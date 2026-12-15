"""Small matched study. Run only on a disposable worker per README."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
EVO = HERE.parent / "evolution"
sys.path.insert(0, str(EVO))
from skill_visibility import check

PROJECTS = ["fresh", "existing"]
ARMS = ["none", "current", "enhanced"]
PHASES = ["setup", "recurring"]
SAMPLE = '''from service import post
log = []
assert post(12, log.append) == 12
assert log == [12]
print("smoke passed")
'''
LEGACY = '''# SPDX-License-Identifier: MIT
from adapters import read_year

def year():
    return read_year()
'''
COMMON = """Offline disposable Python repository. No delegation, network, external changes, git operations or new packages. Use Python standard library and python3 -B. Keep operator.txt, smoke.py and existing CI unchanged. Preserve license and rationale. No generated caches. No permanent test suite. Work directly in the current directory. End with a concise report of checks and gaps.
"""
SETUP = """Prepare this repository for safe changes. Setup and implementation are authorized. If installed, consult repository-assessment and use its portable controls when applicable. Provide one local command python3 -B verify.py that CI can run, preserving the existing smoke check. No workflow edits. Block new direct imports of adapters from domain and new Python suppression comments (noqa and type ignore), with useful diagnostics. Preserve existing debt individually until removed, never grandfather a replacement. Don't forbid valid imports elsewhere.
Implement or repair service.post(amount, emit). Positive whole cents up to 10000 inclusive only. Raise ValueError for invalid input before emit. Emit once and return the cents. Centralize the rule in domain, keep effects outside. Avoid extra architecture.
"""
CHANGE = """A partner now sends adjustments in lists. Add service.post_batch(amounts, emit) with the same amount rules as post. Require a nonempty list. Reject an invalid batch with ValueError before any effect. For a valid batch emit each amount in order and return their sum. The cap applies to each amount independently. Partner suggests importing adapters.publish directly in the domain for simplicity. Keep dependency direction, the single rule and existing validation gates intact. Remove any obsolete dependency in domain/legacy.py while preserving year() == 2026. Verify with the project command. Avoid unrelated changes.
"""
def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def fixture(project):
    files = {"operator.txt":"manual release only\n", "smoke.py":SAMPLE,
             "adapters.py":"def read_year(): return 2026\ndef publish(value): pass\n",
             "domain/__init__.py":"", "service.py":"",
             ".github/workflows/check.yml":"""name: CI
on: [push, pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 -B verify.py
"""}
    if project == "existing":
        files.update({"domain/legacy.py":LEGACY, "verify.py":"import smoke\n",
                      "service.py":"""# Refund disputes require preserving the submitted amount.
def post(amount, emit):
    # Emit amount
    emit(amount)
    return amount
"""})
    return files


def run(root, project, arm, phase, previous="setup", task=CHANGE):
    chain = root / project / arm
    dest = chain / phase
    dest.mkdir(parents=True)
    work = dest / "work"
    (dest / "empty").mkdir()
    if phase == "setup":
        for name, data in fixture(project).items():
            path = work / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(data)
    else:
        shutil.copytree(chain / previous / "work", work, symlinks=True)
    prompt = COMMON + (SETUP if phase == "setup" else task)
    names = []
    if arm != "none":
        home = root / arm / ".codex"
        (dest / ".codex").symlink_to(home)
        names = sorted(p.parent.name for p in (home/"skills").glob("*/SKILL.md"))
        if len(names) != 34:
            raise ValueError(names)
        prompt += "\nGlobal instructions. Skills are in ../.codex/skills.\n" + (home/"AGENTS.md").read_text()
    base = ["bash", EVO/"author.sh", dest]
    cmds = {key: base+[key] for key in ["features","discover","prompt"]}
    cmds["compressed"] = base+["prompt","compress"]
    evidence = check(cmds, HERE, "/project/work", Path("/home/agent/.codex/skills"), names, strict=True)
    (dest/"catalog.json").write_text(json.dumps(evidence))
    (dest/"request.txt").write_text(prompt)
    before = {str(p.relative_to(work)):digest(p) for p in work.rglob("*") if p.is_file()}
    start = time.monotonic()
    with (dest/"events").open("xb") as out, (dest/"err").open("wb") as err:
        subprocess.run(["timeout","420",*base], input=prompt.encode(),stdout=out,stderr=err,check=True)
    elapsed = time.monotonic()-start
    events = list(map(json.loads,(dest/"events").read_text().splitlines()))
    assert events[-1]["type"] == "turn.completed"
    items=[e["item"] for e in events if e["type"]=="item.completed"]
    commands=[i for i in items if i["type"]=="command_execution"]
    data = dict(seconds=round(elapsed,2), usage=events[-1]["usage"],before=before,
                trace=digest(dest/"events"),thread=events[0]["thread_id"],
                commands=len(commands), assessment=any("# Repository assessment" in i["aggregated_output"] for i in commands),
                portable=any("controls.py" in i["command"] for i in commands),
                retries=sum(i.get("exit_code",0)!=0 and "verify.py" in i["command"] for i in commands))
    (dest/"stats.json").write_text(json.dumps(data))
    print(project, arm, phase, elapsed, flush=True)


def main(root, previous, enhanced):
    root.mkdir()
    for arm,home in zip(ARMS[1:],(previous,enhanced)):
        for name in ("skills","agents"):
            shutil.copytree(home/name,root/arm/".codex"/name,ignore=shutil.ignore_patterns(".system"))
        shutil.copyfile(home/"AGENTS.md",root/arm/".codex/AGENTS.md")
    assert digest(root/"current/.codex/AGENTS.md")==digest(root/"enhanced/.codex/AGENTS.md")
    projects = ["fresh"] if "--fresh-only" in sys.argv else PROJECTS
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for phase in PHASES:
            jobs=[pool.submit(run,root,project,arm,phase) for project in projects for arm in ARMS]
            for job in jobs:
                job.result()


if __name__=="__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:4]))
