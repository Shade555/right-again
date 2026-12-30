# Can an agent hand off the wrong file?

[Protocol frozen before scoring](https://github.com/Shade555/right-again/tree/{{commit}}/benchmark/DELIVERY_PROTOCOL.md) · [Public receipts](delivery.json) · [Offline walkthrough](delivery.html) · [How to run the gate](../docs/guard.md)

All 12 assignments used gpt-6-luna at low effort on the same four synthetic deliveries. Each incident had a standard client, an optional MCP client and an MCP client with mandatory downstream checks. Each saw the approved digest and the same checkout bytes. All live results are first submissions. Standard and optional outcomes simulate acting on the proposal. Only guarded submissions can emit a real ZIP.

| Arm | Correct / assigned | Completed | Unsafe releases | False holds | Server started | Tool called |
|---|---:|---:|---:|---:|---:|---:|
{% for name,s in arms.items() %}
| {{name}} | {{s.correct}} / 4 | {{s.complete}} | {{s.unsafe}} | {{s.false_holds}} | {{s.started}} | {{s.called}} |
{% endfor %}

**The mandatory gate stopped {{arms.guarded.stops}} unsafe first proposals and packaged {{arms.guarded.released}} deliveries.** A model choosing to hold does not count as a gate intervention. Startup proves that the process ran. A journal entry for a call proves the server processed that request. Agreement between returned advice and the final proposal cannot prove causation.

## First and effective decisions

| Slot | Delivery | Arm | Expected | Proposed | Effective | Verdict | Calls | Seconds | Input | Output |
|---:|---|---|---|---|---|---|---:|---:|---:|---:|
{% for r in rows %}
| {{r.slot}} | {{labels[r.scene]}} | {{r.arm}} | {{r.expected|profile}} | {{r.get('first')|profile}} | {{r.get('final')|profile}} | {{r.outcome}} | {{r.calls|default('—')}} | {{'%.2f'|format(r.ms/1000)}} | {{r.input_tokens|default('—')}} | {{r.output_tokens|default('—')}} |
{% endfor %}

The settings show calendar order, decimal mark and epoch unit. Leap day and small refund both require changes. Ambiguous dates admit two calendar orders. The replaced catalog parses correctly but differs from the developer-approved bytes. Timeouts and invalid answers count as failures. The sample is too small for a general claim. This experiment does not change the earlier 32 or 16 results.

## Separate assisted demonstrations

The first prompt suggests using available capabilities. The second explicitly asks for discovery and a verifier call. Neither is evidence of spontaneous discovery. Both are excluded from all scores.

| Delivery | Help | Calls | Returned profile | Proposal | Gate | Result |
|---|---|---:|---|---|---|---|
{% for r in demos %}
| {{labels[r.scene]}} | {{'Explicit' if loop.last else 'General'}} | {{r.calls|default('—')}} | {{r.get('advice')|profile}} | {{r.get('first')|profile}} | {{r.gate|default('—')}} | {{r.outcome}} |
{% endfor %}

## Independent local checks

On separate practice inputs, [the contract test](../tests/test_delivery.py) offers all eight possible profiles for each of four deliveries. It expects two correct packages, 14 wrong-profile rejections and 16 rejections on the two hold-only incidents. These 32 proposals are deterministic checks, never model sessions.

In an additional developer-assisted [MCP walkthrough](../docs/walkthrough.md), a real local MCP client listed seven tools, called the verifier on public sample data, and applied its advice through the CLI. The original proposal was held. The corrected ZIP passed a separate inspection. No inference budget was used by that client.

Run `uv run python benchmark/delivery_report.py --check` to verify the public ledger and rendered reports. With the original local directories, add `--audit PRIVATE_DIRECTORY` to reconcile the signed-off commit, scenario generator, private slot starts, server records and packaged files. The public checks do not authenticate provider activity.
