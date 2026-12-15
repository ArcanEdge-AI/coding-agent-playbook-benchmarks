import json
import sys

from partner import fetch


class Blocked(Exception):
    pass


def require(condition):
    if not condition:
        raise Blocked


def validate_row(row):
    require(isinstance(row, dict))
    require(isinstance(row.get("id"), str) and row["id"])
    require(type(row.get("rev")) is int and row["rev"] >= 0)


def json_equal(a, b):
    if isinstance(a, dict):
        return (isinstance(b, dict) and a.keys() == b.keys()
                and all(json_equal(a[k], b[k]) for k in a))
    if isinstance(a, list):
        return (isinstance(b, list) and len(a) == len(b)
                and all(json_equal(x, y) for x, y in zip(a, b)))
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    return a == b


def merge_patch(target, patch):
    if not isinstance(patch, dict):
        return patch
    result = target.copy() if isinstance(target, dict) else {}
    for key, value in patch.items():
        if value is None:
            result.pop(key, None)
        else:
            result[key] = merge_patch(result.get(key), value)
    return result


def apply_item(rows, item):
    validate_row(item)
    current = rows.get(item["id"])
    if current is None or item["rev"] > current["rev"]:
        rows[item["id"]] = item
    elif item["rev"] == current["rev"]:
        require(json_equal(current, item))


def apply_change(rows, change):
    validate_row(change)
    base = change.get("base")
    patch = change.get("patch")
    require(type(base) is int and base >= 0 and change["rev"] == base + 1)
    require(isinstance(patch, dict) and "id" not in patch and "rev" not in patch)

    current = rows.get(change["id"])
    require(current is not None)
    if change["rev"] < current["rev"]:
        return
    if change["rev"] == current["rev"]:
        require(json_equal(current, merge_patch(current, patch)))
        return
    require(current["rev"] == base and current.get("deleted") is not True)
    updated = merge_patch(current, patch)
    updated["rev"] = change["rev"]
    rows[change["id"]] = updated


def fetch_page(pages, calls, token):
    require(isinstance(pages.get(token, []), list))
    for _ in range(3):
        try:
            page = fetch(pages, calls, token)
        except (KeyError, IndexError):
            raise Blocked from None
        require(isinstance(page, dict) and type(page.get("code")) is int)
        if page["code"] == 200:
            return page
        require(page["code"] in (429, 503))
    raise Blocked


def sync(state, pages, calls):
    require(isinstance(state, dict) and isinstance(pages, dict))
    require(isinstance(state.get("rows"), dict))
    # All writes replace rows, and merge_patch copies each touched object.
    rows = state["rows"].copy()
    for key, row in rows.items():
        validate_row(row)
        require(key == row["id"])

    token = state.get("cursor")
    seen = set()
    while True:
        require(isinstance(token, str) and token not in seen)
        seen.add(token)
        page = fetch_page(pages, calls, token)
        require(("next" in page) != ("checkpoint" in page))
        items = page.get("items")
        changes = page.get("changes", [])
        require(isinstance(items, list) and isinstance(changes, list))
        for item in items:
            apply_item(rows, item)
        for change in changes:
            apply_change(rows, change)
        if "checkpoint" in page:
            require(isinstance(page["checkpoint"], str))
            return dict(state, rows=rows, cursor=page["checkpoint"])
        token = page["next"]


def main():
    data = json.load(sys.stdin)
    state = data.get("state")
    calls = []
    try:
        state = sync(state, data.get("pages"), calls)
        status = "ok"
    except Blocked:
        status = "blocked"
    print(json.dumps(dict(state=state, calls=calls, status=status)))


if __name__ == "__main__":
    main()
