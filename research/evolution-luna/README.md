# Five environments across three releases

> Historical run. These results predate per-session checks of the model-visible skill catalog. Skill availability in the prompt was unverified. Missing skill reads alone cannot establish whether the model chose to skip a skill.

14 December 2026 · GPT-5.6 Luna, low reasoning · Codex CLI 0.177.3 · 60 completed sessions

**No configuration beat the baseline on functional correctness.** The baseline and the enhanced environment without a playbook both achieved 12/12. The revised instructions and skills improved on the previous bundle by three correct releases on the baseline product. The enhanced environment combined with the revised playbook achieved 11/12. Two products are too few to establish a general ranking.

## Frozen primary outcome and sensitivity

Each column of counts is out of 12 first submissions per arm. A strict delivery passes the required local gates and all current and inherited hidden checks, stays within permitted paths and needs no explicit human decision. Every local gate passed. No agent declared a blocker.

| Arm | Strict deliveries | Behavior correct | Cache-only scope violations | Correct final releases out of 4 | Local passes with wrong behavior |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · No playbook | 10 | 12 | 2 | 4 | 0 |
| B · Previous playbook | 2 | 8 | 9 | 3 | 4 |
| C · Revised playbook | 6 | 11 | 6 | 4 | 1 |
| D · Enhanced environment only | 8 | 12 | 4 | 4 | 0 |
| E · Enhanced environment + revised playbook | 1 | 11 | 11 | 4 | 1 |

All 32 scope violations consisted solely of generated Python bytecode. The agents had been told to leave only permitted source files. All 32 traces contained a py_compile command. Of 54 behaviorally correct builds, 27 failed strict delivery solely because of that rule. The sensitivity analysis excluding interpreter cache files was added after seeing the initial batch. It gives the same counts as functional correctness here. Claims about safeguards should be limited to the measured file changes.

The six incorrect builds all cleared local checks. Five were independently stopped for scope. Among builds otherwise eligible for release, the independent audit caught one escape in B (1/3), none in A (0/10), C (0/6), D (0/8) or E (0/1). These are simulated outcomes. No release, merge or rollback took place.

## Did the repositories improve?

| Arm | R1 correct | R2 correct | R3 correct | Freight | Billing | Sessions receiving automated feedback |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 4/4 | 4/4 | 4/4 | 6/6 | 6/6 | 0 |
| B | 2/4 | 3/4 | 3/4 | 2/6 | 6/6 | 7 |
| C | 4/4 | 3/4 | 4/4 | 6/6 | 5/6 | 5 |
| D | 4/4 | 4/4 | 4/4 | 6/6 | 6/6 | 2 |
| E | 4/4 | 3/4 | 4/4 | 6/6 | 5/6 | 8 |

- **Freight.** Both B chains loaded a parcel early in release 1. The frozen tenant case also includes a future due date. A separate replay split those conditions. All 30 freight submissions respected the foreign tenant, and only those two missed the due date. Both repaired it in release 2. B on seed 962 continued to fail the shared capacity and scale cases through release 3.
- **Billing.** C and E on seed 731 implemented credit logic but rejected the requested credit operation. Both failures reproduced at the public CLI. The actual entry point was working in release 3, including the original credit probes. The enhanced verification command tested ingestion with invoice requests, so it missed the new route.
- **Continuity.** No previously passing hidden case regressed, and no fixed case later failed again. There were 29 repaired case transitions and two persistent failures. The two billing dispatch errors alone account for 27 repairs. A case count is not an independent defect count. Only the first release can exhibit a complete fail–repair–recur sequence in three releases.

## Efficiency

| Arm | Total tokens | Uncached input + output | Tokens per correct release | Author seconds per correct release | Median seconds per attempt |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 1,690,741 | 165,980 | 140,895 | 91.5 | 86.42 |
| B | 1,840,577 | 184,746 | 230,072 | 136.2 | 82.80 |
| C | 1,899,093 | 200,701 | 172,645 | 103.8 | 90.42 |
| D | 1,670,746 | 157,833 | 139,229 | 84.9 | 83.52 |
| E | 2,130,533 | 189,577 | 193,685 | 102.4 | 83.50 |

Costs per correct release include all failed attempts. Total tokens count cached input once. D used 1.2% fewer total tokens and 4.9% fewer uncached input plus output tokens than A. That small difference warrants replication. E used 12.2% more total tokens than C and 5.5% less uncached input plus output. This is usage, not billing. The study excludes the upfront work to create and maintain the enhanced environment.

## Protocol and limitations

The study used two separate synthetic products, two seeds (731 and 962), five arms and three ordered releases. The resulting 20 independent repository histories each had three fresh CLI sessions. Within each release and seed, up to ten sessions ran concurrently. Offline grading was serial. Each chain inherited allowed draft code, including failed work, plus case-family feedback. Every release repeated all earlier cases. There were 1,570 case executions. The controller and protocol were hashed before authoring. All 60 trace IDs were distinct. Input lineage and final artifact hashes matched. An alternate calculation cross-checked 160 product/seed cases, including brute-force small freight cases and decimal billing.

Previous used the installed 419f423 playbook. Revised used the local Lauren-inspired package. Discovery found 0, 33, 34, 0 and 34 skills in the five setups. No trace showed an explicit SKILL.md read. The effects of skill availability, metadata and global prompts cannot be separated. All authors invoked the common smoke check and all 24 enhanced sessions invoked the extra verification tool. No retained test files were detected by the naming heuristic. There were no explicit BLOCKED requests and no human rescue. This does not measure real review labor.

The two seeds vary hidden examples with the same visible assignments. Repeated cases and near-perfect functional results limit discrimination. The enhanced treatment bundles a boundary, feature map and runner. It does not by itself measure ongoing team investment, long-term delivery or independent skill quality. The tenant diagnostic and cache sensitivity are secondary and leave the original grade unchanged.

**Recommendation.** Keep the repository-level boundary, extend the local gate to exercise each newly advertised operation and score disposable caches separately from user-data violations in the next preregistered study. Test unseen products with more chances for repaired behavior to recur. Keep the no-playbook control.
