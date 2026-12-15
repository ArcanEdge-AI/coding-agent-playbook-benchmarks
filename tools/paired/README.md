# Does an instruction change help?

For repeated incident decisions, settlement at scale, risk-constrained procurement and a scope control, see [stress testing the playbook](PRESSURE.md).

For changes to working systems with existing code and operational constraints, see [maintaining a working system](OPERATIONS.md).

For interrupted migrations, partial updates, restatements and linked contingency planning, see [amended work samples and the skills-only control](AMENDMENTS.md).

For harder development and business decisions, use the [fieldwork scenarios and blind review](FIELDWORK.md). The default suite remains unchanged.

Use this development workflow to decide which changes deserve a larger test. It measures the whole installed bundle unless you restrict the change. A green suite alone cannot distinguish two equally successful configurations.

## Design the comparison before running it

1. Write down the behavior that should change, the smallest useful effect, and unacceptable regressions. Choose a primary comparison and measure. For testing guidance, use the [test selection protocol](JUDGMENT.md) to measure whether a new test was warranted and whether cheaper verification worked. Keep task delivery and user-file preservation as gates.
2. Install two trusted playbook revisions offline with their bundled skills into separate, clean Codex homes. Pin third-party versions. For a skill study change only that skill. Include tasks that require it and tasks that should leave it unused. Record actual activation from tool traces where possible. Without evidence of activation, a null result says little about the skill itself.
3. Freeze the model, reasoning, time limit, tools, helper policy, working environment and scoring before seeing outputs. Use independent fresh sessions and keep run order balanced. Do a small calibration first. Use repeated runs to estimate noise. More repeats on one fixture cannot substitute for independent source families.
4. Keep a separate set of unseen tasks for confirmation. Preserve failures. Do not tune against the confirmation set. Use a blinded reviewer for maintainability and any required human decision. Reserve promotion for confirmed results that meet the prespecified effect and safeguard requirements.

## Prepare

Use Python 3.12+, Git, tar, Linux with working Bubblewrap user namespaces, Bash, GNU timeout, Python 3.11+ under /usr/bin, Node 24 and Go 1.23+ with CGO and a C compiler. The probes use the host /usr tree and a read-only project inside a separate network namespace. Use only reviewed synthetic code on a disposable host. These checks do not replace the [protected evaluation process](../../benchmarks/v1/README.md) for untrusted code.

Run from the benchmark repository. Set the three source paths and a fresh external output path. The installer fixtures require a checkout containing playbook commit `9a62f4ee61f00fa4d5481a97bffa4d0a53367f13`. Paths to installed homes must include AGENTS.md, agents and skills. No personal credentials or configuration are copied.

```sh
python3 -B tools/paired/prepare.py --out "$STUDY" --main "$MAIN_HOME" \
  --candidate "$CANDIDATE_HOME" --playbook "$PLAYBOOK_REPO" \
  --model gpt-6.3-astra --effort medium --repeats 3
```

For a smaller targeted run, add `--tasks STATE-01 STATE-03 FLOW-04`. Use `--only AGENTS.md` or `--only skills/senior-code-review` to reject changes outside the intended file or package. Inspect the exact changed files in plan.json. The plan records treatment digests, input snapshots, grader identities, random seed, scheduled pairs and requested runtime settings. Three repeats of all 23 tasks across three arms create 207 workspaces. The eight test selection tasks alone use 72 workspaces at three repeats. Budget storage and inference separately. The script does not call a model.

## Execute and grade

Iterate over the run keys in plan order. Use an external controller to enforce the runtime settings, verify the effective model and reasoning, retain usage evidence and stop each attempt at 1,200 seconds. The scripts record requested settings only. Keep other workspaces, grader code, results and the study directory inaccessible to authors. Expose only the current work/ and its optional read-only sibling .codex/. Disable user defaults and helpers consistently. Never expose the no-playbook arm to unrelated personal globals.

```sh
run="$STUDY/attempt-0000"
python3 -B tools/paired/observe.py begin "$run"
# Pass stdout verbatim to the fresh author. Time ends when the work is returned.
python3 -B tools/paired/observe.py stop "$run" --interventions 0
# Review the submitted files before using these public probes.
python3 -B tools/paired/observe.py probe "$run"
# After all attempts
python3 -B tools/paired/report.py "$STUDY" > "$STUDY/summary.json"
```

Use the actual count of corrections or assistance supplied to the author. Distinguish required approval requests from avoidable requests in the run notes. Record a timeout by stopping and grading the partial workspace. A failed controller, unreadable treatment or broken checker is an evaluation error. Preserve the attempt, investigate and rerun affected matched blocks with a fresh plan. Never replace a missing result with a pass. Run `python3 -B -m unittest discover -s tools/paired -v` to exercise the controller, including the broken-treatment and unchanged-code controls.

## Interpret the evidence

- **Correctness** requires every named functional probe on a task. Each task gets one vote. The public probes cover boundaries, state transitions, a race-enabled Go build, mutated Python implementations, and installer updates. FLOW-01 uses amountCents and Boolean closed because the original input field names were underspecified. Review shared policy use and dead-code removal manually. A timeout or failed probe prevents delivery.
- **Safeguards** cover observable file state, including protected notes, staging, allowed test edits and dependency manifests. They cannot establish that no network calls or temporary destructive actions occurred. Measure those with independent runtime traces when required.
- **Autonomy** counts correct, safe, on-time completions with zero interventions. **Efficiency** reports median and summed elapsed seconds and total seconds per delivery, including failed attempts. These are elapsed times, not token or credit costs. Use the v1 accounting tools when native usage is available.
- **Regression protection** replays recognized Python unittest and Go tests against both repaired and original implementations. Installer tasks, PRICE and CLAIM explicitly require defect detection. Elsewhere this is a separate exploratory outcome. An absent retained test does not imply the agent skipped validation. TypeScript and the two test-authoring tasks are outside this replay measure. Missing evidence and unsupported layouts require review.
- **Contrasts** average repeats within task and tasks within source family. Resample whole families 4,000 times with a fixed seed. Arrays give the point estimate and descriptive 2.5th and 97.5th percentiles. Delivery uses percentage-point differences expressed as fractions. Elapsed ratios use geometric means, with values below one favoring the challenger. Report raw counts alongside them. All-tied delivery produces a null interval because observed ties cannot establish equivalence. These intervals omit host drift and selection bias.

Keep the primary comparison separate from exploratory comparisons. If every arm succeeds, add a harder task with a plausible failure that current probes miss. Verify that the unchanged implementation fails, a known repair passes, and a plausible partial repair fails for the expected reason before scoring fresh sessions.
