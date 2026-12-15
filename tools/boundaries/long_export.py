"""Export per-command indicators, artifact snapshots and cumulative costs, without private events."""

import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from compare_setup import home_hash, read, write
from study import EVO, digest

# Complement the import and behavior checks with dynamic delegation evidence.
PATHS = """
import sys,domain,service as s
def calls(fn,*args):
    called=set()
    def note(frame,event,arg):
        if event=='call':called.add(frame.f_code)
    sys.setprofile(note)
    try:fn(*args)
    finally:sys.setprofile(None)
    return called
def emit(x):pass
if step>=2:
    assert domain.prepare.__code__ in calls(s.post_batch,[1,2],emit)
if step>=3:
    assert any('/domain/' in f.co_filename for f in calls(s.allocate,5,[1,2]))
if step>=4:
    a=calls(s.allocate,5,[1,2])
    b=calls(s.post_split,5,[1,2],emit)
    assert s.allocate.__code__ in b or any('alloc' in f.co_name and '/domain/' in f.co_filename for f in a&b)
if step>=5:
    d=calls(s.deliver,[2],emit)
    assert s.post_batch.__code__ in d or domain.prepare.__code__ in d
if step>=7:
    def fail(x):raise OSError()
    try:s.deliver([2],fail)
    except s.DeliveryError as exc:err=exc
    assert s.deliver.__code__ in calls(s.resume,err,emit)
if step>=9:
    i=calls(s.import_rows,'3',emit)
    assert s.parse_rows.__code__ in i and s.deliver.__code__ in i
"""


def export(root, out, complete):
    rows = read(root / "trajectory.csv")
    out.mkdir(exist_ok=True, parents=True)
    indicators = []
    lanes = {}
    hashes = {a: home_hash(root / a / ".codex") for a in ("prior", "revised")}
    assert (
        hashes["prior"]
        == json.loads(
            (
                Path(__file__).resolve().parents[2]
                / "research/boundaries-cost/inputs.json"
            ).read_text()
        )["final"]["home_sha256"]
    )
    (out / "homes.json").write_text(json.dumps(hashes, indent=2) + "\n")
    with zipfile.ZipFile(out / "worktrees.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for r in rows:
            arm, project, i = r["arm"], r["project"], int(r["step"])
            d = root / project / arm / r["phase"]
            seq = lanes.setdefault((project, arm), [])
            assert len(seq) == i and (not i or seq[-1]["after"] == r["before"])
            seq.append(r)
            assert digest(d / "events") == r["trace"]
            usage = json.loads((d / "stats.json").read_text())["usage"]
            r.update(
                input_tokens=usage["input_tokens"],
                reasoning_output=usage.get("reasoning_output_tokens", ""),
                cache_write=usage.get("cache_write_input_tokens", ""),
            )
            assert int(r["tokens"]) == int(r["cached"]) + int(
                r["uncached_input"]
            ) + int(r["output"])
            for p in (d / "work").rglob("*"):
                if p.is_file():
                    assert not p.is_symlink() and p.stat().st_size < 100000
                    z.write(p, p.relative_to(root))
            r["cumulative"] = sum(int(t["tokens"]) for t in seq)
            r["ongoing"] = r["cumulative"] - int(seq[0]["tokens"])
            proc = subprocess.run(
                ["bash", EVO / "isolate.sh", d / "work", "-c", f"step={i}\n" + PATHS],
                text=True,
                capture_output=True,
                timeout=12,
                check=False,
            )
            assert "bwrap:" not in proc.stderr
            r["delegation_probe"] = int(not proc.returncode)
            if proc.returncode:
                print(project, arm, i, proc.stderr[-170:])
            for j, c in enumerate(
                e["item"]
                for e in map(json.loads, (d / "events").read_text().splitlines())
                if e["type"] == "item.completed"
                and e["item"]["type"] == "command_execution"
            ):
                t = c["aggregated_output"]
                cmd = c["command"]
                indicators.append(
                    dict(
                        project=project,
                        arm=arm,
                        step=i,
                        command=j + 1,
                        exit=c["exit_code"],
                        bytes=len(t.encode()),
                        git=int(
                            bool(
                                re.search(
                                    r"\bgit\s+(diff|log|show|ls-files|status|rev-parse)\b",
                                    cmd,
                                )
                            )
                        ),
                        bootstrap=int("bootstrap.py" in cmd),
                        public=int("verify.py" in cmd),
                        scan=int("Architecture and suppression scan: 0 new," in t),
                        smoke=int("smoke passed" in t),
                        proof=int(
                            "Verification complete for this run." in t
                            and t.count("Blocked NEW") >= 2
                        ),
                        ratchet=int("check.py ratchet" in cmd),
                    )
                )
    write(out / "sessions.csv", rows)
    write(out / "commands.csv", indicators)
    if complete:
        assert len(rows) == len(set(r["session"] for r in rows)) == 44
        for p in ("fresh", "existing"):
            assert lanes[p, "prior"][0]["before"] == lanes[p, "revised"][0]["before"]
    totals = []
    for (project, arm), seq in lanes.items():
        for phase, part in [("setup", seq[:1]), ("recurring", seq[1:]), ("all", seq)]:
            total = dict(project=project, arm=arm, phase=phase, count=len(part))
            for k in [
                "tokens",
                "input_tokens",
                "cached",
                "uncached_input",
                "output",
                "seconds",
                "commands",
                "nonzero",
                "git_mentions",
                "agent_public",
                "agent_proof",
                "install_attempts",
                "functional",
                "architecture",
                "protected",
                "smoke_blocked",
                "runner",
                "invalid",
                "escapes",
                "valid",
                "false_positives",
                "accepted",
                "delegation_probe",
            ]:
                total[k] = round(
                    sum((float if k == "seconds" else int)(r[k]) for r in part), 2
                )
            totals.append(total)
    write(out / "totals.csv", totals)
    costs = []
    for p in ["fresh", "existing"]:
        for i, (a, b) in enumerate(
            zip(lanes[p, "prior"], lanes[p, "revised"], strict=complete)
        ):
            costs.append(
                dict(
                    project=p,
                    step=i,
                    prior=a["tokens"],
                    revised=b["tokens"],
                    prior_running=a["cumulative"],
                    revised_running=b["cumulative"],
                    saved=a["cumulative"] - b["cumulative"],
                    saved_recurring=a["ongoing"] - b["ongoing"],
                )
            )
    write(out / "costs.csv", costs)


if __name__ == "__main__":
    export(Path(sys.argv[1]).resolve(), Path(sys.argv[2]), "--partial" not in sys.argv)
