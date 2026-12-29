import pytest

from right_again.benchmark import evidence, run_one, save_once, schedule, score, summarize


def test_blindness_and_balance():
    groups = schedule()
    assert len(groups) == 8
    for host in ("codex", "antigravity"):
        assert sum(len(g["order"]) for g in groups if g["host"] == host) == 16
    for g in groups:
        rule = {"probe": "input", "mapping": {"raw": "winner"}}
        a, b, c, d = [evidence(g, cond, rule, "raw") for cond in "ABCD"]
        assert a == {} and set(b) == {"developer_note"}
        assert d.pop("mapping") == rule["mapping"] and c == d
        assert "winner" not in str(c)
        assert set(g["order"]) == set("ABCD")


def test_missing_and_regressions():
    summary = summarize(
        {
            "g1C": {"verdict": "pass"},
            "g1D": {"verdict": "fail"},
            "g2C": {"verdict": "missing"},
            "g2D": {"verdict": "pass"},
        }
    )
    primary = summary["comparisons"]["primary"]["C"]
    assert primary["n"] == 1 and primary["regression"] == 1 and primary["delta_pp"] == -100
    assert summary["comparisons"]["controls"]["C"]["n"] == 0


def test_first_patch(tmp_path):
    g = schedule()[0]
    save_once(
        tmp_path / "freeze.json",
        {
            "groups": [g],
            "cases": {"g1": {"observation": "raw", "seed": 123}},
            "models": {"antigravity": "stub"},
            "rules": {"maps": {"revision": 1}},
            "budget_seconds": 90,
            "practice": True,
        },
    )

    def receiver(*args):
        return "(b,a)", None, None

    attempt = run_one(tmp_path, g, "A", receiver)
    assert attempt["verdict"] == "fail" and attempt["tokens"] is None
    with pytest.raises(FileExistsError):
        run_one(tmp_path, g, "A", receiver)
    assert score("maps", "alpha", "untrusted python text", 99) == "fail"
