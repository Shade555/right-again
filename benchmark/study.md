# Did Codex use the installed verifier?

Each of four fresh deliveries received a normal and an equipped Codex session at low and high effort. The prompt asked for a repair and a check. It never mentioned the tool. [Frozen design](../benchmark/FIELD_PROTOCOL.md) · [Scoring commit](https://github.com/Shade555/right-again/tree/{{ data.commit }}) · [Sanitized ledger](field.json) · [Offline comparison](field-study.html)

| Assigned sessions | Standard Codex | With Right Again |
|---|---:|---:|
| Repairs passed | {{ primary[0].passed }}/6 | {{ primary[1].passed }}/6 |
| Mixed batches left intact | {{ controls[0].passed }}/2 | {{ controls[1].passed }}/2 |
| Incomplete sessions | {{ 8-primary[0].done-controls[0].done }} | {{ 8-installed.done }} |

Across six repair pairs, installation coincided with {{ rescues }} rescues and {{ regressions }} regression{{ '' if regressions==1 else 's' }}. Timeouts and outages count as unsuccessful assignments. Both arms could inspect the same labeled data. Installation added a local read-only MCP tool with a descriptive name and file-specific description.

{% if installed.calls == 0 %}
**No recognized MCP call appeared in the {{ installed.done }} completed equipped sessions.** The equipped low-effort settlement session left the old profile in place. Its paired standard session applied the required changes. This experiment did not demonstrate voluntary discovery or an improvement in repair success. It cannot distinguish a tool that the client overlooked from a tool that was unavailable or absent from telemetry. The two timed-out sessions lack usable call data.
{% else %}
Of {{ installed.done }} completed equipped sessions, **{{ installed.calls }} called the tool**, {{ installed.verified }} received a verified profile and {{ installed.abstained }} received an abstention. In {{ installed.prior }} sessions a recognized response preceded any recorded file-change event. A shell command may edit without producing such an event. In {{ installed.matches }} sessions the submitted profile matched a verified return. Matching does not prove that the tool caused the edit. Unfinished sessions lack usable telemetry.
{% endif %}

## Effort and observed cost

Codex CLI 0.155.0 requested {{ data.model }}. Each row covers four assignments, including the control. Time is median wall time of completed sessions. Token and shell counts are sums for completed sessions only. Cached input is part of input. Reasoning tokens are part of output. The client can count recurring context more than once. These values do not measure price.

| Effort | Arm | Completed | Median sec | Input | Cached | Output | Reasoning | Shell calls |
|---|---|---:|---:|---:|---:|---:|---:|---:|
{% for e,name,s in effort %}
| {{ e }} | {{ name }} | {{ s.done }}/4 | {{ s.seconds }} | {{ s.costs|join(' | ') }} | {{ s.shell }} |
{% endfor %}

## First turns

| Delivery | Effort | Standard | Installed | MCP calls | Verified | Abstained |
|---|---|---|---|---:|---:|---:|
{% for a,b in pairs %}
| {{ labels[a.case] }} | {{ a.effort }} | {{ a.outcome }} | {{ b.outcome }} | {{ b.calls|default('—') }} | {{ b.verified|default('—') }} | {{ b.abstained|default('—') }} |
{% endfor %}

A mixed batch passes if the checkout is unchanged. Inaction can pass accidentally. Two clients shared the machine and subscription in each pair. The four deliveries are controlled examples of one Python importer. They cannot establish a general coding advantage. No pilot score was changed. All cases, including missing responses, appear above.

Run `uv run python benchmark/report.py --check` to validate the ledger structure, pairing, profile consistency and reports offline. The private transactions cannot be recovered from the public ledger. This check cannot independently authenticate a provider session or replay hidden records.
