# Coding Agent Playbook Benchmarks

[Targeted setup and Windows verification](research/setup-verification/README.md) records the two post-study setup sessions and the native bundled installer checks.

[Longitudinal study](research/longitudinal/README.md) follows two playbook revisions across ten consecutive changes to both fresh and existing projects.

[Deterministic setup comparison](research/deterministic-setup/README.md) records paired setup and follow-up costs, actual tool use, enforcement and the correction trial.

[Bounded setup study](research/setup-cost/README.md) compares public-command enforcement and setup usage against three historical measurements.

[Repository control cost replay](research/boundaries-cost/README.md) separates cached input, new input, output and enforcement evidence across 36 additional Luna sessions.

[Repository boundary study](tools/boundaries/README.md) compares fresh setup and incremental adoption, with [Luna results](research/boundaries-luna/README.md) for setup and subsequent work.

[Run the harder multi-release challenge](tools/evolution/CHALLENGE.md) to compare staffing and royalty systems with evolving verification gates and separate cache accounting. Read the [60-session results](research/challenge-luna/README.md).

Start with the [multi-release comparison](tools/evolution/README.md) to measure what happens when agents inherit code, receive feedback and extend a product. Compare playbook changes with improvements to the repository itself. For independent tasks, use the [paired evaluations](tools/paired/README.md). The [first five-way Luna comparison](research/evolution-luna/README.md) reports delivery, functional correctness and cost separately. The original release-readiness fixture and earlier studies remain available.

## Release readiness fixture

This is a compact, public, synthetic TypeScript fixture for evaluating coding-agent workflows. It has no customer data, production dependencies, network calls, clock dependence, or paid-service requirement.

The baseline `release-readiness` CLI reads a JSON release manifest, validates it, and reports whether required checks are ready. Required `failed` or `missing` checks block a release; optional issues are reported without blocking. Check output is ordered by ID for deterministic results.

## Prerequisites and setup

Use Node.js 22 or later. Install exactly from the committed lockfile:

```sh
npm ci
```

Run the baseline checks:

```sh
npm run typecheck
npm test
npm run cli -- examples/ready.json
npm run cli -- examples/blocked.json --json
```

Exit codes: `0` means ready, `2` means valid input with blocking checks, `64` means invalid CLI usage, and `65` means unreadable or invalid manifest input.

## Baseline versus measured work

The TypeScript fixture intentionally contains only the green baseline. Do not treat its baseline test output as a benchmark result. A later, separately recorded session may perform [Benchmark 001](benchmark-001/TASK.md), then follow its [acceptance](benchmark-001/ACCEPTANCE.md) and [reset](benchmark-001/RESET.md) instructions. The future feature is not implemented in this baseline.

## Instruction and skill research

The [research archive](research/README.md) records the skill studies, their isolation correction, controlled global-instruction screens, known-answer coding calibration, and the completed [three-arm DeepSWE comparison](research/deepswe-2026-09/README.md). It includes instruction snapshots, compact results, source provenance, replay instructions, [credit accounting](research/deepswe-2026-09/credits.md), and both retained guides. The [continuation guide](research/CONTINUE.md) identifies the current evidence, portable tools, and the delegation experiment paused before scored execution. These studies are separate from the original Benchmark 001 fixture and do not alter its acceptance contract.

## Comparing prompt and skill revisions

Use the [paired development workflow](tools/paired/README.md) to compare no playbook, an incumbent install, and a candidate on identical inputs. It keeps the 12 [v1 development packages](benchmarks/v1/README.md), adds three installer repairs and [eight test selection scenarios](tools/paired/JUDGMENT.md), and reports elapsed time, intervention counts, observable safeguards and regression-test effectiveness. Its public diagnostic checks are separate from the protected v1 grader. See the [first pilot](research/paired-pilot/README.md) for findings and limitations.

The [24-scenario catalog](benchmarks/v1/manifest.json) is a planning backlog. The [v1 study tools](benchmarks/v1/README.md) cover protected evaluation, native usage accounting and blinded maintainability review. Neither workflow launches models or purchases credits.

## License

MIT. See [LICENSE](LICENSE).

