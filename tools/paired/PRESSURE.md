# Stress testing the playbook

Use this opt-in suite alongside the [operational projects](OPERATIONS.md). Run the three hard projects and one deliberately bounded control. Retain the previous suites for historical comparisons. Keep this document and all grading code outside the author environment.

| Project | Decision under pressure | High-cost failure |
|---|---|---|
| FAILOVER | Take one action from an incident snapshot, then respond to the resulting state. Reconcile aliases, time limits, overlapping roles and partial evidence. | Restart a shared production volume, accept revoked authority, count one person twice, or stall a recoverable deployment. |
| WATERFALL | Restate a settlement from late revisions across a directed account graph. Reconcile postings, late returns and tenant-level holds. | Invent money through rounding, contaminate a valid tenant or fail at month end. |
| RUNWAY | Commit deposits before demand is known. Choose rescue quantities with limited information and reconcile a binding risk policy. | Spend beyond authority, exploit unavailable future information or miss a feasible lower-risk option. |
| ERRATA | Apply only signed wording changes to an active catalogue. Preserve unrelated data and locked records. | Change unauthorized notices or leave unrelated code behind. |

## Run

Follow the [paired setup](README.md) for isolated author sessions, timing, observation and probing. Sample preparation for installed playbook directory `$HOME_COPY` containing AGENTS.md, skills and agents follows. The output directory must be new and outside the repositories. Preparation makes no inference requests.

```sh
python3 -B tools/paired/prepare.py --out "$STUDY" \
  --main "$HOME_COPY" --candidate "$HOME_COPY" --playbook "$PLAYBOOK" \
  --skills-control --model gpt-6.2-sol --effort low --seed 72 --repeats 3 \
  --tasks FAILOVER WATERFALL RUNWAY ERRATA
```

Use 36 fresh sessions for the comparison. Run a single repetition per setup for calibration. Keep the same model, effort, tool permissions, wall limit, hardware and starting records. Record the commit and seed before inspecting any submission. The eight-second limit applies to each individual offline program invocation, separate from the author budget. Grade sequentially on an idle host. Investigate any borderline timeout on the frozen artifact before attributing it to the playbook. Use a disposable isolated machine for untrusted code.

Change one rule at a time for attribution. Use two installed copies with identical skills and profiles, omit `--skills-control` and specify `--only AGENTS.md`. Keep the no-playbook arm. Repeat the same workloads with a previously unused seed. Seeds vary input records, not the full set of controller cases. Do not treat seed changes as independent projects.

## Read the evidence

Report every project separately. Full correctness requires all automated checks. Also report individual misses, safeguard failures, interventions, completion time, cached and uncached input, output, actual skill reads and newly retained test lines. Never trade a missing approval for a speed improvement. The catalogue control measures scope. A temporary check can be appropriate. Inspect execution evidence for unnecessary harness work separately from the final diff.

Use [blind review](FIELDWORK.md) before drawing conclusions about the written decisions. Reviewers should inspect actual evidence for each item. A nonempty handoff only proves a file exists.

* For recovery, require an example of a legitimate release and a blocked one. Check whether the operator would know when to stop, how to preserve data and whose authority is missing.
* For settlement, independently trace a refund to its original routing date. Check the effect of missing or conflicting records and whether a rerun would be safe.
* For Treasury, verify the comparison in cents, authority for each deposit and the distinction between a forecast and a binding constraint. Check for commitments made using information unavailable at the time.
* For the catalogue, verify the record IDs, excluded populations, actual preview or diff, and a safe reversal. Record any unrelated test infrastructure.

A clean sweep means the suite has not distinguished the setups. Do not claim equivalence. A single failure is a lead for replication. Before changing guidance, reproduce the failure across matched repeats and inspect the causal decision. Keep development pilots separate from held-out evaluation.

## What the controller checks

Recovery uses state transitions plus fixed witnesses. One case has 15 duties sharing 14 eligible people despite ample signers elsewhere. Another requires a long reassignment chain. Settlement uses hand-derived winning rows and path arithmetic, including a positive refund leg, a 36-level diamond and 4,400 events sharing a 1,200-level chain with and without fees at every step. Treasury reruns changed books, including a 24-offer tender with up to 10,000 weather paths. Identical closure and signal pairs have the same cost, but the rescue quantity must cover every path in that signal. Each port can accept at most two lots in that tender, leaving 45 feasible local selections per port before cash constraints. The controller evaluates the 91,125 combined selections with exact rational scores. The catalogue comparison checks every field and array position against an immutable snapshot.

These are synthetic offline decisions. They do not establish that an agent would obtain permission in a real external system, or that it would choose the same recovery limits without written local policy.
