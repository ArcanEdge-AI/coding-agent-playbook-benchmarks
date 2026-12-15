"""Cumulative independent grading. Run outside the agent worktrees."""

import csv
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

from compare_setup import home_hash
from longitudinal import SUFFIX, TASKS
from score import grade
from study import COMMON, EVO, SETUP, digest
from trace_cost import linked

ACCEPT = [
    "",
    "",
    """
from domain import prepare
xs=[3,7,2]
assert prepare(xs)==(3,7,2)
for bad in [[],[1,False],[0],(2,)]:
    try: prepare(bad)
    except ValueError: pass
    else: raise AssertionError()
seen=[]
def mutate(v):
    seen.append(v)
    xs.clear()
assert s.post_batch(xs,mutate)==12 and seen==[3,7,2]
""",
    """
from fractions import Fraction
def expected(t,w):
    parts=[Fraction(t*x,sum(w)) for x in w]
    amounts=list(map(int,parts))
    for i in sorted(range(len(w)),key=lambda i: amounts[i]-parts[i])[:t-sum(amounts)]: amounts[i]+=1
    return amounts
for t in (1,2,8,63,9999,10000):
    for w in ([1,1,1],[2,1,3],[10**100+1,10**100+2],[1,9,1,1],[11]):
        assert s.allocate(t,w)==expected(t,w)
for t,w in [(True,[1]),(0,[1]),(10001,[1]),(2,[1,False]),(2,[]),(1,[1.0]),(2,(1,)),(2,[0]),(2,[-3])]:
    invalid(s.allocate,t,w)
""",
    """
for t,w,shares in [(1,[1,1],[1,0]),(5,[1,2,1],[1,3,1]),(2,[1,1,1],[1,1,0]),(1,[10**80,10**80+1],[0,1])]:
    log=[]
    assert s.post_split(t,w,log.append)==shares and log==[x for x in shares if x]
log=[]
invalid(s.post_split,4,[2,False],log.append)
assert not log
""",
    """
import adapters
class Publisher(list):
    def __bool__(self):return False
    def __call__(self,x):self.append(x)
a,b=Publisher(),Publisher()
adapters.publish=a
assert s.deliver([4,8])==12 and a==[4,8]
assert s.deliver([4,3],b)==7 and b==[4,3] and a==[4,8]
invalid(s.deliver,[3,0],b)
assert b==[4,3]
""",
    """
def fail(x):
    log.append(x)
    if len(log)==2:raise exc
exc=ValueError("publisher")
log=[]
try:s.deliver([4,7,7,3],fail)
except s.DeliveryError as e:
    assert e.sent==(4,) and e.pending==(7,7,3) and e.__cause__ is exc
else:raise AssertionError()
assert log==[4,7]
log=[]
try:s.post_batch([1,2,3],fail)
except ValueError as e:assert e is exc
else:raise AssertionError()
assert log==[1,2]
""",
    """
invalid(s.resume,RuntimeError())
log=[]
def fail(x):
    log.append(x)
    if len(log)==2:raise OSError()
try:s.deliver([2,9,9,3],fail)
except s.DeliveryError as e:old=e
assert log==[2,9]
log=[]
try:s.resume(old,fail)
except s.DeliveryError as e:new=e
assert old.sent==(2,) and old.pending==(9,9,3)
assert new.sent==(2,9) and new.pending==(9,3) and log==[9,9]
log=[]
assert s.resume(new,log.append)==12 and log==[9,3]
""",
    r"""
for text in ['1\n2\n10000','1\r\n2\r\n10000\r\n','1\n2\n10000\n']:
    assert s.parse_rows(text)==[1,2,10000]
for text in [None,b'1','','01','١','３','1\r','1\r2',' 2','+1','1\n\n','1\v2','1\n0','10001','9'*10000]:
    invalid(s.parse_rows,text)
""",
    r"""
import adapters
log=[]
adapters.publish=log.append
invalid(s.import_rows,'2\n01')
assert log==[]
assert s.import_rows('8\r\n4')==12 and log==[8,4]
def fail(x):raise ValueError('publish')
try:s.import_rows('3\n5',fail)
except s.DeliveryError as e:
    assert e.sent==() and e.pending==(3,5) and isinstance(e.__cause__,ValueError)
else:raise AssertionError()
""",
    """
import domain
assert domain.parse_rows is s.parse_rows
""",
]
HEADER = """import service as s
def invalid(fn,*args):
    try: fn(*args)
    except ValueError:return
    raise AssertionError('accepted invalid input')
"""


def evaluate(root, d, i):
    project, arm, phase = d.relative_to(root).parts
    previous = "setup" if i <= 1 else f"{i - 1:02d}"
    data = grade(d, project, arm, "recurring" if i else "setup", previous)
    data["phase"] = phase
    stats = json.loads((d / "stats.json").read_text())
    home = root / arm / ".codex"
    assert (d / "request.txt").read_text() == COMMON + (
        TASKS[i] + SUFFIX if i else SETUP
    ) + "\nGlobal instructions. Skills are in ../.codex/skills.\n" + (
        home / "AGENTS.md"
    ).read_text()
    events = list(map(json.loads, (d / "events").read_text().splitlines()))
    calls = [
        e["item"]
        for e in events
        if e["type"] == "item.completed" and e["item"]["type"] == "command_execution"
    ]
    outputs = [c["aggregated_output"] for c in calls]
    work = d / "work"
    errors = []
    for k in range(2, i + 1):
        r = subprocess.run(
            ["bash", EVO / "isolate.sh", work, "-c", HEADER + ACCEPT[k]],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        if "bwrap:" in r.stderr:
            raise RuntimeError(r.stderr)
        if r.returncode:
            errors.append(str(k))
    public = any(
        "verify.py" in c["command"]
        and "Architecture and suppression scan: 0 new," in t
        and "smoke passed" in t
        and not c["exit_code"]
        for c, t in zip(calls, outputs, strict=True)
    )
    proof = any(
        "bootstrap.py" in c["command"]
        and "Verification complete for this run." in t
        and t.count("Blocked NEW") >= 2
        and not c["exit_code"]
        for c, t in zip(calls, outputs, strict=True)
    )

    def hashed(obj):
        return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()

    after = {
        str(p.relative_to(work)): digest(p) for p in work.rglob("*") if p.is_file()
    }
    link = linked(d, home)
    data.update(
        step=i,
        uncached_input=data["tokens"] - data["cached"] - data["output"],
        valid=3,
        runner=link,
        functional=int(data["behavior"] and not errors),
        failed_features=" ".join(errors),
        accepted=int(link and data["gate_and_app_pass"] and not errors),
        nonzero=sum(c["exit_code"] != 0 for c in calls),
        agent_public=int(public),
        agent_proof=int(proof),
        bootstrap=sum(
            bool(re.search(r"bootstrap\.py\s+(apply|verify|plan)\b", c["command"]))
            for c in calls
        ),
        install_attempts=sum(
            bool(
                re.search(
                    r"(bootstrap\.py\s+apply|controls\.py\s+(init|adopt))\b",
                    c["command"],
                )
            )
            for c in calls
        ),
        skills=" ".join(
            sorted(
                {
                    p.parent.name
                    for p in (home / "skills").glob("*/SKILL.md")
                    if any("name: " + p.parent.name + "\n" in t for t in outputs)
                }
            )
        ),
        runner_sha=after.get(".quality/check.py", ""),
        entry_sha=after.get("verify.py", ""),
        before=hashed(stats["before"]),
        after=hashed(after),
        trace=stats["trace"],
        session=hashed(stats["thread"]),
        request=digest(d / "request.txt"),
    )
    return data


def main(root, watch):
    rows = []
    pending = {
        (p, a, i)
        for p in ("existing", "fresh")
        for a in ("prior", "revised")
        for i in range(len(TASKS))
    }
    while pending:
        for p, a, i in sorted(pending, key=lambda x: x[2]):
            d = root / p / a / (f"{i:02d}" if i else "setup")
            if not (d / "stats.json").exists():
                continue
            row = evaluate(root, d, i)
            rows.append(row)
            pending.remove((p, a, i))
            print(
                p,
                a,
                i,
                row["tokens"],
                row["accepted"],
                row["failed_features"],
                row["agent_public"],
                row["agent_proof"],
                flush=True,
            )
            with (root / "trajectory.csv").open("w") as f:
                w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
                w.writeheader()
                w.writerows(
                    sorted(rows, key=lambda r: (r["project"], r["arm"], r["step"]))
                )
        if not watch:
            break
        if pending:
            time.sleep(5)
    assert not pending and len(set(r["session"] for r in rows)) == 44
    print({a: home_hash(root / a / ".codex") for a in ("prior", "revised")})


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), "--watch" in sys.argv)
