"""Replay the first release's superseded conflict in reverse input order, unscored."""
import collections
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "evolution"))
import study
import reference


def replay(file):
    product, seed, arm = file.parent.parent.name.split("-")
    release = int(file.parent.name)
    request = next(
        r for label, version, r in reference.cases(product, release, int(seed))
        if label == "superseded conflict" and version == 1
    )
    expected = reference.solve(request)
    original = study.read(file)["checks"]["1/superseded conflict"]
    reverse = dict(request, rows=list(reversed(request["rows"])))
    if reference.solve(reverse) != expected:
        raise ValueError("Reordering changed the reference result")
    code, actual = study.invoke(file.parent / "work", "app.py", reverse)
    result = "pass" if actual == expected else "wrong" if code == "ok" else code
    return [product, seed, arm, release, original, result]


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    rows = [replay(f) for f in sorted(root.glob("*/*/grade.json"))]
    print(collections.Counter(tuple(x[3:]) for x in rows))
    with (root / "diagnostic.csv").open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["product", "seed", "arm", "release", "original_order", "reversed_order"])
        writer.writerows(rows)
