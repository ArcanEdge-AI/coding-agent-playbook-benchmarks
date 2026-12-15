"""Estimate skill and gate use from completed commands in the original private traces."""
import collections
import csv
import json
import re
import sys
from pathlib import Path


def exposure(root, row):
    directory = root / "{product}-{seed}-{arm}".format(**row) / row["release"]
    used = set()
    commands = []
    with (directory / "trace.jsonl").open() as trace:
        for line in trace:
            event = json.loads(line)
            if event["type"] != "item.completed" or event["item"]["type"] != "command_execution":
                continue
            item = event["item"]
            commands.append(item["command"])
            if "SKILL.md" in item["command"]:
                used.update(re.findall(r"(?m)^name:\s*([a-z-]+)", item["aggregated_output"]))

    def invoked(script):
        pattern = re.compile(r"python(?:3)?\s+(?:-B\s+)?(?:\./)?" + script + r"\.py\b")
        return int(any(pattern.search(command) for command in commands))

    return dict(
        arm=row["arm"], product=row["product"], seed=row["seed"], release=row["release"],
        compile_command=int(any("py_compile" in command for command in commands)),
        smoke=invoked("smoke"), verify=invoked("verify"), read=" ".join(sorted(used))
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    with (root / "attempts.csv").open() as attempts:
        stats = [exposure(root, row) for row in csv.DictReader(attempts)]
    with (root / "exposure.csv").open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=stats[0])
        writer.writeheader()
        writer.writerows(stats)
    for arm in "ABCDE":
        group = [r for r in stats if r["arm"] == arm]
        reads = collections.Counter(k for r in group for k in r["read"].split())
        print(arm, sum(r["smoke"] for r in group), sum(r["verify"] for r in group), reads)
