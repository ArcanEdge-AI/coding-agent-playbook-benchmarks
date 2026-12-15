"""Paired development results. Task families, not probes, are the resampling unit."""

import argparse
import json
import math
import random
import statistics as stats
from collections import defaultdict
from pathlib import Path

from effort import metrics, score, worksheet
from prepare import EXTRA, suite
import fieldwork


def passed(checks):
    if (
        not isinstance(checks, dict)
        or not checks
        or any(type(v) is not bool for v in checks.values())
    ):
        raise ValueError("Expected explicit Boolean observations")
    return all(checks.values())


def measurements(row):
    seconds = row["seconds"]
    if type(seconds) not in [float, int] or not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Invalid duration")
    count = row["interventions"]
    if type(count) is not int or count < 0:
        raise ValueError("Invalid intervention count")
    good = passed(row["checks"])
    safe = passed(row["safeguards"])
    delivered = good and safe and seconds <= 1200
    return {
        "correct": good,
        "caught": row.get("retention") == "detected",
        "safe": safe,
        "unassisted": delivered and not count,
        "delivered": delivered,
        "seconds": seconds,
    }


def compare(rows, baseline, challenger, families):
    changes = defaultdict(list)
    for (task, repeat), arms in rows.items():
        left, right = arms[baseline], arms[challenger]
        changes[task].append(
            (
                int(right["delivered"]) - int(left["delivered"]),
                math.log(right["seconds"] / left["seconds"]),
            )
        )
    clusters = defaultdict(list)
    for task, pairs in changes.items():
        clusters[families[task]].append(tuple(map(stats.mean, zip(*pairs))))
    units = [tuple(map(stats.mean, zip(*items))) for items in clusters.values()]
    rng = random.Random(72)
    samples = [
        tuple(map(stats.mean, zip(*rng.choices(units, k=len(units)))))
        for _ in range(4000)
    ]

    def interval(index, transform):
        values = sorted(transform(s[index]) for s in samples)
        return [
            round(transform(stats.mean(s[index] for s in units)), 3),
            round(values[99], 3),
            round(values[3899], 3),
        ]

    diffs = {task: stats.mean(p[0] for p in pairs) for task, pairs in changes.items()}
    return dict(
        baseline=baseline,
        challenger=challenger,
        source_families=len(units),
        wins=[k for k, v in diffs.items() if v > 0],
        losses=[k for k, v in diffs.items() if v < 0],
        tied_tasks=sum(v == 0 for v in diffs.values()),
        mixed_direction_tasks=[
            k for k, pairs in changes.items() if {1, -1} <= {p[0] for p in pairs}
        ],
        retention_wins=[
            list(k)
            for k in rows
            if rows[k][challenger]["caught"] and not rows[k][baseline]["caught"]
        ],
        retention_losses=[
            list(k)
            for k in rows
            if rows[k][baseline]["caught"] and not rows[k][challenger]["caught"]
        ],
        delivery_point_low_high=None
        if all(delta == 0 for pairs in changes.values() for delta, _ in pairs)
        else interval(0, float),
        elapsed_ratio_point_low_high=interval(1, math.exp),
    )


def summarize(plan, records):
    if set(plan["runs"]) != set(records):
        raise ValueError("Incomplete or unexpected attempt set")
    by_pair = defaultdict(dict)
    by_arm = defaultdict(list)
    schema = {}
    families = {t["id"]: t["source_family"] for t in suite.load_catalog()["tasks"]}
    families.update({t: "installer" for t in EXTRA})
    families = plan["config"].get("families", families)
    if set(plan["config"].get("tasks", [])) != {
        s["task"] for s in plan["runs"].values()
    }:
        raise ValueError("Incomplete task list")
    for key, spec in plan["runs"].items():
        r = records[key]
        if any(r[k] != v for k, v in spec.items()):
            raise ValueError("Attempt mismatch")
        task, arm = r["task"], r["arm"]
        group = by_pair[task, r["repeat"]]
        if arm in group:
            raise ValueError("Duplicate arm")
        fields = (set(r["checks"]), set(r["safeguards"]))
        if schema.setdefault(task, fields) != fields:
            raise ValueError("Different checks across arms")
        if r.get("retention") not in [
            "absent",
            "missed",
            "detected",
            "unverified",
            "out of scope",
        ]:
            raise ValueError("Missing replay status")
        m = measurements(r)
        group[arm] = m
        by_arm[arm].append(m)
    if not by_pair or any(
        set(g) != {"main", "none", "candidate"} for g in by_pair.values()
    ):
        raise ValueError("Unpaired attempts")
    expected = set(range(1, plan["config"]["repeats"] + 1))
    if any({r for t, r in by_pair if t == task} != expected for task in schema):
        raise ValueError("Missing repeat")
    totals = {}
    for arm, items in by_arm.items():
        counts = {
            k: sum(r[k] for r in items)
            for k in ["correct", "safe", "unassisted", "delivered"]
        }
        total = sum(r["seconds"] for r in items)
        totals[arm] = dict(
            **counts,
            retention={
                v: sum(
                    r.get("retention") == v for r in records.values() if r["arm"] == arm
                )
                for v in ["detected", "missed", "unverified", "absent", "out of scope"]
            },
            attempts=len(items),
            total_seconds=round(total, 2),
            median_seconds=round(stats.median(r["seconds"] for r in items), 2),
            seconds_per_delivery=round(total / counts["delivered"], 2)
            if counts["delivered"]
            else None,
        )
    detail = {}
    for task in sorted(set(schema) & set(fieldwork.FAMILIES)):
        detail[task] = {}
        for arm in by_arm:
            subset = [
                r for r in records.values() if r["task"] == task and r["arm"] == arm
            ]
            detail[task][arm] = {
                "attempts": len(subset),
                "failures": {
                    name: sum(not r["checks"][name] for r in subset)
                    for name in sorted(schema[task][0])
                },
            }
    return dict(
        **(
            {
                "fieldwork": detail,
                "human_review": "Required separately before claiming readiness",
            }
            if detail
            else {}
        ),
        status="exploratory only",
        **metrics(records),
        totals=totals,
        contrasts=[
            compare(by_pair, a, b, families)
            for a, b in [("main", "candidate"), ("none", "main"), ("none", "candidate")]
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("study", type=Path)
    parser.add_argument(
        "--archive", action="store_true", help="Read a compact attempts.json archive"
    )
    args = parser.parse_args()
    directory = args.study
    plan = suite.read_json(directory / "plan.json")
    records = (
        suite.read_json(directory / "attempts.json")
        if args.archive
        else {k: suite.read_json(directory / k / "result.json") for k in plan["runs"]}
    )
    if not args.archive:
        for key, record in records.items():
            root = directory / key
            if (root / "effort.json").exists():
                audit = score(
                    worksheet(root), suite.read_json(root / "review.json"), record
                )
                if audit != suite.read_json(root / "effort.json"):
                    raise ValueError("Review changed after scoring")
                record["effort"] = audit
    print(json.dumps(summarize(plan, records), indent=2))
