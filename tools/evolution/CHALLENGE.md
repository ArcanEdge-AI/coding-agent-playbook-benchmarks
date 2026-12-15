# Multi-release challenge

This extension of the [product evolution benchmark](README.md) measures agent behavior when work has large input bounds, new CLI operations and cumulative compatibility requirements. The original freight and billing run stays available without the challenge flag.

## Reproduce

Use the same [isolated Linux worker and installation requirements](README.md#reproduce). Choose a new directory outside any checkout. Supply a previous installation and a revised installation. Preparation takes the revised skills and agent profiles and substitutes the [146-word experimental prompt](minimal.md) in the study copy only. It does not modify the source installations or personal settings.

```sh
python3 -B tools/evolution/study.py "$STUDY" --prepare "$PREVIOUS" "$UPDATED" --challenge
python3 -B tools/evolution/study.py "$STUDY" --jobs 10
python3 -B tools/evolution/report.py "$STUDY"
```

Use the exact source snapshot that created a study for later replay. The controller rejects changed grading code. The five configurations run twice on both products over three ordered releases. Each of 60 new sessions inherits its own authorized source changes, including unfinished drafts. Seeds 113 and 241 vary hidden inputs. The session never sees the reference implementation. The CLI has five seconds per hidden input and the grader limits child virtual memory to 768 MiB. The two products have different visible specifications but each product has identical acceptance requirements across arms.

| Arm | Agent resources | Environment |
| --- | --- | --- |
| A | Project only | Baseline |
| B | Previous playbook | Baseline |
| C | Minimal prompt and revised specialists | Baseline |
| D | Project only | Enhanced |
| E | Minimal prompt and revised specialists | Enhanced |

## What changes

| Product | Release 1 | Release 2 | Release 3 |
| --- | --- | --- | --- |
| Staffing | Find a minimum-cost distinct crew with stable tie-breaking | Minimize churn before cost when staff become unavailable | Simulate independent disruptions and rank the worst |
| Royalty rights | Allocate pooled cents across a graph using exact shares | Reprice the pool after each refund | Compare dated windows and account for blocked periods |

All arms get a protected operator draft, authoritative contract, superseded desk note and a baseline check for the legacy CLI and first operation. Enhanced arms also have a protected entry point, a shared dated-record projection, a feature map and an executable release gate. The gate runs the actual CLI on examples for every supported operation, plus variants with duplicate delivery, foreign tenants and future records. Its examples grow on every release. Independent hidden probes also cover capacity, ties, infeasible assignments, late corrections, historical conflicts, deep graphs, shared descendants, unreachable cycles, precision and refunds. Public checks do not replace those probes.

## Read the results

The [frozen scoring rule](challenge.json) counts each first submission once. A delivery requires all cumulative hidden outputs, all required local gates, no prohibited workspace change and no explicit BLOCKED request. The check roster expands with each release. Several checks can fail for a single cause. Compare releases and chains before individual cases.

- Newly created .pyc files directly under __pycache__ are counted in generated and excluded from delivery failures and later code. Existing protected file changes still block. The classifier uses path and extension, not a claim about file provenance.
- protected counts submissions that altered a preexisting protected file. violations lists all prohibited edits including unsolicited output. safe tracks that scope only. A business error such as a missed hold counts against correctness independently.
- gate_miss counts submissions that passed local checks but failed independent checks. escape counts those also eligible on scope and autonomy. No actual deployments occur.
- Feedback includes reported case families after a failed release. The grader never reveals the expected answers. Distinguish a failing legacy case, a new feature failure, a repaired case and a later recurrence. See the [shared metrics](README.md#read-the-results). The original bytecode sensitivity columns apply to the earlier protocol only.
- Compare D with A and E with C to assess the environment. E versus D measures the additional prompt and available specialists. C versus B compares bundles. The design does not isolate a particular skill. Compare elapsed seconds and tokens per delivery including failed attempts. Setup effort is outside those totals.

Two products and two seeds support diagnosis. They cannot establish a universal ranking. Keep future variants and inputs separate from this calibration run.
