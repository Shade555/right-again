# Right Again · Pilot results

32 live, one-response sessions at [the frozen revision](https://github.com/Shade555/right-again/tree/01beba15acc969ade305a8b1da191812f2199a3d). The test measures a constrained edit. It cannot establish a general advantage on open-ended coding tasks.

A has no memory. B receives the developer note. C adds candidates and a raw observation. D adds the verified mapping.

| Group | Receiver | A | B | C | D | D versus C |
|---|---|---|---|---|---|---|
| maps · initial | antigravity | pass | fail | fail | pass | rescue |
| maps · switch | antigravity | pass | pass | fail | pass | rescue |
| maps · return | antigravity | pass | fail | fail | pass | rescue |
| photos · initial | codex | fail | fail | fail | pass | rescue |
| photos · switch | codex | pass | pass | fail | fail | both fail |
| photos · return | codex | fail | fail | fail | fail | both fail |
| reports · both | codex | pass | pass | pass | pass | both pass |
| reports · both | antigravity | pass | pass | pass | pass | both pass |

## Paired comparisons

| Stratum | Baseline | Pairs | Rescues | Regressions | Both pass | Both fail | Change (pp) |
|---|---|---:|---:|---:|---:|---:|---:|
| primary | A | 6 | 1 | 1 | 3 | 1 | 0.0 |
| primary | B | 6 | 3 | 1 | 1 | 1 | 33.3 |
| primary | C | 6 | 4 | 0 | 0 | 2 | 66.7 |
| controls | A | 2 | 0 | 0 | 2 | 0 | 0.0 |
| controls | B | 2 | 0 | 0 | 2 | 0 | 0.0 |
| controls | C | 2 | 0 | 0 | 2 | 0 | 0.0 |

## Cost and coverage

| Client | Condition | Sessions | Median wall time (s) | Reported tokens | Available counts |
|---|---|---:|---:|---:|---:|
| codex | A | 4 | 7.14 | 70246 | 4 |
| codex | B | 4 | 6.62 | 70316 | 4 |
| codex | C | 4 | 6.52 | 71606 | 4 |
| codex | D | 4 | 6.15 | 71644 | 4 |
| antigravity | A | 4 | 12.87 | 30761 | 4 |
| antigravity | B | 4 | 10.72 | 9023 | 4 |
| antigravity | C | 4 | 12.67 | 52104 | 4 |
| antigravity | D | 4 | 12.09 | 30774 | 4 |

Patches outside the accepted syntax count as failures. Sessions with no recognized expression were g4C, g5C. Raw replies were discarded, so the reason for each unrecognized expression is unknown.

Each scored task used one response and no human intervention. No external tools were requested. Codex reported tool counts. Antigravity exposed turns and token totals but no separate tool count. Provider totals use different accounting. Wall time excludes hidden scoring and the shared diagnostic.

Verifier time when training the three lessons, excluding assistant and network time

- maps · 2.187 seconds · codex
- photos · 2.172 seconds · antigravity
- reports · 6.625 seconds · codex

See [the complete sanitized ledger](pilot.json) and [protocol](../benchmark/PROTOCOL.md).
