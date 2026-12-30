# Right Again

**When a previous fix starts breaking things, test what changed before reusing it.**

[![Reproduce Right Again](https://github.com/Shade555/right-again/actions/workflows/verify.yml/badge.svg)](https://github.com/Shade555/right-again/actions/workflows/verify.yml)
[Download v0.2.0](https://github.com/Shade555/right-again/releases/tag/v0.2.0) · [Watch the two-minute demo](https://github.com/Shade555/right-again/releases/download/v0.2.0/right-again-demo.mp4) · [Evidence pack](evidence/Codex-Evidence-Pack.pdf) · [Delivery study](evidence/DELIVERY.md)

A developer fixes a misplaced map pin by swapping the coordinates. The next exporter already emits longitude first. Repeating the fix moves the pin to the wrong continent.

Right Again is a local harness for Codex and Antigravity CLI. It replays conflicting corrections, learns a small check that tells them apart, and shares the verified rule across fresh sessions. The assistants propose inputs. The verifier controls what survives. Model weights stay fixed.

## Try the delivery gate

Yesterday's vendor settings can silently misread a payment. Right Again checks the proposed settings, packages the exact verified CSV and configuration together, and leaves the checkout untouched. A mismatch or an ambiguous date blocks publication.

**No installation** · Download the [offline delivery desk](https://github.com/Shade555/right-again/releases/download/v0.2.0/right-again-delivery.html) and open the saved HTML. Compare the original settings with the verified handoff.

**Run it locally** · Start from the extracted source with Python 3.12 and uv. These PowerShell commands run a local MCP client without a model account. Use a new output filename for each run.

```powershell
uv sync --locked
Set-Location examples/clearinghouse
uv run right-again bind --setting unknown
uv run right-again imports --learn
uv run right-again guard --mcp --out "$env:TEMP/clearing-local.zip"
```

The CLI discovers the local verifier, requests settings and rechecks them before writing the ZIP. For a live model proposal, replace `--mcp` with `--codex` and choose a different destination. That option uses your signed-in allowance. [The walkthrough](docs/guard.md) also covers proposals from stdin and using the gate in a release job.

**What happened in live use** · On four fresh incidents, standard Codex made three correct decisions, optional MCP made one and guarded MCP made two. All four guarded sessions proposed a hold, including both valid batches. None of the eight equipped sessions called the verifier voluntarily. The automatic local MCP command above is a separate, tested workflow. See [all 12 assignments](evidence/DELIVERY.md) and the [assisted walkthrough](docs/walkthrough.md).

Return to the repository root before starting another example.

![Recorded dashboard showing three verified lessons and the 32-session pilot](evidence/dashboard.png)

## Check a real configuration file

The partner import checker was first evaluated in a [16-session Codex comparison](evidence/FIELD.md). The v0.1.0 release and its 32-session pilot remain unchanged.

**What we learned** · Standard Codex passed 5 of 6 repairs. Codex with the tool installed passed 4 of 6. Neither arm changed either mixed batch. No recognized call appeared in the seven completed equipped sessions. For a required check, use the independent command below. The study measured voluntary use only.

Download the [offline import lab](https://raw.githubusercontent.com/Shade555/right-again/main/evidence/field-study.html) and open the saved HTML file. Switch between three deliveries to see when to keep, change or withhold a repair. The practice panels are separate from the recorded live results below them.

For a local check, start at the repository root with Python 3.12 and uv.

```sh
uv sync --locked
cd examples/clearinghouse
uv run right-again bind --setting unknown
uv run right-again imports --learn
uv run right-again imports
```

The example changes date order, decimal separator and epoch units. Review the proposed values before editing. Run `uv run right-again imports --check` to block a mismatched or uncertain delivery. This works even if an assistant never calls MCP. See [the complete walkthrough](docs/imports.md) for the file format, viewer and automation steps. Return to the repository root before running the other examples.

## Try it in a minute

The fastest option is to download **right-again-results.html** from the [release](https://github.com/Shade555/right-again/releases/latest) and open it in a browser. Switch between Initial, Switched and Unsupported. Expand any benchmark cell to inspect the first recognized patch. This is an offline replay of the recorded pilot.

For a fresh local run, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and use a shell in the extracted source folder. No model account or GPU is needed for practice.

```sh
uv sync --locked --python 3.12
uv sync --locked --project examples/pandas2 --python 3.12
uv sync --locked --project examples/pandas3 --python 3.12
uv run right-again demo --export practice.html
uv run right-again view --practice
```

Open [127.0.0.1:8765](http://127.0.0.1:8765). Stop the local viewer with Ctrl+C. A fresh practice store shows zero scored sessions by design. The source checkout includes the separate [recorded pilot](evidence/replay.html). To run only the map case, omit the pandas setup and use `uv run right-again demo --case maps`.

## What happened in the live handoffs

| Teacher | Diagnostic chosen by the client | Receiver in a fresh session | Recorded decision |
|---|---|---|---|
| Codex | Project 37° east, 12° south | Gemini saw (-12, 37) | Swap the axes |
| Gemini | Decode an EXIF 6 JPEG | Codex saw the original corner order | Apply orientation |
| Codex | Check categorical grouping | Both pandas environments | Explicitly include empty groups, skip further checks |

The learner first looks for a repair that passes everywhere. Otherwise it groups environments by repeated observations. A recommendation must pass for every member of its group. A separate validation run can reject the mapping. Unsupported settings abstain. A developer dispute or confirmed contradiction suspends reuse.

## What the pilot showed

There were **32 live sessions** across two clients and four conditions. Each assistant supplied one constrained Python expression for a route, contact sheet or report. The scorer matched the syntax to reviewed operations and ran hidden checks. This bounded format avoids executing arbitrary model text.

| Evidence provided | Primary tasks passed | Reporting controls passed |
|---|---:|---:|
| A · No memory | 4 / 6 | 2 / 2 |
| B · Developer note | 2 / 6 | 2 / 2 |
| C · Note, candidates and raw observation | 0 / 6 | 2 / 2 |
| D · Same evidence plus learned mapping | 4 / 6 | 2 / 2 |

D rescued four C failures and tied on two failures. **D tied the no-memory baseline overall**, with one rescue and one regression. Two C photo responses fell outside the accepted syntax. The pilot demonstrates cross-client transfer and a difference from raw evidence on these examples. It does not establish a general accuracy gain. Read the [protocol](benchmark/PROTOCOL.md), [sanitized ledger](evidence/pilot.json) and [limitations](evidence/LOG.md).

## Teach your own check

```sh
uv run right-again bind --setting alpha
uv run right-again correct maps keep
uv run right-again teach maps project 30 30
uv run right-again teach maps project 73 19
uv run right-again recall maps
uv run right-again bind --setting beta
uv run right-again recall maps
uv run right-again bind --setting unknown
uv run right-again recall maps
```

Equal coordinates leave the actions tied. The second input separates them. The last three decisions should be keep, swap, abstain. Use `right-again view` via uv to inspect evidence. Use `right-again retire maps REVISION` to withdraw a rule. A later recommendation requires fresh validation.

## Connect the assistants

[Host setup and removal](docs/hosts.md) covers project binding, six standard MCP tools, the optional delivery checker, hook trust, temporary Antigravity registration and the two-way test. Model calls consume the signed-in account's allowance. All CI and practice commands run without provider credentials.

## Scope and safety

* One user, one machine, three registered fixture interfaces and a CSV/TOML import contract. Other tasks require reviewed adapters. Model weights stay fixed.
* The service accepts bounded operations and registered action IDs. The fixture worker uses isolated Python, a temporary directory, a short timeout and an environment allowlist. It is **not** an OS security boundary for arbitrary code.
* The SQLite journal lives outside the project under `~/.right-again` by default. Set `RIGHT_AGAIN_HOME` to another private directory before binding. A second root needs an explicit project ID. The viewer binds only to loopback.
* A hook records selected metadata and hashed identifiers. A hook message alone can never certify a lesson. Full provider conversations and private evaluation inputs stay out of Git.
* To remove a binding and its journal, use `uv run right-again doctor`, then `uv run right-again purge PROJECT_ID`. This affects every linked root. Pilot files remain separate. Remove local registrations first. The uv environments can be discarded after use.

## Build and inspect

```sh
uv run ruff check .
uv run ruff format --check .
uv run pytest -q
uv run python benchmark/report.py --check
uv run python benchmark/delivery_report.py --check
uv build
```

The package lives in [src/right_again](src/right_again). See the [learning rule](docs/learning.md), [original architecture](docs/blueprint.md), [build record](evidence/LOG.md) and [automated replay](.github/workflows/verify.yml). The research question is narrower than a claim of priority. Relevant precedents include [decision-region determination](https://proceedings.mlr.press/v33/javdani14.html), [VERDI](https://arxiv.org/html/2608.09537v2) and [COUNTERMEM](https://arxiv.org/abs/2609.31874).
