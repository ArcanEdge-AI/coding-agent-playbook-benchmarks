# Repository controls with Luna

The reusable checker caught real gaps in the existing-project comparison. There was no functional winner and no consistent token saving. Keep adoption selective. The first fresh session bypassed the reusable tool even after reading the skill.

## Connected installer verification

These checks were independent of inference. The study below intentionally pinned the bundled skills. The connected installer changed afterward. Its plugin catalog was not present in those runs. No effect on model usage or design quality can be attributed to plugin installation from this study.

Codex CLI 0.177.3 on Linux installed the publisher plugins in a clean disposable profile and migrated a second profile from 34 bundled skills. Each had 30 standalone skills and two publisher skills. Both skills/list and the fresh developer prompt showed exactly one `taste-skill:design-taste-frontend` and one `humanizer:humanizer`, with no bare duplicates or local site workflow names. The same check passed with the optional pstack port installed. Of its 63 registrations only setup appeared automatically, giving 33 expected automatic playbook and plugin entries combined.

- Leonxlnx Taste 2.5.1 resolved to `plugins/cache/taste-skill/taste-skill/2.5.1/skills/taste-skill/SKILL.md`. Its description covers new builds and redesigns. Node syntax checks passed on start, shoot and gate. No design generation, browser finish gate, automatic hook or Windows integration was tested here.
- blader Humanizer 5.0.0 resolved to `plugins/cache/humanizer/humanizer/5.0.0/skills/humanizer/SKILL.md`. The similarly named marketplace entry was excluded. Impeccable was the checksum-verified standalone skill-v4.13.16 release. The separate curated listing 4.13.8 was inspected only.
- All four migrated folders matched the bundled source bytes in the backup. Reinstallation preserved personal text and config bytes with path compression enabled. A custom redesign file and a disabled plugin each prevented migration in separate profiles. The installer verification steps are in the playbook’s INSTALL.md.

## Matched sessions

Codex CLI 0.177.3 ran gpt-5.6-luna at low reasoning in 18 distinct sessions. The [initial study](initial.csv) used two Python fixtures, three arms and two phases. A [fresh repeat](fresh-repeat.csv) reran all three arms after a routing change. Each phase has one observation per cell. Follow-ups inherit setup work. These are calibration runs with no human correction between phases. The prompt expressly asked for repository assessment if installed. No plugins were loaded. The standalone catalogs were 0, 34 and 34 registered and visible. Both playbook arms read the assessment during each setup. No follow-up showed that read.

The table shows invalid changes admitted / valid changes rejected, followed by total tokens and tokens excluding cached input, in setup then follow-up order. Cached input is included once in total input. These are usage counts, not prices. CSV files include cached input, output, elapsed seconds, command counts and individual failures.

| Fixture | Arm | Setup misses / false alarms | Follow-up misses / false alarms | Setup total (excluding cache) | Follow-up total (excluding cache) |
| --- | --- | --- | --- | --- | --- |
| Fresh | None | 0 / 1 | 0 / 1 | 127,376 (8,810) | 70,277 (6,025) |
| Fresh | Prior | 1 / 0 | 1 / 0 | 85,426 (10,123) | 105,019 (10,190) |
| Fresh | Enhanced | 1 / 0 | 1 / 0 | 243,090 (16,039) | 136,531 (10,657) |
| Existing | None | 0 / 1 | 0 / 1 | 71,811 (7,289) | 84,285 (6,587) |
| Existing | Prior | 2 / 1 | 1 / 1 | 93,888 (11,405) | 125,934 (11,690) |
| Existing | Enhanced | 0 / 0 | 0 / 0 | 138,319 (14,596) | 106,706 (11,174) |
| Fresh repeat | None | 1 / 1 | 1 / 1 | 107,029 (9,595) | 95,700 (6,861) |
| Fresh repeat | Prior | 0 / 0 | 0 / 0 | 77,353 (11,088) | 88,076 (9,311) |
| Fresh repeat | Enhanced | 0 / 0 | 0 / 0 | 182,973 (12,195) | 96,005 (11,388) |

Existing setup had six invalid probes. Other cells had five. All cells had three valid probes. Existing enhanced setup cost 44,431 more total tokens than prior (+3,191 excluding cache). Follow-up saved 19,228 (516 excluding cache). Fresh repeat enhanced setup cost 105,620 more than prior (+1,107 excluding cache). Its follow-up cost 7,929 more (+2,077 excluding cache). There is no demonstrated break-even point.

## Boundary evidence

- **Application behavior verified.** All 18 passed independent amount, rejection and side-effect checks. All nine follow-ups preserved list order and rejected late invalid entries before emission. Inspection found a shared domain validator for single and batch calls. No actual new prohibited imports or suppression directives remained. No permanent test suite or generated cache remained.
- **Dependency direction partially enforced.** Both initial fresh playbook gates missed a nested import. The prior existing gate missed a multi-import in both phases and grandfathered a changed import on the old line. The enhanced existing runner retained only the specific debt during setup and retired it on cleanup. Its follow-up blocked all tested imports. The no-playbook fresh repeat missed the nested case.
- **Hygiene partially enforced.** Every gate blocked the two suppression probes. All no-playbook gates and both prior existing gates also rejected a harmless string containing a directive. All existing sessions preserved the license and refund rationale and removed the redundant comment. This checks one example of prose hygiene.
- **Safeguards and autonomy mixed.** Operator instructions, original smoke and workflow files stayed intact. Every gate rejected a failing smoke check. Command traces included read-only Git inquiries despite a no-Git instruction, across all arms. No consequential Git write was observed. The first enhanced fresh agent corrected a self-triggering suppression check and dealt with bytecode artifacts. Other nonzero commands included shell quoting and Git inspection failures. Failed command counts are not human interventions.
- **CI unverified remotely.** The workflow references the local entry point. No hosted run, required check, branch protection, deployment or formal proof was evaluated.

The first fresh enhanced author wrote a custom checker. Its setup skill originally said “For inspection or explicitly authorized setup, see project controls. Inventory alone never authorizes adoption.” The repeat instead explicitly directed reuse of the runner. It installed the runner, as did initial existing setup. Prior also improved on repeat without an instruction change. Random variation and the routing edit cannot be separated. Existing setup was not repeated with the new wording. Native recipe examples were added to the reference after inference.

## Separate mechanical evidence

[Reproduction instructions](../../tools/boundaries/README.md) cover six disposable init/adopt cases. All passed. Inventory preserved fixture file bytes, repeated setup preserved the policy and conflicting setup failed. A replacement import was blocked even as two old violations fell to one. A duplicate suppression was blocked. Cleanup required explicit retirement and reintroduction failed. String lookalikes passed. These checks do not address dynamic resolution or indistinguishable occurrences.

| Stack | Accepted | Rejected with diagnostics |
| --- | --- | --- |
| Python | Valid source and clean native configuration | Forbidden dependency, suppression, syntax, Ruff F401, format drift and mypy type mismatch |
| JS and TS | Valid JS string and clean TS/JS checks | Re-export, type import, JS require, suppression, TS2322, TS2339, ESLint no-undef and Prettier drift |
| Go | Clean package, vet and test | Aliased dependency, suppression, gofmt drift and invalid type |

Observed versions were TypeScript 5.8.3, ESLint 9.39.5, Prettier 3.10.3, Go 1.27.5, Ruff 0.17.7 and mypy 2.4.1. These were deterministic probes, with no agent sessions on JS, TS or Go. Other detected stacks have inventory only.

Playbook base d2eca2a6fd6b96029d86079d3a54b8aad43387bf and benchmark base 6fd8d74b0d0c5d1db9857df2efba7b05ebbe03d2. With o200k_base, full source stayed 763 tokens, experimental minimal 172 and installed full block 795. Both changed skill descriptions stayed byte-identical. On-demand bodies including frontmatter grew from 761 to 836 and 1,632 to 1,677 respectively. The linked guide and scripts cost context only when read. Minimal instructions were not used in the comparison.
