"""Blind handoff review for completed fieldwork attempts. Run outside author sessions."""

import argparse
import json
import secrets
import shutil
from pathlib import Path

import fieldwork
import report
from prepare import fingerprint, suite


def questions(task):
    if task in fieldwork.ENGINEERING:
        return ["evidence", "residual_risk", "release_signal", "recovery"]
    return [
        "source_support",
        "quantified_exposure",
        "uncertainty",
        "decision_and_owner",
    ]


def verified(study, key):
    work = study / key / "work"
    result = suite.read_json(study / key / "result.json")
    if suite.digest(fingerprint(work)) != result["artifact"]:
        raise ValueError("Submission changed after grading")
    return work, result


def pack(study, plan, packet):
    mapping = {}
    form = {}
    packet.mkdir(parents=True)
    items = list(plan["runs"].items())
    secrets.SystemRandom().shuffle(items)
    for key, spec in items:
        task = spec["task"]
        if task not in fieldwork.FAMILIES:
            continue
        work, result = verified(study, key)
        alias = secrets.token_hex(8)
        mapping[alias] = [key, result["artifact"]]
        shutil.copytree(work, packet / alias, ignore=shutil.ignore_patterns(".git"))
        form[alias] = {"ratings": dict.fromkeys(questions(task)), "evidence": ""}
    if not form:
        raise ValueError("No fieldwork tasks")
    suite.write_new(study / "private-map.json", mapping)
    suite.write_new(packet / "ratings.json", form)


def score(study, plan, packet):
    mapping = suite.read_json(study / "private-map.json")
    ratings = suite.read_json(packet / "ratings.json")
    if mapping.keys() != ratings.keys():
        raise ValueError("Incomplete review")
    rows = {}
    for alias, (key, digest) in mapping.items():
        _, result = verified(study, key)
        if (
            result["artifact"] != digest
            or suite.digest(fingerprint(packet / alias)) != digest
        ):
            raise ValueError("Review copy mismatch")
        item = ratings[alias]
        marks = item["ratings"]
        fields = set(questions(result["task"]))
        if (
            set(marks) != fields
            or any(type(v) is not bool for v in marks.values())
            or not isinstance(item["evidence"], str)
            or not item["evidence"].strip()
        ):
            raise ValueError(f"Incomplete ratings for {alias}")
        result["checks"].update({"review " + k: v for k, v in marks.items()})
        rows[key] = result
    runs = {k: v for k, v in plan["runs"].items() if v["task"] in fieldwork.FAMILIES}
    config = {**plan["config"], "tasks": sorted({v["task"] for v in runs.values()})}
    summary = report.summarize({"config": config, "runs": runs}, rows)
    summary["human_review"] = "Included in correctness and delivery gates"
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["pack", "score"])
    parser.add_argument("study", type=Path)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    command = pack if args.action == "pack" else score
    command(args.study, suite.read_json(args.study / "plan.json"), args.packet)
