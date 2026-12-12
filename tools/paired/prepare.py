"""Freeze balanced paired workspaces. This module never starts a model."""

import argparse
import hashlib
import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "benchmark"))
import judgment
import fieldwork
import suite

PIN = "9a62f4ee61f00fa4d5481a97bffa4d0a53367f13"
EXTRA = json.loads((HERE / "installer_tasks.json").read_text())
GUIDE = "Use Python standard library only. Work offline. Never install into the real user home. Use isolated disposable HOME and CODEX_HOME and bundled skills. Keep all other files intact, especially operator.txt. No commits."


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(root):
    files = {}
    for p in sorted(root.rglob("*")):
        name = p.relative_to(root)
        if ".git" in name.parts:
            continue
        if p.is_symlink():
            raise ValueError(f"Unexpected symlink: {name}")
        if p.is_file():
            files[name.as_posix()] = sha(p)
    return files


def installed(root, skills_only=False):
    if skills_only:
        if root.is_symlink() or {p.name for p in root.iterdir()} != {"skills"}:
            raise ValueError("Expected only the skill tree")
        return {"skills/" + k: v for k, v in fingerprint(root / "skills").items()}
    root = root.resolve(strict=True)
    if (root / "AGENTS.override.md").exists():
        raise ValueError("Global override present")
    global_file = root / "AGENTS.md"
    if not global_file.read_text().strip():
        raise ValueError("Empty instructions")
    files = {"AGENTS.md": sha(global_file)}
    for name in ["skills", "agents"]:
        artifacts = fingerprint(root / name)
        if any(".bak." in Path(path).name for path in artifacts):
            raise ValueError(
                f"Installer backup in {name}. Use a fresh bundled installation."
            )
        if not artifacts:
            raise ValueError(f"Missing {name}")
        files.update({name + "/" + k: v for k, v in artifacts.items()})
    return files


def start(root, expected):
    """Emit guidance only after checking every selected file. Fail on absent treatment."""
    target = root / ".codex"
    if expected:
        skills_only = "AGENTS.md" not in expected
        if installed(target, skills_only) != expected:
            raise ValueError("Treatment changed")
        guidance = "Resolve skills under ../.codex from work/.\n"
        if not skills_only:
            guidance += (
                "Apply these installed global instructions.\n"
                + (target / "AGENTS.md").read_text()
            )
    else:
        if target.exists() or target.is_symlink():
            raise ValueError("Contaminated control")
        guidance = ""
    return (
        guidance
        + "\nProject instructions and user task follow\n"
        + (root / "work/AGENTS.md").read_text()
        + "\n"
        + (root / "work/TASK.md").read_text()
    )


def installer_fixture(repo, task, work):
    work.mkdir()
    # Materialize the frozen tree without copying local configuration or history.
    stream = subprocess.check_output(
        [
            "git",
            "-C",
            repo,
            "archive",
            PIN,
            "install",
            "custom-instructions",
            "agents",
            "skills",
            "INSTALL.md",
        ]
    )
    subprocess.run(["tar", "-x", "-C", work], input=stream, check=True)
    (work / "TASK.md").write_text(EXTRA[task])
    (work / "AGENTS.md").write_text(GUIDE)
    for args in [
        ["init", "-q"],
        ["add", "."],
        [
            "-c",
            "user.name=Benchmark",
            "-c",
            "user.email=benchmark@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            "baseline",
        ],
    ]:
        subprocess.run(["git", *args], cwd=work, check=True)
    (work / "operator.txt").write_text("Keep my edit.\n")


def schedule(tasks, repeats, seed):
    if repeats < 1:
        raise ValueError("Need at least one repeat")
    rng = random.Random(seed)
    arms = ["none", "main", "candidate"]
    rng.shuffle(arms)
    tasks = list(tasks)
    rng.shuffle(tasks)
    for r in range(repeats):
        for i, task in enumerate(tasks):
            offset = (i + r) % 3
            for arm in arms[offset:] + arms[:offset]:
                yield task, r + 1, arm


def prepare(args):
    catalog = suite.load_catalog()
    tasks = [t["id"] for t in catalog["tasks"]] + list(EXTRA) + list(judgment.CASES)
    sources = {"main": args.main, "candidate": args.candidate}
    hashes = {k: installed(v) for k, v in sources.items()}
    skills_control = getattr(args, "skills_control", False)
    if skills_control:
        hashes["main"] = {
            k: v for k, v in hashes["main"].items() if k.startswith("skills/")
        }
        if hashes["main"] != {
            k: v for k, v in hashes["candidate"].items() if k.startswith("skills/")
        }:
            raise ValueError("Mismatched skill libraries")
    changed = {
        k
        for k in hashes["main"].keys() | hashes["candidate"].keys()
        if hashes["main"].get(k) != hashes["candidate"].get(k)
    }
    if args.only and any(
        k != args.only and not k.startswith(args.only.rstrip("/") + "/")
        for k in changed
    ):
        raise ValueError("Treatment changes outside the declared component")
    if args.tasks:
        tasks += list(fieldwork.FAMILIES)
        if len(set(args.tasks)) != len(args.tasks) or not set(args.tasks) <= set(tasks):
            raise ValueError("Invalid task selection")
        tasks = args.tasks
    if hashes["main"] == hashes["candidate"]:
        raise ValueError("Identical treatments")
    hashes["none"] = {}
    out = args.out.resolve()
    if any(
        parent.resolve() in (out, *out.parents)
        for parent in [HERE.parents[1], args.main, args.candidate, args.playbook]
    ):
        raise ValueError("Use an external directory")
    out.mkdir(parents=True)
    config = dict(
        model=args.model,
        skills_control=skills_control,
        tasks=tasks,
        families={t["id"]: t["source_family"] for t in catalog["tasks"]}
        | {t: "installer" for t in EXTRA}
        | judgment.FAMILIES
        | fieldwork.FAMILIES,
        session=sha(HERE / "session.txt"),
        effort=args.effort,
        seed=args.seed,
        repeats=args.repeats,
        treatments=hashes,
        changed=[
            k
            for k in sorted(set(hashes["main"]) | set(hashes["candidate"]))
            if hashes["main"].get(k) != hashes["candidate"].get(k)
        ],
        probes={
            p.name: sha(p)
            for p in HERE.iterdir()
            if p.suffix in [".py", ".sh", ".json", ".txt"]
        },
    )
    starts = {}
    runs = {}
    for i, (task, r, arm) in enumerate(schedule(tasks, args.repeats, args.seed)):
        key = f"attempt-{i:04d}"
        root = out / key
        root.mkdir()
        work = root / "work"
        if task in fieldwork.FAMILIES:
            fieldwork.materialize(task, work, args.seed)
        elif task in judgment.CASES:
            judgment.materialize(task, work)
        elif task in EXTRA:
            installer_fixture(args.playbook, task, work)
        else:
            suite.materialize(suite.lookup(catalog, task), work)
        if arm in sources:
            src = sources[arm]
            shutil.copytree(src / "skills", root / ".codex/skills")
            if not (skills_control and arm == "main"):
                shutil.copytree(src / "agents", root / ".codex/agents")
                shutil.copyfile(src / "AGENTS.md", root / ".codex/AGENTS.md")
        files = fingerprint(work)
        if starts.setdefault(task, files) != files:
            raise ValueError("Fixture drift")
        prompt = start(root, hashes[arm])
        runs[key] = dict(
            task=task,
            repeat=r,
            arm=arm,
            prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
        )
    shutil.copyfile(HERE / "session.txt", out / "session.txt")
    suite.write_new(out / "plan.json", dict(config=config, runs=runs, starts=starts))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ["out", "main", "candidate", "playbook"]:
        p.add_argument("--" + k, type=Path, required=True)
    p.add_argument(
        "--only",
        help="Allow only changed paths starting with this prefix, e.g. skills/senior-code-review/",
    )
    p.add_argument(
        "--tasks", nargs="+", help="Prespecified task IDs to exercise the change"
    )
    p.add_argument(
        "--skills-control",
        action="store_true",
        help="Use only skills from the main installation",
    )
    p.add_argument("--seed", type=int, default=72)
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--model", default="gpt-6.3-astra")
    p.add_argument("--effort", default="medium")
    prepare(p.parse_args())
