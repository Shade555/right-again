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
The first Codex test session did not deliver native PostToolUse events.
After trust review, the [native recheck](#native-hook-recheck) succeeded.
The MCP path works independently on both hosts.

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

## Native hook recheck

The reviewed project hook delivered the following map-case events. These
are sanitized journal records from the native smoke checks. An assertion
failure is the expected result of the second command in each trial.

| Host | Pass, UTC | Deliberate assertion failure, UTC |
|---|---|---|
| Antigravity | 2026-12-29 21:06:41 | 2026-12-29 21:06:51 |
| Codex | 2026-12-29 21:48:00 | 2026-12-29 21:48:02 |

The [smoke test](../benchmark/hooks.py) checks the external journal after
the client runs. Both registrations are local to the workstation. No hook
trial is counted as a scored session.

## 2026-12-30 UTC · From a pilot to a checkout

The original pilot supplied the mapping in a prompt. It answered a question
about interpreting evidence, leaving tool discovery untested. We kept
the old ledger and [committed a new protocol](https://github.com/Shade555/right-again/commit/7c2c508)
before the first new launch. Codex built the sample reconciler, constrained
verifier, generator, grader and tests. The new agents worked in separate
temporary copies. They never received a prompt to use the verifier.

| Starting point | Decision and rejected alternative | How to check |
|---|---|---|
| Named alpha and beta environments | Learn profiles from labeled history and identify the current delivery by parsing it. Depending on a vendor name would repeat a stale decision after a switch. | [Verifier](../src/right_again/imports.py) |
| A correct result on training rows | Require an independent final transaction to agree. Do not pick the winner on that transaction. | [Calibration tests](../tests/test_imports.py) |
| A constrained expression submitted in chat | Let clients edit a working checkout. Grade the resulting file against unseen transactions without executing generated code. | [Runner](../benchmark/field_study.py) |
| Two timeouts could appear to be a stable unknown observation | Require two nonempty observations and complete timing data. A missing sample keeps the rule pending. | [Regression](../tests/test_learning.py) |
| The viewer test emitted a deprecation warning | Exercise the ASGI application directly. Check both the cache policy and rejection of writes. | [Viewer test](../tests/test_viewer.py) |
| A tool can be available and still go unused | Offer an independent deployment check that exits nonzero on mismatch or abstention. This was added outside the experiment and receives no credit for live repairs. | [Gate](../docs/imports.md#block-unsafe-delivery-without-relying-on-tool-discovery) |

The original pilot, newer study, offline examples and native smoke checks
have distinct roles. The [checkout report](FIELD.md) separates voluntary
tool calls, completed work, control cases and usage by effort.

### Choosing a reasoning budget

The original desktop session did not expose its per-edit effort setting.
For the checkout work, the signed-in CLI exposed both low and high effort
on gpt-6-luna. We used one model to avoid changing both model and effort.
Low was the economical starting point for bounded edits. High tested
whether extra work helped reconcile multiple files or conflicting evidence.
Both were assigned in advance. No failed task was retried at higher effort.

* **Migration** succeeded in all four sessions. Low effort was sufficient
  for both clients. The installed session used 1,095 output tokens at low
  effort and 1,187 at high. The measured times were 82.7 and 45.6 seconds,
  so output length alone would predict the wrong speed ordering.
* **Settlement** passed at high effort in both arms. The installed session
  left its old profile at low effort with 485 output tokens. At high effort
  it changed decimal and epoch settings with 1,908 output tokens. Standard
  Codex passed at both levels. No tool call explains that difference.
* **Calendar** timed out twice at low effort. High effort completed both
  edits. Machine and service conditions were uncontrolled. Those timeouts
  tell us nothing about the correctness of a missing response.
* **Mixed delivery** stayed intact at either effort. An explicit check
  is preferable to paying for additional reasoning to enforce a fixed
  invariant. The new gate is tested offline, outside every scored session.

For future work, start with low effort on small, mechanically checked edits.
Reserve high effort for diagnosing contradictory evidence or a failed check.
No amount of model effort should grant verification. This is a proposed
working policy, not a measured optimal schedule.

### Reconciliation

The private audit matched 16 start receipts, 16 results, four checkout
digests and the seed commitment. Re-encoding the 14 retained completed
profiles reproduced their grades. This second pass cannot recover discarded
transcripts, exact edits or client availability. The two timeouts stay in
the denominator. The public [report generator](../benchmark/report.py)
can check the structural invariants without private files. Its optional
`--audit PRIVATE_DIRECTORY --check` mode also compares the private receipts.

### Development build 0.2.0.dev0

The [transition test](../tests/test_imports.py) checks all 64 combinations
of initial and incoming formats across the eight supported profiles. The
[stdio contract test](../tests/test_mcp.py) lists the optional tool, obtains
a recommendation, changes the calibration and verifies that the same server
abstains. These are local integration tests. They do not establish voluntary
discovery by a live assistant. The source build has its own development
version to keep the original v0.1.0 package and pilot distinguishable.

## Stable v0.2.0 · Controlling the handoff

The 16-session study could not distinguish a tool that never started from a tool that started but received no calls. Codex added opt-in audit records at two separate points, when the MCP server initializes and when it processes a verifier call. The new [12-slot protocol](../benchmark/DELIVERY_PROTOCOL.md) and implementation were committed at [22e1ea8](https://github.com/Shade555/right-again/tree/22e1ea8) before launching a client.

The 12 new assignments all completed. All eight equipped servers started and none recorded a voluntary call. Standard Codex made three correct decisions, optional MCP made one, and guarded MCP made two. Every guarded proposal was a hold. Two valid deliveries were delayed. There were no unsafe first proposals for the gate to catch in that arm. An optional client proposed releasing an ambiguous delivery. That case does not count as a rescue by a different session.

Two further sessions were assisted. Only the explicitly directed session called the verifier. The tool returned a valid leap-day profile and the assistant chose to hold anyway. Both demonstrations are outside the scored set. [Inspect the first and effective decisions](DELIVERY.md).

### Decisions during development

* Archived turn metadata recovered after the first review identifies gpt-6.3-astra at high effort on the original development turns. The earlier statements about missing metadata describe what was visible when those summaries were written. There is no evidence of a per-edit effort switch in that build.
* The new delivery study held gpt-6-luna at low effort for a bounded choice among eight profiles and a hold. We used a separate deterministic parser and archive inspection for scoring. The previous comparison had shown successful low-effort migrations but had also exposed a missed settlement edit. The new false holds reinforce the need to measure lost throughput as well as prevented mistakes.
* A check of the working tree followed by a separate copy could ship different bytes. The new guard verifies a captured snapshot, prepares a package from those bytes, checks for changes again and publishes with an exclusive hard link. It never overwrites an existing destination. It cannot prevent a person from bypassing the workflow and copying files manually.
* The first timeout test found that the command returned an unhandled exception when invoked directly through the CLI test runner. It now emits a held receipt and exits 2. A missing tool, unavailable evidence, stale revision, incorrect setting or incompatible delivery cannot produce a package.
* After the comparison, Codex used a local MCP client to [discover and apply the verifier](../docs/walkthrough.md). The repeatable `guard --mcp` path performs that sequence without a second model. This is a developer-selected mode. It never changes an earlier hold, and received no credit in the model experiments.

### Verification

The Windows release checkout passed 73 tests under Python 3.12 with warnings treated as errors. The practice stress test supplied all eight candidate settings for four independent sample deliveries. It required two correct packages and rejected the remaining 30. These are contract checks. The real client study has 12 assignments. The [automated workflow](../.github/workflows/verify.yml) checks both generated reports and rebuilds the wheel on Windows and Linux.
