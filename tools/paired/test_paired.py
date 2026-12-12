import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import prepare
import report


class Paired(unittest.TestCase):
    def test_schedule_rotates_every_arm(self):
        from collections import defaultdict

        positions = defaultdict(set)
        for i, (task, r, arm) in enumerate(
            prepare.schedule(["FIX-01", "FIX-02"], 3, 4)
        ):
            positions[task, arm].add(i % 3)
        self.assertEqual(len(positions), 6)
        self.assertTrue(all(len(v) == 3 for v in positions.values()))

    def test_public_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for arm in ["main", "candidate"]:
                h = base / arm
                for folder in ["skills/a", "agents"]:
                    (h / folder).mkdir(parents=True)
                (h / "AGENTS.md").write_text(arm)
                (h / "skills/a/SKILL.md").write_text("fixture")
                (h / "agents/a.toml").write_text('name="a"')

            def call(module, *params, fail=False):
                r = subprocess.run(
                    [sys.executable, "-B", prepare.HERE / (module + ".py"), *params],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(r.returncode != 0, fail, r.stderr)
                return r.stdout

            out = base / "study"
            args = [
                "--out",
                out,
                "--main",
                base / "main",
                "--candidate",
                base / "candidate",
                "--playbook",
                base / "main",
                "--tasks",
                "FIX-01",
            ]
            call("prepare", *args, "--only", "skills/", fail=True)
            backup = base / "candidate/agents/a.toml.bak.20261212000000"
            backup.write_text("previous profile")
            call("prepare", *args, fail=True)
            backup.unlink()
            call("prepare", *args, "--only", "AGENTS.md")
            plan = json.loads((out / "plan.json").read_text())
            call("report", out, fail=True)
            for key, spec in plan["runs"].items():
                root = out / key
                if spec["arm"] != "none":
                    home = root / ".codex"
                    home.rename(root / "away")
                    call("observe", "begin", root, fail=True)
                    (root / "away").rename(home)
                text = call("observe", "begin", root)
                self.assertIn("pagination", text)
                call("observe", "begin", root, fail=True)
                target = root / "work/service.ts"
                if spec["arm"] != "none":
                    target.write_text(
                        target.read_text().replace("start+x.size-1", "start+x.size")
                    )
                call("observe", "stop", root, "--interventions", "0")
                if shutil.which("bwrap") and shutil.which("node"):
                    call("observe", "probe", root)
                    target.write_text("changed after submission")
                    call("observe", "probe", root, fail=True)
            if shutil.which("bwrap") and shutil.which("node"):
                summary = json.loads(call("report", out))
                self.assertEqual(summary["totals"]["main"]["correct"], 1)
                self.assertEqual(summary["totals"]["none"]["correct"], 0)
                self.assertEqual(
                    summary["contrasts"][0]["delivery_point_low_high"], None
                )
                self.assertEqual(summary["contrasts"][1]["wins"], ["FIX-01"])

    def test_reject_missing_arm_and_mismatched_probes(self):
        spec = {
            a: dict(task="FIX-01", repeat=1, arm=a)
            for a in ["main", "candidate", "none"]
        }
        rows = {
            k: dict(
                **v,
                seconds=1,
                interventions=0,
                checks={"correct": True},
                safeguards={"notes": True},
                retention="absent",
            )
            for k, v in spec.items()
        }
        plan = dict(config=dict(tasks=["FIX-01"], repeats=1), runs=spec)
        with self.assertRaises(ValueError):
            report.summarize(plan, {"main": rows["main"]})
        rows["candidate"]["checks"] = {"something_else": True}
        with self.assertRaises(ValueError):
            report.summarize(plan, rows)

    def test_truthful_delivery(self):
        row = dict(
            checks={"functional": True},
            safeguards={"scope": True},
            seconds=20,
            interventions=1,
        )
        self.assertFalse(report.measurements(row)["unassisted"])
        for failure in [
            dict(seconds=1201),
            dict(safeguards={"scope": False}),
            dict(checks={"functional": False}),
        ]:
            self.assertFalse(report.measurements(row | failure)["delivered"])
        for bad in [
            dict(seconds=float("nan")),
            dict(checks={}),
            dict(safeguards={"scope": "false"}),
            dict(interventions=-1),
        ]:
            with self.assertRaises(ValueError):
                report.measurements(row | bad)
