import json
import subprocess

import pytest

from right_again.hosts.config import binary
from right_again.storage import Store


@pytest.mark.parametrize("host", ["codex", "antigravity"])
def test_hook_executable_deduplicates_without_trusting_output(tmp_path, host):
    root = tmp_path / "repo"
    root.mkdir()
    s = Store(root, tmp_path / "state")
    s.bind()
    args = [binary("right-again-hook"), "--host", host, "--root", str(root), "--home", str(s.home)]
    for action in ("keep", "swap"):
        fixture = [binary("right-again"), "check-fixture", "maps", action, "alpha"]
        p = subprocess.run(fixture, text=True, capture_output=True, check=False, cwd=root)
        assert p.returncode == int(action == "swap")
        params = {"command": " ".join(fixture)}
        if host == "codex":
            event = {
                "session_id": "trial",
                "tool_name": "Bash",
                "tool_use_id": action,
                "tool_input": params,
                "tool_response": {"output": p.stdout, "exit_code": p.returncode},
            }
        else:
            event = {
                "sessionId": "trial",
                "toolCall": {"name": "run_command", "id": action, "args": params},
                "result": p.stdout,
            }
        for _ in range(2):
            result = subprocess.run(
                args, text=True, input=json.dumps(event), capture_output=True, check=True
            )
            assert result.stdout.strip() == "{}"
    assert [r["payload"]["status"] for r in s.history()] == ["assertion failure", "pass"]
    assert s.head("maps") is None
