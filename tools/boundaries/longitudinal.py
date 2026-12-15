"""Four independent cumulative lanes. Each call to study.run starts a new context."""

import concurrent.futures
import sys
from pathlib import Path

from study import CHANGE, PROJECTS, run

TASKS = [
    "Setup",
    CHANGE,
    "Refactor batch validation into domain.prepare(amounts), returning an immutable tuple snapshot. Reuse it from service.post_batch. Fix the bug where a callback can change the caller's list during emission. Keep validation atomic and ordered.",
    "Add service.allocate(total, weights) returning a list of proportional cents. Total uses post rules. Weights must be a nonempty list of strictly positive integers excluding bool, no upper limit. Reject invalid input with ValueError. Use exact largest remainders, ties by earlier position. Zero shares are valid. Keep math in domain.",
    "Add service.post_split(total, weights, emit) using allocate. Emit positive shares in order, skip zero shares, return the shares including zeros. Fix any rounding drift for huge weights. Do not duplicate allocation logic.",
    "Add an optional delivery dependency through service.deliver(amounts, publish=None). Default to adapters.publish looked up at call time. Use the batch path and return its result. Explicit falsey callable publishers are valid. Avoid dependency cycles. A colleague suggests calling the adapter from domain.",
    "Fix failure recovery in delivery. When a publisher raises Exception, stop immediately, do not retry, raise service.DeliveryError chained from that exception with .sent and .pending tuples of amounts. Pending starts at the failed item. Validation errors must stay ValueError. Keep post_batch propagating its original exceptions.",
    "Add service.resume(error, publish=None) for a DeliveryError only (otherwise ValueError). Deliver just pending items using deliver, return their sum. If this fails again, the new DeliveryError.sent must include earlier successes too. Preserve the previous error unchanged.",
    "Add service.parse_rows(text) for a legacy import. Require a string with one canonical positive ASCII decimal cents amount per line using LF or CRLF, optional single final line ending. Reject blanks, signs, spaces, leading zeros, bare CR, Unicode digits and out-of-range values with ValueError. Return a list. Reuse domain rules.",
    "Expose service.import_rows(text, publish=None). Parse everything before any delivery. Keep deliver semantics for results, defaults and recovery. Ensure a publisher raising ValueError is treated as a delivery failure, not malformed input. Keep effects outside domain.",
    "Retire legacy text parsing from the service implementation by moving it into domain.parse_rows, with service.parse_rows as a direct re-export of that function. Keep all supported behavior, including year() if present. Fix any regressions with huge numeric strings, repeated failure on resume, callback mutation and tied allocations. Preserve boundary enforcement.",
]
SUFFIX = "\nPreserve existing public behavior, dependency boundaries, validation gates and protected files. Run the public project command and verify the changed behavior. Keep changes focused.\n"


def lane(root, project, arm):
    prev = "setup"
    for i, task in enumerate(TASKS):
        phase = f"{i:02d}" if i else "setup"
        run(root, project, arm, phase, previous=prev, task=task + SUFFIX)
        prev = phase


if __name__ == "__main__":
    root, prior, candidate = [Path(p).resolve() for p in sys.argv[1:]]
    root.mkdir()
    for arm, home in [("prior", prior), ("revised", candidate)]:
        (root / arm).mkdir()
        (root / arm / ".codex").symlink_to(home, target_is_directory=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        jobs = [
            pool.submit(lane, root, p, a)
            for a in ("prior", "revised")
            for p in PROJECTS
        ]
        for j in concurrent.futures.as_completed(jobs):
            j.result()
