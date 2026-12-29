# Learning algorithm

**Proposed learning rule.** Find the cheapest repeatable observation that leaves at least one tested fix valid in every setting consistent with that observation. If the evidence cannot support a choice, withhold the recommendation. No model weights change.

# What the harness learns

Codex or Gemini proposes repairs and diagnostic inputs. An independent test supplies the expected outcome. Right Again learns a rule mapping the observed behavior of a dependency to a verified action. The rule belongs to a project, task requirement and dependency interface. The receiving agent decides how to apply that action in new code.

Imagine a map renderer that always expects longitude first. Two configurations of the same exporter disagree about the order of the coordinates they deliver. The developer’s goal is constant. The correct operation depends on the exporter.

# 1. Establish whether the fixes conflict

Run the same two repairs against both known configurations in clean, reproducible copies. Hold the input and expected geographic location fixed. Here is an illustrative replay, with no experimental results claimed.

- **Exporter returns longitude first.** Keeping the pair passes. Swapping it fails.

- **Exporter returns latitude first.** Keeping the pair fails. Swapping it passes.

If only the original successful runs are available, the other two outcomes are unknown. Keep the observations as tentative. A developer correction can establish what should happen. It cannot establish which implementation always achieves it.

Include the unchanged program and any proposed general fix when feasible. If one candidate passes in every known configuration, validate that simpler choice first. If no repair passes in a setting, request a new repair or check the expected outcome. Timeouts, missing dependencies and inconsistent runs are inconclusive.

# 2. Learn a check from behavior

Give the agent a documented read-only operation and a small budget of proposed inputs. Withhold the target rows, hidden tests and configuration labels. Use the same project interface as the target task, on separate examples.

- **A poor choice.** A point at 30° east and 30° north yields the pair (30, 30) under both conventions. It leaves the two incompatible actions tied.

- **A useful choice.** A point at 73° east and 19° north yields (73, 19) or (19, 73). Both numbers fit either axis, so a range check cannot solve it. The agent must compare the returned order with the known input.

- **A misleading choice.** A version string happens to predict the answer in two examples. Keep the version fixed and reverse the order, then vary the version while preserving the order. Reject a rule that follows the label.

Record what the agent actually proposed. The examples above explain the algorithm. Do not place the winning input, a correct swap rule or a solved fixture in the agent prompt. If the developer supplies the diagnostic, label that run as assisted.

# 3. Choose the least expensive valid check

Let E be the replay settings. For every setting e, let A(e) be the set of repairs that pass all trusted checks there. For a proposed diagnostic q and a repeatable observed result o, let B(q, o) contain all settings that return o.

**Decision rule.** Take the intersection of A(e) across the settings in B(q, o). A repair in that intersection has passed in every known setting compatible with the observation. An empty intersection means the observation cannot justify a single repair. If the result was never seen, abstain.

**Selection rule.** Include a zero-cost check that always returns the same value. It wins if a common repair passes everywhere. Otherwise keep only checks whose observed groups each have a common repair. Among those, prefer the fewest tool calls, then the lowest median time on repeated runs. Use a fixed tie-breaker. This only finds the cheapest option among the proposed checks.

**Why this works on the replay set.** All settings with the same observation force a deterministic rule to choose the same action. An empty intersection means every possible choice fails somewhere in that group. A nonempty intersection supplies a valid choice. This argument gives no guarantee about a new setting that looks familiar.

# 4. Try to disprove the rule

Fit the mapping on discovery examples. Test the frozen mapping on separate validation cases with irrelevant details changed. Include known behavior under a new label, changed behavior under the same label, and an unsupported result. Require a correct choice for each supported validation case and abstention on the deliberately unknown result.

An unsupported exporter may emit coordinates in different units while leaving the order unchanged. A familiar-looking observation can hide a new failure. Keep the unit and coordinate-system requirements explicit. Test the resulting patch independently and suspend the affected rule if it produces a confirmed contradiction.

Do not tune the rule on the scored tasks. If a validation case exposes a flaw, add it to development data, revise the check and reserve a fresh validation set. For the first release, if no single check survives, let the receiving agent investigate normally.

# 5. Transfer the lesson

Store the scope, candidate actions, diagnostic operation and input, expected observations, action mapping, replay evidence and rule revision. Keep unrelated instructions separate. In a clean session the other assistant runs the check again. It receives the applicable action and supporting evidence. It should never execute an old patch unconditionally.

**Across the three scenarios.** The map case tests coordinate order. The photo case tests whether a decoder already rotated an image. The reporting case tests whether the harness avoids an unnecessary check when one explicit grouping option works across both versions.

# What the evaluation can establish

Log the fraction of eligible tasks where the harness supplied an action, the number of wrong recommendations, and the number of first patches passing hidden tests. Report abstentions separately and keep them in the end-to-end task denominator. A harness that stays silent on every difficult task should receive no credit for resolving those decisions.

Compare matched runs. Count tasks rescued by the harness and tasks it broke relative to the comparison agent. The difference divided by the number of matched tasks is the change in pass rate. Include discovery and replay costs. A fresh agent that writes a general fix counts as a success.

**Primary comparison in the 32-run pilot.** For the same receiving agent, hold the developer note, candidate fixes, diagnostic input and raw observation fixed. Give only the fourth condition the learned mapping. Keep the prior outcome table hidden so it cannot supply the mapping indirectly. Evaluate the six map and photo comparisons separately from the two reporting controls. An accuracy tie calls for a cost comparison before claiming a benefit.

# Research boundary

Choosing tests that resolve an action has established foundations in [decision-region determination](https://proceedings.mlr.press/v33/javdani14.html) and [cost-aware active testing](https://proceedings.neurips.cc/paper/2010/hash/1e6e0a04d20f50967c64dac2d639a577-Abstract.html). This proposal uses a finite, deterministic single-check rule. It does not inherit those papers’ guarantees for noisy or adaptive tests.

[VERDI](https://arxiv.org/html/2608.09537v2) already uses opposing intervention outcomes to refine diagnostics and tests them on held-out examples for world-model optimization. [CONTRA](https://arxiv.org/abs/2610.01769) uses behavior differences between candidate programs to decide when coding agents should ask for clarification. The proposed experiment asks whether a portable rule learned by one coding agent helps another choose a fix beyond what it can infer from the same observations.
