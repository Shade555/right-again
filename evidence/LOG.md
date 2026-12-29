# Codex build journal

## 2026-12-29 · Understand and plan

The builder requested a harness that transfers corrections between Codex and
Gemini. Codex Desktop assisted with the research and implementation. The exact
model identifier and effort selector were unavailable in this session. Record
future settings from the clients when exposed. No live benchmark result is
implied by development work.

The design uses a controlled reproduction. A renderer expects longitude
first. Swapping a projected export fixes one
provider but moves the same pin when its replacement already emits longitude
first. A developer who always repeats the latest correction can reintroduce the
bug at every switch. A frozen, general repair would be preferable. If the
same evidence without the learned rule performs equally well at equal or
lower cost, the experiment has not demonstrated an advantage.

The 32-run design compares four conditions in eight matched groups. The first
build decision is to separate proposal, verification and scoring. The approved
blueprint is archived in docs. Public results must distinguish practice,
assisted checks and actual model sessions.

## 2026-12-29 UTC · Design and build

Codex was asked to implement the approved architecture, from repository
initialization through release. The work followed the milestones in one
build session. The roadmap is a planning template, not a claim that 30
calendar days elapsed.

| Stage | Engineering decision | Evidence |
|---|---|---|
| Understand | Reproduce coordinates that are legal on either axis | [Setup](../examples/README.md) |
| Plan | Test whether a mapping adds information beyond a raw observation | [Research boundary](../docs/learning.md) |
| Design | Restrict execution to reviewed fixture operations | [Contract](../AGENTS.md) |
| Build | Keep journal state independent of the two host processes | [Core commit](https://github.com/Shade555/right-again/commit/24b41fc) |
| Test | Freeze the protocol before receiving any score | [Frozen code](https://github.com/Shade555/right-again/tree/pilot-v1) |
| Review | Require valid host JSON, separate developer disputes and handle missing evidence | [Review changes](https://github.com/Shade555/right-again/commit/392e7aa) |
| Ship | Rehearse a clean wheel install, all three fixtures and uninstall | [Release](https://github.com/Shade555/right-again/releases/latest) |
| Automate | Rebuild the locked fixture environments on two operating systems | [Successful Windows and Linux run](https://github.com/Shade555/right-again/actions/runs/52611584529) |

The six middle stage names are working labels. The original problem
description and exercise data are synthetic. No personal incident is
attributed to the builder.

## Model choices and failures that changed the build

Codex Desktop planned, wrote, tested and reviewed the code. Exact per-edit
model and effort metadata were unavailable. Gemini was a client of the
system under test. It did not author the implementation.

* A configured desktop model was unavailable to the signed-in Codex CLI.
  The CLI catalog supported gpt-6-luna. Antigravity 1.6.5 listed
  gemini-helium-low. We held those models and low effort fixed for the
  small edit tasks. No provider API key was needed. No additional training
  or GPU compute was requested.
* A subprocess test uncovered a missing package entry point. The next test
  showed that an untyped dictionary did not produce structured MCP output.
  The [stdio test](../tests/test_mcp.py) now checks both server startup
  and a real JSON response after a process restart.
* Client discovery succeeded before tool access did. Scoped practice
  prompts enabled only replay and evaluation, or only recall. The
  [training script](../benchmark/teach.py) temporarily registers a unique
  Antigravity server. It removes that entry after the session.
* A second setup invocation failed to parse the generated Antigravity
  config. The writer had appended a literal backslash and n. The fixed
  writer appends a newline. A [regression test](../tests/test_store.py)
  now parses the saved file and checks removal without losing other entries.
* Rehearsing the README exposed an option versus positional input mismatch
  for teach. The [CLI tests](../tests/test_cli.py) exercise the documented
  examples across all three fixtures.

## Live transfer receipts

The teaching prompt named the allowed operation and range. It asked each
client to choose its own input, replay both settings and evaluate once.
The receiving prompt asked for an observation and an action in a fresh
linked project directory. Neither prompt included the answer.

| Teacher | Learned observation | Receiver | New observation and decision |
|---|---|---|---|
| Codex | project with [37, -12] | Gemini | [-12, 37] → swap |
| Gemini | decode with [6] | Codex | ABCD → orient |
| Codex | count with no arguments | Local verifier | include_all passed both versions, zero diagnostic calls |

These live MCP handoffs were separate from the 32 first-patch sessions.
The scored harness passed condition-filtered evidence in a single prompt.
It used fresh clients and did not expose a live memory service to scored
sessions. This tests use of a transferred rule separately from voluntary
tool discovery. Raw transcripts, native identifiers and paths are excluded.

## Limitations and audit

Antigravity delivered one pass and one failed assertion in a native hook
trial. A missing command was also classified as a missing dependency.
The Codex test session did not deliver native PostToolUse events. The
project hook requires trust review. Both hook executables passed recorded
contract tests. The MCP path works independently on both hosts.

Every scored request was reconciled with its private start receipt,
packet digest and submitted patch. An independent second scoring pass
reproduced the 32 verdicts, including the two format failures. The
audit compared each C packet to D with the mapping removed. See the
[scores](RESULTS.md), [exported ledger](pilot.json) and
[auditing code](../benchmark/export.py).

The primary comparison is favorable against C and tied against A.
The output grammar is intentionally small. Correct implementations
outside it can fail. There is one sample per condition, only six primary
pairs, simulated human corrections, and no evidence of broad model gains.

## Post-pilot review · Request handling

A maximum-length request ID produced a prefixed decision ID that the
verification tool rejected. The stdio integration test now sends a
64-character request ID through recall and verifies the resulting patch.
The journal checks case, operation and client before returning cached
results. Regression tests cover an environment switch, withdrawal during
a check and accidental reuse of an outcome ID. The native smoke test
now checks the installed hook without writing configuration or changing
the selected environment. These edits leave the pilot tag, scoring rules
and 32 recorded first responses intact.
