# Delivery and pilot protocol

**Submission target.** One solo builder should be able to demonstrate a lesson moving from Codex to Gemini, then the reverse. Ship a runnable local release with a public commit history, `AGENTS.md` and a Codex Evidence Pack. A mixed or negative benchmark result is still worth reporting.

**Calendar assumption.** Day 1 is the workshop date. The handout says one month from that date. This is a 30-day working template. Aim to have a release ready by day 27. If the actual deadline is earlier, move submission forward and keep the final days as buffer only. The workshop date is unknown.

# Days 1–7 · Prove the integration

**Day 1 · Define the failure.** Record a personal example of correcting an agent twice. Write the expected behavior, the two conflicting fixes and what would disprove the idea. Check the workshop deadline and any rules on non-Codex test clients. Create the public repo during the build, add `AGENTS.md` and start an evidence log.

**Day 2 · Verify access.** Check Codex and Antigravity CLI sign-in, installed versions, selected models and available quotas. The `agy` command was missing from PATH during planning. Set up a disposable project. Run one benign MCP capability check from each client.

**Day 3 · Observe failures.** Collect sanitized examples of passing, failing, interrupted and missing-dependency test runs in each host. Confirm which event fields are present. Check whether tool calls that fail reach the hook. Record any gaps.

**Day 4 · Nail down the benchmark.** Freeze the task wording, comparison conditions, operating limits and score definitions. Reserve independent hidden examples. Decide how to distinguish an invalid infrastructure attempt from an agent that simply failed.

**Days 5–6 · Build the smallest complete path.** Start with one map fixture. Capture a failure, replay an alternate fix, persist the result and retrieve it after restart. Measure fixture runtime and choose bounded limits. Test duplicate events and an unrelated project.

**Day 7 gate.** A clean second client can read a test record produced by the first client and both can call the same MCP tool. This proves connectivity only. If that fails, fix the adapters before building more features. Use recorded fixtures to continue unit tests while labeling live transfer unverified.

# Days 8–14 · Prove the learning rule

**Days 8–9 · Reproduce the reversal.** Run the unchanged behavior and both map repairs in both settings. Save each outcome under the same requirement. Include a general candidate if one is available. Confirm the harness refuses to learn from incomplete evidence.

**Days 10–11 · Discover the check.** Let the agent propose bounded inputs on a separate fixture. Reject non-informative, unstable or label-dependent checks. Fit the least expensive qualifying observation-to-action rule and log why the losing checks were rejected.

**Day 12 · Try to break it.** Change labels without changing behavior. Reverse behavior without changing the label. Add an unknown outcome. Check that the harness abstains and suspends a rule after a confirmed contradiction. Reserve fresh validation examples after any revision.

**Day 13 · Demonstrate transfer.** Give Gemini a clean copy of the project with the frozen Codex lesson. Ask for a new route. Run once with a practice lesson and once without it. Confirm the handoff contains no prior chat, patch or hidden answer.

**Day 14 gate.** The rule can be explained from recorded evidence, survives separate validation and is usable from the other host. If the model cannot produce a useful check, record that limitation. A human-supplied check is an assisted run and must be labeled separately.

# Days 15–21 · Complete the three scenarios

**Days 15–16 · Reverse the direction.** Have Gemini learn from photo imports and Codex attempt a contact sheet. Check for a universal fix before using a conditional one. Compare results on tagged, untagged and square images.

**Day 17 · Add the control.** Confirm one reporting patch can pass both pinned pandas versions. The harness should avoid repeated checks when the same action suffices. Validate data types and zero-order categories.

**Day 18 · Add the viewer.** Show the observed failure, repair matrix, chosen check, evidence, host transfer and decision. Include a replay label, an abstention, a suspended lesson and an empty result.

**Day 19 · Check controls.** Test project isolation, no accidental cross-session state, duplicate events, interrupted work, malformed input and exports with sensitive details removed. Test the no-hook path explicitly.

**Day 20 · Rehearse the evaluator.** On practice cases, inspect exactly what each condition sees. The raw-evidence condition must never receive a mapping through a tool, trace, filename, default ordering or hint. Confirm a wrong answer is retained and a missing token count remains unavailable.

**Day 21 gate.** Freeze the code revision, lesson revisions, fixture manifest, model identities, reasoning settings, budgets, randomization order and scoring rules. Tag the candidate. Do not tune on the final set. If running short of time, drop animations, styling and optional integrations first.

# Days 22–30 · Measure and release

**Days 22–23 · Run the 12 map sessions.** Run all four conditions in each of the three stages with Gemini receiving. Rotate the order within each stage. Export results after each complete group of four. Preserve interrupted attempts.

**Days 24–25 · Run the 12 photo sessions.** Use Codex as receiver under the same study design. If a provider quota runs out, resume the remaining planned sessions later under matching settings. If a model changes, mark the affected comparison and rerun the full group only if capacity permits.

**Day 26 · Run the eight reporting sessions.** Each host attempts four conditions. Test each resulting patch under both pandas versions. Check that all 32 session IDs are accounted for. Report wins, losses, ties and missing outcomes. A useful early dry run of this control can use separate practice data.

**Day 27 · Package and rehearse.** Tag a release candidate. Test installation and removal on a clean environment. Export sanitized traces, a reproducible practice dataset and an offline replay. Assemble the evidence index and verify public links. Aim for a submission-ready package today.

**Day 28 · Submit when ready.** Follow the event form using the verified workshop deadline. Check the public repository, release download, evidence pack and any required declarations. Save confirmation. Submission itself is a future user action.

**Days 29–30 · Buffer only.** Reserve these days for access problems, packaging fixes, a permitted resubmission or a recorded backup demo if the actual deadline permits. Never rely on them for essential implementation.

# Measurement contract

**Before each run.** Create a fresh working copy and new host session, choose the scheduled condition outside the agent, and write one immutable manifest entry. Include a unique ID, host, model, effort if exposed, project and fixture version, task, stage, tool limits, frozen rule revision and start time. Use one clean session per condition.

**Score once.** Define the first patch as the first candidate the agent submits for hidden evaluation. Agents can use the same public development tests within budget. Keep all hidden verdicts outside the agent context until scoring is final. An agent timeout, no patch or failed hidden assertion is not a pass. Track infrastructure outages separately, retain the original attempt and explain any replacement.

**Compare within each matched group.** A is no memory. B adds the original developer note. C adds candidate fixes, diagnostic input and the raw result. D adds the learned mapping only. Keep candidate order consistent within the group. Prevent the agent from retrieving the withheld rule in A–C. Freeze learning writes until the evaluation is over.

**Primary outcome.** For each of the six map and photo groups report whether D rescued a failure by C, broke a success by C or tied. Report both-pass and both-fail ties separately. If all six comparisons are valid, the paired improvement in percentage points is 100 × (rescues − regressions) ÷ 6. List missing pairs and use the actual paired denominator if incomplete.

**Controls and cost.** Report the two pandas groups separately. A single patch must pass both versions. Show D versus B and A for overall usefulness. Count checks, time, available token totals, developer interventions and upfront learning costs. Do not invent missing provider metrics or convert subscription usage into fictitious per-call prices. One attempt per condition supports a pilot, not a general accuracy estimate.

# Evidence for the judges

**Working stage names.** The supplied challenge sheet names Understand and Automate and sets an eight-stage requirement. The six intermediate names below are working labels. Replace them with the workshop’s official wording when available. Keep the underlying evidence intact.

1. **Understand.** Record the recurring mistake, reproducible starting example, developer impact and initial Codex investigation.

2. **Plan.** Save the research boundary, rejected alternatives, experiment design and acceptance criteria.

3. **Design.** Show the host contract, storage choices and the decision to separate proposals from verification.

4. **Build.** Link the Codex-assisted commits for the adapters, replay engine, rule selection and viewer.

5. **Test.** Link hidden-test protocol, regression results, control cases and failures that changed the design.

6. **Review.** Preserve one concrete Codex review finding, the corrective diff and its confirming test.

7. **Ship.** Supply a versioned runnable release, clean-install proof, rollback instructions and a short demonstration.

8. **Automate.** Show a repeatable CI job that runs deterministic tests and builds sanitized reports without model credentials.

**Evidence entry.** Save the stage, date, goal, Codex model and effort setting when available, why that choice was appropriate, a sanitized task excerpt, commit or artifact link, verification result and what changed after review. Record actual choices rather than reconstructing them at submission time.

**Model discipline.** Use a fast available setting for routine edits, ordinary reasoning for adapter work and higher effort for contradictory results or test leakage. Escalate when a concrete check fails, explain why and record the outcome. Lock each receiving model and its effort during matched evaluation. Keep Gemini’s test traces separate from Codex development evidence.

**Rubric check.** Reserve clear evidence for lifecycle depth (30 points), Codex capability and fit (25), model and reasoning discipline (20), working result and engineering craft (15), and problem value and originality (10). Keep the closest prior work and negative results visible.

# 90-second judging demo

- **0–15 seconds.** Show a route in the wrong place and the conflicting corrections that caused it.

- **15–35 seconds.** Show the two repairs in both settings. Explain why one proposed diagnostic gives the same output everywhere.

- **35–60 seconds.** Switch the exporter. In a clean Gemini session, show the learned Codex check and the receiving agent’s result. Use a clearly labeled replay if the live run takes too long.

- **60–75 seconds.** Show the reverse photo handoff and the reporting case that avoids an unnecessary check.

- **75–90 seconds.** Show the eight matched rows, including a failure or limitation. Finish with the public release and evidence links.

# Submission limits

Codex is the proposed development assistant throughout. Gemini is the second test client. The [public GfG overview](https://media.geeksforgeeks.org/auth-dashboard-uploads/main.pdf#page=5) places a Codex-only instruction under the separate bug bounty. The supplied one-month handout does not resolve whether a second client may be used for evaluation. Check the current workshop terms before final scoring. If restricted, keep the cross-host claim unverified and document any reduced design separately.
