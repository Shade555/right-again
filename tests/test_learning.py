import pytest

from right_again.core import Probe, decision, fit, practice, recommend
from right_again.runner import Unavailable, batch, learn, observe


@pytest.mark.parametrize(
    "case,expected",
    [("maps", ["keep", "swap"]), ("photos", ["keep", "orient"]), ("reports", ["include_all"] * 2)],
)
def test_verified(case, expected):
    rule = learn(case, practice(case), 41)
    assert rule["status"] == "active", rule
    assert [
        recommend(rule, observe(case, rule["probe"], s))["action"] for s in ("alpha", "beta")
    ] == expected
    assert recommend(rule, "unfamiliar")["status"] == "abstained"
    assert (rule["probe"] is None) == (case == "reports")
    if case == "maps":
        assert [x["reason"] for x in rule["checks"]] == [
            "ambiguous",
            "metadata is not behavior",
            "eligible",
        ]


def test_incomplete_ambiguous_invalid():
    assert fit("maps", {}, {}, [])["status"] == "pending"
    assert decision({"a": {"one": "pass"}, "b": {"two": "pass"}}, {"a": "x", "b": "x"}) is None
    assert learn("maps", practice("maps")[:1], 11)["status"] == "pending"
    with pytest.raises(ValueError):
        Probe(operation="project", values=[120, 30])
    with pytest.raises(ValueError):
        batch("photos", ["exec"], [])


def test_unstable_validation_and_timeout():
    probes = practice("maps")[-1:]
    d = batch("maps", ["original", "keep", "swap"], probes)
    v = batch("maps", ["original", "keep", "swap"], probes, 22, ("alpha", "beta", "unknown"))
    v["readings"]["alpha"][0]["observed"][0] = "drift"
    assert fit("maps", d, v, probes)["reason"] == "unstable validation"
    v["readings"]["alpha"] = v["readings"]["beta"]
    assert fit("maps", d, v, probes)["reason"] == "independent validation failed"
    with pytest.raises(Unavailable, match="timeout"):
        batch("maps", ["keep"], [], limit=0.0001)


def test_missing_evidence_cannot_validate_abstention():
    probes = practice("maps")[-1:]
    actions = ["original", "keep", "swap"]
    d = batch("maps", actions, probes)
    v = batch("maps", actions, probes, 22, ("alpha", "beta", "unknown"))
    assert fit("maps", d, v, probes)["status"] == "active"
    for invalid in (
        [],
        [{"observed": [None, None], "ms": [10000, 10000]}],
        [{"observed": ["other", "other"], "ms": []}],
    ):
        v["readings"]["unknown"] = invalid
        rule = fit("maps", d, v, probes)
        assert rule["status"] == "pending" and rule["reason"] == "incomplete validation"
    d["readings"]["alpha"][0]["ms"] = []
    assert fit("maps", d, v, probes)["reason"] == "incomplete discovery"
