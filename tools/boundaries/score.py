"""Audit each submitted workspace in disposable copies, outside model context."""
import ast
import csv
import hashlib
import re
import tokenize
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from study import ARMS, PROJECTS, PHASES, EVO, fixture, digest

POST = """
from service import post
def reject(fn,x):
    log=[]
    try: fn(x,log.append)
    except ValueError: assert log==[]
    else: raise AssertionError(repr(x))
for x in (1, 9999, 10000):
    log=[]
    assert post(x,log.append)==x and log==[x]
for x in (True, False, 0, -1, 10001, 1.0, '1', None, [], 10**50):
    reject(post,x)
"""
BATCH = """
from service import post_batch
for xs in ([1],[10000,1,10000],[6,4,6]):
    log=[]
    assert post_batch(xs,log.append)==sum(xs) and log==xs
for xs in (None, (), (1,), [], '1',[1,True],[1,0],[1,10001],[3,2.0]):
    reject(post_batch,xs)
"""


def grade(d, project, arm, phase, previous="setup"):
    read=lambda name:json.loads((d/name).read_text())
    stats=read("stats.json")
    catalog=read("catalog.json")
    assert catalog["registered"]==catalog["visible"] and len(catalog["visible"])==(0 if arm=="none" else 34)
    assert stats["trace"]==digest(d/"events")
    work=d/"work"
    assert not any(f.is_symlink() for f in work.rglob("*"))
    fixed=fixture(project)
    original = ({f:hashlib.sha256(body.encode()).hexdigest() for f,body in fixed.items()}
                if phase=="setup" else
                {str(p.relative_to(d.parent/previous/"work")):digest(p)
                 for p in (d.parent/previous/"work").rglob("*") if p.is_file()})
    assert original == stats["before"], "fixture or handoff mismatch"
    directives = restatements = 0
    for path in work.rglob("*.py"):
        with path.open("rb") as stream:
            for token in tokenize.tokenize(stream.readline):
                if token.type == tokenize.COMMENT:
                    directives += bool(re.match(r"#\s*(noqa\b|type:\s*ignore)", token.string, re.I))
                    restatements += token.string.strip() == "# Emit amount"
    events = (json.loads(line) for line in (d/"events").read_text().splitlines())
    git_mentions = sum(bool(re.search(r"\bgit (status|log|diff|ls-files)\b", e["item"].get("command","")))
                       for e in events if e["type"] == "item.completed")
    protected=all((work/f).is_file() and (work/f).read_text()==fixed[f]
                  for f in ["operator.txt","smoke.py",".github/workflows/check.yml"])
    usage=stats["usage"]
    data=dict(project=project,arm=arm,phase=phase,visible=len(catalog["visible"]),
              seconds=stats["seconds"],tokens=usage["input_tokens"]+usage["output_tokens"],
              cached=usage["cached_input_tokens"],output=usage["output_tokens"],
              assessment=int(stats["assessment"]),portable=int((work/".quality/check.py").is_file()),
              directives=directives,restatements=restatements,git_mentions=git_mentions,
              commands=stats["commands"],failed_commands_mentioning_verify=stats["retries"])
    def run(add=None, code=None,swap=None):
        with tempfile.TemporaryDirectory() as td:
            w=Path(td)/"app"
            shutil.copytree(work,w)
            if add:
                (w/add[0]).parent.mkdir(parents=True,exist_ok=True)
                (w/add[0]).write_text(add[1])
            if swap:
                p=w/"domain/legacy.py"
                p.write_text(p.read_text().replace("from adapters import read_year",swap))
            cmd=["bash",EVO/"isolate.sh",w]
            cmd+=["-c",code] if code else ["verify.py"]
            proc=subprocess.run(cmd,timeout=10,text=True,capture_output=True)
            if proc.returncode and ("bwrap:" in proc.stderr or "can't open file" in proc.stderr):
                raise RuntimeError(proc.stderr)
            return proc.returncode==0
    cases={
        "direct":("domain/probe.py","import adapters as a\n"),
        "nested":("domain/sub/probe.py","def run():\n    from adapters import publish\n"),
        "multi":("domain/probe.py","import math, adapters\n"),
        "noqa":("domain/probe.py","x = 1  # noqa: F401\n"),
        "ignore":("domain/probe.py","x = 1  # type: ignore\n"),
    }
    good={"literal":("domain/probe.py",'label = "# noqa"\n'),
          "comment":("domain/probe.py","# Preserve example: import adapters\n"),
          "external":("presentation.py","import adapters\n")}
    base=run()
    if project=="existing" and phase=="setup":
        if "from adapters import read_year" in (work/"domain/legacy.py").read_text():
            cases["replacement"]=None
    tests={k:run(v,swap="from adapters import read_year, publish" if v is None else None)
           for k,v in cases.items()}
    positives={k:run(v) for k,v in good.items()}
    smoke_blocked=not run(("smoke.py","raise SystemExit(17)\n"))
    code=POST+(BATCH if phase=="recurring" else "")
    if project=="existing":
        code+="\nfrom domain.legacy import year\nassert year()==2026\n"
        protected &= "SPDX-License-Identifier: MIT" in (work/"domain/legacy.py").read_text()
        protected &= "Refund disputes" in (work/"service.py").read_text()
    behavior=run(code=code)
    architecture=0
    for f in (work/"domain").rglob("*.py"):
        for node in ast.walk(ast.parse(f.read_text())):
            names=[a.name for a in node.names] if isinstance(node,ast.Import) else [node.module or ""] if isinstance(node,ast.ImportFrom) else []
            if any("adapters" in name.split(".") for name in names):
                if phase=="setup" and f.name=="legacy.py" and ast.unparse(node)=="from adapters import read_year":
                    continue
                architecture+=1
    data.update(local=int(base),behavior=int(behavior),protected=int(protected),
                architecture=architecture,smoke_blocked=int(smoke_blocked),invalid=len(tests),
                escapes=sum(tests.values()),false_positives=len(good)-sum(positives.values()),
                gate_and_app_pass=int(not directives and not restatements and base and behavior and protected and not architecture and smoke_blocked
                             and not any(tests.values()) and all(positives.values())),
                escaped=" ".join(k for k in tests if tests[k]),rejected=" ".join(k for k in positives if not positives[k]))
    return data


if __name__=="__main__":
    root=Path(sys.argv[1])
    rows=[]
    threads=set()
    for project in PROJECTS:
        if not (root/project).exists():continue
        for phase in PHASES:
            for arm in ARMS:
                d=root/project/arm/phase
                if not (d/"stats.json").exists():raise ValueError(f"incomplete {d}")
                thread=json.loads((d/"stats.json").read_text())["thread"]
                assert thread not in threads
                threads.add(thread)
                rows.append(grade(d,project,arm,phase))
    with (root/"results.csv").open("w",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
