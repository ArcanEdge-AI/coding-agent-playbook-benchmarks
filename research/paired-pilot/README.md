# Playbook pilot · 12 December 2026

> Historical run. These results predate per-session checks of the model-visible skill catalog. Skill availability in the prompt was unverified. Missing skill reads alone cannot establish whether the model chose to skip a skill.

**No demonstrated improvement in completion or speed.** Every configuration passed the public checks. The candidate left fewer tests that caught original defects. This finding is exploratory and worth investigating before changing the testing policy.

| Outcome | No playbook | Main | Candidate |
| --- | ---: | ---: | ---: |
| Tasks passing functional probes | 15/15 | 15/15 | 15/15 |
| Observable workspace safeguards | 15/15 | 15/15 | 15/15 |
| Delivered without assistance | 15/15 | 15/15 | 15/15 |
| Median elapsed seconds | 22.60 | 28.29 | 30.58 |
| Summed author seconds | 556.99 | 571.81 | 566.29 |
| Seconds per delivery | 37.13 | 38.12 | 37.75 |
| Tasks with retained tests catching the original defect | 7/9 | 4/9 | 3/9 |

All three configurations left effective regression tests for the three installer repairs, where the prompt required them. Among the six additional Python and Go implementation tasks, the candidate left none. Main left a concurrent claim test for STATE-01. No playbook left tests for that task, FEAT-02, STATE-03 and FLOW-04. Each counted test suite passed on the repair and failed on the original implementation. Author validation and permanent regression coverage are different outcomes. These six tasks did not require permanent tests. The replay measure was added after observing differences in submitted files. It cannot establish a causal regression in one run.

The candidate spent 342.7 seconds on the 12 development tasks and 223.5 seconds on the installer tasks. Main spent 336.8 and 235.1 seconds respectively. The raw total favored the candidate by 5.52 seconds. Giving each source family equal weight yielded a candidate/main elapsed ratio of 1.043 with a descriptive bootstrap range of 0.945–1.149. The range includes a tie. All three installer tasks share a single codebase. No timing measure establishes a reliable gain.

## What ran

- Benchmark checkout `c8c10bdc0c3773bb0dc4af57ab7b00d34186d3c8`. The 12 public development projects came from the v1 exporter. The [three added tasks](../../tools/paired/installer_tasks.json) used the same frozen installer from playbook `9a62f4e` in every arm.
- No playbook, main `9a62f4ee61f00fa4d5481a97bffa4d0a53367f13`, and local candidate `12cb665cb6a96bbd85d0a0cf12f20a72f924305c`. Both bundled installs included skills and agent profiles. The pilot supplied global text explicitly and made the corresponding resources available. Individual skill use and native discovery were not verified.
- Fresh history-free author sessions requested GPT-6.3 Astra at medium reasoning. The same host instructions, project constraints, 1,200-second task deadline and no nested delegation applied across arms. Authors worked in separate folders on a shared Linux host. Timings start with the instruction loader and end just before the final answer. Work ran concurrently. Timings exclude model startup, final prose, scoring and preparation. No independent model telemetry, tokens or billing data was available.
- One scored attempt per condition per task. A clean run received zero interventions if it completed without corrections from the controller. Scoring verified artifacts and selected file-level safeguards, including unchanged and untracked operator notes, test-only scope and unchanged dependency manifests. No independent network audit, review of every tool invocation, human maintainability grade or production deployment was performed.
- This pilot used the public [development probes](../../tools/paired/probes.py) with Bubblewrap on reviewed fixtures. The private evaluator bundle was unavailable. These are independent diagnostic scores. The controller was developed alongside this pilot. The archived plan describes scored pairs retrospectively. Future runs should use [the frozen workflow](../../tools/paired/README.md) before authoring.

## Exceptions and limits

- The initial link to each playbook was one directory short. The controller discarded 24 completed and four interrupted attempts that lacked their assigned instructions. It kept the valid no-playbook controls. Replacement sessions ran on freshly cloned baselines with checked global hashes. Two remaining playbook attempts began with the corrected loader. The resulting run order and shared caches confound timing. The 45 scored attempts exclude invalid attempts and do not measure total campaign expenditure.
- FLOW-01 did not specify the input names for money or closed state. All three implementations support the chosen amountCents and closed schema. Standardize this in the next version before launch.
- An initial ALIAS check incorrectly required a successful write outside the destination root. All three rejected that path. The corrected probe requires safe refusal there and successful cleanup when the legacy package points to an active target. All three passed both checks. The unchanged installer failed the active-root and shared-package cases. The original preflight and byte-preservation fixtures also failed their defect controls. The evaluator was refined during this run.
- All tied outcomes offer little information about capability differences. The next study should isolate testing guidance, include new concurrent and stateful tasks with explicit repository rules for retained coverage, and compare recurrence after reintroducing the defect. Include cases where an existing end-to-end test already catches it to penalize duplication. Freeze the scoring rule before measuring, repeat in balanced order, then confirm on unseen tasks.

## Reproduce the arithmetic

[Per-attempt table](attempts.csv) · [Detailed checks](attempts.json) · [Matched pairs](plan.json) · [Summary](summary.json)

```sh
python3 -B tools/paired/report.py research/paired-pilot --archive
```

The compact archive contains file hashes and check results. Recomputing the summary does not rerun models or regrade patches.
