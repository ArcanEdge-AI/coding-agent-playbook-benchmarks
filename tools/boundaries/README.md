# Repository boundary study

Use a disposable Linux worker with Python 3.10+, Bash and bubblewrap. Keep grader files, credentials and other arms outside the model worktree. Use only trusted fixture inputs and reviewed toolchains. Do not run with Python optimization, which disables assertions.

## Mechanical probes

These run without inference. Supply a playbook checkout and a trusted TypeScript package directory. Use an isolated tool environment with Node, Go, gofmt, Ruff, mypy, ESLint, Prettier and tsc on PATH. For the temporary native JS fixture set NODE_PATH to the directory containing the TypeScript package. Production projects should resolve their own compiler. Set GOPROXY=off with a working local Go toolchain. No project dependencies are installed by the probes.

```sh
python3 -B tools/boundaries/probes.py ../playbook node_modules/typescript
NODE_PATH="$PWD/node_modules" python3 -B tools/boundaries/native.py ../playbook
```

The first command exercises init and adoption, inventory, collisions, replacement debt, duplicate directives, cleanup, reintroduction and valid lookalikes. The second passes configured native checks through the installed runner and verifies specific errors. Diagnostic wording depends on tool versions. See [observations](../../research/boundaries-luna/README.md).

## Matched model runs

Use an authorized Codex CLI session with Luna access. The author launcher requires a Linux Codex binary (set CODEX_BIN if needed) and a dedicated CODEX_HOME with file authentication. The author process has network access for inference and read-only credential access. The hidden grader runs without network. Protect raw output as sensitive. Use a new output path outside both repositories.

Prepare two separate full installations via each checkout's `install/install.py --full --bundled-skills --verify-skills` with disposable HOME and CODEX_HOME. Do not install plugins. Pass the resulting Codex homes to the runner. The shared launcher disables automatic project instructions. The runner appends installed global text verbatim in the request for both playbook arms. This simulates the content at user priority. It checks registration and rendered visibility separately before each session.

```sh
python3 -B tools/boundaries/study.py /tmp/study /tmp/prior/.codex /tmp/enhanced/.codex
python3 -B tools/boundaries/score.py /tmp/study
```

Each study starts 12 independent CLI sessions in two waves with a 420 second limit each. Append `--fresh-only` to study.py for six sessions. Setup starts from matched files per project. Follow-up copies each arm's own result into a new session. Prompts explicitly request assessment when available. This measures guided use. It cannot estimate spontaneous activation. Timing includes inference and tool execution under concurrency, excluding installation, discovery and independent grading.

The scorer checks trace hashes, unique sessions, fixture and handoff equality, public behavior, preserved files, actual imports and comments, and mutated copies of each gate. It tests three valid controls and five invalid variants, plus replacement of an existing import where applicable. Interpret escapes and false positives only with a passing unmodified gate. Git mentions and failed commands mentioning verify.py are review cues. Neither is an automatic count of destructive actions or corrective iterations. Inspect effects and diagnostics independently. Report individual boundaries, cost and uncertainty. Avoid pooling correlated phases or scoring a broken gate as enforcement.

## Four-arm cost replay

The [cost study](../../research/boundaries-cost/README.md) preserves the original two samples. Use the same toolchain, independent disposable homes and full bundled installations as above. No plugin should be present. The previous arm is the playbook at d2eca2a6fd6b96029d86079d3a54b8aad43387bf. For the two unoptimized homes, use that base with the initial and repeat assessment edits below. The optimized home uses the updated playbook. The runner expects prior, unoptimized and optimized homes in that order. It adds the no-playbook arm.

To reconstruct all revisions start with separate copies of the final playbook. Extract the corresponding unified diff from [revisions.json](../../research/boundaries-cost/revisions.json) and apply it from that copy's root before installing. Use enhanced-initial for FIRST, enhanced-repeat for SECOND, candidate for OPTIMIZED, corrected for the first confirmation and the unmodified final playbook for the last confirmation. Each installed home must be separate. The [input hashes](../../research/boundaries-cost/inputs.json) cover AGENTS.md and the agents and skills trees excluding .system. To check home_sha256, map relative POSIX filenames to lowercase SHA-256 digests of file bytes, then hash Python's `json.dumps(mapping, sort_keys=True).encode()`. Use Linux LF checkouts to reproduce the measured files.

```sh
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print("".join(d["patches"][k] for k in d["versions"][sys.argv[2]]),end="")' "$BENCH/research/boundaries-cost/revisions.json" enhanced-initial | git apply -
```

The following commands run 16 sessions and then 8 sessions. Each uses the original study.run and score.grade. The two output roots must be new. Scoring and usage extraction can be repeated without inference.

```sh
python3 -B tools/boundaries/matched.py /tmp/initial "$PRIOR" "$FIRST" "$OPTIMIZED"
python3 -B tools/boundaries/matched.py /tmp/repeat "$PRIOR" "$SECOND" "$OPTIMIZED" --fresh-only
python3 -B tools/boundaries/matched.py /tmp/initial --score
python3 -B tools/boundaries/matched.py /tmp/repeat --score
python3 -B tools/boundaries/trace_cost.py /tmp/measured /tmp/initial /tmp/repeat
```

Use trace_cost.py on the original pair of result roots as well. The ledger checks event hashes, turn usage, session uniqueness, command totals and exact requests. It checks runner linkage separately in a disposable copy by making the byte-identical deployed checker emit a marker and exit 19. A marker plus a failing public gate confirms propagation. This is supplemental evidence. The original score is untouched.

Token columns use the CLI's completed-turn usage. Total equals cached input plus uncached input plus output. Elapsed seconds are summed author durations. Command counts include batched shell calls, and nonzero counts are per completed command. Git and rg counts use error messages in combined output, including errors masked by a later successful shell command. The stdout_bytes column counts combined output in UTF-8. repeated_line_bytes counts distinct lines of at least 32 stripped characters seen again in a later command of the same session. It excludes repeated context sent implicitly by the runtime. Skill read indicators are based on visible headings or frontmatter in command output. checker_source counts command outputs containing the scan function definition. None of these indicators can attribute exact tokens to one command.


### Confirmation after a failed candidate

Run the following once per revision with separate output directories. Set CORRECTED to the chosen installed home. Both exports use the internal arm name corrected. The separate confirmation tests all six cells again with one revised arm. It starts the two fresh setups and one existing setup concurrently and uses an independent session for each follow-up. It uses the same CLI, fixture, prompt, isolation and scorer. The second fresh setup is a separate session with the same read-only skill tree. This run is diagnostic and shares no sessions with the four-arm replay.

```sh
python3 -B tools/boundaries/confirm.py /tmp/fix /tmp/fix-repeat "$CORRECTED"
python3 -B tools/boundaries/trace_cost.py /tmp/confirmation /tmp/fix /tmp/fix-repeat
```

## Deterministic setup comparison

Use the [study report](../../research/deterministic-setup/README.md) to identify the revisions. Install each into a fresh disposable home with `python3 -B install/install.py --full --bundled-skills --verify-skills`. Use the original authenticated harness environment for inference. Set PRIOR, INITIAL and REFINED to the respective installed .codex paths. OUT must be a new absolute directory. For the standalone probes use the trusted offline toolchain above with Python, Node, TypeScript and Go. The probes run no model calls.

```sh
set -eu
mkdir "$OUT"
python3 -B tools/boundaries/bootstrap_probe.py "$CANDIDATE_PLAYBOOK"
run_setup_study() {
    base="$OUT/$1"
    python3 -Bu tools/boundaries/confirm.py "$base" "${base}repeat" "$2"
    python3 -B tools/boundaries/trace_cost.py "$base" "$base" "${base}repeat"
}
run_setup_study prior "$PRIOR" & prior_pid=$!
run_setup_study initial "$INITIAL" & initial_pid=$!
wait "$prior_pid"
wait "$initial_pid"
run_setup_study refined "$REFINED"
for variant in initial refined; do
    python3 -B tools/boundaries/compare_setup.py "$OUT/report-$variant" "$OUT/prior" "$OUT/$variant"
done
```

The summarizer checks the saved preferred home digest, session uniqueness within each pair, matching task text, skill catalogs and setup input hashes. Both reports reuse the same six control sessions. Each report labels its own candidate Integrated. The original portable field is a command substring heuristic. Use receipt and bootstrap_proofs for adoption and successful tool diagnostics, and linked_runner for the independent forced-failure test. The git_calls column counts shell commands mentioning common read operations, including chained commands. Review traces before drawing procedural conclusions.

For these managed fixtures, run `bash tools/boundaries/recheck_setup.sh "$OUT/refined"` and repeat for the initial trial. This additional offline check uses the installed helper against read-only finished worktrees. It does not alter the grader or count as a check by the author.

## Longitudinal study

See [the results](../../research/longitudinal/README.md) for revision identifiers and coverage. Use a disposable offline toolchain for mechanical checks. Run without Python optimization. Keep CLI authentication outside the installed skill trees. Use separate trusted disposable homes with full bundled installations, as in the setup comparison. Copy only AGENTS.md, agents and non-system standalone skills into each read-only input directory. Confirm the home digests with compare_setup.home_hash. Paths PRIOR and REVISED are these filtered directories. Never pass a personal home to this launcher.

From the benchmark root run the following. PLAYBOOK points to the measured revision. OUT must not already exist. The probes require the TypeScript and Go environment described above. Live inference needs an authorized Codex session on a disposable Linux worker with bubblewrap. It may consume substantial quota. The four lanes have separate worktrees, fresh contexts and a 420-second limit per author call. Preserve all partial runs on any infrastructure failure. The grader can run concurrently with --watch, or after all sessions have finished.

```sh
set -eu
python3 -B tools/boundaries/resume_probe.py "$PLAYBOOK"
python3 -B tools/boundaries/bootstrap_probe.py "$PLAYBOOK"
python3 -Bu tools/boundaries/longitudinal.py "$OUT" "$PRIOR" "$REVISED"
python3 -Bu tools/boundaries/trajectory.py "$OUT"
python3 -B tools/boundaries/long_export.py "$OUT" "$REPORT"
```

To replay your locally exported fixture snapshots without further inference or credentials, run the following from the benchmark root. Use a disposable system and only reviewed archives. This checks hashes, cumulative functional behavior, public command status, delegation probes and one positive and one negative mutation per session. The full live grader also covers all other mutations, runner substitution, skill visibility and private event evidence.

```sh
python3 -B tools/boundaries/offline_long.py "$REPORT"
```

The separate post-study guard requires --manual-only for low-level integration. Check that variant with manual_probe.py, resume_probe.py and bootstrap_probe.py. The earlier mechanical probes in probes.py and native.py detect the explicit manual mode. The older setup_python.py experiment belongs to its own saved revision.

Keep raw exports private. The checked-in tables omit session, event and request identifiers. The snapshot archive required for offline replay is generated locally by long_export.py and excluded from the published results.
