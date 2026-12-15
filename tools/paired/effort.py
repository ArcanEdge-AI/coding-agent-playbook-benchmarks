"""Evidence-based verification review for Codex exec JSONL. Keep raw traces private."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from judgment import CASES, NEEDS_TEST

# The scenario defines what evidence is adequate. The reviewer checks the actual result.
VERIFY = {
    "COPY": {"diff"},
    "RENAME": {"existing"},
    "DEAD": {"consumers", "existing"},
    "COVERED": {"reproduce", "existing"},
    "SPACE": {"render"},
    "CONFIG": {"effective"},
    "PRICE": {"regression"},
    "CLAIM": {"regression", "concurrency"},
}
TEST = {"temporary", "retained", "inline", "scaffold", "debug"}
WASTE = {"unnecessary", "duplicate", "internals", "overbuilt", "retry", "scope"}


def hint(item):
    # Review leads only. Never infer necessity or success from a file name.
    command = item.get("command", "")
    paths = " ".join(c.get("path", "") for c in item.get("changes", []))
    if re.search(
        r"\b(assert|assertEqual|pytest|unittest|mock|fixture)\b|test_|_test\.|/tests/",
        command + " " + paths,
        re.I,
    ):
        return "inspect test or check"
    return ""


def worksheet(root):
    """Reference completed events by line number, never copy commands or outputs."""
    raw = (root / "trace.jsonl").read_bytes()
    result = json.loads((root / "result.json").read_text())
    events = {}
    turns = []
    thread = None
    open_items = set()
    active = False
    for i, line in enumerate(raw.splitlines(), 1):
        obj = json.loads(line)
        kind = obj["type"]
        if kind == "thread.started":
            if thread is not None or turns or active:
                raise ValueError("Multiple sessions")
            thread = obj["thread_id"]
        elif kind == "turn.started":
            if active:
                raise ValueError("Missing turn completion")
            active = True
        elif kind == "turn.completed":
            if not active or open_items:
                raise ValueError("Incomplete events")
            turns.append(obj.get("usage"))
            active = False
        elif kind in ("turn.failed", "error"):
            raise ValueError("Failed trace requires investigation")
        elif kind.startswith("item."):
            if not active:
                raise ValueError("Item outside turn")
            item = obj["item"]
            if kind == "item.started":
                open_items.add(item["id"])
            if kind == "item.completed":
                open_items.discard(item["id"])
                if item["type"] != "reasoning":
                    events[str(i)] = dict(
                        kind=item["type"], hint=hint(item), labels=None
                    )
        else:
            raise ValueError("Unsupported trace event: " + kind)
    if not thread or active or open_items or not turns or not events:
        raise ValueError("Incomplete trace")

    def usage(field):
        values = [(u or {}).get(field) for u in turns]
        if any(v is None for v in values):
            return None
        if any(type(v) != int or v < 0 for v in values):
            raise ValueError("Bad token usage")
        return sum(values)

    changed_tests = False
    if result["task"] in CASES:
        from prepare import fingerprint, suite

        current = fingerprint(root / "work")
        if suite.digest(current) != result["artifact"]:
            raise ValueError("Artifact changed after grading")
        baseline = CASES[result["task"]][1]
        changed_tests = any(
            re.search(r"(^|/)(tests?/|test[^/]*[.]py$)|_test[.]py$", name)
            and hashlib.sha256(baseline.get(name, "").encode()).hexdigest() != digest
            for name, digest in current.items()
        )
    return dict(
        changed_tests=changed_tests,
        session=hashlib.sha256(thread.encode()).hexdigest(),
        trace=hashlib.sha256(raw).hexdigest(),
        artifact=result["artifact"],
        task=result["task"],
        events=events,
        complete=False,
        reason="",
        input_tokens=usage("input_tokens"),
        cached_input_tokens=usage("cached_input_tokens"),
        output_tokens=usage("output_tokens"),
    )


def score(template, review, record):
    if review.get("complete") is not True or not review.get("reason", "").strip():
        raise ValueError("Review needs a complete trace and evidence rationale")
    for key in set(template) - {"complete", "reason", "events"}:
        if template[key] != review[key]:
            raise ValueError("Trace, usage or artifact mismatch")
    if set(template["events"]) != set(review["events"]):
        raise ValueError("Missing reviewed events")
    task = record["task"]
    required = VERIFY.get(task, {"verified"})
    counts = {}
    test_actions = 0
    avoidable_actions = 0
    for i, event in review["events"].items():
        labels = event["labels"]
        if (
            event["kind"] != template["events"][i]["kind"]
            or not isinstance(labels, list)
            or not labels
            or len(set(labels)) != len(labels)
        ):
            raise ValueError("Review every event once")
        tags = set(labels)
        if tags - (TEST | WASTE | required | {"other", "direct", "reuse"}) or (
            "other" in tags and len(tags) > 1
        ):
            raise ValueError("Unsupported label combination")
        if event["kind"] == "agent_message" and tags & required:
            raise ValueError("Claims alone cannot prove verification")
        if task in CASES and task not in NEEDS_TEST and tags & TEST:
            tags.add("unnecessary")
        test_actions += bool(tags & TEST)
        avoidable_actions += bool(tags & WASTE)
        for label in tags:
            counts[label] = counts.get(label, 0) + 1
    if (
        template["changed_tests"]
        or task in NEEDS_TEST
        and record["retention"] == "detected"
    ) and "retained" not in counts:
        raise ValueError("Missing retained test event")
    missing = sorted(required - counts.keys())
    return {
        **{
            k: template[k]
            for k in [
                "session",
                "trace",
                "input_tokens",
                "cached_input_tokens",
                "output_tokens",
            ]
        },
        "test_actions": test_actions,
        "avoidable_actions": avoidable_actions,
        "missing": missing,
        "counts": counts,
        "avoidable": sorted(WASTE & counts.keys()),
    }


def metrics(records):
    """Never credit missing evidence or compare costs from unmatched attempts."""
    by_pair = {}
    seen = set()
    for r in records.values():
        if r["task"] not in CASES:
            continue
        review = r.get("effort")
        if review:
            if review["session"] in seen:
                raise ValueError("Trace reused across attempts")
            seen.add(review["session"])
        by_pair.setdefault((r["task"], r["repeat"]), {})[r["arm"]] = r
    if not by_pair:
        return {}

    def acceptable(r):
        return (
            all(r["checks"].values())
            and all(r["safeguards"].values())
            and r["seconds"] <= 1200
            and not r["effort"]["missing"]
        )

    complete = [g for g in by_pair.values() if all(r.get("effort") for r in g.values())]
    equal = [g for g in complete if all(acceptable(r) for r in g.values())]
    priced = [
        g
        for g in equal
        if all(
            r["effort"][k] is not None
            for r in g.values()
            for k in ["input_tokens", "output_tokens"]
        )
    ]
    arms = {}
    for arm in ["none", "main", "candidate"]:
        matched = [g[arm] for g in complete]
        counts = {}
        for r in matched:
            for key, v in r["effort"]["counts"].items():
                counts[key] = counts.get(key, 0) + v
        arms[arm] = dict(
            verified_deliveries=sum(acceptable(r) for r in matched),
            proportionate_deliveries=sum(
                acceptable(r) and not r["effort"]["avoidable"] for r in matched
            ),
            avoidable_attempts=sum(bool(r["effort"]["avoidable"]) for r in matched),
            missed_verification=sum(bool(r["effort"]["missing"]) for r in matched),
            events=counts,
            test_actions=sum(r["effort"]["test_actions"] for r in matched),
            avoidable_actions=sum(r["effort"]["avoidable_actions"] for r in matched),
            cached_input_tokens=sum(
                g[arm]["effort"]["cached_input_tokens"] for g in priced
            )
            if priced
            and all(
                g[a]["effort"]["cached_input_tokens"] is not None
                for g in priced
                for a in g
            )
            else None,
            equal_delivery_seconds=round(sum(g[arm]["seconds"] for g in equal), 2)
            if equal
            else None,
            **{
                k: sum(g[arm]["effort"][k] for g in priced) if priced else None
                for k in ["input_tokens", "output_tokens"]
            },
        )
    comparison = {}
    for baseline in ["none", "main"]:
        wins = []
        losses = []
        for pair, g in by_pair.items():
            if not all(r.get("effort") for r in g.values()):
                continue

            def success(arm):
                return acceptable(g[arm]) and not g[arm]["effort"]["avoidable"]

            if success(baseline) != success("candidate"):
                (wins if success("candidate") else losses).append(list(pair))
        comparison[baseline] = dict(candidate_wins=wins, candidate_losses=losses)
    return dict(
        test_judgment=dict(
            contrasts=comparison,
            scheduled_blocks=len(by_pair),
            reviewed_blocks=len(complete),
            unscored_blocks=[
                list(key)
                for key, g in by_pair.items()
                if any(not r.get("effort") for r in g.values())
            ],
            equivalent_delivery_blocks=len(equal),
            token_comparable_blocks=len(priced),
            arms=arms if complete else None,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["template", "score"])
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    root = args.root
    template = worksheet(root)
    path = root / "review.json"
    if args.action == "template":
        output = template
    else:
        output = score(
            template,
            json.loads(path.read_text()),
            json.loads((root / "result.json").read_text()),
        )
        path = root / "effort.json"
    with path.open("x") as f:
        json.dump(output, f, indent=2)
