# One bounded Python setup comparison

**Decision.** Keep the prior revised playbook. Each condition includes three setups and three follow-ups. Only the candidate used new inference here. The other measurements are preserved from the earlier runs.

## Candidate token differences

| Compared with | Total | Setup | Follow-up |
| --- | ---: | ---: | ---: |
| Original enhanced | -107,065 | -93,960 | -13,105 |
| Enhanced replay | +21,253 | +10,851 | +10,402 |
| Prior revision | -24,884 | -51,402 | +26,518 |

A negative value means fewer tokens. All six candidate sessions passed functional, protection, public linkage and smoke enforcement checks. All 31 invalid cases were rejected and all 18 valid controls accepted. The candidate saved 24,884 total tokens versus the prior revision but remained 21,253 above the enhanced replay. Follow-ups rose 26,518 (+8.9%). The prior revision therefore remains preferred for daily work. This is a conservative choice based on the request to preserve follow-up efficiency. Setup is the only intentional change. Follow-up sessions inherit different implementations, and session variability prevents attributing the increase to the helper alone.

The candidate saved 25,933 cached input tokens against the prior revision, used 2,423 more uncached input and 1,374 fewer output tokens. Excluding cache hits, usage rose 1,049 tokens. The net savings are entirely in cached traffic. Do not infer lower billed spend or quota consumption. Full and minimal instruction sources stayed at 725 and 172 tokens. The six author prompts matched the prior revision byte for byte. The plugin installer and portable checker were unchanged. Both fresh follow-ups attempted read-only Git discovery despite the task restriction. No Git writes were observed. The protection score covers specified artifacts, not full procedural compliance.

Against the prior revision, fresh setup went from 184,440 to 168,277 and existing setup from 210,938 to 126,075. The fresh repeat rose from 126,446 to 176,070. The paired setup total improved by 51,402. It remained 10,851 above the enhanced replay. The new sessions followed the prior revision’s schedule. The original and replay used other concurrency schedules.

## Cost and enforcement

| Condition | Phase | Total | Cached input | Uncached input | Output | Seconds | Bad blocked | Valid rejected | Linked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original enhanced | all | 903,624 | 827,575 | 61,443 | 14,606 | 463.92 | 29/31 | 0 | 4 |
| Original enhanced | setup | 564,382 | 521,552 | 33,781 | 9,049 | 266.47 | 15/16 | 0 | 2 |
| Original enhanced | recurring | 339,242 | 306,023 | 27,662 | 5,557 | 197.45 | 14/15 | 0 | 2 |
| Enhanced replay | all | 775,306 | 694,700 | 66,976 | 13,630 | 438.57 | 31/31 | 0 | 4 |
| Enhanced replay | setup | 459,571 | 414,159 | 37,032 | 8,380 | 246.47 | 16/16 | 0 | 2 |
| Enhanced replay | recurring | 315,735 | 280,541 | 29,944 | 5,250 | 192.10 | 15/15 | 0 | 2 |
| Prior revision | all | 821,443 | 747,534 | 58,855 | 15,054 | 485.07 | 31/31 | 0 | 6 |
| Prior revision | setup | 521,824 | 478,893 | 33,552 | 9,379 | 309.72 | 16/16 | 0 | 3 |
| Prior revision | recurring | 299,619 | 268,641 | 25,303 | 5,675 | 175.35 | 15/15 | 0 | 3 |
| Setup candidate | all | 796,559 | 721,601 | 61,278 | 13,680 | 401.07 | 31/31 | 0 | 6 |
| Setup candidate | setup | 470,422 | 427,137 | 35,491 | 7,794 | 221.83 | 16/16 | 0 | 3 |
| Setup candidate | recurring | 326,137 | 294,464 | 25,787 | 5,886 | 179.24 | 15/15 | 0 | 3 |

Positive controls number three per session. The six-session functional and preservation counts appear in phases.csv. Seconds sum author durations, excluding preflight and grading. Totals include cached inputs once. Public linkage means an exact runner match and a visible forced failure propagated through the project entry point. A custom checker can pass the behavioral probes without reproducing that runner.

## Per-session results

| Setup or follow-up | Original enhanced | Enhanced replay | Prior revision | Setup candidate | Blocked | False positives | Linked |
|---|---:|---:|---:|---:|---:|---:|---:|
| initial fresh setup | 243,090 | 165,366 | 184,440 | 168,277 | 5/5 | 0 | 1 |
| initial fresh recurring | 136,531 | 108,748 | 94,341 | 108,868 | 5/5 | 0 | 1 |
| initial existing setup | 138,319 | 119,868 | 210,938 | 126,075 | 6/6 | 0 | 1 |
| initial existing recurring | 106,706 | 103,922 | 115,520 | 109,341 | 5/5 | 0 | 1 |
| repeat fresh setup | 182,973 | 174,337 | 126,446 | 176,070 | 5/5 | 0 | 1 |
| repeat fresh recurring | 96,005 | 103,065 | 89,758 | 107,928 | 5/5 | 0 | 1 |

The last three columns describe the candidate. sessions.csv gives every session’s full usage split, duration, command counts, named misses and safeguards. setup-evidence.csv records the new helper’s successful rejection evidence separately from the unchanged grader.

## Rationale and verification

In the previous revision all three setups printed checker source. The first fresh setup tried to read a public file before creating it. Existing setup printed a guide and implementation in one 16,580-byte response, then ran separate disposable probes. The candidate offers a single setup operation after the agent wires the public command. It installs or reuses the portable checker, displays policy, runs the actual command and exercises a valid lookalike, each forbidden dependency and a suppression in a temporary source-only copy. It requires the expected diagnostic and a failing public exit. Application behavior is still verified separately. The follow-up fixture, validation policy, installed checker, global instructions and plugin installer are unchanged.

For small trusted Python projects only. Commands inherit permissions and environment. Copies are disposable, not sandboxes. Use repeatable offline validation with no external effects. A failed integration can leave the newly installed policy for inspection. Other stacks and non-source fixtures keep the prior manual workflow. Mechanical probes before inference accepted clean setup and adoption, preserved unchanged policy on repeat, and rejected a missing or swallowed checker, failed prerequisite and replacement violation.

## Trace review

The new operation returned successful proof in both fresh setups. On the first fresh task the agent tried the wrong CLI flag, then included the example dependency in the policy. It corrected the configuration and reran setup. Only the requested dependency remained. On existing setup the helper found a public command that ran smoke without the checker. It returned a failure. The agent fixed the caller and used direct checks without repeating the helper. Count this as a caught integration error, not a successful helper rerun. Linkage and mutation results come from the independent evaluator. The three setup sessions still included reads of tool source. The operation reduces manual steps when used as intended. This sample cannot isolate its effect from differences in how the model used it.

## Method

Codex CLI 0.177.3, gpt-5.6-luna, low reasoning, 34 standalone skills registered and visible. Same three chains, fresh sessions, setup handoffs, full bundled installation, unchanged confirm.py, study.run, score.grade and trace_cost.py. No plugin or model changes. Six new sessions only. Earlier replay arms used a different concurrency schedule. The prior revised run used the same confirmation schedule as this one. One sample per cell cannot separate variability from instruction effects. No billing inference or generalization to other stacks.

The portable helper was measured with the following commands in an isolated Linux worker. Use the matching playbook revision and disposable full bundled home. Do not replay against a personal home.

```sh
python3 -B tools/boundaries/setup_probe.py "$PLAYBOOK"
python3 -Bu tools/boundaries/confirm.py "$INITIAL" "$REPEAT" "$INSTALLED_HOME"
python3 -B tools/boundaries/trace_cost.py "$OUTPUT" "$INITIAL" "$REPEAT"
```

The candidate change is stored as a unified diff in candidate.json. The companion playbook remains at the prior revision. Apply this diff only in a disposable candidate checkout.
