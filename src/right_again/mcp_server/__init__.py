"""STDIO bridge. The host chooses the bound directory at startup."""

import argparse
import sqlite3
from typing import Annotated, Literal

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from right_again.core import CASES, Case
from right_again.runner import Unavailable
from right_again.service import Service
from right_again.storage import Store

ID = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")]
RunID = Annotated[str, Field(pattern=r"^decision-[a-zA-Z0-9_-]{1,64}$")]
Action = Literal["original", "keep", "swap", "orient", "observed", "include_all"]


def server(store, host):
    store.binding()
    service = Service(store, host)
    mcp = FastMCP(
        "Right Again",
        instructions="Recall before editing. Only reviewed fixture references can be run.",
    )

    def safe(fn, *args):
        try:
            return fn(*args)
        except (sqlite3.Error, OSError):
            return {"status": "degraded", "reason": "storage unavailable"}
        except Unavailable:
            return {"status": "inconclusive", "reason": "fixture unavailable"}

    @mcp.tool()
    def inspect_failure(event_id: ID) -> dict[str, object]:
        """Inspect sanitized hook data. Use latest if the host did not expose an event ID."""
        for row in store.history("event"):
            if event_id in ("latest", row["uid"]):
                return row["payload"]
        return {"status": "no event"}

    @mcp.tool()
    def submit_correction(
        case_id: Case, intent: ID, action_ref: Action, request_id: ID
    ) -> dict[str, object]:
        """Record a candidate. The verifier alone can activate a lesson."""
        return safe(service.submit, case_id, intent, action_ref, "proposal-" + request_id)

    @mcp.tool()
    def replay_case(
        case_id: Case,
        action_refs: list[Action],
        fixture_refs: list[Literal["alpha", "beta"]],
        request_id: ID,
    ) -> dict[str, object]:
        """Run registered candidates in either or both discovery settings."""
        return safe(service.replay, case_id, action_refs, fixture_refs, "replay-" + request_id)

    @mcp.tool()
    def evaluate_check(
        case_id: Case,
        operation: Literal["project", "decode", "count", "label"],
        input: Annotated[list[int], Field(max_length=2)],
        request_id: ID,
    ) -> dict[str, object]:
        """Try project [longitude,latitude], decode [EXIF orientation], count [] or label []."""
        return safe(service.evaluate, case_id, operation, input, "check-" + request_id)

    @mcp.tool()
    def recall_lesson(interface: ID, intent: ID, request_id: ID) -> dict[str, object]:
        """Use projected_pin/longitude_first, jpeg_decode/upright_pixels or regional_counts/include_empty."""
        for case, spec in CASES.items():
            if (spec.interface, spec.intent) == (interface, intent):
                return safe(service.recall, case, "decision-" + request_id)
        return {"status": "abstained", "reason": "unknown scope"}

    @mcp.tool()
    def report_outcome(run_id: RunID, artifact_ref: Action, request_id: ID) -> dict[str, object]:
        """Verify a reviewed implementation independently. Verdicts cannot be submitted."""
        return safe(service.outcome, run_id, artifact_ref, "outcome-" + request_id)

    return mcp


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--home")
    parser.add_argument("--host", choices=["codex", "antigravity"], required=True)
    args = parser.parse_args()
    server(Store(args.root, args.home), args.host).run(transport="stdio")


if __name__ == "__main__":
    main()
