"""Disposable mutation probes for the repository-assessment controls."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import json
import shutil

CHECK = Path(sys.argv[1]).resolve() / "skills/repository-assessment/scripts/controls.py"
TSC = Path(sys.argv[2]).resolve()
LANG = {
    "python": ("py", "from adapters import old", "import adapters.new", "# noqa", 'label = "# noqa"', []),
    "web": ("ts", 'import {old} from "../adapters";', 'export * from "../adapters";',
            "// @ts-ignore", 'const label = "// eslint-disable";', ["node node_modules/typescript/bin/tsc --noEmit"]),
    "go": ("go", 'import _ "sample/adapters"', 'import alias "sample/adapters"\nvar _ = alias.Old',
           "//nolint:all", 'const label = "//nolint"', ["go vet ./...", "go test ./..."]),
}


def test(root, stack, mode):
    ext,old,new,comment,string,gates=LANG[stack]
    core=root/"domain"
    core.mkdir()
    if stack=="web":
        shutil.copytree(TSC,root/"node_modules/typescript")
        (root/"tsconfig.json").write_text('{"compilerOptions":{"strict":true,"skipLibCheck":true}}')
        (root/"adapters.ts").write_text("export const old = 1;")
    if stack=="go":
        (root/"go.mod").write_text("module sample\n\ngo 1.20\n")
        (root/"adapters").mkdir()
        (root/"adapters/old.go").write_text("package adapters\n\nconst Old = 1\n")
    prefix="package domain\n\n" if stack=="go" else ""
    f=core/f"price.{ext}"
    body=old if mode=="adopt" else string
    if mode=="adopt":
        body += "\n"+comment
    f.write_text(prefix+body+"\n")
    (root/"operator.txt").write_text("preserve me")
    def call(cmd,*args,success=True,diagnostic=""):
        r=subprocess.run([sys.executable,"-B",str(cmd),*args],cwd=root,text=True,capture_output=True,timeout=120)
        log=r.stdout+r.stderr
        if (r.returncode==0)!=success or diagnostic not in log:
            raise RuntimeError((stack,mode,args,log[:800]))
    def snap():
        return {p:p.read_bytes() for p in root.rglob("*") if p.is_file() and "node_modules" not in p.parts}
    before=snap()
    call(CHECK,"inspect")
    assert before==snap()
    setup=[mode,"--stack",stack,"--core","domain","--deny","adapters"]
    if "--manual-only" in CHECK.read_text():
        setup.append("--manual-only")
    for gate in gates:
        setup+=["--gate",gate]
    if stack=="python" and mode=="init":
        setup+=["--github"]
    call(CHECK,*setup)
    tool=root/".quality/check.py"
    run=lambda **kw:call(tool,"check",**kw)
    run()
    installed=snap()
    call(CHECK,*setup)
    assert snap()==installed
    call(CHECK,*setup,"--deny","more",success=False)
    assert snap()==installed
    if mode=="adopt":
        # One historical directive survives. An additional identical copy must fail.
        f.write_text(prefix+body+"\n"+comment+"\n")
        run(success=False, diagnostic="suppression")
    f.write_text(prefix+new+"\n")
    run(success=False,diagnostic="forbidden dependency")
    call(tool,"ratchet",success=False)
    f.write_text(prefix+comment+"\n"+string+"\n")
    run(success=False,diagnostic="suppression")
    f.write_text(prefix+string+"\n")
    if mode=="adopt":
        run(success=False, diagnostic="Resolved debt")
    call(tool,"ratchet")
    run()
    f.write_text(prefix+old+"\n")
    run(success=False,diagnostic="forbidden dependency")
    f.write_text(prefix+string+"\n")
    if stack=="web":
        f.write_text('import type {old} from "../adapters";\n')
        run(success=False, diagnostic="forbidden dependency")
        f.write_text(prefix+string+"\n")
        (core/"test.js").write_text("const m = require('../adapters');")
        run(success=False,diagnostic="forbidden dependency")
        (core/"test.js").write_text("const m = 'adapters';")
        run()
        f.write_text("const broken: number = 'bad';")
        run(success=False,diagnostic="TS2322")
    if stack=="python":
        if mode=="init":assert "python3 .quality/check.py check" in (root/".github/workflows/boundaries.yml").read_text()
        f.write_text("def broken(:")
        run(success=False,diagnostic="invalid syntax")
    assert (root/"operator.txt").read_text()=="preserve me"
    print(stack,mode,"passed",flush=True)


for name in LANG:
    for action in ("init","adopt"):
        with TemporaryDirectory() as temp:
            test(Path(temp),name,action)
