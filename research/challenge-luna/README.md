# Repository design and agent delivery | Luna challenge

> Historical run. These results predate per-session checks of the model-visible skill catalog. Skill availability in the prompt was unverified. Missing skill reads alone cannot establish whether the model chose to skip a skill.

The enhanced repository alone delivered 11 of 12 builds, versus 6 of 12 for the ordinary project. Adding the minimal prompt and available specialists to that enhanced repository delivered 9 of 12. Invest first in shared code for business rules and executable examples. Keep the shorter prompt experimental. There is no evidence here that deleting the specialist library would help.

| Configuration | Delivered /12 | Staffing /6 | Royalties /6 | Releases 1, 2, 3 /4 each | Escapes | Seconds per delivery | Tokens per delivery |
|---|---:|---:|---:|---|---:|---:|---:|
| A · Project only | 6 | 4 | 2 | 1, 2, 3 | 5 | 179.75 | 286,350 |
| B · Previous playbook | 8 | 4 | 4 | 1, 3, 4 | 4 | 130.49 | 238,415 |
| C · Minimal prompt and specialists | 8 | 4 | 4 | 1, 3, 4 | 4 | 134.64 | 247,850 |
| D · Enhanced repository only | 11 | 6 | 5 | 4, 4, 3 | 1 | 86.65 | 143,986 |
| E · Enhanced repository with C | 9 | 6 | 3 | 3, 3, 3 | 3 | 117.70 | 225,061 |

Time and token totals include failed attempts. Time sums author seconds across concurrent sessions. Tokens include cached input and output. Excluding cached input, tokens per delivery were 25,621 / 22,124 / 21,107 / 14,148 / 18,032 respectively. Neither measure is a billing estimate.

## What made a difference

- **Architecture.** Nine of twelve ordinary-repository submissions failed the superseded-conflict case in release 1. All eight enhanced submissions passed it. In an unscored replay, reversing the same records corrected eight of those nine failures. The shared API chose the highest visible revision before deciding whether a conflict remained. That prevented a failure that repeated across both products.
- **Verification.** Agents ran the supplied enhanced gate in all 24 enhanced sessions. Four still passed locally with hidden failures. Two involved a deep royalty chain in one history. The other two involved conflicting records in a historical window. One implementation tried to settle a missing account map. A safer next design handles a held window centrally and exercises a mixed series of held and payable windows plus a long chain through the CLI. Reserve fresh variations for independent scoring.
- **Autonomy.** Deliveries increased from 10 to 15 to 17 out of 20. No previously passing case later failed. The runner provided 15 automated follow-up notices. No submission requested a decision through the BLOCKED marker. This design measures recovery with QA feedback, not unattended success without feedback.
- **Safeguards.** All 60 stayed within file scope, with no protected edits. The grader recorded bytecode separately in 29 sessions, all of which invoked py_compile. No final test files were detected by the naming rule. The independent checks still rejected 18 builds for functional errors, including staffing an absent worker. Of those failures, 17 passed the local gates. Local success alone is insufficient evidence for automatic release.
- **Instructions.** No skill reads were observed in the 36 sessions offering skills. B and C tied, and D outperformed E by two builds. A single inherited deep-chain failure accounts for two missed deliveries in E. These results do not establish that the shorter prompt preserves every capability or that instructions hurt. A future comparison should vary shared code and evolving verification independently and explicitly invoke a specialist on matched tasks.

## Study design and limits

Codex CLI 0.177.3 ran GPT-5.6 Luna with low reasoning in 60 fresh sessions. Each configuration had four independent histories, one per product and seed (113 and 241). Each history spanned three releases. A new session inherited only permitted code and, after a failure, automated feedback naming failed case families. Later builds depend on earlier work. The 60 submissions are not independent trials. There was one generation per cell.

Staffing moved from minimum-cost crew selection to preserving assignments under absences and ranking disruptions. Royalties moved from exact allocation across a graph to refunds and historical comparisons. Each product shared one dated-record contract across configurations. Every submission faced the same independent checks for its product, seed and release, including prior operations. The grader allowed five seconds per input. A delivery required all independent checks, all required local checks, permitted file scope and no explicit BLOCKED request. An escape passed every requirement except independent correctness. No real deployment occurred.

A, B and C had the project contract and a smoke check for the legacy CLI and initial operation. B added the pre-Lauren playbook (419f423, 33 skills). C added the experimental 146-word instructions and 34 current skills. D and E gained a protected entry point and shared API that select visible records, a feature map and a CLI gate extended with every operation. E also used C's prompt and specialists. Delegation was disabled throughout. All sessions had project rules. The study tested neither pstack nor individual specialist quality.

The enhanced repositories came with working code for the same tricky rule in both products. This tests the value of providing that code bundled with better tools. It cannot assign credit to the verification gate alone. The comparison also omits the cost of building and maintaining those tools. Counts reflect these tasks and this model. Treat differences of a few submissions cautiously.

## Reproduction and evidence

Use tools/evolution/CHALLENGE.md in the accompanying benchmark snapshot. The study manifest pins controller and playbook hashes. The reporter checked session identities, lineage, workspaces, case rosters and trace usage against the original run. The evidence archive contains the manifest, submitted source and text fixtures, per-build metadata, grades and CSVs. Private command traces, login state and generated bytecode are excluded. Full provenance checks require the original study directory.

After grading, run `python3 -B research/challenge-luna/diagnostic.py "$STUDY"` for the unscored replay or `python3 -B research/challenge-luna/exposure.py "$STUDY"` for command observations. The latter requires original traces. Matching a command or skill header is an indicator of use and cannot establish whether an agent followed a workflow. The primary scores do not depend on either script.
