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

The patch was tested on Windows in bundled mode. Earlier connected-mode testing used a manual path workaround. It does not verify the patched connected-mode path. These checks do not measure provider availability or agent cost.

The verified 2,563-file playbook tree has SHA-256 `31bdf3de3d21218baecf86b30ac1f40ce2ff9b2d18938b771ea45944acd79866`. Hash UTF-8 lines consisting of each sorted relative POSIX path, a space, the raw file SHA-256 in lowercase hexadecimal and LF. The installer file `install/pstack.py` has SHA-256 `8350b64ad1003fc112fb087fbfb670b9431b1eb568a31aa3fb01bf7d3c72f36a`.
