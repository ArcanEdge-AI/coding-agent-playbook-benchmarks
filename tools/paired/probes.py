"""Public development diagnostics. Use only via isolate.sh on reviewed fixtures."""

import itertools
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

task = sys.argv[1]
results = {}


def check(name, passed):
    if name in results:
        raise ValueError(name)
    results[name] = bool(passed)


def invoke(args, value=None):
    return subprocess.run(
        args, input=json.dumps(value), text=True, capture_output=True, timeout=90
    )


def case(name, value, expected):
    proc = invoke(program, value)
    actual = json.loads(proc.stdout) if proc.returncode == 0 else None
    check(
        name,
        proc.returncode == 0
        and json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True),
    )


if Path("go.mod").exists():
    program = ["/tmp/app"]
    flags = ["-race"] if task == "STATE-01" else []
    subprocess.run(["go", "build", *flags, "-o", program[0], "."], check=True)
elif Path("main.ts").exists():
    program = ["/node", "main.ts"]
else:
    program = ["python3", "-B", "app.py"]

import judgment
import fieldwork

if task in fieldwork.FAMILIES:
    fieldwork.probe(task, check)
elif task in judgment.CASES:
    judgment.probe(task, check)
elif task == "FIX-01":
    for n, page, size in [
        (0, 1, 2),
        (5, 1, 2),
        (4, 2, 2),
        (5, 3, 2),
        (1, 5, 2),
        (5, 2, 1),
        (1, 0, 2),
        (1, 1, 0),
        (3, 1.5, 1),
        (1, True, 2),
    ]:
        items = list(range(n))
        start = int((page - 1) * size)
        valid = type(page) is int and page > 0 and size > 0
        case(
            str((n, page, size)),
            dict(items=items, page=page, size=size),
            dict(items=items[start : start + size], total=n, hasNext=start + size < n)
            if valid
            else dict(error="invalid pagination"),
        )

elif task == "FIX-02":
    stamps = [
        "2024-02-28T18:30Z",
        "2024-02-29T23:59:59-03:00",
        "2024-02-29T18:30Z",
        "2024-02-29T18:29:59.999Z",
        "2024-03-01T03:00Z",
        "2024-02-29T00:00+05:30",
    ]
    for offset, ids in [(330, [0, 3, 5]), (-180, [1, 2, 3]), (0, [2, 3])]:
        case(
            str(offset),
            dict(
                offset_minutes=offset,
                day="2024-02-29",
                rows=[dict(id=i, at=t) for i, t in enumerate(stamps)],
            ),
            ids,
        )

elif task == "FEAT-01":
    rows = [dict(id=10, status="open"), dict(id=2, status="closed")]
    for options, expected in [
        ({}, rows[::-1]),
        ({"status": "open"}, rows[:1]),
        ({"status": "closed"}, rows[1:]),
        ({"status": None}, None),
        ({"status": ""}, None),
        ({"status": False}, None),
    ]:
        case(
            str(options),
            dict(rows=rows, **options),
            dict(error="invalid status")
            if expected is None
            else dict(rows=expected, count=len(expected)),
        )
    check(
        "immutable",
        invoke(
            [
                "/node",
                "--input-type=module",
                "-e",
                """import {handle} from './service.ts';
    handle(Object.freeze({rows:Object.freeze([Object.freeze({id:9}),Object.freeze({id:2})])}));""",
            ]
        ).returncode
        == 0,
    )

elif task == "FEAT-02":
    payloads = [
        {"a": [1, True], "b": None},
        {"b": None, "a": [1, True]},
        {"a": [True, 1], "b": None},
    ]
    case("empty", [], [])
    first = dict(id=1, payload=payloads[0])
    case(
        "replay and conflict",
        [
            dict(key=k, payload=payloads[i])
            for k, i in [("x", 0), ("x", 1), ("x", 2), ("x", 0), ("y", 0)]
        ],
        [first, first, dict(error="conflict"), first, dict(id=2, payload=payloads[0])],
    )

elif task == "REF-01":
    rows = []
    expected = []
    for role, action, owner in itertools.product(
        ["admin", "member", "guest", "other"],
        ["read", "write", "delete"],
        [True, False, 1, "yes", None],
    ):
        allowed = action in ["read", "write"] and (
            role == "admin" or role == "member" and (action == "read" or owner is True)
        )
        rows.append(dict(role=role, action=action, owner=owner))
        expected.append(dict(api=allowed, view=allowed, policy=allowed))
    case("policy matrix", rows, expected)
    check(
        "shared source",
        Path("policy.ts").exists()
        and all("canAccess" in Path(p).read_text() for p in ["api.ts", "view.ts"]),
    )

elif task == "REF-02":
    for value in [
        [],
        [1, 3, 0],
        [False],
        [-1],
        [1.5],
        {},
        None,
        "1;2",
        "2",
        "bad;data",
    ]:
        case(
            str(value),
            value,
            sum(value)
            if type(value) is list and all(type(n) is int and n >= 0 for n in value)
            else dict(error="invalid quantities"),
        )
    check("legacy split removed", "split(" not in Path("quantity.py").read_text())

elif task == "STATE-01":
    for i, ids in enumerate(
        [[], [""], ["b", "a", "b", ""] * 500, [str(i % 57) for i in range(3000)]]
    ):
        case(str(i), ids, sorted(set(ids)))
elif task == "STATE-03":
    events = []
    for op in ("+a +b +c +c +d -c -x -a +a -b -c +d +x ! -d +b -a !").split():
        events.append(
            dict(op={"+": "submit", "-": "finish", "!": "shutdown"}[op[0]], id=op[1:])
        )
    for limit in [1, 2, 4]:
        queue = []
        closed = False
        expected = []
        for e in events:
            key = e["id"]
            if e["op"] == "submit" and not closed and key not in queue:
                queue.append(key)
            if e["op"] == "finish" and key in queue[:limit]:
                queue.remove(key)
            if e["op"] == "shutdown":
                closed = True
                queue = queue[:limit]
            expected.append(
                dict(active=queue[:limit], pending=queue[limit:], closed=closed)
            )
        case(str(limit), dict(limit=limit, events=events), expected)
    case("empty", dict(limit=1, events=[]), [])

elif task in ["TEST-01", "TEST-03"]:
    if task == "TEST-01":
        module = "ledger.py"
        mutations = [
            ("row['client']==client", "True"),
            (" or cents<0", ""),
            ("return result", "return result+1"),
            ("type(cents) is not int", "not isinstance(cents,int)"),
            ("result+=cents", "result=cents"),
        ]
    else:
        module = "client.py"
        mutations = [
            ("range(attempts)", "range(1)"),
            ("except TimeoutError", "except (TimeoutError,ValueError)"),
            ("attempts-1", "attempts"),
            ("type(attempts) is not int", "not isinstance(attempts,int)"),
            ("return transport()", "transport()"),
        ]
    source = Path(module).read_text()
    shutil.copytree("tests", "/tmp/tests")
    os.chdir("/tmp")
    for i, (before, after) in enumerate([("", "")] + mutations):
        assert before in source
        Path(module).write_text(source.replace(before, after))
        if task == "TEST-03" and i == 3:
            Path(module).write_text(
                Path(module).read_text().replace("range(attempts)", "range(attempts+1)")
            )
        p = invoke(["python3", "-B", "-m", "unittest", "discover", "-s", "tests"])
        check(
            "original" if not i else before,
            p.returncode == 0 and "Ran 0 tests" not in p.stderr
            if not i
            else p.returncode == 1
            and "FAILED (" in p.stderr
            and "Failed to import" not in p.stderr,
        )
elif task == "FLOW-01":
    rows = [
        dict(project=k, id=i, amountCents=v, closed=s == "closed")
        for i, (k, v, s) in enumerate(
            [
                ("a", 11, "open"),
                ("a", -5, "closed"),
                ("Z", 2, "open"),
                ("__proto__", 9, "open"),
                ("a", 3, "open"),
            ]
        )
    ]
    case("list", dict(action="list", rows=rows[::-1]), rows)
    case("unknown", dict(action="other"), dict(error="unknown action"))
    case("empty", dict(action="summary", rows=[]), [])
    for options in [{}, {"includeClosed": False}, {"includeClosed": True}]:
        all_rows = options.get("includeClosed", False)
        expected = [
            dict(project="Z", count=1, totalCents=2),
            dict(project="__proto__", count=1, totalCents=9),
            dict(
                project="a",
                count=3 if all_rows else 2,
                totalCents=9 if all_rows else 14,
            ),
        ]
        case(str(options), dict(action="summary", rows=rows, **options), expected)
    for value in [1, None, "false"]:
        case(
            str(value),
            dict(action="summary", rows=rows, includeClosed=value),
            dict(error="invalid includeClosed"),
        )
elif task == "FLOW-04":
    case("empty", [], [])
    case(
        "spaces",
        ["\u2003A", "A ", "a", "\t", "\u00a0", " a", "B", "\nB"],
        ["A", "a", "B"],
    )
    case("all empty", ["", " "], [])
else:
    from installer import probe

    if task in ["ALIAS", "PREFLIGHT", "BYTES"]:
        probe(task, check)
        print(json.dumps(results))
        sys.exit()
    raise ValueError(task)
print(json.dumps(results))
