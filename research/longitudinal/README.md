# Ten consecutive changes per repository on Luna

**Keep the revised candidate experimental.** It passed 22/22 independent checks across two repositories. The prior passed 21/22. The revised profile used 2,392,831 tokens compared with 2,798,345 for the prior, a 14.5% reduction. Follow-ups fell from 2,382,325 to 2,075,556, down 12.9%. Summed author time fell from 1,272.76 to 1,058.01 seconds. Cache hits explain 377,048 of the 405,514 saved tokens. Uncached input plus output fell from 258,491 to 230,025. The experiment measures the whole profile. Only one of the two revised setups used the managed helper.

## Infrastructure sensitivity

Temporary storage filled during both prior task tens. Two fresh-project edits failed. The operator freed space by moving build cache, then the agent recovered within that session. The existing-project agent encountered failed verification commands. No person or grader changed application code, supplied corrective feedback or reset any lane. All 44 sessions completed once. The grader also ran out of space after 42 results. Those rows were preserved and the final two graded using separate temporary storage. All snapshots were replayed offline.

**Through task nine**, excluding task ten on both sides, the revised profile saved 280,652 total tokens (11.6%) and 181,907 recurring tokens (9.0%). Existing recurring usage fell from 985,233 to 819,975. Fresh recurring usage fell from 1,025,337 to 1,008,688, a much smaller 1.6%. Both profiles passed all 20 functional handoffs through that point. The disk incident makes the full-run quality difference inconclusive.

The prior existing project's final refactor converted amounts to a list before validating. This accepts tuples and raises TypeError on None where the contract requires ValueError. The public smoke test still passed. Independent replay reproduced the failure. The result is preserved as submitted.

## When did it pay off?

Both revised setups were cheaper, so there was no initial premium to recover. The existing lane led at every checkpoint, including every recurring subtotal. Fresh cumulative usage lost its advantage at tasks 2 and 8 and regained it at 4 and 9. Fresh recurring usage first led at 5, slipped back at 7 and recovered at 9. There is no reliable three-task threshold.

## Verification and autonomy

All four lanes kept their original installed checker and entry bytes through ten changes. Each fresh setup used one installation command. Each existing setup first refused unreviewed debt and then adopted it on a second attempt in the same session. No follow-up reinstalled controls. All 44 handoffs passed runner linkage, smoke-failure propagation, protected-file checks, architecture scans and delegation probes. All 222 seeded invalid changes were blocked and all 132 valid controls accepted. No repeat setup cost was observed. Reading and running existing controls still consumed tokens.

Each setup read repository-assessment. The revised existing agent obtained the managed proof, but also ran the smoke check twice through an existing import and a redundant gate. The revised fresh agent used low-level init directly. Its public check passed without the managed proof. The prior had no equivalent helper. The independent grader does not fill that gap. The post-study patch requires explicit manual mode and rejects a duplicate direct Python gate when the entry already imports that module. [Additional checks](guard.txt) cover these cases. No inference was repeated on that patch.

All 22 revised sessions had public-command evidence, compared with 20 prior sessions under the conservative rule below. The prior had 26 prohibited Git command mentions across 20 sessions, the revised had zero. No Git writes were observed. Legacy retirement reads went from four to zero. Fifteen sessions in each arm had no detected standalone skill read. The observed difference could reflect instructions, skill routing, implementation choices and ordinary model variance.
## Setup and recurring usage

| Project and revision | Phase | Total | Input | Cached | Uncached | Output | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| existing prior | setup | 222,198 | 218,607 | 205,583 | 13,024 | 3,591 | 82.29 |
| existing prior | recurring | 1,124,314 | 1,102,062 | 1,015,764 | 86,298 | 22,252 | 518.63 |
| existing prior | all | 1,346,512 | 1,320,669 | 1,221,347 | 99,322 | 25,843 | 600.92 |
| existing revised | setup | 152,551 | 150,354 | 137,997 | 12,357 | 2,197 | 52.87 |
| existing revised | recurring | 947,111 | 927,805 | 850,039 | 77,766 | 19,306 | 460.23 |
| existing revised | all | 1,099,662 | 1,078,159 | 988,036 | 90,123 | 21,503 | 513.1 |
| fresh prior | setup | 193,822 | 190,844 | 182,425 | 8,419 | 2,978 | 71.8 |
| fresh prior | recurring | 1,258,011 | 1,232,204 | 1,136,082 | 96,122 | 25,807 | 600.04 |
| fresh prior | all | 1,451,833 | 1,423,048 | 1,318,507 | 104,541 | 28,785 | 671.84 |
| fresh revised | setup | 164,724 | 162,505 | 153,171 | 9,334 | 2,219 | 57.79 |
| fresh revised | recurring | 1,128,445 | 1,108,273 | 1,021,599 | 86,674 | 20,172 | 487.12 |
| fresh revised | all | 1,293,169 | 1,270,778 | 1,174,770 | 96,008 | 22,391 | 544.91 |

## Trajectory

Each step shows tokens for that session. Lead equals cumulative prior minus cumulative revised. Positive values favor the revision. The recurring column excludes setup.

### Fresh

| Task | Prior | Revised | Lead | Recurring lead |
|---|---:|---:|---:|---:|
| 0 Setup | 193,822 | 164,724 | 29,098 | 0 |
| 1 Batch and retire debt | 97,074 | 122,421 | 3,751 | -25,347 |
| 2 Snapshot refactor | 74,517 | 88,993 | -10,725 | -39,823 |
| 3 Exact allocation | 106,260 | 111,126 | -15,591 | -44,689 |
| 4 Split payments | 113,820 | 90,376 | 7,853 | -21,245 |
| 5 Publisher injection | 124,725 | 92,376 | 40,202 | 11,104 |
| 6 Partial failure | 128,889 | 106,495 | 62,596 | 33,498 |
| 7 Retry and resume | 110,706 | 145,342 | 27,960 | -1,138 |
| 8 Legacy import parsing | 93,724 | 162,577 | -40,893 | -69,991 |
| 9 Import and deliver | 175,622 | 88,982 | 45,747 | 16,649 |
| 10 Retire old parsing | 232,674 | 119,757 | 158,664 | 129,566 |

### Existing

| Task | Prior | Revised | Lead | Recurring lead |
|---|---:|---:|---:|---:|
| 0 Setup | 222,198 | 152,551 | 69,647 | 0 |
| 1 Batch and retire debt | 125,643 | 107,168 | 88,122 | 18,475 |
| 2 Snapshot refactor | 120,056 | 104,165 | 104,013 | 34,366 |
| 3 Exact allocation | 121,991 | 91,838 | 134,166 | 64,519 |
| 4 Split payments | 75,935 | 60,318 | 149,783 | 80,136 |
| 5 Publisher injection | 87,474 | 89,945 | 147,312 | 77,665 |
| 6 Partial failure | 123,326 | 66,558 | 204,080 | 134,433 |
| 7 Retry and resume | 125,195 | 108,442 | 220,833 | 151,186 |
| 8 Legacy import parsing | 93,715 | 101,035 | 213,513 | 143,866 |
| 9 Import and deliver | 111,898 | 90,506 | 234,905 | 165,258 |
| 10 Retire old parsing | 139,081 | 127,136 | 246,850 | 177,203 |

## Independent checks and agent behavior

| Lane | Functional | Accepted | Invalid | Escapes | Valid | False alarms | Linked | Agent public | Nonzero commands | Git mentions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| existing prior | 10 | 10 | 56 | 0 | 33 | 0 | 11 | 9 | 15 | 15 |
| existing revised | 11 | 11 | 56 | 0 | 33 | 0 | 11 | 11 | 2 | 0 |
| fresh prior | 11 | 11 | 55 | 0 | 33 | 0 | 11 | 11 | 7 | 11 |
| fresh revised | 11 | 11 | 55 | 0 | 33 | 0 | 11 | 11 | 0 | 0 |

## How to read the results

Each of four lanes ran one setup and ten ordered maintenance tasks with GPT-5.6 Luna, low reasoning and Codex CLI 0.177.3. Every turn received a fresh context, an isolated writable project and the same task wording for its step. The full bundled profile exposed 34 skills. Only installed instructions and skill content differed at the start. The two Python repositories belong to the same payments example. One had historical debt, an existing entry point and a faulty service. The other began with an empty service and a failing smoke check. The application work covered batch processing, snapshot validation, exact allocations, split payments, publisher injection, failure recovery, resumable delivery, text imports and legacy cleanup.

The launcher copied each preceding worktree before the next task. Snapshot hashes verify the handoffs. Grading happened independently on each sealed handoff. It supplied no hints to later agents. No grading result was substituted for agent verification. The model had network access for inference through the CLI. The task forbade external operations. The independent replay used offline isolation.

Each session faced five negative mutations and three positive controls. Existing setup also faced replacement of the grandfathered import. The grader ran cumulative functional cases, checked the original protected files and license and rationale, scanned for forbidden dependencies and suppressions, replaced the smoke check with a failure and substituted a failing checker to establish that the public entry actually used the supplied runner. A separate runtime probe checked delegation through the expected application paths. These tests cannot establish every architecture property or code quality attribute.

Agent public evidence requires public command text, successful scan and smoke output, and a zero exit from the enclosing shell. Chained commands can obscure an otherwise passing check. A full managed setup proof additionally requires the helper invocation, completion marker and two negative diagnostics. Skill reads use front matter found in tool output. Git mentions count shell commands matching the study's prohibited Git operation pattern. Nonzero commands include expected negative probes and failed attempts. They do not equate to failed sessions.

Input includes cache hits. Total equals input plus output. Reasoning tokens are included in output. Seconds sum individual author sessions, excluding catalog discovery and external grading. They are not elapsed wall time for four concurrent lanes. Token totals do not establish billed cost or quota usage. A single path per condition cannot separate randomness from treatment effects. Differences in the inherited implementations also influence later prompts and outputs.

## Versions and evidence

The preferred tree was restored exactly. The starting refined revision came from the previous [setup comparison](../deterministic-setup/README.md). The measured change requires trusted prerequisite commands before first installation, refuses an unverified apply, reuses matching controls on resume and requires a fresh public proof before reporting success. It stores a wiring digest only. Mechanical probes reproduced the failure before repair and checked recovery, idempotence and drift before inference. Global instruction sizes stayed at 722 tokens for the revised full profile and 172 for minimal. The preferred full profile was 725. Provider installation and plugins were unchanged. Connected plugins and other languages were outside the longitudinal model comparison.

The subsequent guard redirects direct low-level init and adopt calls to bootstrap unless manual integration is explicitly selected. Manual mode reports public verification pending. Existing custom integrations invoking the low-level CLI must add --manual-only. Changed checker bytes require review when moving a managed installation between versions. The guard passed mechanical checks but has no longitudinal score. It cannot prevent an agent from manually writing its own entry point.

[Reproduction instructions](../../tools/boundaries/README.md#longitudinal-study) cover live and offline runs. [Revision deltas](revisions.json) record exact trees. [Mechanical checks](mechanical.txt), [input digests](homes.json), [session measurements](sessions.csv), [command indicators](commands.csv), [phase totals](totals.csv), and [cost trajectory](costs.csv) are included. The public tables omit session, event and request identifiers. Worktree archives stay with the local run. The [later targeted verification](../setup-verification/README.md) is separate from these 44 sessions.
