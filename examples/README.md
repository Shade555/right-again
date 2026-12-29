# Practice fixtures

Run from the repository root. The tested Python version is 3.12.

```sh
uv sync --locked
uv sync --locked --project examples/pandas2
uv sync --locked --project examples/pandas3
uv run right-again demo --export practice.html
```

The three cases share the same approved operations as the verifier.
`runner/worker.py` builds inputs in memory. No network downloads occur during
replay. Practice is stored separately from live projects.

| Case | Operation | Weak example | Useful example | Independent assertion |
| --- | --- | --- | --- | --- |
| maps | project | 30 30 | 73 19 | Compare geographic coordinates to the original point |
| photos | decode | 1 | 6 | Check corner sequence and output shape for several EXIF tags |
| reports | count | — | No probe needed | Every region occurs once with integer counts, including zero |

A practice command can be replayed on a local project with
`uv run right-again bind --setting alpha`,
`uv run right-again teach maps project 73 19` and
`uv run right-again recall maps`. Change to beta with
`uv run right-again bind --setting beta` and recall again.
Use unknown to see the harness abstain. The configured setting selects the
fixture. The decision procedure uses the observed behavior, never the
setting name.
