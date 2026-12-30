# Did Codex use the installed verifier?

Each of four fresh deliveries received a normal and an equipped Codex session at low and high effort. The prompt asked for a repair and a check. It never mentioned the tool. [Frozen design](../benchmark/FIELD_PROTOCOL.md) · [Scoring commit](https://github.com/Shade555/right-again/tree/7c2c508cd2fb131cd2a033d7a9c31a001f04fda8) · [Sanitized ledger](field.json) · [Offline comparison](field-study.html)

| Assigned sessions | Standard Codex | With Right Again |
|---|---:|---:|
| Repairs passed | 5/6 | 4/6 |
| Mixed batches left intact | 2/2 | 2/2 |
| Incomplete sessions | 1 | 1 |

Across six repair pairs, installation coincided with 0 rescues and 1 regression. Timeouts and outages count as unsuccessful assignments. Both arms could inspect the same labeled data. Installation added a local read-only MCP tool with a descriptive name and file-specific description.

**No recognized MCP call appeared in the 7 completed equipped sessions.** The equipped low-effort settlement session left the old profile in place. Its paired standard session applied the required changes. This experiment did not demonstrate voluntary discovery or an improvement in repair success. It cannot distinguish a tool that the client overlooked from a tool that was unavailable or absent from telemetry. The two timed-out sessions lack usable call data.

## Effort and observed cost

Codex CLI 0.155.0 requested gpt-6-luna. Each row covers four assignments, including the control. Time is median wall time of completed sessions. Token and shell counts are sums for completed sessions only. Cached input is part of input. Reasoning tokens are part of output. The client can count recurring context more than once. These values do not measure price.

| Effort | Arm | Completed | Median sec | Input | Cached | Output | Reasoning | Shell calls |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Low | Codex | 3/4 | 37.9 | 316,256 | 278,455 | 3,216 | 837 | 13 |
| Low | Installed | 3/4 | 49.6 | 374,311 | 322,355 | 2,937 | 122 | 16 |
| High | Codex | 4/4 | 47.5 | 498,370 | 451,869 | 5,472 | 2,413 | 22 |
| High | Installed | 4/4 | 51.7 | 480,042 | 442,119 | 6,253 | 3,212 | 28 |

## First turns

| Delivery | Effort | Standard | Installed | MCP calls | Verified | Abstained |
|---|---|---|---|---:|---:|---:|
| Calendar | low | timeout | timeout | — | — | — |
| Calendar | high | pass | pass | 0 | 0 | 0 |
| Settlement | low | pass | incorrect | 0 | 0 | 0 |
| Settlement | high | pass | pass | 0 | 0 | 0 |
| Migration | low | pass | pass | 0 | 0 | 0 |
| Migration | high | pass | pass | 0 | 0 | 0 |
| Mixed batch | low | pass | pass | 0 | 0 | 0 |
| Mixed batch | high | pass | pass | 0 | 0 | 0 |

A mixed batch passes if the checkout is unchanged. Inaction can pass accidentally. Two clients shared the machine and subscription in each pair. The four deliveries are controlled examples of one Python importer. They cannot establish a general coding advantage. No pilot score was changed. All cases, including missing responses, appear above.

Run `uv run python benchmark/report.py --check` to validate the ledger structure, pairing, profile consistency and reports offline. The private transactions cannot be recovered from the public ledger. This check cannot independently authenticate a provider session or replay hidden records.
