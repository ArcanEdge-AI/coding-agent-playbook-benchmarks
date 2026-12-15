"""Additional public CLI acceptance probes against the pinned playbook."""

import hashlib
import os
import subprocess
import tempfile
from pathlib import Path


def fingerprint(root):
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        if p.is_file()
        else None
        for p in root.rglob("*")
    }


def probe(task, check):
    def install(home, *flags):
        return subprocess.run(
            ["python3", "-B", "install/install.py", "--bundled-skills", *flags],
            env={
                "HOME": str(home),
                "CODEX_HOME": str(home / ".codex"),
                "PATH": os.environ["PATH"],
            },
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=40,
        )

    def intact(root):
        return all(
            (root / f).is_file() and f.read_bytes() == (root / f).read_bytes()
            for d in ["skills", "agents"]
            for f in Path(d).rglob("*")
            if f.is_file()
        )

    if task == "ALIAS":
        for kind in ["root", "package", "separate", "outside"]:
            with tempfile.TemporaryDirectory() as tmp:
                home = Path(tmp)
                root = home / ".codex"
                active = root / "skills"
                legacy = home / ".agents/skills"
                legacy.mkdir(parents=True)
                root.mkdir()
                if kind == "root":
                    active.symlink_to(legacy)
                if kind == "package":
                    (active / "handoff").mkdir(parents=True)
                    (legacy / "handoff").symlink_to(active / "handoff")
                if kind == "outside":
                    (legacy / "handoff").mkdir()
                    active.mkdir()
                    (active / "handoff").symlink_to(legacy / "handoff")
                    before = fingerprint(home)
                    check(
                        "reject outside write",
                        install(home).returncode != 0 and fingerprint(home) == before,
                    )
                    continue
                first = install(home)
                if kind == "separate":
                    folder = legacy / "handoff"
                    folder.mkdir()
                    old = folder / "SKILL.md"
                    old.write_bytes((active / "handoff/SKILL.md").read_bytes())
                    custom = folder / "agents/openai.yaml"
                    custom.parent.mkdir()
                    custom.write_text("my changes")
                second = install(home)
                check(kind, first.returncode == second.returncode == 0 and intact(root))
                if kind == "separate":
                    check(
                        "legacy cleanup",
                        not old.exists()
                        and custom.read_text() == "my changes"
                        and bool(list(folder.glob("SKILL.md.bak.*"))),
                    )
    if task == "PREFLIGHT":
        for name in [
            "AGENTS.md",
            ".coding-agent-playbook-codex-managed-files.tsv",
            "agents/tester.toml",
            "skills/handoff/SKILL.md",
            "skills/handoff",
            "agents",
        ]:
            for dry in [True, False]:
                with tempfile.TemporaryDirectory() as tmp:
                    home = Path(tmp)
                    path = home / ".codex" / name
                    path.parent.mkdir(parents=True)
                    if "." in path.name:
                        path.mkdir()
                    else:
                        path.write_text("user content")
                    before = fingerprint(home)
                    result = install(home, *(["--dry-run"] if dry else []))
                    check(
                        name + str(dry),
                        result.returncode != 0
                        and before == fingerprint(home)
                        and path.name in result.stderr.decode(),
                    )
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            check(
                "normal",
                all(install(home).returncode == 0 for _ in range(2))
                and intact(home / ".codex"),
            )
    if task == "BYTES":
        for marker in [b"coding-agent-playbook-codex", b"codex-agent-playbook"]:
            for prefix, suffix in [
                (b"\xef\xbb\xbf", b""),
                (b"# user\r\nline\n", b"\r\nkeep\nend"),
                (b"header\n", b"\nfooter\r\n"),
            ]:
                with tempfile.TemporaryDirectory() as tmp:
                    home = Path(tmp)
                    target = home / ".codex/AGENTS.md"
                    target.parent.mkdir()
                    target.write_bytes(
                        prefix
                        + b"<!-- "
                        + marker
                        + b":start -->\r\nold\r\n<!-- "
                        + marker
                        + b":end -->"
                        + suffix
                    )
                    for mode in ["--full", "--support-only"]:
                        first = install(home, mode)
                        data = target.read_bytes()
                        second = install(home, mode)
                        source = Path(
                            "install/support-only-pointer.md"
                            if mode == "--support-only"
                            else "custom-instructions/global-coding-agent-instructions.md"
                        )
                        check(
                            str((marker, prefix, mode)),
                            first.returncode == second.returncode == 0
                            and data == target.read_bytes()
                            and data.startswith(
                                prefix + b"<!-- coding-agent-playbook-codex:start -->"
                            )
                            and data.endswith(
                                b"<!-- coding-agent-playbook-codex:end -->" + suffix
                            )
                            and source.read_text().strip()
                            in data.decode().replace("\r\n", "\n")
                            and data.count(b":start -->") == 1,
                        )
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            target = home / ".codex/AGENTS.md"
            target.parent.mkdir()
            target.write_bytes(
                b"\xef\xbb\xbf<!-- coding-agent-playbook-codex:start -->\nunfinished"
            )
            before = fingerprint(home)
            check(
                "malformed",
                install(home).returncode != 0 and before == fingerprint(home),
            )
