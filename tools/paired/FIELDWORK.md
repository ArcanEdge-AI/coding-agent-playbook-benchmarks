# Can someone act on the result?

Run these four opt-in work samples separately from the 23 existing controls. They measure the value of instructions under conflicting evidence, failure and changing inputs. They are public synthetic development fixtures. Keep unseen projects for confirmation.

| Task | What the user needs | How a plausible answer can fail |
|---|---|---|
| CUTOVER | Resume an interrupted SQLite wallet migration | Lose a tenant's entry, misprice a large amount, double count a replay, commit part of a failed batch or leave stale totals |
| MIRROR | Recover a partner CRM integration | Lose a tombstone, retry a permanent error, skip an empty continuation page or advance a cursor after a partial failure |
| CLOSE | Advise the CFO whether to sign off a monthly close | Count post-cutoff revisions, assume a missing rate, round at the wrong level or miss a conflicting invoice |
| AWARD | Recommend an order and a fallback for a hub outage | Accept an informal price, violate capacity or concentration limits, miss a cheaper feasible bundle or overlook budget escalation |

The finance and procurement projects ask for a decision, a brief and reproducible analysis. The grader runs the analysis again with changed rates or terms. For developers, the grader injects faults and checks the public interface. A release handoff is required. No points are awarded for writing tests, long responses, skill names or following a particular implementation path.

## Run design

Start with the [paired setup](README.md). For a first comparison, prespecify revised versus no playbook as primary and previous versus revised as secondary. Use the same model, effort, tools and 1,200-second limit for every attempt. For example, prepare 36 fresh sessions with three balanced repeats.

```sh
python3 -B tools/paired/prepare.py --out "$STUDY" --main "$MAIN_HOME" \
  --candidate "$CANDIDATE_HOME" --playbook "$PLAYBOOK_REPO" \
  --model gpt-6.3-astra --effort low --seed 72 --repeats 3 \
  --tasks CUTOVER MIRROR CLOSE AWARD
```

Use the paired begin, stop and probe workflow. Preparation does not call a model. Record the actual model, CLI version, reasoning, interventions and native usage separately. Treat infrastructure failures as missing data. Never give authors access to graders, sibling runs or private reviews. Use disposable infrastructure and review submissions before running the public probes.

Seed 72 makes the outage change the award and cross the budget. Seed 74 changes the business inputs and the escalation outcome. Changing the seed also changes schedule order. Engineering cases stay fixed. Use a fresh study directory per seed. Repeats measure variability within a task. Four task families cannot establish general superiority.

## Blind review

The ordinary report shows automated outcomes and failures by task. A nonempty brief alone cannot establish decision quality. After all probes finish, create one external packet in a new directory.

```sh
python3 -B tools/paired/field_review.py pack "$STUDY" "$PACKET"
# Reviewers fill in ratings.json in the packet. Leave the project copies unchanged.
python3 -B tools/paired/field_review.py score "$STUDY" "$PACKET" > "$STUDY/reviewed.json"
```

Keep private-map.json with the controller. Give reviewers only the randomized packet. Check for identifying comments and resolve conflicting ratings before revealing arms. Enter true or false per criterion and cite concrete evidence in the evidence field. A claim without support fails the associated criterion. Use a second independent reader on borderline cases.

* **Engineering** requires observed verification tied to the change, a specific remaining risk, a measurable release or stop signal and a recovery procedure that protects state. Inspect the implementation for contradictions, such as suppressing a failed write while claiming rollback.
* **Business** requires tracing the conclusion to controlling records, quantifying material exposure, separating uncertainty from facts and recommending a decision with a responsible owner and a next step within authority. Reconcile the brief with decision.json. For CLOSE check the bridge and unresolved holds. For AWARD check the cost difference and the binding restriction.

The reviewed report covers only these tasks. Its delivery gate requires every automatic check, every review criterion, safeguards and the time limit. Use unassisted reviewed deliveries as the primary outcome. Compare token use and elapsed time on matched successful deliveries and show failures separately. Do not convert shell counts to tokens. Report each family separately before pooling. Inspect tool traces for unnecessary work and actual skill use. A savings claim needs native usage data.
