"""Deterministic 48-combination truth table for FolderAtlas safety lights.

AI results and user notes are intentionally absent from these types so that
neither can ever alter derived safety lights.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

REQUIRED_BY_VALUES = frozenset({"system", "program", "none", "unknown"})
USER_DATA_VALUES = frozenset({"true", "false", "unknown"})
RECOVERY_VALUES = frozenset({"automatic", "manual", "impossible", "unknown"})


class Light(str, Enum):
    RED = "red"
    WHITE = "white"
    YELLOW = "yellow"
    GREEN = "green"


# Strict fail-closed conflict resolution precedence: RED > WHITE > YELLOW > GREEN.
# Placing WHITE above YELLOW and GREEN guarantees that disabled/unreadable rules
# block looser rules at the same path without overriding RED.
LIGHT_PRIORITY: dict[Light, int] = {
    Light.RED: 4,
    Light.WHITE: 3,
    Light.YELLOW: 2,
    Light.GREEN: 1,
}

LIGHT_EMOJI: dict[Light, str] = {
    Light.RED: "🔴",
    Light.YELLOW: "🟡",
    Light.GREEN: "🟢",
    Light.WHITE: "⚪",
}


@dataclass(frozen=True)
class Facts:
    required_by: str
    user_data: str
    recovery: str

    def validate(self) -> list[str]:
        errors: list[str] = []
        if self.required_by not in REQUIRED_BY_VALUES:
            errors.append(f"invalid required_by: {self.required_by!r}")
        if self.user_data not in USER_DATA_VALUES:
            errors.append(f"invalid user_data: {self.user_data!r}")
        if self.recovery not in RECOVERY_VALUES:
            errors.append(f"invalid recovery: {self.recovery!r}")
        return errors

    def is_contradictory(self) -> bool:
        return self.user_data == "true" and self.recovery == "automatic"


@dataclass(frozen=True)
class DeriveResult:
    light: Light
    reason_code: str
    incomplete: bool = False


def derive_light(facts: Facts, *, hard_protected: bool = False) -> DeriveResult:
    """Derive a safety light deterministically from objective facts.

    Order (first match wins):
      0. Hard-protected system root -> RED (HARD_PROTECTED)
      1. required_by in {system, program} -> RED (24 combos)
      2. user_data == true and recovery in {impossible, unknown} -> RED (4 combos)
      3. Any remaining field == unknown -> WHITE (15 combos)
      4. required_by == none and user_data == false and recovery == automatic -> GREEN (1 combo)
      5. Remaining (required_by == none, no unknown) -> YELLOW (4 combos)
    """
    if hard_protected:
        return DeriveResult(Light.RED, "HARD_PROTECTED", incomplete=False)

    if facts.validate():
        return DeriveResult(Light.WHITE, "INVALID_FACTS", incomplete=True)

    has_unknown = "unknown" in (facts.required_by, facts.user_data, facts.recovery)

    if facts.required_by == "system":
        return DeriveResult(Light.RED, "REQUIRED_SYSTEM", incomplete=has_unknown)
    if facts.required_by == "program":
        return DeriveResult(Light.RED, "REQUIRED_PROGRAM", incomplete=has_unknown)

    if facts.user_data == "true" and facts.recovery in ("impossible", "unknown"):
        return DeriveResult(Light.RED, "USER_DATA_LOSS", incomplete=has_unknown)

    if has_unknown:
        return DeriveResult(Light.WHITE, "INSUFFICIENT_FACTS", incomplete=True)

    if (
        facts.required_by == "none"
        and facts.user_data == "false"
        and facts.recovery == "automatic"
    ):
        return DeriveResult(Light.GREEN, "AUTO_REBUILD", incomplete=False)

    if facts.user_data == "true" and facts.recovery == "manual":
        return DeriveResult(Light.YELLOW, "RECOVERABLE_USER_DATA", incomplete=False)
    if facts.user_data == "true" and facts.recovery == "automatic":
        # CI rejects this combination; runtime fails safe to YELLOW (never GREEN).
        return DeriveResult(Light.YELLOW, "CONTRADICTORY_FACTS", incomplete=False)
    if facts.user_data == "false" and facts.recovery == "manual":
        return DeriveResult(Light.YELLOW, "MANUAL_REBUILD", incomplete=False)

    # required_by == none, user_data == false, recovery == impossible
    return DeriveResult(Light.YELLOW, "NOT_RECOVERABLE", incomplete=False)
