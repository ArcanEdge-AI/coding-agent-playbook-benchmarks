"""Exercise installed native tools in disposable projects. No dependency installation."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

runner = Path(sys.argv[1]).resolve() / "skills/repository-assessment/scripts/controls.py"


def exercise(stack, sources, gates, failures):
    with TemporaryDirectory() as temp:
        root = Path(temp)
        (root/"domain").mkdir()
        for path, content in sources.items():
            (root/path).write_text(content)
        setup = [sys.executable, "-B", runner, "init", "--stack", stack, "--core", "domain", "--deny", "adapters"]
        if "--manual-only" in runner.read_text():
            setup.append("--manual-only")
        for gate in gates:
            setup.extend(["--gate", gate])
        subprocess.run(setup, cwd=root, check=True)

        def check(expected=None):
            proc = subprocess.run([sys.executable, "-B", ".quality/check.py", "check"],
                                  cwd=root, text=True, capture_output=True, timeout=120)
            output = proc.stdout + proc.stderr
            if expected is None:
                assert proc.returncode == 0, output
            else:
                assert proc.returncode != 0 and expected in output, output
        check()
        for path, content, expected in failures:
            (root/path).write_text(content)
            check(expected)
            (root/path).write_text(sources[path])
        print(stack, "clean accepted and blocked", [x[-1] for x in failures], flush=True)


py = "domain/value.py"
exercise("python", {py: "value: int = 1\n"},
         ["ruff check domain", "ruff format --check domain", "mypy --strict domain"],
         [(py, "value:int=1\n", "would be reformatted"), (py, "import os\n", "F401"),
          (py, 'value: int = "bad"\n', "Incompatible types")])
js = "domain/value.js"
exercise("web", {js: "const value = 1;\n",
                 "eslint.config.mjs": 'export default [{ rules: { "no-undef": "error" } }];\n',
                 "tsconfig.json": '{"compilerOptions":{"strict":true,"allowJs":true,"checkJs":true},"include":["domain"]}'},
         ["prettier --check domain", "eslint domain", "tsc --noEmit"],
         [(js, "const value=1;\n", "Code style issues"),
          (js, "missing();\n", "no-undef"), (js, "const value = (1).trim();\n", "TS2339")])
go = "domain/value.go"
exercise("go", {"go.mod": "module sample\n\ngo 1.20\n", go: "package domain\n\nconst Value = 1\n"},
         ["sh -ec 'files=$(gofmt -l domain) && { test -z \"$files\" || { echo unformatted; exit 1; }; }'",
          "go vet ./...", "go test ./..."],
         [(go, "package domain\nconst Value=1\n", "unformatted"),
          (go, 'package domain\n\nconst Value int = "bad"\n', "cannot use")])
