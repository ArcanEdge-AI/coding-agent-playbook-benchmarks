"""Offline integration probes. Supply an isolated PATH and TypeScript via NODE_PATH."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

tool = Path(sys.argv[1]).resolve() / "skills/repository-assessment/scripts/bootstrap.py"
py = sys.executable


def snapshot(root):
    return {
        str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()
    }


def execute(root, cmd, ok=True, contains=""):
    r = subprocess.run(
        cmd,
        cwd=root,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=180,
    )
    if (r.returncode == 0) != ok or contains not in r.stdout:
        raise AssertionError((cmd, r.returncode, r.stdout[-1100:]))
    return r.stdout


def test(root, stack, adopt):
    core = root / "pricing"
    core.mkdir()
    entry = root / "validate.py"
    prefix = ""
    if stack == "python":
        src = core / "cost.py"
        bad, other = "import transport", "from transport import send"
        gate = "python3 -B checks.py"
        (root / "checks.py").write_text("print('old check')\n")
    elif stack == "web":
        src = core / "cost.ts"
        (root / "tsconfig.json").write_text(
            '{"compilerOptions":{"allowJs":true,"strict":true,"skipLibCheck":true}}'
        )
        (core / "calc.js").write_text("export const cents = 1;\n")
        (root / "transport.ts").write_text("export const send = 1;\n")
        bad, other = (
            'import {send} from "../transport";',
            'export * from "../transport";',
        )
        gate = "tsc --noEmit"
    else:
        src = core / "cost.go"
        (root / "go.mod").write_text("module sample\n\ngo 1.20\n")
        (root / "transport").mkdir()
        (root / "transport/send.go").write_text("package transport\n\nconst Send = 1\n")
        prefix = "package pricing\n\n"
        bad, other = (
            'import _ "sample/transport"',
            'import api "sample/transport"\nvar _ = api.Send',
        )
        gate = "go vet ./..."
    src.write_text(prefix + (bad if adopt else "") + "\n")
    args = ["--core", "pricing", "--deny", "transport", "--entry", entry.name]
    if adopt:
        entry.write_text("# Keep the original checks\nimport checks\n")
        (root / "checks.py").write_text("print('old check')\n")
        args += ["--adopt"]
        if stack != "python":
            args += ["--stack", stack, "--gate", gate]
    else:
        args += ["--gate", gate]

    def run(action, *extra, ok=True, contains=""):
        return execute(root, [py, "-B", tool, action, *args, *extra], ok, contains)

    before = snapshot(root)
    run("plan", contains="Inventory")
    assert snapshot(root) == before
    if adopt:
        args.remove("--adopt")
        run("apply", "--run", ok=False, contains="Fresh projects must start clean")
        assert snapshot(root) == before
        args.append("--adopt")
    run("apply", "--run", contains="Verification complete")
    after = snapshot(root)
    report = run("apply", "--run", contains="suppression")
    assert "forbidden dependency transport" in report and snapshot(root) == after
    if adopt:
        assert (
            entry.read_bytes().startswith(before["validate.py"])
            and "old check" in report
        )
    run("apply", "--deny", "another", ok=False, contains="Policy differs")
    assert snapshot(root) == after
    if stack == "python":
        (root / "checks.py").write_text("raise SystemExit(19)\n")
        run("verify", ok=False, contains="Public command failed")
        (root / "checks.py").write_bytes(after["checks.py"])
        entry.write_text("print('bypass')\n")
        run("apply", ok=False, contains="Public entry changed")
        assert entry.read_text() == "print('bypass')\n"
        entry.write_bytes(after["validate.py"])
        runner = root / ".quality/check.py"
        runner.write_text("raise SystemExit(0)\n")
        run("verify", ok=False, contains="Checker changed")
        runner.write_bytes(after[".quality/check.py"])
    public = [py, "-B", entry.name]
    src.write_text(prefix + other + "\n")
    execute(root, public, False, "forbidden dependency")
    execute(
        root, [py, "-B", ".quality/check.py", "ratchet"], False, "forbidden dependency"
    )
    assert (root / ".quality/policy.json").read_bytes() == after[".quality/policy.json"]
    if adopt:
        src.write_text(prefix + "\n")
        execute(root, public, False, "Resolved debt")
        execute(root, [py, "-B", ".quality/check.py", "ratchet"])
        run("apply", "--run")
        assert json.loads((root / ".quality/policy.json").read_text())["baseline"] == {}
        src.write_text(prefix + bad + "\n")
        execute(root, public, False, "forbidden dependency")
    if stack == "web":
        (core / "calc.js").write_text("const m = require('../transport');\n")
        src.write_text("\n")
        execute(root, public, False, "forbidden dependency")
    print(stack, "adopt" if adopt else "new", "passed", flush=True)


for stack in ("python", "web", "go"):
    for adopt in [False, True]:
        with tempfile.TemporaryDirectory() as tmp:
            test(Path(tmp), stack, adopt)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "pricing").mkdir()
    (root / "pricing/main.py").write_text("pass\n")
    (root / "validate.py").write_text("raise SystemExit(0)\n")
    args = [
        py,
        "-B",
        tool,
        "apply",
        "--entry",
        "validate.py",
        "--core",
        "pricing",
        "--deny",
        "transport",
    ]
    before = snapshot(root)
    execute(root, args, False, "Custom entry")
    assert before == snapshot(root)
    (root / "other.go").write_text("package main\n")
    execute(root, args, False, "Mixed or unsupported")
    (root / "linked.py").symlink_to(root / "pricing/main.py")
    execute(root, args, False, "linked path")
    print("custom, ambiguous and linked inputs preserved")
