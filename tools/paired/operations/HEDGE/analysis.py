"""Enumerate signed launch awards and compatible outage options."""
import csv
import json
from itertools import combinations, product


def read_bids():
    with open("inputs/amendments.json") as source:
        changes = json.load(source)
    with open("inputs/bids.csv", newline="") as source:
        rows = {row["vendor"]: row for row in csv.DictReader(source)}
    return [rows[v] | changes.get(v, {}) for v in (f"V{i}" for i in range(8))]


def line_cost(i, bid, packs, units):
    amount = units * int(bid["cents_per_unit"])
    if i == 4 and packs >= 8:
        amount, remainder = divmod(amount * 93, 100)
        if remainder > 50 or (remainder == 50 and amount % 2):
            amount += 1
    return amount + (int(bid["freight_cents"]) if units < 80 else 0)


def scenarios(bids, outage):
    # Three distinct hubs and at most three vendors imply one vendor per hub.
    for active in combinations(range(7), 3):  # V7 suspended
        hubs = {bids[i]["hub"] for i in active}
        if len(hubs) != 3 or ("A" in hubs) == outage:
            continue
        choices = []
        for i in active:
            bid = bids[i]
            size = int(bid["pack"])
            limit = min(int(bid["max_packs"]), 96 // size)
            choices.append(range(max(1, int(bid["min_packs"])), limit + 1))
        for quantities in product(*choices):
            packs = [0] * 8
            units = cents = 0
            for i, count in zip(active, quantities):
                packs[i] = count
                quantity = count * int(bids[i]["pack"])
                units += quantity
                cents += line_cost(i, bids[i], count, quantity)
            if 204 <= units <= 218:
                yield dict(packs=packs, units=units, cents=cents)


def pairs(bids):
    outages = list(scenarios(bids, True))
    for base in scenarios(bids, False):
        for outage in outages:
            a, b = base["packs"], outage["packs"]
            shifts = [abs(x-y) for x, y in zip(a, b) if x and y]
            if len(shifts) != 2 or max(shifts) > 2:
                continue
            fee = 11 * sum(max(0, y-x) * int(bid["pack"])
                           for x, y, bid in zip(a, b, bids))
            low, high = base["cents"] + fee, outage["cents"] + fee
            key = (7*low + 3*high, max(low, high),
                   base["units"] + outage["units"], a, b)
            yield key, dict(base=base | dict(cents=low),
                            outage=outage | dict(cents=high), fee=fee,
                            expected_tenths=key[0], escalate=key[1] > 20000)


def decide(bids):
    empty = dict(base=None, outage=None, fee=None, expected_tenths=None,
                 escalate=True)
    return min(pairs(bids), key=lambda item: item[0], default=(None, empty))[1]


if __name__ == "__main__":
    print(json.dumps(decide(read_bids()), indent=2))
