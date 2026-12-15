"""Exercise setup with disposable Python projects. No inference or network."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

tool = (
    Path(sys.argv[1]).resolve() / "skills/repository-assessment/scripts/setup_python.py"
)
entry = """import subprocess, sys
import smoke
subprocess.run([sys.executable, '-B', '.quality/check.py', 'check'], check=True)
"""


def exercise(work, mode, ok, expected):
    run = subprocess.run(
        [
            sys.executable,
            "-B",
            tool,
            mode,
            "--core",
            "logic",
            "--deny",
            "storage",
            "--entry",
            "python3 -B validate.py",
        ],
        cwd=work,
        capture_output=True,
        text=True,
        timeout=30,
    )
    log = run.stdout + run.stderr
    assert (run.returncode == 0) == ok and expected in log, log
    if ok:
        assert "forbidden dependency storage" in log and " | suppression |" in log
    assert not list(work.glob("logic/tmp*.py"))
    assert (work / "notes.txt").read_text() == "keep"


for mode in ("init", "adopt"):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "logic").mkdir()
        source = root / "logic/module.py"
        source.write_text("import storage\n" if mode == "adopt" else "x = 1\n")
        (root / "notes.txt").write_text("keep")
        public = root / "validate.py"
        public.write_text(entry)
        smoke = root / "smoke.py"
        smoke.write_text("print('smoke ran')\n")
        if mode == "adopt":
            exercise(root, "init", False, "Fresh projects must start clean")
            assert not (root / ".quality").exists()
        exercise(root, mode, True, "smoke ran")
        policy = (root / ".quality/policy.json").read_bytes()
        exercise(root, mode, True, "smoke ran")
        public.write_text("import smoke\n")
        exercise(root, mode, False, "omitted checker evidence")
        public.write_text(entry.replace("check=True", "check=False"))
        exercise(root, mode, False, "Expected rejection")
        public.write_text(entry)
        smoke.write_text("raise SystemExit(17)\n")
        exercise(root, mode, False, "exit 17")
        smoke.write_text("print('smoke ran')\n")
        source.write_text("import storage as replacement\n")
        exercise(root, mode, False, "forbidden dependency")
        assert (root / ".quality/policy.json").read_bytes() == policy
        print(
            mode,
            "clean, linked, skipped, swallowed, failing prerequisite and replacement checks passed",
        )
