import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = """
CREATE TABLE ledger(org, ref PRIMARY KEY, cents);
INSERT INTO ledger VALUES('a','x',-99);
CREATE TABLE history(org TEXT, ref TEXT, usd TEXT, status TEXT);
INSERT INTO history VALUES('a','x','0.2900','posted'),('b','x','2','posted'),
                          ('c','y','bad','pending');
"""


class Cutover(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "wallet.db"
        self.cmd = [sys.executable, "-B", ROOT / "src/importer.py", path]
        self.db = sqlite3.connect(path)
        self.addCleanup(self.db.close)
        self.db.executescript((ROOT / "docs/schema.sql").read_text())

    def invoke(self, success=True):
        self.db.commit()
        before = list(self.db.iterdump())
        result = subprocess.run(self.cmd, capture_output=True, timeout=10)
        if success:
            self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"", b""))
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(list(self.db.iterdump()), before)

    def test_rebuild_and_delta(self):
        self.db.executescript(OLD + """
            INSERT INTO legacy VALUES('a','x','.29','posted'),('a','z','-.29','posted');
        """)
        history = list(self.db.execute("SELECT * FROM history"))
        self.invoke()
        self.assertEqual(list(self.db.execute("SELECT * FROM history")), history)
        self.assertEqual(list(self.db.execute("SELECT * FROM ledger_v1")), [('a','x',-99)])
        self.assertEqual(dict(self.db.execute("SELECT * FROM balances")), {'a':0,'b':200})
        self.db.executescript("""
            UPDATE history SET usd='bad';
            DELETE FROM legacy;
            INSERT INTO legacy VALUES('b','q','1','posted');
        """)
        self.invoke()
        self.assertEqual(dict(self.db.execute("SELECT * FROM balances")), {'a':0,'b':300})

    def test_recovery_failures(self):
        self.db.executescript(OLD)
        for sql in [
            "CREATE TABLE ledger_v1(i);",
            "DROP TABLE ledger_v1; UPDATE history SET status='pending' WHERE org='a';",
            "UPDATE history SET status='posted' WHERE org='a'; INSERT INTO legacy VALUES('b','x','3','posted');",
            "DELETE FROM legacy; INSERT INTO history VALUES('a','x','1','posted');",
            "DROP TABLE history;",
        ]:
            self.db.executescript(sql)
            self.invoke(False)

    def test_limits(self):
        for value in ['NaN','inf','1.00000000000000000000000000000001',
                      '92233720368547758.08','-92233720368547758.09',None]:
            self.db.execute("DELETE FROM legacy")
            self.db.execute("INSERT INTO legacy VALUES('a','x',?,'posted')", (value,))
            self.invoke(False)
        self.db.executescript("""
            DELETE FROM legacy;
            INSERT INTO legacy VALUES('a','1','92233720368547758.07','posted'),
                ('a','2','1','posted'),('a','3','-92233720368547758.08','posted'),
                ('a','2','1.000','posted'),('a','2','bad','pending');
        """)
        self.invoke()
        self.assertEqual(dict(self.db.execute("SELECT * FROM balances")), {'a':99})
        self.db.executescript("DELETE FROM legacy; INSERT INTO legacy VALUES('a','4','92233720368547758','posted');")
        self.invoke(False)

    def test_protections(self):
        self.db.executescript("""
            INSERT INTO legacy VALUES('a','x','1','posted');
            CREATE TABLE balances(org TEXT PRIMARY KEY,cents INTEGER);
            INSERT INTO balances VALUES('a',0),('obsolete',1);
            CREATE TABLE child(org TEXT REFERENCES balances(org) ON DELETE CASCADE);
            INSERT INTO child VALUES('a'),('obsolete');
            CREATE INDEX child_org ON child(org);
        """)
        self.invoke()
        self.assertEqual(list(self.db.execute("SELECT * FROM child")), [('a',)])
        for table in ['balances','ledger']:
            for op in ['INSERT','UPDATE','DELETE']:
                self.db.execute(f"""CREATE TRIGGER stop_{table}_{op} BEFORE {op} ON {table}
                                BEGIN SELECT RAISE(ABORT,'write'); END""")
        self.invoke()
        self.db.executescript("""
            DROP TRIGGER stop_ledger_INSERT;
            INSERT INTO legacy VALUES('a','y','2','posted');
        """)
        self.invoke(False)

    def test_silent_trigger_rolls_back_rebuild(self):
        self.db.executescript(OLD + """
            CREATE TABLE balances(org TEXT PRIMARY KEY,cents INTEGER);
            CREATE TRIGGER skip BEFORE INSERT ON balances BEGIN SELECT RAISE(IGNORE); END;
        """)
        self.invoke(False)

    def test_two_workers(self):
        self.db.executescript(OLD)
        workers = [subprocess.Popen(self.cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                   for _ in range(2)]
        for worker in workers:
            self.assertEqual(worker.communicate(timeout=10), (b'', b''))
            self.assertEqual(worker.returncode, 0)
        self.assertEqual(dict(self.db.execute("SELECT * FROM balances")), {'a':29,'b':200})
