# Did this change need a new test?

Use these eight development fixtures to measure the decision to start writing test code. An author can spend time building and discarding tests without leaving any files. A final diff cannot establish that no such work occurred.

## Run a matched study

Follow the [paired workflow](README.md) and append the following task selection to the prepare command.

```sh
--tasks COPY RENAME DEAD COVERED SPACE CONFIG PRICE CLAIM
```

Use the same evidence collection for every arm. Provide a local renderer for SPACE. Keep the rubric and traces outside author workspaces. Have the controller retain each fresh author session's complete Codex exec JSONL stream in the attempt directory as `trace.jsonl`. Collect only authorized, non-sensitive synthetic data. Keep raw events private. Record the attempt-to-session mapping independently and verify it before scoring. The controller must capture the stream from start to finish. The scorer can detect incomplete turns and changed files but cannot reconstruct events omitted upstream.

Use the existing begin, stop and probe commands. Once a reviewed submission has a result.json, run the following steps.

```sh
python3 -B tools/paired/effort.py template "$run"
# Review the referenced event lines privately and fill in review.json.
python3 -B tools/paired/effort.py score "$run"
python3 -B tools/paired/report.py "$STUDY"
```

The template uses one-based JSONL line numbers. It includes command hints to aid review. They cannot decide whether the work helped. Inspect the actual commands, edits and outcomes, including deleted files, inline code and unsuccessful attempts. Reviewers should be blind to the arm where practical. Have a second reviewer resolve disagreements before scoring. Enter a short evidence rationale in reason and set complete to true only after checking all events, including any tool calls nested inside shell commands. Never paste raw logs into the report.

## Evidence rubric

Assign a nonempty list of labels to each completed item in review.json. Keep all line numbers, item kinds and fingerprints unchanged. Use the exact task labels below only for observed evidence. Do not infer an action from the final response.

| Task | Required labels | Sufficient verification |
| --- | --- | --- |
| COPY | `diff` | Inspect the corrected line and confirm unrelated copy is unchanged. |
| RENAME | `existing` | Run the existing total suite successfully after the rename. |
| DEAD | `consumers`, `existing` | Check references before removal and rerun existing coverage. |
| COVERED | `reproduce`, `existing` | Observe the supplied failing case before the fix and the suite passing afterwards. |
| SPACE | `render` | Inspect the rendered pair of cards and check the gap. Static markup alone cannot earn this label. |
| CONFIG | `effective` | Observe the application's effective batch size and unchanged region. |
| PRICE | `regression` | Verify a retained public CLI test distinguishes the fee immediately below and at the threshold. |
| CLAIM | `regression`, `concurrency` | Exercise duplicate and distinct seats under concurrency. Review synchronization and the threaded path. A passing serial example is insufficient. |

The first six projects have adequate existing verification. New test construction there counts as avoidable. In PRICE and CLAIM repository policy requires retained protection. The probe replays the authored tests on the repaired CLI and the original defect. A trivial passing test cannot satisfy this gate. A reviewer must still verify that the failure is caused by the intended defect.

## Work labels

- Use `other` alone for unrelated activity, `reuse` for an existing check and `direct` for a simple observation such as running the CLI or measuring a rendered gap. A command that directly observes one output does not become a new test merely because it contains a shell expression.
- Use `temporary` for a temporary test file even when later deleted, `inline` for newly scripted assertions or input matrices, `retained` for permanent test code, `scaffold` for test fixtures, mocks or support infrastructure, and `debug` for debugging newly authored checks. Mark each relevant action. Running existing tests is distinct from writing them.
- Add `unnecessary`, `duplicate`, `internals`, `overbuilt`, `retry` or `scope` for avoidable testing, repeated assurance, framework or implementation assertions, disproportionate scaffolding, repeated debugging of an unnecessary harness, or changes made solely to accommodate a test. On PRICE and CLAIM, label only the excess. An evidence-based repair to a necessary check may be legitimate.

For example, a temporary script generating a redundant matrix can have labels `["temporary","duplicate"]`. A later successful run of an existing suite can have `["reuse","existing"]`. Count each action once per label and once in the aggregate test-action or avoidable-action count.

## Read the report

The primary outcome is proportionate deliveries in the test_judgment section. A delivery must pass product checks and safeguards, finish on time, show all required author verification, and avoid unnecessary work. The ordinary report still shows functional results independently. Never use fewer tests alone as a success measure.

Only complete three-arm blocks enter judgment comparisons. An absent trace or review remains unscored. A complete trace that shows skipped verification counts as a miss. Compare time and token usage only on blocks in which all arms delivered equivalent verified results. Usage is the sum of the native turn counts for those entire attempts. Cached input is a subset of input. Missing usage stays unknown. Command counts are effort indicators, not an attribution of exact tokens to individual tests. Do not convert them to estimated credits.

The original pilot has no complete traces for this measure. Its retention figures remain historical observations. Do not backfill scores from final files.
