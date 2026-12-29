# Right Again implementation plan

Original planning snapshot. For actual progress see the evidence log.

**First milestone.** Codex learns a condition from a failed map import. A fresh Gemini session uses that condition on a route without reading the old conversation or patch. Changing the exporter back should revive the earlier fix. This is a proposed design. No integrations or experiments have run.

# 1. Scope and architecture

Build one local Python package with four entry points for setup, MCP service, hook capture and a read-only dashboard. Each host starts its own stdio service. A short-lived hook records selected events. A shared store persists verified lessons after the processes exit. The user keeps using their existing assistant.

**Bound the first release.** One machine, one user, two hosts and three reproducible Python examples. The core handles actions, checks and evidence generically. Each supported project supplies a small adapter describing the dependency operations and trusted tests it can run. Compatibility with arbitrary repositories remains a future question.

**Ownership.** The assistant proposes fixes and experiment inputs. The harness controls replay, validation and recall. A separate evaluator owns the hidden tests and final scores. The dashboard reads sanitized records. Neither agent can promote its own idea by declaring it correct.

## Proposed technology choices

- Use Python 3.12, a pinned [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) with stdio transport, Pydantic for strict input schemas and Typer for local commands. Freeze a tested package lock after both hosts can call the same tool.

- Use [SQLite](https://docs.python.org/3/library/sqlite3.html) with short transactions and project-scoped keys. Keep fixtures and larger evidence files in local directories outside the checkout. Start with exact project, interface and intent matches. Add semantic retrieval only if measured misses justify it.

- Use FastAPI with server-rendered Jinja templates, CSS and minimal JavaScript. Serve the viewer locally on loopback. Refresh the active trace every two seconds. A static, sanitized replay should work offline without model access.

- Use pytest for contracts and integration tests. Pin pyproj, opencv-python-headless and Pillow in the main fixture environment. Use separate locked environments for pandas 2.x and 3.x. Test on Windows first, then a clean Linux runner. CI should replay recorded fixtures without paid model calls.

## Proposed repository layout

```text
right-again/
  AGENTS.md                 Codex scope, tests and evidence rules
  README.md                 Install, demo, limits and uninstall
  pyproject.toml            Package and CLI entry points
  uv.lock                   Reproducible base environment
  src/right_again/
    cli.py                  Setup, checks and local review
    hosts/                  Codex and Antigravity adapters
    mcp_server/             Typed tools and protocol responses
    core/                   Replay, selection and validation
    storage/                SQLite schema, migrations and revisions
    runner/                 Fixture isolation and limits
    viewer/                 Read-only routes, templates and styles
  examples/                 Maps, photos and reporting projects
  benchmark/                Protocol, condition filters and scoring
  tests/                    Unit, integration and host contracts
  docs/                     Design decisions and demo instructions
  evidence/                 Only reviewed, sanitized exports
```

Hidden fixtures, private traces, raw databases, account credentials and local host configuration stay outside the public repository. Publish a separate practice set and scoring instructions. Release the frozen evaluation cases after scoring if licensing permits, and mark them as public for future work.

# 2. End-to-end flow

1. **Bind the project.** Associate approved working directories with one local project identifier. A fresh copy needs an explicit binding to the same project. Never infer trust from the folder name. Resolve scope from the local registration before serving any request.

2. **Capture evidence.** A hook sees an eligible test call and the adapter emits a normalized event. The assistant can add a correction through MCP. Queue long work for the next bounded tool call. A slow or unavailable collector must leave the host’s original output intact.

3. **Confirm the problem.** Repeat the failing assertion on a clean fixture. Check the proposed repair against the same expected result and regression suite. Store inconclusive outcomes separately. A conflicting user instruction pauses that candidate for clarification.

4. **Learn the condition.** Replay the old fix, new fix and unchanged behavior in both environments. Look for a common fix first. Otherwise compare small checks, choose one that distinguishes the required actions, and validate on separate examples. The detailed rule is in [Learning algorithm](learning.md).

5. **Recall in a fresh session.** The project instructions ask the assistant to consult Right Again before editing a supported interface. Match the task scope, run the verified check on the receiving system and return an action with the observation that supports it. The host writes its own patch.

6. **Verify the outcome.** A separate test runner checks the patch. Record the decision and result. In ordinary use a reproducible contradiction suspends the affected rule. During evaluation the store stays frozen and contradictions go to a separate log for analysis afterward.

# 3. Host contracts

**Codex.** Use a trusted project’s `.codex/config.toml` for the MCP server and `.codex/hooks.json` for matched `PostToolUse` events. Record `session_id`, `tool_use_id`, the tool name and selected fields from `tool_response`. A nonzero shell exit is evidence to inspect. [MCP configuration](https://developers.openai.com/codex/mcp/) and [hook reference](https://developers.openai.com/codex/hooks/).

**Antigravity CLI.** Register the local server through `agy mcp` and use workspace `.agents/hooks.json`. Read the `PostToolUse` payload through `toolCall.id`, `toolCall.name`, `result` and optional `error`. Discover actual shell tool names in a practice run. Leave the output unchanged. [MCP configuration](https://antigravity.google/docs/mcp/) and [hook reference](https://antigravity.google/docs/hooks/?tab=cli).

**Setup contract.** The proposed `right-again doctor` reports binary visibility, adapter versions, project binding, hook delivery and MCP readiness separately. Setup should preview config changes, preserve existing entries, and offer removal of only its own registrations. Never print credentials or change the user’s default model.

**Degraded behavior.** If the host lacks hook access, MCP tools can still run checks when the agent calls them. Label such runs as partial coverage. If the host cannot call MCP, pause its scored runs. A recorded replay remains a demonstration and must never be scored as a live run.

## Proposed MCP tools

Use typed data and bounded results. Derive project identity from the local server binding. Every write receives a unique request identifier. Repeated requests return the original result. Benchmark conditions are assigned outside the agent and cannot be changed through these tools.

- `inspect_failure(event_id)` returns the assertion, fixture reference, sanitized observation and run status. If the event was missed, a developer can start from a registered test instead.

- `submit_correction(case_id, intent, action_ref)` records the intended outcome and a proposed action. A developer note and an assistant proposal retain distinct sources.

- `replay_case(case_id, action_refs, fixture_refs)` returns an outcome matrix and evidence IDs from approved fixtures. The caller cannot supply verdicts, shell commands or hidden tests.

- `evaluate_check(case_id, operation, input)` invokes an allowed operation on independent fixtures. It returns normalized observations, repeatability and cost. Selection and promotion happen inside the verifier after its validation gates pass.

- `recall_lesson(interface, intent)` returns a verified recommendation, a common fix, or an explicit reason to abstain. It includes the rule revision and current observation when available. In benchmark mode a separate filter exposes only the assigned condition.

- `report_outcome(run_id, artifact_ref)` links the host’s attempted repair to a fresh independent verification. It cannot mark a run passed. A reviewer can retire a lesson through a separate local command.

# 4. What persists

Keep the first schema small. One project may have many cases, each with multiple episodes and immutable rule revisions. Store UTC time, schema version and provenance on every record. Use explicit foreign keys and uniqueness checks. Never index a lesson globally by default.

- **Project** stores an opaque ID, approved roots, allowed operations, adapter version and fixture manifests. A new checkout is separate until a developer links it.

- **Event** stores host, session, tool call, run identifier, test identifier, exit category and a redacted excerpt. Deduplicate native events by host, session and call ID. Use the harness run ID to join a hook with an MCP invocation. Leave unmatched events unverified.

- **Case and episode** bind an intent and interface to a reproducible setting, input reference, expected outcome, candidate action and one of pass, assertion failure, inconclusive or interrupted. Store the original and repaired snapshots by reference.

- **Check** stores the permitted operation, bounded input, observation format, repeat results, measured tool calls and elapsed time. Keep a separate check that makes no tool call for common fixes.

- **Lesson revision** stores scope, action references, check, result-to-action mapping, validation evidence, status, predecessor and reason for change. Only one revision per scope may be active. A failed revision remains available for review.

- **Evaluation run** stores case, stage, assigned condition, receiver, model, effort, fixture version, decision, first submitted patch reference, independent verdict, elapsed time, counters and missing-data reasons. Keep this ledger outside the model’s view.

## Admission and invalidation

Start as a candidate. Confirm the replay before checking an independent validation set. Activate only after validation. If evidence is missing or unstable, leave the candidate pending. Explicit retirement, a changed dependency contract or a verified counterexample stops reuse. A replacement must pass the same gates. A failed check or unfamiliar observation yields no recommendation.

Write evidence and the active revision pointer atomically. Use a short bounded retry for busy storage. If writes still fail, return a visible degraded status. A host can keep coding, but no experience is called verified until its evidence is safely stored.

## Limits for the first release

Use registered local fixture operations. Proposed starting limits are five candidate inputs per conflict, two observations per setting, ten seconds per check, and sixty seconds per replay batch. A timeout is inconclusive. Measure real duration on day 6 and freeze final limits before evaluation.

Run candidate patches only in disposable workspaces with no credentials, no host database and no network access. Keep the verifier and expected outputs outside the writable fixture. A temporary directory alone does not isolate arbitrary code. If isolation cannot be enforced, allow only reviewed fixture routines and require manual review for new executable code.

Keep only selected test metadata and redacted notes. Exclude transcripts, prompts unrelated to the correction, environment variables and secrets. Do not execute commands embedded in remembered text. Reject unexpected fields and unregistered paths. The viewer escapes all captured output. Provide local deletion and a preview of every public export.

# 5. Three fixture contracts

**Maps.** Start with a fixed projected input interface and output in geographic coordinates. Use two controlled configurations of a pyproj exporter, including its axis-order option. The expected location comes from an independently checked reference. Teach on single pins. Score a route with unseen points and both axis values in valid ranges. A point with equal coordinates is an intentional weak check. [pyproj reference](https://pyproj4.github.io/pyproj/stable/api/transformer.html).

**Photos.** Use small synthetic JPEGs with distinctive corners and EXIF metadata. Exercise a decoder that respects orientation and one that ignores it. Teach on a single import and score a contact sheet. Verify corner positions and orientation independently of the candidate code. Include a square image, a 180-degree rotation and an untagged control. Count an idempotent general fix as a win. [OpenCV flags](https://raw.githubusercontent.com/opencv/opencv/4.x/modules/imgcodecs/include/opencv2/imgcodecs.hpp) and [Pillow orientation handling](https://pillow.readthedocs.io/en/stable/reference/ImageOps.html#PIL.ImageOps.exif_transpose).

**Reports.** Declare a categorical region with a region that has no orders. Require that all regions appear exactly once, including zero counts. Test each submitted patch under pinned pre-3.0 and 3.x pandas environments. A common fix such as an explicit grouping choice should pass both. A check that only discovers the installed version wastes effort in this case. [pandas groupby](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html).

Keep separate discovery, validation and scored fixtures for all three cases. Randomize irrelevant labels and paths. Give every condition identical legitimate access to the project. Never hide a simpler working solution just to make the harness look useful. These controlled reproductions do not establish performance on arbitrary repositories.

# 6. What the judge sees

**Run view.** At the top show the project, receiving agent, stage and whether the trace is live, a recorded replay or an illustration. Show the requested outcome beside the original failure. The central panel compares each fix in each environment. Beneath it, show what the diagnostic returned and why the harness recommended a fix or abstained.

**Lesson view.** Show the two alternatives, validation history, last confirmed use, scope and current revision. Let the developer view a sanitized diff and a retirement instruction. Keep the viewer read-only. If a rule is suspended, show the counterexample and suppress the suggestion.

**Benchmark view.** Display all eight matched cases as rows and the four conditions as columns. Let a judge inspect the first-patch verdict and tool cost. Show wins, losses, unchanged outcomes and missing runs with text labels. Never color an unfinished run as a failure or report an unavailable token count as zero.

**Accessibility.** Provide keyboard navigation, visible focus and textual verdicts. Stack the evidence panels on narrow screens. Use a table for exact comparisons. Clearly distinguish no event, pending validation, verified, abstained, suspended and failed integration.

# 7. Definition of done

- Each host observes one passing test and one failed assertion, records them once, and keeps an interruption or missing dependency out of the verified store. A restart does not lose a lesson. A different project cannot retrieve it.

- Automated tests cover a repair that works everywhere, opposite fixes, a useless probe, an ambiguous result, a failed validation, duplicate events, conflicting updates, revocation, timeout and no available historical environment.

- A clean receiving session can use the other host’s frozen lesson in both directions. Verify that the same raw evidence reaches the two matching conditions and that only the final condition receives the mapping.

- Complete and account for all 32 planned live sessions. Preserve actual losses and ties. An incomplete pilot is labeled as such. A second person should be able to install the package, run a practice fixture and open a recorded trace using the release instructions.

- Deliver the public repository, runnable release and evidence pack. Keep a frank account of limits, including manual interventions, unavailable usage fields and any host that failed compatibility checks.
