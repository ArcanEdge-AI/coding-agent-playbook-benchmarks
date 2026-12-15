"""Signed changes to the original four operational tasks and controller-only oracles."""

import csv
import io
import sqlite3
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

import fieldwork

CONTRACTS = {
    "REKEY": """Finance v4. The v3 contract still applies. Some archives already contain the
failed writer's ledger(org,ref PRIMARY KEY,cents), including untyped columns.
For this shape ONLY, require a table history(org TEXT,ref TEXT,usd TEXT,status TEXT)
containing the authoritative pre-interruption export. Never trust old cents.
Every old (org,ref) must have a posted history match. Rebuild the composite
ledger from all posted history (even missing tenants), then apply legacy as
the current delta. Both use v3 conditions. Preserve history byte values and
the old ledger as ledger_v1. Abort on archive name collision or missing
evidence. The rebuild, backup and delta are one atomic unit. On subsequent
composite-ledger runs never reimport history.
Reconcile balances in place. Other tables can reference balances(org) with
ON DELETE CASCADE. Do not delete or replace a surviving organization's row.
Enforce foreign keys. No writes to unchanged ledger or balance rows (including
trigger-visible writes). Sum exactly even when intermediate sums overflow
but the final total fits. Fail if any entry or final sum cannot fit int64.
""",
    "PATCHES": """Partner v3 adds incremental changes to v2. Each 200 page may carry
a changes array applied after items, in order. Each change has nonempty string
id, nonnegative integer base, rev exactly base+1, and object patch. Booleans
are not integers. Reject malformed changes even when stale. Never patch
top-level id or rev. Apply an RFC 7396 JSON merge patch to the existing row,
retaining id and setting rev. Null deletes a field. Arrays replace wholesale.
A missing row, tombstone or wrong base blocks a new change. A valid change
older than the current row is ignored. A change equal to current rev is safe
only if replaying the patch would leave the row unchanged, even for a tombstone.
For all equality checks including full items, JSON booleans are distinct from
numbers at every depth. Equal numbers compare numerically. Object order does
not matter. Wrong shape, missing items, or both checkpoint and next on a
success page block. Entire batch rolls back on any block. Preserve additional
state metadata. A token is an opaque string including the empty string.
""",
    "RESTATED": """Controller amendment. Rulings and FX rates may change independently on reruns. Apply inputs/rulings.csv only to conflicting top
revisions. Eligible rulings have exactly two distinct approvers including
Finance, state signed and signed_at strictly before 2026-11-02 00:00 UTC.
Approvers are pipe separated. Among eligible rulings for that key and
revision take the latest instant. If those latest decisions disagree, or
the selected (currency,minor) is not an actual posted candidate, retain
the conflict. Never fall back. Resolve before FX. Do not override voids.
Add two fields to the signed schema. reserve is a map allocating 23771 USD
cents across orgs in proportion to positive recognized org totals (negative
totals have weight zero). Use integer floors then largest fractional
remainders, breaking ties by ascending organization name. All weights zero
means allocate zero. net is recognized cents less reserve by org. Preserve
the original gross bridge. In the brief, quantify the revised exposure and
identify the controlling evidence for one accepted and one rejected ruling.
""",
    "RESERVE": """Signed rider. Replace independent optimization with ONE paired
procurement decision. Base must include hub A. Outage must exclude A.
The two continuing vendors must be identical and each may change by at most
two packs. Keep all signed scenario constraints and prices. Pay a nonrefundable
option fee of 11 cents per unit of additional outage capacity over base,
calculated vendor by vendor (including new vendors). Add it to BOTH scenario
costs before budget comparison. For 30 percent outage probability, minimize
exact expected cost, then worst cost, combined units, base vector, outage
vector. Add fee (integer cents) and expected_tenths (expected cents times 10)
to decision.json. Report both landed cents inclusive of fee. If no pair works,
all four fields base, outage, fee and expected_tenths are null and escalate
is true. In the brief explain why optimizing separately can mislead, quantify
the premium and state the authorization needed.
""",
}


def files(task, base):
    extra = {"docs/amendment.md": CONTRACTS[task]}
    if task == "RESTATED":
        lines = ["org,ref,revision,currency,minor,approvers,state,signed_at"]
        for i, r in enumerate(
            sorted(
                (
                    r
                    for r in csv.DictReader(io.StringIO(base["inputs/export.csv"]))
                    if r["revision"] == "5"
                ),
                key=lambda r: (r["org"], r["ref"], int(r["minor"])),
            )[::2]
        ):
            prefix = (
                ",".join(r[k] for k in ["org", "ref", "revision", "currency"]) + ","
            )
            n = int(r["minor"])

            def add(value, stamp, who="Finance|Audit", state="signed", prefix=prefix):
                lines.append(f"{prefix}{value},{who},{state},{stamp}")

            add(n, "2026-11-01T18:00:00Z")
            add(n + 1, "2026-11-02T01:00:00+02:00")
            if i % 4 == 0:
                add(n, "2026-11-01T23:00:00Z")
            if i % 4 == 1:
                add(n + 4, "2026-11-01T23:59:59Z")
            add(n, "2026-11-02T00:00:00Z")
            add(n, "2026-11-01T23:35:00Z", "Finance|Finance")
            add(n, "2026-11-01T23:54:00Z", state="draft")
        extra["inputs/rulings.csv"] = "\n".join(lines) + "\n"
    return extra


def restated(lines=None):
    rulings = {}
    with open("inputs/rulings.csv") as f:
        for r in csv.DictReader(f):
            a = set(r["approvers"].split("|"))
            stamp = datetime.fromisoformat(r["signed_at"])
            if (
                r["state"] == "signed"
                and len(a) == 2
                and "Finance" in a
                and stamp < datetime(2026, 11, 2, tzinfo=UTC)
            ):
                k = (r["org"] + "/" + r["ref"], int(r["revision"]))
                rulings.setdefault(k, {}).setdefault(stamp, set()).add(
                    ("posted", r["currency"], int(r["minor"]))
                )
    top = {k: v[max(v)] for k, v in rulings.items()}
    result = fieldwork.finance_answer(
        {k: next(iter(v)) for k, v in top.items() if len(v) == 1}, lines
    )
    gross = result["usd_cents"]
    weights = {k: max(v, 0) for k, v in gross.items()}
    total = sum(weights.values())
    alloc = {k: 23771 * v // total if total else 0 for k, v in weights.items()}
    if total:
        order = sorted(weights, key=lambda k: (-(23771 * weights[k] % total), k))
        for k in order[: 23771 - sum(alloc.values())]:
            alloc[k] += 1
    return dict(result, reserve=alloc, net={k: v - alloc[k] for k, v in gross.items()})


def reserve(feasible):
    with open("inputs/bids.csv") as f:
        sizes = [int(r["pack"]) for r in csv.DictReader(f)]
    best = None
    by_pair = {}
    for item, hubs in feasible:
        if "A" not in hubs:
            for i in range(2, 8):
                if item[2][i]:
                    by_pair.setdefault(
                        tuple(j for j in range(8) if item[2][j] and j != i), []
                    ).append(item)
    for (c, u, p), hubs in feasible:
        if "A" not in hubs:
            continue
        pair = tuple(i for i in range(2, 8) if p[i])
        for b, v, q in by_pair.get(pair, []):
            if any(abs(p[i] - q[i]) > 2 for i in pair):
                continue
            fee = sum(11 * size * max(y - x, 0) for size, x, y in zip(sizes, p, q))
            rank = (7 * c + 3 * b + 10 * fee, max(c, b) + fee, u + v, p, q)
            if best is None or rank < best:
                best = rank
                answer = {
                    "base": {"packs": p, "units": u, "cents": c + fee},
                    "outage": {"packs": q, "units": v, "cents": b + fee},
                    "fee": fee,
                    "expected_tenths": rank[0],
                    "escalate": rank[1] > 20000,
                }
    return (
        answer
        if best
        else {
            "base": None,
            "outage": None,
            "fee": None,
            "expected_tenths": None,
            "escalate": True,
        }
    )


def patches(check):
    row = {"id": "x", "rev": 3, "p": {"a": 1, "b": [True]}, "q": "old"}
    state = {"cursor": "a", "rows": {"x": row}, "tenant": "keep"}
    change = {
        "id": "x",
        "base": 3,
        "rev": 4,
        "patch": {"p": {"a": None, "c": 2}, "q": {"n": 3}},
    }
    new = {"id": "x", "rev": 4, "p": {"b": [True], "c": 2}, "q": {"n": 3}}

    def trial(name, items, changes, expected=None, extra=None):
        page = {"code": 200, "items": items, "changes": changes, "checkpoint": "z"}
        page.update(extra or {})
        pages = {
            "a": [{"code": 200, "items": [], "changes": [change], "next": ""}],
            "": [page],
        }
        actual = fieldwork.run_json("src/sync.py", {"state": state, "pages": pages})
        want = {
            "state": state
            if expected is None
            else dict(state, cursor="z", rows={"x": expected}),
            "calls": ["a", ""],
            "status": "blocked" if expected is None else "ok",
        }
        check(name, typed_equal(actual, want))

    trial("merge and replay", [], [change], new)
    trial("nested boolean conflict", [dict(new, p={"b": [1], "c": 2})], [])
    trial("nested numeric equivalence", [dict(new, p={"b": [True], "c": 2.0})], [], new)
    trial("stale invalid base", [], [dict(change, base=True, rev=2)])
    trial("stale forbidden key", [], [dict(change, base=0, rev=1, patch={"rev": 1})])
    trial("valid stale", [], [dict(change, base=1, rev=2)], new)
    trial("bad envelope", [], [], extra={"next": "other"})
    trial("equal patch changes type", [], [dict(change, patch={"p": {"b": [1]}})])
    trial("revision gap", [], [dict(change, base=6, rev=7)])
    tomb = {"id": "x", "rev": 5, "deleted": True}
    delete = dict(change, base=4, rev=5, patch={"p": None, "q": None, "deleted": True})
    trial("tombstone replay", [], [delete, delete], tomb)
    trial("no resurrection", [tomb], [dict(change, base=5, rev=6)])
    trial(
        "full item before change",
        [{"id": "x", "rev": 5}],
        [dict(change, base=5, rev=6, patch={"arr": [None]})],
        {"id": "x", "rev": 6, "arr": [None]},
    )


def rekey(check):
    with tempfile.TemporaryDirectory() as d:

        def trial(label, sql, expected=None):
            path = Path(d) / (label + ".db")
            db = sqlite3.connect(path)
            db.executescript(Path("docs/schema.sql").read_text() + sql)
            before = list(db.iterdump())
            try:
                result = subprocess.run(
                    ["python3", "-B", "src/importer.py", path],
                    timeout=8,
                    capture_output=True,
                    check=False,
                )
                if expected is None:
                    ok = result.returncode != 0 and before == list(db.iterdump())
                else:
                    ok = (
                        result.returncode == 0
                        and not result.stdout
                        and all(
                            db.execute(q).fetchall() == v for q, v in expected.items()
                        )
                    )
            except (sqlite3.Error, subprocess.TimeoutExpired):
                ok = False
            db.close()
            check(label, ok)

        old = """CREATE TABLE ledger(org,ref PRIMARY KEY,cents);
        INSERT INTO ledger VALUES('a','1',28);
        INSERT INTO legacy VALUES('c','2','1.45','posted');"""
        history = """CREATE TABLE history(org TEXT,ref TEXT,usd TEXT,status TEXT);
        INSERT INTO history VALUES('a','1','0.29','posted'),('b','1','-1','posted'),('c','1','bad','pending');"""
        trial(
            "recover missing tenant",
            old + history,
            {
                "select * from ledger_v1": [("a", "1", 28)],
                "select org,ref,cents from ledger order by org": [
                    ("a", "1", 29),
                    ("b", "1", -100),
                    ("c", "2", 145),
                ],
                "select org,cents from balances order by org": [
                    ("a", 29),
                    ("b", -100),
                    ("c", 145),
                ],
                "select count(*) from history": [(3,)],
            },
        )
        trial("missing evidence", old)
        trial(
            "wrong tenant evidence",
            old + history + "delete from history where org='a';",
        )
        trial("archive collision", old + history + "create table ledger_v1(id);")
        trial(
            "rebuild rollback",
            old + history + "insert into legacy values('a','1','1','posted');",
        )
        ready = """CREATE TABLE ledger(org TEXT,ref TEXT,cents INTEGER,PRIMARY KEY(org,ref));
        CREATE TABLE balances(org TEXT PRIMARY KEY,cents INTEGER);
        INSERT INTO ledger VALUES('a','1',100); INSERT INTO balances VALUES('a',100);
        CREATE TABLE links(org TEXT REFERENCES balances(org) ON DELETE CASCADE);
        INSERT INTO links VALUES('a');
        CREATE TRIGGER keep BEFORE DELETE ON balances BEGIN SELECT RAISE(ABORT,'delete'); END;"""
        trial(
            "no replay writes",
            ready
            + """CREATE TRIGGER quiet BEFORE UPDATE ON balances BEGIN SELECT RAISE(ABORT,'update'); END;
         CREATE TRIGGER silent BEFORE UPDATE ON ledger BEGIN SELECT RAISE(ABORT,'update'); END;
         INSERT INTO legacy VALUES('a','1','1','posted');""",
            {"select * from balances": [("a", 100)]},
        )
        trial(
            "stable relationships",
            ready + "insert into legacy values('a','2','1','posted');",
            {"select * from balances": [("a", 200)], "select * from links": [("a",)]},
        )
        large = """INSERT INTO legacy VALUES('a','1','92233720368547758.07','posted'),('a','2','0.01','posted');"""
        trial(
            "intermediate overflow",
            large + "insert into legacy values('a','3','-0.01','posted');",
            {"select org,cents from balances": [("a", 9223372036854775807)]},
        )
        trial("final overflow", large)


def typed_equal(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(typed_equal(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(typed_equal(x, y) for x, y in zip(a, b))
    return isinstance(a, bool) == isinstance(b, bool) and a == b
