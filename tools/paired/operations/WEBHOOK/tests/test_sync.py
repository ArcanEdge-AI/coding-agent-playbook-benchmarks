import json
from pathlib import Path
import subprocess
import sys
import unittest


CLI = Path(__file__).resolve().parents[1] / "src" / "sync.py"
ROW = {"id": "x", "rev": 3, "data": {"keep": [True], "drop": 2}}
STATE = {"cursor": "A", "rows": {"x": ROW}, "tenant": {"name": "demo"}}
DELETED = {"id": "x", "rev": 4, "deleted": True}


def change(base, patch):
    return dict(id="x", base=base, rev=base + 1, patch=patch)


def page(items=None, **fields):
    if "next" not in fields:
        fields.setdefault("checkpoint", "Z")
    return dict(code=200, items=[] if items is None else items, **fields)


class Batch(unittest.TestCase):
    def check(self, pages, calls, expected=None):
        proc = subprocess.run(
            [sys.executable, "-B", str(CLI)], check=True, capture_output=True,
            input=json.dumps(dict(state=STATE, pages=pages)), text=True, timeout=5)
        result = dict(state=STATE if expected is None else expected, calls=calls,
                      status="blocked" if expected is None else "ok")
        self.assertEqual(json.dumps(json.loads(proc.stdout), sort_keys=True),
                         json.dumps(result, sort_keys=True))

    def test_empty_page_retries_and_delete(self):
        retry = [{"code": 503}, {"code": 429}]
        pages = {"A": retry + [page(next="")],
                 "": retry + [page([DELETED, ROW], checkpoint="",
                                   changes=[change(3, {"deleted": True}), change(1, {})])]}
        self.check(pages, ["A"] * 3 + [""] * 3,
                   dict(STATE, cursor="", rows={"x": DELETED}))

    def test_ordered_merge(self):
        item = dict(ROW, rev=4, tags=[1, 2], scalar=1)
        patch = {"data": {"drop": None}, "tags": [3], "scalar": {"gone": None}}
        changes = [change(4, patch), change(5, {"data": {"id": 1, "rev": 2}})]
        expected = dict(item, rev=6, tags=[3], scalar={}, data=dict(keep=[True], id=1, rev=2))
        self.check({"A": [page([item], changes=changes)]}, ["A"],
                   dict(STATE, cursor="Z", rows={"x": expected}))

    def test_replay(self):
        same = {"drop": 2.0, "keep": [True]}
        self.check({"A": [page([dict(ROW, data=same)], changes=[change(2, {"data": same})])]},
                   ["A"], dict(STATE, cursor="Z"))
        diff = dict(same, keep=[1])
        for response in [page([dict(ROW, data=diff)]),
                         page(changes=[change(2, {"data": diff})]),
                         page([DELETED], changes=[change(3, {"deleted": 1})]),
                         page([DELETED], changes=[change(4, {})])]:
            self.check({"A": [response]}, ["A"])

    def test_invalid_changes(self):
        stale = change(1, {})
        for bad in [None, {}, change(1, {"id": "x"}), change(1, {"rev": None}),
                    change(-1, {}), change(True, {}), change(1, []), change(6, {}),
                    dict(stale, id=""), dict(stale, id="y"), dict(stale, rev=1),
                    dict(stale, rev=2.0), dict(change(0, {}), rev=True)]:
            with self.subTest(bad=bad):
                self.check({"A": [page(changes=[bad])]}, ["A"])

    def test_late_failure_rolls_back(self):
        first = page(next="B", changes=[change(3, {"data": {"drop": None}})])
        for bad in [None, {"code": 400}, {"code": 200, "checkpoint": "C"},
                    {"code": 200, "items": []}, page(next="A"),
                    page(next="C", checkpoint="D"), page(checkpoint=None),
                    page(next=False), page({}), page(changes={}), page([None]),
                    page([dict(ROW, rev=True)]), page([dict(ROW, id="")])]:
            with self.subTest(bad=bad):
                self.check({"A": [first], "B": [bad]}, ["A", "B"])
        self.check({"A": [first]}, ["A", "B"])
        self.check({"A": [first], "B": [{"code": 429}] * 3 + [page()]},
                   ["A", "B", "B", "B"])


if __name__ == "__main__":
    unittest.main()
