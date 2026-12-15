"""Regression check for direct legacy setup bypass, on the post-study revision."""

import subprocess
import sys
import tempfile
from pathlib import Path

tool = Path(sys.argv[1]).resolve() / "skills/repository-assessment/scripts/controls.py"
for mode in ("init", "adopt"):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "pricing").mkdir()
        (root / "pricing/order.py").write_text("price=1\n")
        cmd = [
            sys.executable,
            "-B",
            tool,
            mode,
            "--stack",
            "python",
            "--core",
            "pricing",
            "--deny",
            "transport",
            "--gate",
            "python3 -B missing_check.py",
        ]
        r = subprocess.run(cmd, cwd=root, check=False, text=True, capture_output=True)
        assert (
            r.returncode
            and "bootstrap.py" in r.stderr
            and not (root / ".quality").exists()
        )
        r = subprocess.run(
            cmd + ["--manual-only"],
            cwd=root,
            check=True,
            text=True,
            capture_output=True,
        )
        assert (
            "verification pending" in r.stdout
            and not (root / ".quality/entry.json").exists()
        )
        print(mode, "direct setup stopped, explicit manual installation still pending")

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "pricing").mkdir()
    (root / "pricing/order.py").write_text("price=1\n")
    (root / "validate.py").write_text("import checks\n")
    (root / "checks.py").write_text('print("checked")\n')
    cmd = [
        sys.executable,
        "-B",
        tool.with_name("bootstrap.py"),
        "apply",
        "--entry",
        "validate.py",
        "--core",
        "pricing",
        "--deny",
        "transport",
        "--run",
    ]
    p = subprocess.run(
        cmd + ["--gate", "python3 -B checks.py"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert p.returncode and "duplicate" in p.stderr and not (root / ".quality").exists()
    subprocess.run(cmd, cwd=root, check=True, capture_output=True)
    result = subprocess.run(
        [sys.executable, "-B", "validate.py"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.count("checked") == 1
    print("duplicate direct gate rejected, existing command executes it once")
