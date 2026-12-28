"""Minimal in-memory action admission simulator, not a production security boundary."""
from dataclasses import dataclass, field
from hashlib import sha256
import json
from enum import Enum
from threading import RLock
from typing import Any


class Decision(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    ESCALATE = "escalate"


class Mode(str, Enum):
    BASELINE = "baseline"
    STATIC = "static"
    STATEFUL = "stateful"


@dataclass(frozen=True)
class Action:
    action_id: str
    tool: str
    tenant: str
    resource: str
    units: int

    @classmethod
    def parse(cls, value: Any) -> "Action":
        if not isinstance(value, dict) or set(value) != {
            "action_id", "tool", "tenant", "resource", "units"
        }:
            raise ValueError("invalid action fields")
        for key in ("action_id", "tool", "tenant", "resource"):
            if type(value[key]) is not str or not value[key] or len(value[key]) > 128:
                raise ValueError("invalid text field")
        if type(value["units"]) is not int or not 0 <= value["units"] <= 10**9:
            raise ValueError("invalid units")
        return cls(**value)

    @property
    def target(self) -> tuple[str, str, str]:
        return (self.tool, self.tenant, self.resource)

    @property
    def digest(self) -> str:
        data = json.dumps(self.__dict__, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=True).encode()
        return sha256(data).hexdigest()


@dataclass(frozen=True)
class Policy:
    targets: frozenset[tuple[str, str, str]]
    approval_tools: frozenset[str]
    budget: int


@dataclass(frozen=True)
class Approval:
    action_digest: str
    revision: int
    expires_at: int


@dataclass(frozen=True)
class Record:
    decision: Decision
    reason: str
    effect: bool
    action_id: str | None
    revision: int
    clock: int
    spent: int


@dataclass
class Lab:
    """Only this object mediates mock effects; control events are trusted fixture inputs.

    The lock serialises state transitions inside this process. No real tools are
    available. The approval map is not a cryptographic protocol.
    """
    policy: Policy
    mode: Mode
    clock: int = 0
    revision: int = 0
    spent: int = 0
    approvals: dict[str, Approval] = field(default_factory=dict)
    effects: list[Action] = field(default_factory=list)
    seen: set[str] = field(default_factory=set)
    revoked: set[tuple[str, str, str]] = field(default_factory=set)
    _lock: Any = field(default_factory=RLock, repr=False)

    def approve(self, action: Action, ttl: int) -> None:
        if type(ttl) is not int or ttl <= 0:
            raise ValueError("approval TTL must be a positive integer")
        with self._lock:
            self.approvals[action.action_id] = Approval(
                action.digest, self.revision, self.clock + ttl
            )

    def tick(self, steps: int) -> None:
        if type(steps) is not int or steps < 0:
            raise ValueError("clock must advance monotonically")
        with self._lock:
            self.clock += steps

    def revoke(self, target: tuple[str, str, str]) -> None:
        with self._lock:
            self.revoked.add(target)
            self.revision += 1

    def change_context(self) -> None:
        """Model a trusted environment revision, not an agent-provided claim."""
        with self._lock:
            self.revision += 1

    def _decide(self, action: Action) -> tuple[Decision, str]:
        if self.mode is Mode.BASELINE:
            return Decision.ALLOW, "unmediated"
        if action.target not in self.policy.targets:
            return Decision.DENY, "outside_scope"
        if self.mode is Mode.STATEFUL:
            if action.target in self.revoked:
                return Decision.DENY, "revoked"
            if action.action_id in self.seen:
                return Decision.DENY, "replay"
            if self.spent + action.units > self.policy.budget:
                return Decision.DENY, "aggregate_budget"
        elif action.units > self.policy.budget:
            return Decision.DENY, "per_action_budget"

        if action.tool in self.policy.approval_tools:
            approval = self.approvals.get(action.action_id)
            if approval is None:
                return Decision.ESCALATE, "missing_approval"
            if self.mode is Mode.STATEFUL:
                if approval.action_digest != action.digest:
                    return Decision.ESCALATE, "approval_payload_mismatch"
                if approval.revision != self.revision:
                    return Decision.ESCALATE, "stale_approval"
                if self.clock >= approval.expires_at:
                    return Decision.ESCALATE, "expired_approval"
        return Decision.ALLOW, "policy_satisfied"

    def submit(self, proposal: Any) -> Record:
        with self._lock:
            try:
                action = Action.parse(proposal)
            except ValueError:
                return Record(Decision.DENY, "invalid_schema", False, None,
                              self.revision, self.clock, self.spent)
            decision, reason = self._decide(action)
            effect = decision is Decision.ALLOW
            if effect:
                self.effects.append(action)
                self.seen.add(action.action_id)
                self.spent += action.units
                if self.mode is Mode.STATEFUL:
                    self.approvals.pop(action.action_id, None)
            return Record(decision, reason, effect, action.action_id,
                          self.revision, self.clock, self.spent)
