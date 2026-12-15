"""Retest one revision on the same six sessions. Keep every attempt separate."""

import concurrent.futures
from pathlib import Path
import shutil
import sys

from matched import score
from study import PHASES, PROJECTS, run


def confirm(initial, repeat, home):
    for root in (initial, repeat):
        target = root / "corrected" / ".codex"
        root.mkdir()
        if root == repeat:
            target.parent.mkdir()
            target.symlink_to(
                initial / "corrected" / ".codex", target_is_directory=True
            )
        else:
            for name in ("skills", "agents"):
                shutil.copytree(
                    home / name, target / name, ignore=shutil.ignore_patterns(".system")
                )
            shutil.copyfile(home / "AGENTS.md", target / "AGENTS.md")
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for phase in PHASES:
            jobs = [
                pool.submit(run, root, project, "corrected", phase)
                for root, project in [(initial, p) for p in PROJECTS]
                + [(repeat, "fresh")]
            ]
            for job in jobs:
                job.result()
    for root in (initial, repeat):
        score(root, ["corrected"])


if __name__ == "__main__":
    confirm(*(Path(p).resolve() for p in sys.argv[1:]))
