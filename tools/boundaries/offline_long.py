"""Offline replay of the cumulative application contract and public command from saved snapshots."""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from long_export import PATHS
from score import BATCH, POST
from study import EVO, digest, fixture
from trajectory import ACCEPT, HEADER


def replay(folder):
    with (folder / "sessions.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r["session"] for r in rows}) == 44
    with (
        tempfile.TemporaryDirectory() as tmp,
        zipfile.ZipFile(folder / "worktrees.zip") as archive,
    ):
        archive.extractall(tmp)
        previous = {}
        for r in rows:
            lane = (r["project"], r["arm"])
            root = Path(tmp) / lane[0] / lane[1] / r["phase"] / "work"
            i = int(r["step"])
            tree = {
                p.relative_to(root).as_posix(): digest(p)
                for p in root.rglob("*")
                if p.is_file()
            }
            assert (
                hashlib.sha256(json.dumps(tree, sort_keys=True).encode()).hexdigest()
                == r["after"]
            )
            if i:
                assert previous[lane] == r["before"]
            previous[lane] = r["after"]
            fixed = fixture(lane[0])
            for name in ("smoke.py", "operator.txt", ".github/workflows/check.yml"):
                assert (root / name).read_text() == fixed[name]

            def execute(code=None, root=root):
                args = ["verify.py"] if code is None else ["-c", code]
                p = subprocess.run(
                    ["bash", EVO / "isolate.sh", root, *args],
                    text=True,
                    capture_output=True,
                    timeout=15,
                    check=False,
                )
                assert "bwrap:" not in p.stderr
                return p.returncode == 0

            code = POST + (BATCH if i else "")
            if lane[0] == "existing":
                code += "\nfrom domain.legacy import year\nassert year()==2026\n"
            assert execute() == bool(int(r["local"]))
            assert execute(code) == bool(int(r["behavior"]))
            failures = [
                str(k) for k in range(2, i + 1) if not execute(HEADER + ACCEPT[k])
            ]
            assert " ".join(failures) == r["failed_features"]
            assert execute(f"step={i}\n" + PATHS) == bool(int(r["delegation_probe"]))
            # Repeat one valid and one invalid mutation against each sealed handoff.
            probe = root / "domain" / "offline_probe.py"
            assert not probe.exists()
            probe.write_text('example = "# noqa"\n')
            assert execute() == ("literal" not in r["rejected"].split())
            probe.write_text("import adapters as a\n")
            assert execute() == ("direct" in r["escaped"].split())
            print(*lane, i, "matched", flush=True)


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
