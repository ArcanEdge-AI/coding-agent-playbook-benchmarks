"""Run matched arms using the original author and scorer without changing either."""

import argparse
import concurrent.futures
import csv
import json
from pathlib import Path
import shutil

from study import ARMS, PROJECTS, PHASES, run
from score import grade


def compare(root, homes, projects, workers):
    root.mkdir()
    for arm, source in homes.items():
        target = root / arm / ".codex"
        for name in ("skills", "agents"):
            shutil.copytree(
                source / name, target / name, ignore=shutil.ignore_patterns(".system")
            )
        shutil.copyfile(source / "AGENTS.md", target / "AGENTS.md")
    if "current" in homes:
        assert (homes["current"] / "AGENTS.md").read_bytes() == (
            homes["enhanced"] / "AGENTS.md"
        ).read_bytes()
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        for phase in PHASES:
            jobs = [
                pool.submit(run, root, project, arm, phase)
                for project in projects
                for arm in ["none", *homes]
            ]
            for job in jobs:
                job.result()


def score(root, arms):
    rows = []
    threads = set()
    for project in PROJECTS:
        if not (root / project).exists():
            continue
        for phase in PHASES:
            for arm in arms:
                dest = root / project / arm / phase
                thread = json.loads((dest / "stats.json").read_text())["thread"]
                assert thread not in threads
                threads.add(thread)
                rows.append(grade(dest, project, arm, phase))
                print(
                    project,
                    arm,
                    phase,
                    rows[-1]["tokens"],
                    rows[-1]["gate_and_app_pass"],
                    flush=True,
                )
    with (root / "results.csv").open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("homes", nargs="*", type=Path)
    parser.add_argument("--fresh-only", action="store_true")
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    arms = [*ARMS, "optimized"]
    if args.score:
        score(args.root.resolve(), arms)
    else:
        if len(args.homes) != 3:
            parser.error("Supply previous, enhanced and optimized Codex homes")
        compare(
            args.root.resolve(),
            dict(zip(arms[1:], args.homes)),
            ["fresh"] if args.fresh_only else PROJECTS,
            6,
        )
