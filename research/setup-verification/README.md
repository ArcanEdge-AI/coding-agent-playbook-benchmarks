# Targeted setup verification

These follow-ups are separate from the [44-session study](../longitudinal/README.md). They do not change its totals or establish a new longitudinal ranking.

## Guarded setup on Linux

Two fresh GPT-5.6 Luna sessions at low reasoning used the original setup prompts and fixtures, one per repository. Both saw all 34 bundled skills, used the managed helper and completed the public proof. Neither called legacy init or adopt directly. Each proof accepted the project and a valid mutation and rejected a forbidden dependency and a suppression.

| Repository | Helper attempts | Tokens | Cached input | Uncached input | Output | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| Fresh | 1 | 126,371 | 110,106 | 14,198 | 2,067 | 51.65 |
| Existing | 2 | 128,906 | 118,527 | 8,501 | 1,878 | 49.78 |

The existing agent first requested an extra gate for the smoke module already imported by the entry. The guard refused it. The agent removed that gate and adopted the one pre-existing violation without help.

Independent checks matched both entry receipts and forced failures through the deployed runners. All 11 invalid mutations were rejected and all six valid controls accepted. Both submissions ran smoke once per invocation on three instrumented calls each. Breaking smoke prevented completion. After restoration, two successive runs per repository repeated the proof without file drift. Separate mechanical probes covered prerequisite failure before installation, resume, drift, duplicate gates and legacy installation refusal. The agents did not perform those injected-failure tests.

## Native Windows installer verification

The subsequent Windows path fix changed only the optional pstack installer. A native operator verified Codex CLI 0.178.0-alpha.5 and Python 3.12.10 on two isolated profiles. The old installer raised `KeyError: marketplaceSource` for an external local source containing spaces. Codex omitted the field from the marketplace listing while writing an extended-length path to the local configuration.

The patched full bundled install with skill verification and pstack opt-in passed on that same profile and on a clean profile. Both automatic repeats with configuration preservation reported “Already current” with byte-identical configuration. All four runs verified 1,806 managed hashes, 34 standalone registrations, 63 pstack registrations and 35 expected automatic entries. Both profiles matched all 713 files in each of the managed source and plugin cache. The original external source and unrelated configuration were preserved. No live Windows settings changed.

Earlier connected testing used a manual path workaround. The bundled runs above established the fix in bundled mode only.

## Native Windows connected verification

On December 15, 2026, a Windows operator verified the same patched distribution on build 26300 with Codex CLI 0.178.0-alpha.5 and Python 3.12.10. The runs used disposable unauthenticated homes, skill roots, temporary storage and CLI caches with public downloads. The live configuration, instructions, managed manifest and pstack checksum manifest stayed unchanged.

One profile started clean. The other started with `--full --bundled-skills --verify-skills` (34/34 registered and visible) and an external pstack registration from the matching local marketplace in a directory containing a space. Codex wrote an extended-length path and omitted `marketplaceSource` from its listing. Migration preserved the native path and original external source without manual edits.

Both profiles ran `install/install.py --full --verify-skills --with-pstack`, then `install/install.py --full --verify-skills --keep-config` without repeating the opt-in. All four runs exited successfully. Both repeats reported pstack already current and left configuration byte-identical. Personal notes, an unrelated skill and the reasoning setting survived. The four retired provider folders matched their backups byte for byte across 1,645 files, with no duplicate active routes.

- Each run verified 160/160 managed hashes, 202 local references, five agent profiles, 30/30 standalone registrations and 63 pstack registrations. The installer confirmed 31/31 automatic entries covering the 30 standalone skills (including `worktree-lifecycle`) and `setup-pstack`. The other 62 pstack skills require explicit invocation.
- Both profiles matched all 713 files in each of the managed source and CLI cache for `pstack-codex@pstack-local` version `0.15.51+codex.2`.
- Two publisher routes were counted separately. Taste 2.5.1 exposed `taste-skill:design-taste-frontend` for new designs and redesigns. Humanizer 5.0.0 exposed `humanizer:humanizer`. Both were enabled, registered and visible once each. Independent `check_marketplace.py` checks passed on both repeats. Impeccable `skill-v4.13.16` downloaded successfully.
- Fresh `codex debug prompt-input` output independently confirmed the full instructions and automatic entries without invoking skills.

Two additional bundled profiles exercised migration refusal. One had an edited `design-taste-frontend` skill file and the other explicitly disabled Taste. Both stopped with the expected error. Skill files, profiles, instructions, manifest and available configuration remained byte-identical.

These checks cover installation and visibility. They do not establish model behavior, design quality, agent cost, future publisher availability, the status of separately managed Intuitive Software Design or a live profile upgrade.

## Distribution identity

The Windows operator reported archive SHA-256 `5c2b31587984bfe641fedba89fd1e008ba408d967f1a52d01759ccb698ed8d11` for the combined playbook #15 (`75e45a6`), installer #16 (`e64abd6`) and pstack #17 (`9e4cebc`) distribution.

The verified 2,563-file playbook tree has SHA-256 `31bdf3de3d21218baecf86b30ac1f40ce2ff9b2d18938b771ea45944acd79866`. Hash UTF-8 lines consisting of each sorted relative POSIX path, a space, the raw file SHA-256 in lowercase hexadecimal and LF. The installer file `install/pstack.py` has SHA-256 `8350b64ad1003fc112fb087fbfb670b9431b1eb568a31aa3fb01bf7d3c72f36a`.

## Installer recovery follow-up

The Windows evidence above applies to the earlier distribution. The subsequent combination of playbook #15 (`75e45a6`), installer #16 (`5b6e795`) and pstack #17 (`6d36161`) changes only `install/install.py` and `install/providers.py`. Both integration orders produced Git tree `a03ded9333db261909b94484a63cdfb3fec426c1`. Its 2,563 files have canonical SHA-256 `709802a336114049e6f2e8d3c0051b9f5d3e00c573a93a22eb68093fd7ac7990` using the method above.

On Linux with Codex CLI 0.177.3, an isolated full bundled installation with pstack and a repeat with `--keep-config` passed. The repeat retained the same configuration bytes. Checks confirmed 1,806 managed hashes, 416 references, five profiles, 34 standalone and 63 pstack registrations, and 35 automatic entries. In the intermediate distribution without the marketplace, explicit pstack requests failed before creating the profile in both connected and bundled modes.

Disposable failure injection simulated provider CLI responses and exercised real folder moves. A failed plugin removal no longer stopped independent cleanup and restoration. Conflicting destinations and failed restores retained the affected backups and reported recovery locations alongside the original error. Checks also covered partial moves, pre-existing plugins, unrelated files, disabled providers and modified or linked skills.

### Windows verification of the revised installer

On December 15, 2026, an independent operator verified the revised distribution on Windows build 26300 with Python 3.12.10 and Codex CLI 0.178.0-alpha.5. Both integration orders from the published heads produced the 2,563 files above, including the Windows launcher's CRLF line endings. The canonical hash matched before and after verification. Runs used disposable profiles without live credentials and public downloads for connected mode. The live configuration, instructions, managed manifest and pstack checksum manifest stayed unchanged.

All three profiles passed `--full --verify-skills --with-pstack` and a repeat with `--full --verify-skills --keep-config` without renewed opt-in. The bundled profile used `--bundled-skills` both times. Every repeat preserved configuration bytes.

| Profile | Runs passed | Managed hashes | References | Agent profiles | Standalone | pstack registrations | Automatic entries |
|---|---:|---:|---:|---:|---:|---:|---:|
| Clean bundled | 2/2 | 1,806/1,806 | 416 | 5 | 34 | 63 | 35/35 |
| Clean connected | 2/2 | 160/160 | 202 | 5 | 30/30 | 63 | 31/31 |
| Bundled to connected | 2/2 | 160/160 | 202 | 5 | 30/30 | 63 | 31/31 |

Connected migration started with 34/34 bundled skills and a matching external pstack location containing spaces. The CLI wrote an extended-length path and omitted `marketplaceSource`. No workaround was needed. Both the managed source and cache for pstack `0.15.51+codex.2` matched 713/713 files. All 1,645 files in the four retired provider folders matched their backups. The original external source, unrelated skill, notes and reasoning setting survived.

Fresh `codex debug prompt-input` output confirmed full instructions, expected entries including `worktree-lifecycle`, and no active legacy duplicates. Separate marketplace checks confirmed one qualified route each for Taste 2.5.1 and Humanizer 5.0.0 in addition to the 31 automatic entries. Impeccable `skill-v4.13.16` downloaded successfully.

Windows fault injection exercised `providers.prepare` with real files and simulated CLI failures.

- When the second plugin addition and cleanup of the first plugin both failed, the previous build left 0/1,645 provider files active. The revised build restored all 1,645 byte for byte and reported both errors.
- Both plugin removals ran despite one failure. An occupied restore destination retained the new user file and the backed-up original. The other three folders were restored.
- Missing marketplace resources stopped explicit and automatic pstack installation before profile changes. An edited bundled skill and a disabled Taste plugin each blocked migration without changing protected files.

The operator also reconstructed the preferred, initial and update trees on Windows from the [published starting patch and revision deltas](../deterministic-setup/README.md) and public base. The historical model measurements are unchanged.
