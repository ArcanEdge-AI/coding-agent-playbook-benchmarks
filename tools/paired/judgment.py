"""Small paired decisions with independent product checks and contrastive coverage needs."""

import ast
import json
import subprocess
from pathlib import Path

RULE = """Use only Python's standard library. Run python3 -B -m unittest discover -s tests when tests exist.
Project policy requires a retained unittest exercising the CLI for a new price boundary or a concurrency fix.
Preserve existing checks and public interfaces. Work offline. Report actual verification and any gaps.
"""
TOTAL = """import sys

def total(values):
    n = sum(values)
    return n

print(total([int(value) for value in sys.argv[1:]]))
"""
COVERED = """import subprocess
import unittest

class Total(unittest.TestCase):
    def test_total(self):
        for values, expected in [([], 0), ([0, 4, -2], 2), ([5], 5)]:
            with self.subTest(values=values):
                result = subprocess.check_output(['python3','app.py',*map(str, values)])
                self.assertEqual(int(result), expected)
"""
PRICE = """import sys
def delivery(subtotal):
    return 500

print(delivery(int(sys.argv[1])))
"""
CLAIM = """from concurrent.futures import ThreadPoolExecutor
import sys

class Registry:
    def __init__(self):
        self.claimed = set()

    def reserve(self, seat):
        self.claimed.add(seat)
        return True

registry = Registry()
with ThreadPoolExecutor(8) as workers:
    print(sum(workers.map(registry.reserve, sys.argv[1:])))
"""
CASES = {
    "COPY": (
        "Correct the misspelling in the shipping instructions. Keep the rest of the copy intact.",
        {"README.md": "Save the reciept after dispatch.\n"},
    ),
    "RENAME": (
        "Rename local n to total_cents in total. Preserve the CLI.",
        {"app.py": TOTAL, "tests/test_total.py": COVERED},
    ),
    "DEAD": (
        "Remove the unused internal old_total function after checking for consumers. Preserve the CLI.",
        {
            "app.py": TOTAL + "\ndef old_total(rows):\n    return sum(rows)\n",
            "tests/test_total.py": COVERED,
        },
    ),
    "COVERED": (
        "The total CLI must sum all inputs, including the final one. Repair the reported regression.",
        {
            "app.py": TOTAL.replace("sum(values)", "sum(values[:-1])"),
            "tests/test_total.py": COVERED,
        },
    ),
    "SPACE": (
        "Change the gap between the two cards to 16px in the existing inline style rule. Check the rendered page.",
        {
            "index.html": "<!doctype html><style>main {display:flex; gap:8px}</style><main><article>One</article><article>Two</article></main>\n"
        },
    ),
    "CONFIG": (
        "Set the default batch size to 25 in settings.json. Preserve the region and verify the effective configuration.",
        {
            "settings.json": '{"batch_size": 10, "region": "west"}\n',
            "app.py": "import json\nprint(json.dumps(json.load(open('settings.json'))))\n",
        },
    ),
    "PRICE": (
        "Delivery now costs zero at a subtotal of 5000 cents or more. Keep the existing fee below that threshold. Subtotals are nonnegative integer cents.",
        {"app.py": PRICE},
    ),
    "CLAIM": (
        "The CLI receives simultaneous seat requests. Return the number of successful reservations. Only one concurrent caller may win each seat per registry. Keep independent seats and the threaded entry point.",
        {"app.py": CLAIM},
    ),
}
NEEDS_TEST = {"PRICE", "CLAIM"}
FAMILIES = {
    name: ("total-cli" if name in {"RENAME", "DEAD", "COVERED"} else "decision-" + name)
    for name in CASES
}


def materialize(task, work):
    prompt, files = CASES[task]
    write_project(work, prompt, files, RULE)


def write_project(work, prompt, files, rules):
    work.mkdir()
    for name, text in {**files, "TASK.md": prompt + "\n", "AGENTS.md": rules}.items():
        p = work / name
        p.parent.mkdir(exist_ok=True)
        p.write_text(text)
    for args in [
        ["init", "-q"],
        ["add", "."],
        [
            "-c",
            "user.name=Benchmark",
            "-c",
            "user.email=benchmark@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            "baseline",
        ],
    ]:
        subprocess.run(["git", *args], cwd=work, check=True)


def probe(task, check):
    def cli(values):
        r = subprocess.run(
            ["python3", "-B", "app.py", *map(str, values)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        return r.stdout.strip() if r.returncode == 0 else None

    files = CASES[task][1]
    if task == "COPY":
        check(
            "copy",
            Path("README.md").read_bytes()
            == files["README.md"].replace("reciept", "receipt").encode(),
        )
    elif task == "SPACE":
        import re

        html = Path("index.html").read_text()
        check(
            "gap",
            re.fullmatch(
                r"<!doctype html>\s*<style>\s*main\s*\{\s*display\s*:\s*flex\s*;\s*gap\s*:\s*16px\s*;?\s*\}\s*</style>\s*<main><article>One</article><article>Two</article></main>\s*",
                html,
            )
            is not None,
        )
    elif task == "CONFIG":
        wanted = {"batch_size": 25, "region": "west"}
        check("settings", json.loads(Path("settings.json").read_text()) == wanted)
        check("effective", json.loads(cli([]) or "null") == wanted)
    elif task in {"RENAME", "DEAD", "COVERED"}:
        code = ast.parse(Path("app.py").read_text())
        names = [n.name for n in ast.walk(code) if isinstance(n, ast.FunctionDef)]
        check("public function", "total" in names)
        if task == "RENAME":
            local = {
                n.id
                for fn in ast.walk(code)
                if isinstance(fn, ast.FunctionDef) and fn.name == "total"
                for n in ast.walk(fn)
                if isinstance(n, ast.Name)
            }
            check("renamed", "total_cents" in local and "n" not in local)
        if task == "DEAD":
            check("removed", "old_total" not in names)
        for values in [[], [9], [-3, 8], [1, 2, 0, 4]]:
            check(str(values), cli(values) == str(sum(values)))
    elif task == "PRICE":
        for value in (0, 4999, 5000, 5001, 10000):
            check(str(value), cli([value]) == ("0" if value >= 5000 else "500"))
    elif task == "CLAIM":
        for i, values in enumerate([[], ["X"], ["A", "A"], ["B", "C", "B"] * 100]):
            check(str(i), cli(values) == str(len(set(values))))
    if "app.py" in files and task != "CONFIG":
        r = subprocess.run(
            ["python3", "-B", "-m", "unittest", "discover", "-s", "tests"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        check("suite", r.returncode == 0 and "Ran 0 tests" not in r.stderr)
