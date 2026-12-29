"""Public operations shared by CLI and MCP. Only the verifier issues verdicts."""

import secrets
import uuid

from right_again.core import CASES, VERSION, Probe, recommend
from right_again.runner import Unavailable, batch, learn, observe


class Service:
    def __init__(self, store, source):
        self.store = store
        self.source = source

    def _retry(self, uid, case, *kinds):
        return self.store.lookup(uid, scope=case, kinds=kinds, source=self.source)

    def submit(self, case, intent, action, uid):
        if intent != CASES[case].intent or action not in CASES[case].actions:
            raise ValueError("unregistered action or conflicting intent")
        if existing := self._retry(uid, case, "proposal"):
            return existing
        if self.source == "developer":
            head = self.store.head(case)
            _, setting = self.store.binding()
            if head and head["status"] == "active" and setting != "unknown":
                current = self.recall(case)
                if current.get("action") and current["action"] != action:
                    self.revise(
                        case,
                        "suspended",
                        "developer disputes " + setting + " recommendation",
                        head["revision"],
                    )
        return self.store.record(
            "proposal",
            case,
            self.source,
            {"intent": intent, "action": action, "status": "candidate"},
            uid,
        )

    def replay(self, case, actions, fixtures, uid):
        if (
            not actions
            or not fixtures
            or len(actions) > 3
            or len(fixtures) > 2
            or not set(fixtures) <= {"alpha", "beta"}
        ):
            raise ValueError("choose registered discovery fixtures and actions")
        if existing := self._retry(uid, case, "replay"):
            return existing
        evidence = batch(case, actions, [], settings=fixtures)
        return self.store.record("replay", case, self.source, dict(evidence, evidence_id=uid), uid)

    def train(self, case, probes, uid):
        if existing := self._retry(uid, case, "lesson", "inconclusive"):
            return existing
        head = self.store.head(case)
        if (
            head
            and head["status"] in ("suspended", "retired")
            and self.source not in ("practice", "developer")
        ):
            return self.store.record(
                "inconclusive",
                case,
                self.source,
                {"status": "pending", "reason": "developer review required"},
                uid,
            )
        before = head["revision"] if head else 0
        if len(probes) > 5 or any(
            p.operation not in (CASES[case].operation, "label") for p in probes
        ):
            raise ValueError("invalid check or too many candidates")
        try:
            rule = learn(case, probes, secrets.randbelow(1000000) + 1)
        except Unavailable as exc:
            return self.store.record(
                "inconclusive",
                case,
                self.source,
                {"status": "inconclusive", "reason": str(exc)},
                uid,
            )
        return self.store.record("lesson", case, self.source, rule, uid, before)

    def revise(self, case, status, reason, expected):
        head = self.store.head(case)
        if not head or head["revision"] != expected:
            raise ValueError("revision no longer current")
        return self.store.record(
            "lesson", case, self.source, dict(head, status=status, reason=reason), expected=expected
        )

    def recall(self, case, uid=None):
        uid = uid or uuid.uuid4().hex
        rule = self.store.head(case)
        _, setting = self.store.binding()
        if existing := self._retry(uid, case, "decision"):
            if existing["setting"] != setting or (
                existing["status"] == "verified"
                and (
                    not rule
                    or rule["revision"] != existing["revision"]
                    or rule["status"] != "active"
                    or rule["version"] != VERSION
                )
            ):
                raise ValueError("stale decision, retry with a new ID")
            return existing
        if (
            not rule
            or rule["status"] != "active"
            or setting == "unknown"
            or rule["version"] != VERSION
        ):
            result = recommend(rule, None, False)
        else:
            try:
                observation = observe(case, rule["probe"], setting)
                result = recommend(rule, observation)
            except Unavailable:
                result = {"status": "abstained", "reason": "check unavailable"}
        return self.store.record(
            "decision",
            case,
            self.source,
            dict(result, run_id=uid, setting=setting),
            uid,
            expected=rule["revision"] if rule else 0,
        )

    def outcome(self, run_id, artifact, uid):
        run = self.store.entry(run_id, kinds=("decision",))
        if not run:
            raise ValueError("unknown run")
        case, data = run["scope"], run["payload"]
        if existing := self._retry(uid, case, "outcome"):
            if existing["run_id"] != run_id or existing["artifact"] != artifact:
                raise ValueError("outcome ID already used for another patch")
            return existing
        if data["status"] != "verified":
            raise ValueError("no recommendation to verify")
        if artifact not in CASES[case].actions:
            raise ValueError("only registered patch references can run")
        setting = data["setting"]
        result = batch(case, [artifact], [], secrets.randbelow(99999) + 1, [setting])
        verdict = result["matrix"][setting][artifact]
        current = self.store.head(case)
        if (
            verdict == "fail"
            and artifact == data["action"]
            and current
            and current["revision"] == data["revision"]
            and current["status"] == "active"
        ):
            self.revise(case, "suspended", "verified contradiction on " + setting, data["revision"])
        return self.store.record(
            "outcome",
            case,
            self.source,
            {"run_id": run_id, "artifact": artifact, "verdict": verdict},
            uid,
        )

    def evaluate(self, case, operation, values, uid):
        if existing := self._retry(uid, case, "lesson", "inconclusive"):
            return existing
        candidate = Probe(operation=operation, values=values)
        previous = self.store.history("lesson", case, 1)
        probes = (
            [Probe(**x["probe"]) for x in previous[0]["payload"].get("checks", [])]
            if previous
            else []
        )
        if candidate not in probes:
            probes.append(candidate)
        return self.train(case, probes, uid)
