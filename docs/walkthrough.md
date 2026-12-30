# One verified delivery, from refusal to release

This is a developer-assisted walkthrough on the public [clearinghouse sample](../examples/clearinghouse). It used Codex Desktop and an actual local MCP stdio client. It is excluded from scored sessions. The harness did not receive permission to write to a live service.

| Step | Recorded observation |
|---|---|
| Approve history | 30 December 2026, 19:58:49 UTC. The verifier activated two historical formats at revision 1. |
| Propose yesterday's settings | DMY, comma, seconds. The gate returned held, exit 1. The destination did not exist. |
| Discover capabilities | At 19:58:51 UTC a Python MCP client initialized the installed server. The list contained inspect_imports and the six standard tools. |
| Call the relevant tool | At 19:59:06 UTC the server recorded a verified call. It found two rows and recommended MDY, point and milliseconds. |
| Apply the recommendation | The corrected release proposal produced a ZIP. A separate file hash matched the receipt. |
| Check the handoff | The ZIP contained only partner.toml and incoming.csv. The incoming bytes matched, the queue remained settlements and retries remained 3. The original configuration still used DMY. |

The local ZIP digest was `dc66ce719b5173dba54e471dd199c74af669d5722ed4e08716cb9a3707a3f48b`. ZIP timestamps vary across runs. Verify each artifact against its own receipt.

[Repeat the CLI steps](guard.md) or run `uv run pytest -q tests/test_delivery.py tests/test_mcp.py tests/test_guard.py` to check tool discovery, verification and packaging locally. Those are deterministic tests. The live study and its two assisted examples have [separate receipts](../evidence/DELIVERY.md).
