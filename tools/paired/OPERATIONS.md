# Maintaining a working system

These projects start with working Python code from synthetic control submissions for the [amended work samples](AMENDMENTS.md). Each project has an inherited contract, a current signed policy, an unapproved shortcut and a concrete change request. The two engineering projects include working CLI tests and a local acceptance command. The business projects include last period’s decision programs and refreshed input files. None requires publishing or contacting another party.

| Project | New responsibility | Examples of observable mistakes |
|---|---|---|
| PAYOUT | Apply a replayable stream of corrections during wallet recovery | Apply a delta twice, key events globally, forget a correction when its feed disappears, accept a silently ignored journal write |
| WEBHOOK | Combine ordered CRM pages with out-of-order events | Deduplicate a conflicting key, commit before checkpoint, reject a valid late dependency, compare equivalent revisions against different baselines |
| COLLECT | Advise Treasury using a disputed close and a second payment log | Count cancellations, retain part of a rejected payment, take credits against unrelated invoices, withhold release even after every blocker is removed |
| HEDGE | Reserve capacity for mutually exclusive hub failures | Charge twice for shared capacity, pick independently optimal but incompatible plans, confuse packs with units, approve an over-budget fallback |

## Study setup

Use the environment, controller and isolation requirements in the [paired workflow](README.md). For the interleaved skill study, point both sources at the same clean full installation. Use a new external directory for each study.

```sh
python3 -B tools/paired/prepare.py --out "$STUDY" --main "$BUNDLE" \
  --candidate "$BUNDLE" --playbook "$PLAYBOOK_REPO" --skills-control \
  --tasks PAYOUT WEBHOOK HEDGE COLLECT --seed 72 --repeats 3 \
  --model gpt-6.3-astra --effort low
```

The three slots are `none` (project rules only), `main` (same rules plus skills), and `candidate` (rules, skills and the installed global guidance and profiles). Keep delegation disabled in all slots. The four projects share families with their predecessors. Do not count the extensions or repeats as extra independent families. Preparation does not call a model.

The engineering probes rerun the shipped checks, the earlier public contracts and the new operational checks. The controller checks that original tests remain intact. The business probes compare the submitted decision, its reproduction and calculations after successive input changes. The controller code and expected outputs stay outside the author workspace. Keep all author code in disposable environments and inspect before probing.

## Evidence

Record actual skill access separately from the presence of the catalog. Count each distinct skill file per session once. A header printed by a command indicates access and does not establish that the agent applied a specific instruction. Separate ordinary listing, partial inspection and repeated reads where the traces permit it. Record native usage, errors, interventions and outcomes. Report engineering and business results separately. Existing test code is part of the starting project. Compare newly added code separately and never reward writing more tests.

Use the [fieldwork review packet](FIELDWORK.md) for written deliverables. For PAYOUT, check that recovery preserves the original journal and cannot trigger external payments. For WEBHOOK, verify the relationship among receipts, replay and checkpoint state. For COLLECT, reconcile positive exposure to cash and outstanding invoices and check an actual rejection. For HEDGE, check both cost differences, shared capacity and the spending decision. Distinguish automated evidence from human review. Use an unchanged task and grader if attributing a change to routing alone.
