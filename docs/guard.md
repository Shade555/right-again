# Only ship the verified files

A release job should consume a configuration and data together. A check on a working directory followed by a separate copy can pick up different bytes. Right Again snapshots the reviewed profile history, incoming batch and existing configuration, checks the proposal and packages the exact verified inputs. A mismatch, conflicting rows or changed inputs block publication.

## Try it locally with no model

From the source root, use Python 3.12 and uv. The commands assume a fresh filename in a directory outside the project. Review the [sample history](../examples/clearinghouse/history.csv) first.

```powershell
uv sync --locked
Set-Location examples/clearinghouse
uv run right-again bind --setting unknown
uv run right-again imports --learn
$target = Join-Path $env:TEMP "clearing-sample.zip"
'{"decision":"release","date_order":"DMY","decimal":"comma","clock":"seconds"}' | uv run right-again guard --out $target
```

The old settings disagree with the batch. The command exits 1 without writing a ZIP. Try the matching proposal in the same shell.

```powershell
'{"decision":"release","date_order":"MDY","decimal":"point","clock":"milliseconds"}' | uv run right-again guard --out $target
Get-FileHash -LiteralPath $target
```

A successful receipt includes the archive SHA-256 and calibration revision. Compare the digest before handing off the file. The ZIP contains only incoming.csv and partner.toml. The original checkout remains unchanged. To repeat, pick another filename.

On Linux or macOS use the same JSON and pipe it with `printf '%s' '…'` into `uv run right-again guard --out /tmp/clearing-sample.zip`. The parent directory must exist and support hard links. Publication refuses an existing destination.

## Run the verified path through local MCP

For an automated job with no model, choose the local tool as the proposal source. This was added after the study. It is a separate mode and never replaces a client's explicit hold.

```powershell
uv run right-again guard --mcp --out "$env:TEMP/clearing-local.zip"
```

The command starts the installed stdio server, lists its capabilities and calls `inspect_imports`. A structured recommendation becomes a proposal. The gate rechecks it against the pinned inputs before publishing. An abstention, missing tool, unavailable process or changed evidence blocks delivery. The CLI never attempts a live model call in this mode.

## Use Codex for the proposal

The following command spends one signed-in CLI session and provides the assistant a temporary copy of the three files plus the approved history digest. Use only authorized data. The local sample is synthetic. For Windows npm installations, set RIGHT_AGAIN_CODEX to the native Codex executable if the shim cannot launch.

```powershell
uv run right-again guard --codex --effort low --out "$env:TEMP/clearing-codex.zip"
```

Codex gets a read-only checkout and an optional MCP verifier. It returns one structured proposal. Even if it never calls the verifier, the downstream gate runs for every release proposal. The client can explicitly hold a delivery. A hold cannot turn into an automatic release. The default model is gpt-6-luna. Both low and high effort are available. The timeout is 180 seconds. No client call is made unless you request `--codex`.

## Deployment contract

* Bind and calibrate in a trusted step before accepting a proposed delivery. Never relearn the catalog from untrusted changes. Keep the external journal private and retain the original binding.
* Fail the job on **any nonzero exit**. Only consume the new ZIP from a successful invocation. A previous archive at the same name must never be treated as this run's output. Use a fresh path per job. Protect the destination and journal against concurrent writers.
* The CLI expects exactly one object on standard input. A hold uses `{"decision":"hold"}`. A release must supply the three exact enum values as in the example. Duplicate keys, extra fields and executable instructions are invalid. End the input after the object.
* No partner code runs inside the gate. It verifies the [registered CSV/TOML contract](imports.md). Review unrelated settings, including routing, separately. They are preserved from the source. This command neither uploads data nor modifies a live service. It can enforce delivery only where the downstream job requires its output.
* The read-only viewer never creates packages. Audit mode in the study records only tool startup and checked decisions in private state. No command output or raw model response belongs in a public release.
