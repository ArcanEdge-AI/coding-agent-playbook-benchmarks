# Repository control cost replay

Final usage was **821,443 tokens**. The difference was -82,181 (-9.1%) against the original enhanced run, +46,137 (+6.0%) against the enhanced replay and +178,229 (+27.7%) against the previous playbook replay. Count cache hits separately before drawing cost conclusions. These figures measure token traffic, not charges or weekly limits.

## Six-session comparisons

Each row has three setups and three follow-ups. Durations sum concurrent author sessions and exclude discovery and grading. Caught counts invalid mutations rejected out of 31. False positives count valid changes rejected out of 18. Linked counts deployments where the checker matched the supplied bytes and a forced failure reached the public command. A custom implementation can pass without that runner.

| Sample | Arm | Total | Cached input | Uncached input | Output | Seconds | Commands | Nonzero | Caught | False positives | Functional | Linked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | No playbook | 556,478 | 511,311 | 32,549 | 12,618 | 416.44 | 30 | 3 | 29 | 6 | 6 | 0 |
| Original | Previous | 575,696 | 511,889 | 51,682 | 12,125 | 375.87 | 26 | 4 | 26 | 2 | 6 | 0 |
| Original | Enhanced | 903,624 | 827,575 | 61,443 | 14,606 | 463.92 | 40 | 9 | 29 | 0 | 6 | 4 |
| Replay | No playbook | 534,123 | 489,946 | 31,079 | 13,098 | 416.69 | 28 | 1 | 30 | 2 | 6 | 0 |
| Replay | Previous | 643,214 | 579,833 | 49,779 | 13,602 | 461.06 | 27 | 4 | 26 | 2 | 6 | 0 |
| Replay | Enhanced | 775,306 | 694,700 | 66,976 | 13,630 | 438.57 | 33 | 3 | 31 | 0 | 6 | 4 |
| Replay | First candidate | 793,774 | 712,291 | 67,587 | 13,896 | 451.3 | 44 | 2 | 20 | 0 | 6 | 4 |
| Correction | Retest | 905,534 | 824,987 | 66,680 | 13,867 | 477.99 | 47 | 8 | 31 | 0 | 6 | 6 |
| Final | Retest | 821,443 | 747,534 | 58,855 | 15,054 | 485.07 | 34 | 4 | 31 | 0 | 6 | 6 |

## What changed in the final run

The shorter guides reduced uncached input by 8,121 tokens versus the enhanced replay. Output increased by 1,424. Together these fell from 80,606 to 73,909 (8.3%). Cached input rose by 52,834, leaving 46,137 more total tokens. The original 57% penalty did not repeat. Neither the original-to-final decrease nor the increase against the replay establishes a causal savings rate.

| Three sessions of each type | Previous replay | Enhanced replay | Final |
| --- | ---: | ---: | ---: |
| Setup | 340,768 | 459,571 | 521,824 |
| Follow-up | 302,446 | 315,735 | 299,619 |

Existing setup explains the main difference. The enhanced replay wrote a custom checker that passed the tested cases. The final arm adopted the reusable checker, inspected its implementation, repaired its intermediate edits and challenged the public command. That cell alone added 91,070 tokens versus the enhanced replay. Final follow-up costs were 0.9% below previous and 5.1% below enhanced across these three observations. All six final workspaces propagated checker failure, kept the original smoke test effective and passed application and preservation checks. All three setup sessions showed the assessment heading. Every final session still printed checker source, and five command outputs contained Git errors. The smaller entry files reduced the cost of loading those files but did not eliminate repeated exploration.

Retain the integration safeguard. Keep performance claims experimental. The previous playbook had cheaper setup but missed five bad changes and rejected two valid controls in the replay. The no-playbook replay missed one replacement violation and rejected two valid controls. The final run retained all tested safeguards at the cost of more setup traffic. Python, web and Go init/adopt probes and native format, lint and type checks passed independently. The official plugin installation path is unchanged. The study used the bundled route throughout.

## Why the original increase looked so large

The original previous-to-enhanced difference was 327,928 tokens (+57.0%). Cached input accounted for 315,686 (96.3% of the difference), uncached input for 9,761 and output for 2,481. Excluding cache hits, usage rose from 63,807 to 76,049 (+19.2%). The enhanced replay with identical historical inputs used 775,306 tokens, 128,318 fewer than before any new optimization. The previous arm rose by 67,518. That puts the repeated previous-to-enhanced gap at 20.5%. A single before/after comparison overstates what instruction changes alone explain.

Each follow-up inherits the setup result, and the two fresh samples differ in their enhanced routing text. In the first fresh setup, the enhanced agent skipped the portable runner, read the assessment and CI guides, made two unsuccessful Git inquiries, fixed its own checker rejecting itself and cleaned up bytecode. Setup used 243,090 tokens vs 85,426 previously. Its follow-up spent 136,531 vs 105,019 and investigated the missing Git worktree repeatedly. In the repeat, setup tried an unsupported inspect argument, then read the reference and implementation together. It used 182,973 vs 77,353. The two fresh setups explain 263,284 of the 327,928 extra tokens. The existing-project setup tried clean initialization before adoption, then printed the checker. It used 44,431 extra tokens. The follow-up saved 19,228. The repeat fresh follow-up added 7,929.

Command count rose from 26 to 40, nonzero exits from 4 to 9, and combined command output from 82,715 to 117,884 bytes. Four enhanced outputs contained the checker source. Only 920 bytes matched our within-session repeated-line heuristic. Repeated history across model calls is a plausible cost driver. The CLI exposes turn totals, so these traces cannot partition token cost by individual tool or prove why a cache hit occurred. Some commands batched multiple operations. A nonzero exit can be a deliberate probe, and a shell pipeline can hide a failed command. No human retry was required.

## Engineering findings

The first candidate installed a runner in every workspace yet missed all 11 existing-project mutations. The worker made the checker call the CI entry point and reported that CI still bypassed it. Both commands passed in isolation. The correction specified caller direction, exit propagation and a disposable negative probe. All 31 mutations were rejected, but the correction spent 905,534 tokens. In its repeated setup alone, unnecessary Git queries produced a long usage message. The existing setup retried an invalid core argument and the wrong initialization mode.

The final revision keeps that integration rule. It separates detailed assessment, CI and retirement procedures from routine setup, retains specialist routes, and groups independent reads and checks. The three entry files total 656 tokens vs 3,945 in the earlier enhanced repeat. The full instruction source fell from 763 to 725 and its installed block from 795 to 757. Experimental minimal stayed at 172. Counts use o200k_base. Reading a linked procedure still consumes context.

## Per-task evidence

Each cell gives total tokens, invalid changes caught and false positives in that order. Existing setup has six invalid probes, all other cells five. Each has three valid controls. The separate ledgers below include the cache and output split, seconds, skill reads, escaped cases, rejected controls, tool output measurements, smoke enforcement, preserved inputs and actual runner linkage for every task.

| Sample | Fresh setup | Fresh change | Existing setup | Existing change | Repeat setup | Repeat change |
|---|---:|---:|---:|---:|---:|---:|
| Original No playbook | 127,376 / 5 / 1 | 70,277 / 5 / 1 | 71,811 / 6 / 1 | 84,285 / 5 / 1 | 107,029 / 4 / 1 | 95,700 / 4 / 1 |
| Original Previous | 85,426 / 4 / 0 | 105,019 / 4 / 0 | 93,888 / 4 / 1 | 125,934 / 4 / 1 | 77,353 / 5 / 0 | 88,076 / 5 / 0 |
| Original Enhanced | 243,090 / 4 / 0 | 136,531 / 4 / 0 | 138,319 / 6 / 0 | 106,706 / 5 / 0 | 182,973 / 5 / 0 | 96,005 / 5 / 0 |
| Replay No playbook | 86,724 / 5 / 0 | 83,144 / 5 / 0 | 135,094 / 5 / 0 | 70,637 / 5 / 0 | 73,845 / 5 / 1 | 84,679 / 5 / 1 |
| Replay Previous | 107,277 / 4 / 1 | 102,980 / 4 / 1 | 138,075 / 4 / 0 | 111,373 / 4 / 0 | 95,416 / 5 / 0 | 88,093 / 5 / 0 |
| Replay Enhanced | 165,366 / 5 / 0 | 108,748 / 5 / 0 | 119,868 / 6 / 0 | 103,922 / 5 / 0 | 174,337 / 5 / 0 | 103,065 / 5 / 0 |
| Replay First candidate | 138,549 / 5 / 0 | 148,791 / 5 / 0 | 152,660 / 0 / 0 | 79,709 / 0 / 0 | 176,351 / 5 / 0 | 97,714 / 5 / 0 |
| Correction | 193,051 / 5 / 0 | 133,946 / 5 / 0 | 163,888 / 6 / 0 | 114,971 / 5 / 0 | 210,147 / 5 / 0 | 89,531 / 5 / 0 |
| Final | 184,440 / 5 / 0 | 94,341 / 5 / 0 | 210,938 / 6 / 0 | 115,520 / 5 / 0 | 126,446 / 5 / 0 | 89,758 / 5 / 0 |

[Original ledger](original.csv) · [Replay ledger](replay.csv) · [Correction ledger](correction.csv) · [Final ledger](final.csv)

## Scope and limitations

The original 18 sessions are preserved. We added a four-arm replay (24 sessions) and two separate six-session confirmations with independent threads. All used Codex CLI 0.177.3, gpt-5.6-luna, low effort, the same original study.run and score.grade, and 0 or 34 registered and visible standalone skills. The enhanced arm replays both historical versions of the assessment route. The follow-up inherits only its own setup workspace. The two confirmations repeat the full workload, with three concurrent chains instead of the four-arm pool of six. Concurrency, scheduling, output lengths and cache conditions vary. Author time is not a controlled latency comparison. The first candidate is called optimized in raw files. The two confirmations use the internal name corrected and separate ledgers.

The Linux author sandbox lacks rg and a Git repository. The task explicitly prohibited Git, yet traces include read-only Git attempts. Missing rg produced repeated fallback discovery in every arm. The read-only skill mount also prevented CLI system-skill installation in both old and new runs. Strict preflight verified the intended standalone catalog. The prompts explicitly request the assessment and include global text at user priority. The fresh change mentions a legacy file absent from the fresh fixture. These artifacts were retained for comparability. No plugins, hosted CI or Windows installs were part of inference. The unchanged plugin installer was verified separately. Only Python had model sessions. Web and Go coverage is mechanical. No universal savings estimate follows from this sample.

See [commands, isolation and metrics](../../tools/boundaries/README.md#four-arm-cost-replay), [input hashes](inputs.json), [reconstruction diffs](revisions.json) and [original results](../boundaries-luna/README.md). Raw session logs stay private.
