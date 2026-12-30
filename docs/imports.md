# Verify a partner delivery

A vendor reuses the same columns across exporters. A date such as 03/07 can mean two different days. Repeating a previous fix or trusting the first row can silently change a settlement.

## Try the sample without a model

Start in a source checkout on main. The original v0.1.0 package predates this command. Run these commands in the same shell.

```sh
uv sync --locked
cd examples/clearinghouse
uv run right-again bind --setting unknown
uv run right-again imports --learn
uv run right-again imports
uv run right-again view
```

Visit [the local viewer](http://127.0.0.1:8765) and look for **Partner delivery**. The three practice fixtures and their pilot counter are separate. Stop the server with Ctrl+C. The setting flag belongs to those fixtures. It never selects a partner profile.

In a disposable copy of the sample, replace the three entries in the import section with the values recommended by the harness.

```toml
[import]
date_order = "MDY"
decimal = "point"
clock = "milliseconds"
```

Run `uv run right-again imports` again. An empty changes object means the file matches this delivery. Run `uv run python -B reconcile.py` to see the two transactions. Switch the second date to 04/09. Both dates now have two possible interpretations, so the checker abstains even if only one interpretation was previously certified.

## Bring a delivery

Use a bound project with the same [CSV headers and TOML layout](../examples/clearinghouse). Use different bindings for different partners. The checker reads exactly three ordinary UTF-8 files in the bound root. Each has a 64 KiB limit. Keep real partner data outside this public repository.

* **history.csv** contains reviewed labels. Group rows by an arbitrary profile ID. Supply at least three distinct labeled transactions per group, up to 16 groups. The last transaction in each group must independently identify the same profile. It cannot rescue ambiguous training rows. Include a day greater than 12 and nonzero fractional units for clarity.
* **incoming.csv** needs at least two distinct raw transactions. Include every row in the batch. A single incompatible row prevents a recommendation.
* **partner.toml** contains the three supported settings. A verifier reports only suggested keys and values. It never edits the file, imports a project module or executes a command.

The verifier evaluates eight combinations of calendar order, decimal mark and epoch unit. It rejects unsupported dates, malformed fractional amounts and invalid timestamps. Labeled results must agree exactly with the expected ISO date, integral cents and UTC time down to seconds. The verifier stores a digest and the approved profiles. It repeats the checks on recall and rejects changes during a read. Missing data, a changed history or an uncertified profile cause abstention. A failed explicit recalibration suspends the previous revision. Review corrected labels before running `imports --learn` again.

The local journal is outside the project. The viewer and MCP response omit transaction contents. A coding assistant that can read the checkout can still read its files. Only provide data authorized for that host. The checks assume an ordinary local checkout and trusted developer labels. A malicious process swapping files during reads is outside this trust model.

## Block unsafe delivery without relying on tool discovery

For a combined handoff, use [the delivery gate](guard.md). It packages a checked pair of files and rejects stale proposals. The informational checker below works with a file already edited in your checkout.

In a bound workspace with a trusted, previously reviewed calibration, run
`uv run right-again imports --check` before reconciliation. Exit 0 means every
setting matches the verified batch. Exit 1 means changes are required. Exit 2
means stop for review, including unavailable evidence. The ordinary
`imports` command remains informational. Both forms leave the files alone.

For an automated check, bind and learn from the trusted history before staging
incoming files. Preserve the same external journal and bound path. Never
relearn from the proposed change as part of the gate. Treat any nonzero exit
as a block. Validate the same immutable inputs that you will import.

## Connect a host

After learning, restart the project MCP server using [the host setup](hosts.md). A calibrated binding adds the read-only `inspect_imports` tool. A manual stdio registration can pass `--imports-only` to expose only that tool. The developer retains control of calibration. A caller cannot supply a path, parser, transaction or verdict.

See the [paired study protocol](../benchmark/FIELD_PROTOCOL.md) for how the tool was evaluated. No model calls are needed for the sample above.
