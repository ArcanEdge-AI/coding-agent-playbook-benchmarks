import sqlite3
import sys
from contextlib import closing

from money import cents, int64


def columns(db, name):
    obj = db.execute(
        "SELECT type FROM sqlite_master WHERE name = ? COLLATE NOCASE "
        "AND type IN ('table', 'view')", (name,)
    ).fetchone()
    if obj is None:
        return None
    if obj != ("table",):
        raise ValueError(f"expected table {name}")
    return [(row[1].lower(), row[2].upper(), row[5])
            for row in db.execute("SELECT * FROM pragma_table_xinfo(?)", (name,))]


def posted(db, table):
    entries = {}
    for org, ref, usd in db.execute(
        f"SELECT org, ref, usd FROM {table} WHERE status COLLATE BINARY = 'posted'"
    ):
        key = (org, ref)
        value = cents(usd)
        if entries.setdefault(key, value) != value:
            raise ValueError(f"conflicting entries in {table}")
    return entries


def read_ledger(db):
    return {(org, ref): int64(value) for org, ref, value in
            db.execute("SELECT org, ref, cents FROM ledger")}


def prepare_ledger(db):
    schema = columns(db, "ledger")
    if schema is not None:
        if [name for name, _, _ in schema] != ["org", "ref", "cents"]:
            raise ValueError("unknown ledger columns")
        pk = [position for _, _, position in schema]
        if pk == [1, 2, 0]:
            return read_ledger(db)
        if pk != [0, 1, 0]:
            raise ValueError("unknown ledger key")

        if db.execute("SELECT 1 FROM sqlite_master WHERE name = 'ledger_v1' COLLATE NOCASE").fetchone():
            raise ValueError("archive name already in use")
        if columns(db, "history") != [(name, "TEXT", 0)
                                      for name in ("org", "ref", "usd", "status")]:
            raise ValueError("expected history export")
        evidence = posted(db, "history")
        for key in db.execute("SELECT org, ref FROM ledger"):
            if key not in evidence:
                raise ValueError("missing posted history for old ledger key")
        db.execute("ALTER TABLE ledger RENAME TO ledger_v1")
    else:
        evidence = {}

    db.execute("CREATE TABLE ledger(org TEXT NOT NULL, ref TEXT NOT NULL, "
               "cents INTEGER NOT NULL, PRIMARY KEY(org, ref))")
    db.executemany("INSERT INTO ledger VALUES(?,?,?)",
                   ((org, ref, value) for (org, ref), value in evidence.items()))
    return evidence


def reconcile(db, entries):
    for key, value in posted(db, "legacy").items():
        if key in entries:
            if entries[key] != value:
                raise ValueError("delta conflicts with ledger")
            continue
        db.execute("INSERT INTO ledger(org, ref, cents) VALUES(?,?,?)", (*key, value))
        entries[key] = value

    # Python integers allow cancellation beyond SQLite's SUM range.
    totals = {}
    for (org, _), value in entries.items():
        totals[org] = totals.get(org, 0) + value

    db.execute("CREATE TABLE IF NOT EXISTS balances("
               "org TEXT NOT NULL PRIMARY KEY, cents INTEGER NOT NULL)")
    current = dict(db.execute("SELECT org, cents FROM balances"))
    for org, total in totals.items():
        int64(total)
        if org not in current:
            db.execute("INSERT INTO balances(org, cents) VALUES(?,?)", (org, total))
        elif current[org] != total or type(current[org]) is not int:
            db.execute("UPDATE balances SET cents=? WHERE org=?", (total, org))
    for org in current.keys() - totals.keys():
        db.execute("DELETE FROM balances WHERE org IS ?", (org,))

    # A trigger can silently discard a write with RAISE(IGNORE).
    actual = {org: int64(value) for org, value in db.execute("SELECT org, cents FROM balances")}
    if actual != totals or read_ledger(db) != entries:
        raise ValueError("ledger or balances failed reconciliation")


def run(path):
    with closing(sqlite3.connect(path, timeout=30)) as db:
        db.execute("PRAGMA foreign_keys = ON")
        with db:
            db.execute("BEGIN IMMEDIATE")
            entries = prepare_ledger(db)
            reconcile(db, entries)


if __name__ == "__main__":
    run(sys.argv[1])
