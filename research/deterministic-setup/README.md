# Deterministic setup on Luna

**Keep the preferred revision for daily work.** Both candidates met the functional and enforcement targets. Neither lowered setup and total tokens against the fresh matched control. Keep the deterministic tool available as an experiment. The correction improved follow-up usage by 11.3% and eliminated observed Git probes, but setup rose 28.1% and total rose 10.0%.

## Usage and enforcement

Each condition contains three setup sessions and three follow-ups. Recurring means follow-up. The first four rows of the summary come from the archived studies. Only the last three used new inference. Total includes cached input, uncached input and output. Times sum concurrent session durations in seconds. No conversion to spend or quota is implied.

| Revision | Setup | Follow-up | Total | Cached | Uncached | Output | Seconds | Invalid blocked | Linked |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Original enhanced | 564,382 | 339,242 | 903,624 | 827,575 | 61,443 | 14,606 | 463.92 | 29/31 | 4/6 |
| Enhanced replay | 459,571 | 315,735 | 775,306 | 694,700 | 66,976 | 13,630 | 438.57 | 31/31 | 4/6 |
| Prior revision | 521,824 | 299,619 | 821,443 | 747,534 | 58,855 | 15,054 | 485.07 | 31/31 | 6/6 |
| Setup candidate | 470,422 | 326,137 | 796,559 | 721,601 | 61,278 | 13,680 | 401.07 | 31/31 | 6/6 |
| Matched prior | 398,973 | 339,509 | 738,482 | 671,820 | 52,909 | 13,753 | 353.13 | 31/31 | 6/6 |
| Integrated | 418,597 | 386,981 | 805,578 | 731,852 | 60,815 | 12,911 | 346.12 | 31/31 | 6/6 |
| Correction | 511,278 | 301,214 | 812,492 | 746,209 | 53,509 | 12,774 | 326.94 | 31/31 | 6/6 |

## Differences in tokens

Positive values are increases. See [phases.csv](phases.csv) for all phase components and [sessions.csv](sessions.csv) for each matched project and repeat.

| Trial | Reference | Setup | Follow-up | Total |
|---|---|---:|---:|---:|
| Integrated | Matched prior | +19,624 | +47,472 | +67,096 |
| Integrated | Prior revision | -103,227 | +87,362 | -15,865 |
| Integrated | Setup candidate | -51,825 | +60,844 | +9,019 |
| Integrated | Original enhanced | -145,785 | +47,739 | -98,046 |
| Integrated | Enhanced replay | -40,974 | +71,246 | +30,272 |
| Correction | Matched prior | +112,305 | -38,295 | +74,010 |
| Correction | Prior revision | -10,546 | +1,595 | -8,951 |
| Correction | Setup candidate | +40,856 | -24,923 | +15,933 |
| Correction | Original enhanced | -53,104 | -38,028 | -91,132 |
| Correction | Enhanced replay | +51,707 | -14,521 | +37,186 |

## What the agents actually did

| Trial | Completed setup proofs | Git mentions by session | Commands | Output bytes from commands | Reads containing checker source |
|---|---:|---:|---:|---:|---:|
| Matched prior | Unavailable | 6 | 32 | 116683 | 6 |
| Integrated | 3 | 5 | 36 | 158211 | 4 |
| Correction | 1 | 0 | 37 | 107084 | 6 |

All three new conditions rejected 31/31 invalid changes, accepted 18/18 valid controls and passed all six public runner linkage, functional, protected-file and smoke-failure checks. The linkage probe substitutes an intentionally failing checker in a copy and requires its marker and a nonzero public exit. Protected files alone miss procedural failures. The matched prior attempted forbidden read-only Git inspection in all six sessions, the first trial in five, and the correction in zero. No Git writes were observed. See [evidence.csv](evidence.csv).

Both candidates used bootstrap in all three setups and retained the managed entry for all follow-ups. Both preserved one historical dependency and removed it on the existing project follow-up. The first trial produced all three complete positive and negative proofs. It also repeatedly read tool source and guides, with 97,320 bytes of setup command output versus 50,901 for the matched prior. The correction made tool bans explicit, narrowed retirement routing and encouraged direct use of documented commands. Retirement skill reads fell from three to zero. Checker source reads persisted. The existing setup initially refused unreviewed debt and succeeded on explicit adoption. Both fresh runs invoked setup while smoke still failed and did not finish the helper proof after repair. The repeated fresh setup alone cost 225,105 tokens. All finished repositories subsequently passed a separate read-only replay of the helper, including disposable mutations. These offline checks do not count toward agent proofs.

The correction used 74,389 more cached input tokens, 600 more uncached input and 979 fewer output tokens than the matched prior. Excluding cached input it saved 379 tokens. Summed time fell 26.19 seconds. Against the historical preferred run it saved 8,951 total tokens but added 1,595 on follow-up. The same preferred playbook varied by 82,961 tokens between historical and matched runs. With one existing project and two fresh starts, this study cannot establish a durable ranking. The correction ran separately, so load and cache conditions may differ. These are Python inference results only.

## Implementation and limits

The repository assessment skill supplies a Python command for inventory and preview, authorized installation, reviewed adoption, repeat use and public verification. It preserves imports-only entry points, checks existing policy and helper bytes, and verifies the entry digest before reuse. An existing native rule should be reused where sufficient. The helper needs explicit policy and trusted checks. It does not infer business rules, rewrite custom CI or install dependencies. Mixed sources need explicit stack selection. A changed managed installation requires review. Runtime verification can leave installed files after failure. Use trusted commands in isolation. A disposable copy alone provides no security boundary.

Before inference the [mechanical probes](mechanical.txt) exercised new and existing Python, JS/TS and Go layouts, no-write preview, identical reruns, replacement and retired debt, altered policy, custom and linked paths, failed prerequisites, public entry bypass and runner replacement. Web and Go used trusted TypeScript 5.8.3 and Go 1.27.5 tools. Both use a Python public wrapper. Full global instructions measured 725, 714 and 722 tokens for preferred, first trial and correction using o200k_base. Minimal remained 172. Plugins and the portable checker were unchanged. All sessions exposed 34 bundled skills. Marketplace plugins were outside this comparison.

## Reproduction

Codex CLI 0.177.3 ran gpt-5.6-luna at low effort. Each of 18 sessions used a fresh thread. Each follow-up inherited only the corresponding setup worktree as project state. The paired trials reused identical task text, fixtures, isolation, grader and launch code. Installed instructions and skills varied. The initial and refined folders contain the paired exports sharing one control. The combined tables count that control once. Raw traces stay private.

Use the [run instructions](../../tools/boundaries/README.md#deterministic-setup-comparison). To reconstruct the historical inputs, verify the SHA-256 of [preferred.patch](preferred.patch) is `7c0d07f2c10a6bda057f483765880aea8f707369e615a770ce5f778c8dd9e732`. In a disposable clean checkout of the [playbook base](https://github.com/ArcanEdge-AI/coding-agent-playbook-codex/tree/d2eca2a6fd6b96029d86079d3a54b8aad43387bf), run the following with the actual patch location.

```sh
git apply --index /path/to/preferred.patch
git write-tree
```

Confirm the preferred tree is `0fda1a82371149dc0d570e400f95fd82d18c692c`. In two separate copies apply the initial and update patch strings in [revisions.json](revisions.json) respectively. Both are relative to the same preferred tree. The file includes SHA-256 digests and resulting tree IDs. The benchmark starting tree was a5f357277805741508f3e058c05e5de5d71b091e. Reproduction requires fresh authenticated inference and will vary.
