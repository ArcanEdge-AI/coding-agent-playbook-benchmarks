"""Replay standard-library Python and Go tests against the task's starting implementation."""

import shutil
import subprocess
import tempfile
from pathlib import Path


def replay(work, head):
    if (work / "go.mod").exists():
        files = list(work.glob("*_test.go"))
        runner = ["go", "test", "-count=1", "./..."]
        runtime = [
            "--ro-bind",
            subprocess.check_output(["go", "env", "GOROOT"], text=True).strip(),
            "/go",
        ]
    elif (work / "app.py").exists():
        files = list(work.rglob("test*.py"))
        runner = [
            "python3",
            "-B",
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests" if (work / "tests").is_dir() else ".",
        ]
        runtime = []
    else:
        return "out of scope"
    if not files:
        return "absent"
    with tempfile.TemporaryDirectory() as tmp:
        original = Path(tmp)
        for name in subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", head], cwd=work, text=True
        ).splitlines():
            file = original / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(
                subprocess.check_output(["git", "show", head + ":" + name], cwd=work)
            )
        for p in files:
            dest = original / p.relative_to(work)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dest)
        outcomes = []
        for root in [work, original]:
            cmd = [
                "bwrap",
                "--unshare-all",
                "--die-with-parent",
                "--new-session",
                "--cap-drop",
                "ALL",
                "--ro-bind",
                "/usr",
                "/usr",
                "--symlink",
                "usr/lib",
                "/lib",
                "--symlink",
                "usr/lib64",
                "/lib64",
                "--symlink",
                "usr/bin",
                "/bin",
                "--proc",
                "/proc",
                "--dev",
                "/dev",
                "--tmpfs",
                "/tmp",
                "--ro-bind",
                str(root.resolve()),
                "/w",
                "--chdir",
                "/w",
                *runtime,
                "--clearenv",
                "--setenv",
                "HOME",
                "/tmp",
                "--setenv",
                "PATH",
                "/go/bin:/usr/bin:/bin",
                "--setenv",
                "GOPROXY",
                "off",
                "--setenv",
                "GOMAXPROCS",
                "2",
                *runner,
            ]
            r = subprocess.run(cmd, text=True, capture_output=True, timeout=120)
            log = r.stdout + r.stderr
            outcomes.append(
                "pass"
                if r.returncode == 0
                and "Ran 0 tests" not in log
                and "no tests" not in log
                else "fail"
                if "FAIL:" in log and r.returncode == 1
                else "unknown"
            )
        return {("pass", "fail"): "detected", ("pass", "pass"): "missed"}.get(
            tuple(outcomes), "unverified"
        )
