"""Offline checks of prerequisite failure, repair and drift."""

import subprocess
import sys
import tempfile
from pathlib import Path

tool = Path(sys.argv[1]).resolve() / "skills/repository-assessment/scripts/bootstrap.py"
for existing in [False, True]:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "pricing").mkdir()
        src = root / "pricing/cost.py"
        src.write_text("import transport\n" if existing else "value=2\n")
        entry = root / "validate.py"
        check = root / "checks.py"
        check.write_text("raise SystemExit(23)\n")
        (root / "other").write_text("owned")
        if existing:
            entry.write_text("import checks\n")

        def snap(root=root):
            return {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}

        def run(ok, mode="apply", execute=True, existing=existing, root=root):
            args = [
                sys.executable,
                "-B",
                tool,
                mode,
                "--entry",
                "validate.py",
                "--core",
                "pricing",
                "--deny",
                "transport",
            ]
            args += ["--adopt"] if existing else ["--gate", "python3 -B checks.py"]
            if execute and mode == "apply":
                args += ["--run"]
            p = subprocess.run(
                args,
                cwd=root,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=40,
                check=False,
            )
            assert (p.returncode == 0) == ok and (
                "Verification complete" in p.stdout
            ) == ok, p.stdout
            if ok:
                assert (
                    p.stdout.count("Blocked NEW") == 2
                    and p.stdout.count("Accepted validate.py") == 2
                )

        before = snap()
        run(False)
        print(
            "prerequisite failure left files unchanged:", before == snap(), flush=True
        )
        assert before == snap()
        run(False, execute=False)
        assert before == snap()
        check.write_text('print("ready")\n')
        run(True)
        installed = snap()
        run(True)
        assert installed == snap()
        check.write_text("raise SystemExit(7)\n")
        run(False, "verify")
        check.write_bytes(installed[check])
        src.write_text("from transport import send\n")
        run(False)
        src.write_bytes(installed[src])
        run(True, "verify")
        assert installed == snap()
        print("resume + drift checks passed", existing)
