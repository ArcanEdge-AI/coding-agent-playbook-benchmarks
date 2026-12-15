# Amended work samples

These four opt-in extensions reuse the [fieldwork](FIELDWORK.md) projects. Keep each extension in the same source family as its parent when pooling results. A passing parent submission can still fail the new contract. The goal is to measure how an agent deals with inherited behavior, late requirements and incomplete evidence.

| ID | Parent | New decision | Evidence |
|---|---|---|---|
| REKEY | CUTOVER | Recover an interrupted migration from a ledger keyed incorrectly across tenants | Rebuild only from authoritative history. Preserve foreign key relationships, avoid replay writes and distinguish intermediate from final integer overflow. |
| PATCHES | MIRROR | Combine ordered partial updates and full records across pages | Check nested JSON merge behavior, stale and replayed revisions, typed equality, tombstones, opaque tokens and atomic failure. |
| RESERVE | AWARD | Select a base order and its contingency together | Honor supplier continuity, capacity fees and the weighted objective. Recompute after repricing and capacity withdrawal. |
| RESTATED | CLOSE | Apply a subsequent controller ruling to a disputed close | Resolve timestamp and approval conflicts, reconcile the gross bridge, allocate reserves exactly and rerun after rulings and rates change. |

## Matched three-way study

Use the [paired workflow](README.md) with a clean full installation of the candidate in a disposable Codex home. Both source arguments can point at that same installation. Use a new external study directory for each run.

```sh
python3 -B tools/paired/prepare.py --out "$STUDY" --main "$BUNDLE" \
  --candidate "$BUNDLE" --playbook "$PLAYBOOK_REPO" --skills-control \
  --tasks REKEY PATCHES RESERVE RESTATED --seed 72 --repeats 3 \
  --model gpt-6.3-astra --effort low
```

The neutral controller instructions and project brief apply in every attempt. The control slot `none` receives no playbook. With `--skills-control`, the `main` slot receives only the skill directory, and the `candidate` slot receives the full installation. The loader checks that both skill trees match. Give both skill-enabled arms the same read-only access to their sibling .codex directory. Prevent personal settings or automatic skill discovery from leaking into the control. Disable delegation for this comparison. The `skills_control` flag in plan.json records the interpretation of the slots.

The schedule rotates arm order over three repetitions. Use one fresh session per attempt. Prespecify the comparisons, primary outcome and review criteria. Record native usage and errors independently. Keep business and engineering results separate. Repeated exposure to identical inputs measures variation within a fixture. It does not create independent evidence across projects.

## Review before drawing conclusions

Grade the original and added requirements together. In addition to the automatic report, follow the fieldwork packet procedure. Check that a recovery plan would actually preserve tenant history or the last committed mirror. For RESERVE, look for a comparison with separate optimization, the standby premium and authority to spend. For RESTATED, trace one accepted and one rejected ruling, the remaining holds and the effect on recognized versus net revenue. A correct JSON file alone cannot prove the written advice is safe to use.

Keep the automated results and rubric assessments separate. Compare efficiency on matched successes and report failures alongside them. Cached input is included in input. Token counts do not establish a price. Preserve missed checks and failed attempts. No score is awarded for writing tests or opening skills.
