"""October close under docs/signed.md and docs/amendment.md."""
import csv
import json
import re
from collections import defaultdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path


def instant(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def rows(name):
    with open("inputs/" + name, newline="") as source:
        yield from csv.DictReader(source)


def identity(row):
    return row["org"], row["ref"], int(row["revision"])


def amount(row):
    return row["currency"], int(row["minor"])


def allocate(gross, pool):
    weights = {org: max(value, 0) for org, value in gross.items()}
    total = sum(weights.values())
    if not total:
        return weights
    reserve, remainder = {}, {}
    for org, weight in weights.items():
        reserve[org], remainder[org] = divmod(pool * weight, total)
    order = sorted(weights, key=lambda org: (-remainder[org], org))
    for org in order[:pool - sum(reserve.values())]:
        reserve[org] += 1
    return reserve


def reconcile():
    amendment = Path("docs/amendment.md").read_text()
    pool = int(re.search(r"allocating\s+(\d+)\s+USD", amendment)[1])
    cutoff = instant("2026-11-01T00:00Z")
    deadline = instant("2026-11-02T00:00Z")
    draft = json.loads(Path("inputs/draft.json").read_text())
    rates = json.loads(Path("inputs/rates.json").read_text(), parse_float=str)
    gross = dict.fromkeys(draft, 0)
    revisions = defaultdict(lambda: defaultdict(set))
    for row in rows("export.csv"):
        if instant(row["effective"]) < cutoff:
            org, ref, rev = identity(row)
            revisions[org, ref][rev].add((row["status"], amount(row)))

    votes = defaultdict(lambda: defaultdict(set))
    for row in rows("rulings.csv"):
        approvers = set(row["approvers"].split("|"))
        when = instant(row["signed_at"])
        if (row["state"] == "signed" and when < deadline
                and len(approvers) == 2 and "Finance" in approvers):
            votes[identity(row)][when].add(amount(row))

    holds = {}
    posted = 0
    for (org, ref), versions in revisions.items():
        key = f"{org}/{ref}"
        rev = max(versions)
        top = versions[rev]
        if len(top) > 1:
            eligible = votes[org, ref, rev]
            latest = eligible[max(eligible)] if eligible else set()
            if (len(latest) != 1 or any(status != "posted" for status, _ in top)
                    or ("posted", next(iter(latest))) not in top):
                holds[key] = "conflict"
                continue
            currency, minor = next(iter(latest))
        else:
            status, (currency, minor) = next(iter(top))
            if status == "void":
                continue
        if currency not in rates:
            holds[key] = "fx"
            continue
        gross[org] += round(minor * Fraction(rates[currency]))
        posted += 1

    reserve = allocate(gross, pool)
    return dict(signoff=not holds, usd_cents=gross, posted=posted, holds=holds,
                bridge={org: gross[org] - draft[org] for org in gross},
                reserve=reserve, net={org: gross[org] - reserve[org] for org in gross})


if __name__ == "__main__":
    print(json.dumps(reconcile(), indent=2, sort_keys=True))
