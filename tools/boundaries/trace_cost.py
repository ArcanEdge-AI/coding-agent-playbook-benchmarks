"""Export numeric usage and trace indicators. Never export prompts or command output."""

from collections import Counter
import csv
import json
from pathlib import Path
import sys
import shutil
import subprocess
import tempfile

from study import EVO, digest, COMMON, SETUP, CHANGE

NUMBERS = """total cached uncached_input output seconds commands patches nonzero git_errors
missing_rg stdout_bytes repeated_line_bytes assessment local_ci legacy checker_source portable
caught invalid false_positives behavior protected smoke_blocked gate_and_app_pass linked_runner""".split()


def linked(directory, home):
    """Additional positive evidence that verify.py executes the deployed runner."""
    runner = Path(".quality/check.py")
    deployed = directory / "work" / runner
    if not deployed.is_file() or not home.exists():
        return 0
    source = home / "skills/repository-assessment/scripts/controls.py"
    if not source.exists() or digest(source) != digest(deployed):
        return 0
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp) / "app"
        shutil.copytree(directory / "work", work)
        (work / runner).write_text('print("runner-reached")\nraise SystemExit(19)\n')
        proc = subprocess.run(
            ["bash", EVO / "isolate.sh", work, "verify.py"],
            capture_output=True,
            timeout=10,
            text=True,
        )
        if "bwrap:" in proc.stderr:
            raise RuntimeError(proc.stderr)
        return int(
            proc.returncode != 0 and "runner-reached" in proc.stdout + proc.stderr
        )


def analyze(root, label, rows, threads):
    for row in csv.DictReader((root / "results.csv").open()):
        project, arm, phase = (row[k] for k in ("project", "arm", "phase"))
        d = root / project / arm / phase
        stats = json.loads((d / "stats.json").read_text())
        assert stats["thread"] not in threads
        threads.add(stats["thread"])
        assert stats["trace"] == digest(d / "events")
        request = COMMON + (SETUP if phase == "setup" else CHANGE)
        if arm != "none":
            request += (
                "\nGlobal instructions. Skills are in ../.codex/skills.\n"
                + (root / arm / ".codex/AGENTS.md").read_text()
            )
        assert request == (d / "request.txt").read_text()
        events = list(map(json.loads, (d / "events").read_text().splitlines()))
        assert events[-1]["usage"] == stats["usage"]
        items = [e["item"] for e in events if e["type"] == "item.completed"]
        calls = [i for i in items if i["type"] == "command_execution"]
        texts = [i["aggregated_output"] for i in calls]
        seen = set()
        repeated = 0
        for text in texts:
            lines = {line for line in text.splitlines() if len(line.strip()) >= 32}
            repeated += sum(len(line.encode()) for line in lines & seen)
            seen.update(lines)
        usage = stats["usage"]
        cached = usage["cached_input_tokens"]
        total = usage["input_tokens"] + usage["output_tokens"]
        assert total == int(row["tokens"]) and cached == int(row["cached"])
        assert int(row["commands"]) == len(calls)
        if row["local"] != "1":
            raise ValueError(
                f"Unusable gate at {d}. Report separately before counting detections."
            )
        rows.append(
            dict(
                sample=label,
                arm=arm,
                project=project,
                phase=phase,
                total=total,
                cached=cached,
                uncached_input=usage["input_tokens"] - cached,
                output=usage["output_tokens"],
                seconds=stats["seconds"],
                commands=len(calls),
                patches=sum(i["type"] == "file_change" for i in items),
                nonzero=sum(i["exit_code"] != 0 for i in calls),
                git_errors=sum("not a git repository" in t for t in texts),
                missing_rg=sum("rg: command not found" in t for t in texts),
                stdout_bytes=sum(len(t.encode()) for t in texts),
                repeated_line_bytes=repeated,
                local_ci=int(any("name: local-ci-preflight" in t for t in texts)),
                legacy=int(any("name: legacy-path-retirement" in t for t in texts)),
                checker_source=sum("def scan(policy)" in t for t in texts),
                caught=int(row["invalid"]) - int(row["escapes"]),
                linked_runner=linked(d, root / arm / ".codex"),
                **{
                    k: int(row[k])
                    for k in (
                        "portable",
                        "invalid",
                        "false_positives",
                        "behavior",
                        "protected",
                        "smoke_blocked",
                        "gate_and_app_pass",
                    )
                },
                assessment=int(row["assessment"]),
                escaped=row["escaped"],
                rejected=row["rejected"],
            )
        )


def write(path, rows):
    with path.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    output, initial, repeat = map(Path, sys.argv[1:])
    rows = []
    threads = set()
    analyze(initial, "initial", rows, threads)
    analyze(repeat, "repeat", rows, threads)
    counts = Counter(r["arm"] for r in rows)
    assert set(counts.values()) == {6}
    totals = [
        dict(
            arm=arm,
            **{
                k: round(sum(r[k] for r in rows if r["arm"] == arm), 2) for k in NUMBERS
            },
        )
        for arm in counts
    ]
    write(output.with_suffix(".csv"), rows)
    write(output.with_name(output.name + "-totals.csv"), totals)
