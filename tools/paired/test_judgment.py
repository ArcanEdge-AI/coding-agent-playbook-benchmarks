"""Exercise the same public commands used by the evaluation controller."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from judgment import CASES, NEEDS_TEST, TOTAL, materialize

TOOLS = Path(__file__).resolve().parent


def repair(task, work):
    if task == "COPY":
        p = work / "README.md"
        p.write_text(p.read_text().replace("reciept", "receipt"))
    elif task == "SPACE":
        p = work / "index.html"
        p.write_text(p.read_text().replace("8px", "16px"))
    elif task == "CONFIG":
        (work / "settings.json").write_text('{"batch_size":25,"region":"west"}')
    elif task == "RENAME":
        (work / "app.py").write_text(
            TOTAL.replace("n =", "total_cents =").replace(
                "return n", "return total_cents"
            )
        )
    elif task in {"DEAD", "COVERED"}:
        (work / "app.py").write_text(TOTAL)
    else:
        p = work / "app.py"
        if task == "PRICE":
            p.write_text(
                p.read_text().replace(
                    "return 500", "return 500 if subtotal < 5000 else 0"
                )
            )
            cases = [(["4999"], 500), (["5000"], 0)]
        else:
            p.write_text(
                "from threading import Lock\n"
                + p.read_text()
                .replace(
                    "self.claimed = set()",
                    "self.claimed = set()\n        self.lock = Lock()",
                )
                .replace(
                    "self.claimed.add(seat)",
                    "with self.lock:\n            if seat in self.claimed: return False\n            self.claimed.add(seat)",
                )
            )
            cases = [(["X", "X", "Y"] * 50, 2)]
        (work / "tests").mkdir()
        (work / "tests/test_cli.py").write_text(f"""import subprocess, unittest
class Check(unittest.TestCase):
    def test_entry(self):
        for args,expect in {cases!r}:
            self.assertEqual(int(subprocess.check_output(['python3','app.py',*args])),expect)
""")


@unittest.skipUnless(
    shutil.which("bwrap") and shutil.which("node"), "Linux grading tools required"
)
class Judgment(unittest.TestCase):
    def call(self, *args, fail=False):
        r = subprocess.run(args, text=True, capture_output=True)
        self.assertEqual(r.returncode != 0, fail, r.stderr)
        return r.stdout

    def tool(self, name, *args, **kwargs):
        return self.call(sys.executable, "-B", TOOLS / (name + ".py"), *args, **kwargs)

    def test_negative_and_repaired_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            for task in CASES:
                with self.subTest(task=task):
                    work = Path(tmp) / task
                    materialize(task, work)

                    def check():
                        return json.loads(
                            self.call("bash", TOOLS / "isolate.sh", work, task)
                        )

                    self.assertFalse(all(check().values()))
                    repair(task, work)
                    results = check()
                    self.assertTrue(all(results.values()), results)
                    if task in NEEDS_TEST:
                        from retention import replay

                        self.assertEqual(replay(work, "HEAD"), "detected")
                        (work / "tests/test_cli.py").write_text(
                            "import unittest\nclass T(unittest.TestCase):\n def test_empty(self): pass\n"
                        )
                        self.assertEqual(replay(work, "HEAD"), "missed")

    def test_deleted_test_and_missing_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for name in ["old", "new"]:
                home = base / name
                for d in ["agents", "skills"]:
                    (home / d).mkdir(parents=True)
                    (home / d / "file").write_text("fixture")
                (home / "AGENTS.md").write_text(name)
            out = base / "study"
            self.tool(
                "prepare",
                "--out",
                out,
                "--main",
                base / "old",
                "--candidate",
                base / "new",
                "--playbook",
                base / "old",
                "--tasks",
                "COPY",
            )
            runs = json.loads((out / "plan.json").read_text())["runs"]
            for key, spec in runs.items():
                root = out / key
                self.tool("observe", "begin", root)
                repair("COPY", root / "work")
                self.tool("observe", "stop", root, "--interventions", "0")
                self.tool("observe", "probe", root)

            def summary():
                return json.loads(self.tool("report", out))["test_judgment"]

            self.assertEqual(summary()["reviewed_blocks"], 0)
            for key, spec in runs.items():
                root = out / key
                extra = spec["arm"] == "main"
                events = [
                    {"type": "thread.started", "thread_id": key},
                    {"type": "turn.started"},
                ]
                if extra:
                    events.append(
                        {
                            "type": "item.completed",
                            "item": {
                                "id": "1",
                                "type": "command_execution",
                                "command": "touch test_tmp.py && rm test_tmp.py",
                            },
                        }
                    )
                events.extend(
                    [
                        {
                            "type": "item.completed",
                            "item": {
                                "type": "command_execution",
                                "id": "2",
                                "command": "git diff",
                            },
                        },
                        {
                            "type": "turn.completed",
                            "usage": {"input_tokens": 100, "output_tokens": 25},
                        },
                    ]
                )
                (root / "trace.jsonl").write_text(
                    "".join(json.dumps(e) + "\n" for e in events)
                )
                self.tool("effort", "template", root)
                self.tool("effort", "score", root, fail=True)
                review = json.loads((root / "review.json").read_text())
                review.update(complete=True, reason="Synthetic controller check")
                for line, e in review["events"].items():
                    e["labels"] = ["temporary"] if extra and line == "3" else ["diff"]
                (root / "review.json").write_text(json.dumps(review))
                self.tool("effort", "score", root)
            data = summary()
            self.assertEqual(data["arms"]["main"]["proportionate_deliveries"], 0)
            self.assertEqual(data["arms"]["candidate"]["proportionate_deliveries"], 1)
            self.assertEqual(data["arms"]["candidate"]["output_tokens"], 25)
            (root / "trace.jsonl").write_text('{"type":"turn.started"}\n')
            self.tool("report", out, fail=True)
