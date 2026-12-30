# Connecting a local assistant

Use the environment created by the main README. For the standard project setup, run these from the exact root you want to bind. Review the files and commands before applying them.

```sh
uv run right-again bind
uv run right-again setup codex
uv run right-again setup antigravity
uv run right-again setup codex --apply
uv run right-again setup antigravity --apply
uv run right-again doctor
```

Codex reads the local MCP definition in `.codex/config.toml` and the PostToolUse handler in `.codex/hooks.json`. Open the trusted project in Codex, use **Review hooks** or `/hooks`, and inspect the exact command before trusting it. The application never grants itself trust. Trust requirements can change with a command or path change. See [Codex hooks](https://developers.openai.com/codex/hooks/) and [Codex MCP](https://developers.openai.com/codex/mcp/).

Antigravity uses `.agents/hooks.json` and a workspace `.agents/mcp_config.json`. Some CLI versions do not load workspace MCP definitions in headless mode. The live teaching script uses a uniquely named `agy mcp add` registration and removes it in a finally block. If stopped forcefully, inspect `agy mcp list` and remove only the temporary entry with the matching name. See [Antigravity MCP](https://antigravity.google/docs/mcp/) and [Antigravity hooks](https://antigravity.google/docs/hooks/?tab=cli).

## Live practice

Set up both official CLIs and sign in. Confirm quota and model IDs with your clients before running these optional model calls. Set `RIGHT_AGAIN_CODEX` to the native executable if the Windows npm shim is unsuitable. The Antigravity adapter recognizes `agy` on PATH or a local `.private/tools/agy.exe` beside the project's virtual environment. The release contains no host binary.

```sh
uv run python benchmark/teach.py codex maps gpt-6-luna
uv run python benchmark/teach.py antigravity maps gemini-helium-low --receive
uv run python benchmark/teach.py antigravity photos gemini-helium-low
uv run python benchmark/teach.py codex photos gpt-6-luna --receive
uv run python benchmark/teach.py codex reports gpt-6-luna
```

Each invocation opens a fresh fixture directory linked to the same store. The teaching script scopes the session to its reviewed MCP calls. A probe is proposed by the client. The harness verifies it. Check the journal receipt, not just the client's exit status. The receiving host runs a new behavioral observation.

| Tool | Purpose |
|---|---|
| inspect_failure | Read sanitized hook metadata using an event ID or latest |
| submit_correction | Store a proposal with explicit scope |
| replay_case | Test registered actions in alpha or beta |
| evaluate_check | Try an allowed input and validate the fitted decision |
| recall_lesson | Resolve a registered interface and intent |
| report_outcome | Independently verify a registered implementation |
| inspect_imports | Check a calibrated partner delivery without editing it. Only available after calibration or with `--imports-only` |

For writes, use a fresh request ID per operation. Reuse it only for a retry by the same client on the same case. Pass the entire returned `decision-...` ID to `report_outcome`. A stale decision or an ID used by a different task, operation or client is rejected. Start a new recall when the setting or lesson changes.

A host without hook approval can still use MCP. A missing hook means partial event coverage. The CLI doctor separates executable visibility, workspace binding and observed journal activity.

### Verify native delivery

After reviewing and enabling the workspace hook in the host, run the relevant check from the bound project. Each command spends one live client session and uses the existing project configuration. Neither command changes the registered setting or supplies a replacement hook.

```sh
uv run python benchmark/hooks.py codex gpt-6-luna
uv run python benchmark/hooks.py antigravity gemini-helium-low
```

The expected result is exactly one pass and one assertion failure. The second fixture is deliberately wrong. Two correct shell exit codes alone do not establish that the hook observed them.

Both native hosts delivered the expected pair on the tested workstation after user review. See the [dated journal entries](../evidence/LOG.md#native-hook-recheck). An installation on a different machine still needs its own verification.

## Re-run the pilot

A new evaluation spends allowance on 32 sessions. Use a new private state directory, complete the teaching calls above, then run `uv run right-again pilot gpt-6-luna gemini-helium-low COMMIT_SHA` from a clean checkout. Supply the full current Git revision. Run `uv run python benchmark/run.py --live` and inspect `uv run right-again scores`. Use `uv run python benchmark/export.py PRIVATE_FOLDER --recheck` to reconcile a complete ledger before public review. The historical revision is tagged `pilot-v1`. The auditing script was added afterward. Keep distinct ledgers for different revisions.

## Uninstall

```sh
uv run right-again setup codex --remove --apply
uv run right-again setup antigravity --remove --apply
```

Run removal from the same root and environment before deleting the virtual environment. Existing unrelated configuration entries are preserved. Edited registrations are left for manual review. Deleting the package alone does not delete the local journal.
