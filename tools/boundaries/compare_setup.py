"""Summarize two confirm.py pairs after trace_cost.py, without exporting raw traces."""

import csv
import hashlib
import json
from pathlib import Path
import re
import sys


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def home_hash(root):
    files = {
        f.relative_to(root).as_posix(): sha(f)
        for d in ["skills", "agents"]
        for f in (root / d).rglob("*")
        if f.is_file() and ".system" not in f.parts
    }
    files["AGENTS.md"] = sha(root / "AGENTS.md")
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def main(out, prior, candidate):
    history = Path(__file__).resolve().parents[2] / "research"
    expected = json.loads((history / "boundaries-cost/inputs.json").read_text())[
        "final"
    ]["home_sha256"]
    assert home_hash(prior / "corrected/.codex") == expected
    phases = read(history / "setup-cost/phases.csv")
    sessions = []
    evidence = []
    threads = set()
    pairs = {}
    for label, base in [("Matched prior", prior), ("Integrated", candidate)]:
        rows = read(base.with_suffix(".csv"))
        assert len(rows) == 6
        for r in rows:
            root = (
                base
                if r["sample"] == "initial"
                else base.with_name(base.name + "repeat")
            )
            d = root / r["project"] / r["arm"] / r["phase"]
            stats = json.loads((d / "stats.json").read_text())
            assert (
                stats["thread"] not in threads and sha(d / "events") == stats["trace"]
            )
            threads.add(stats["thread"])
            catalog = json.loads((d / "catalog.json").read_text())
            assert len(catalog["visible"]) == len(catalog["registered"]) == 34
            prompt = (d / "request.txt").read_text().split("\nGlobal instructions.")[0]
            key = (r["sample"], r["project"], r["phase"])
            signature = (
                prompt,
                catalog,
                stats["before"] if r["phase"] == "setup" else None,
            )
            assert pairs.setdefault(key, signature) == signature
            calls = [
                e["item"]
                for e in map(json.loads, (d / "events").read_text().splitlines())
                if e["type"] == "item.completed"
                and e["item"]["type"] == "command_execution"
            ]
            proved = sum(
                i["exit_code"] == 0
                and "bootstrap.py" in i["command"]
                and "Public command: python3 -B" in i["aggregated_output"]
                and len(re.findall(r"(?m)^Blocked NEW x", i["aggregated_output"])) >= 2
                for i in calls
            )
            q = d / "work/.quality"
            debt = (
                json.loads((q / "policy.json").read_text())["baseline"]
                if (q / "policy.json").exists()
                else {}
            )
            evidence.append(
                dict(
                    condition=label,
                    sample=r["sample"],
                    project=r["project"],
                    phase=r["phase"],
                    home_sha256=home_hash(root / r["arm"] / ".codex"),
                    request_sha256=sha(d / "request.txt"),
                    trace_sha256=stats["trace"],
                    bootstrap_proofs=proved,
                    receipt=int((q / "entry.json").is_file()),
                    debt=sum(debt.values()),
                    linked_runner=r["linked_runner"],
                    git_calls=sum(
                        bool(
                            re.search(
                                r"\bgit\s+(status|diff|ls-files|log|show|rev-parse)\b",
                                i["command"],
                            )
                        )
                        for i in calls
                    ),
                )
            )
            sessions.append(dict(condition=label, **r))
        for phase in ("all", "setup", "recurring"):
            group = [r for r in rows if phase == "all" or phase == r["phase"]]
            phases.append(
                dict(
                    condition=label,
                    phase=phase,
                    **{
                        k: round(
                            sum(
                                (float if k == "seconds" else int)(r[k]) for r in group
                            ),
                            2,
                        )
                        for k in list(phases[0])[2:]
                    },
                )
            )
    assert len(pairs) == 6
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [
        ("sessions", sessions),
        ("phases", phases),
        ("evidence", evidence),
    ]:
        write(out / (name + ".csv"), data)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
