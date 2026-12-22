"""Exhaustive 48-combination unit tests for DeriveLight(Facts)."""

from itertools import product

from validator.derive import (
    Facts,
    LIGHT_PRIORITY,
    Light,
    RECOVERY_VALUES,
    REQUIRED_BY_VALUES,
    USER_DATA_VALUES,
    derive_light,
)


def test_truth_table_all_48_combinations_distribution() -> None:
    counts = {Light.RED: 0, Light.WHITE: 0, Light.YELLOW: 0, Light.GREEN: 0}
    green_cases: list[Facts] = []

    for req, udata, rec in product(
        sorted(REQUIRED_BY_VALUES),
        sorted(USER_DATA_VALUES),
        sorted(RECOVERY_VALUES),
    ):
        facts = Facts(required_by=req, user_data=udata, recovery=rec)
        res = derive_light(facts)
        counts[res.light] += 1
        if res.light == Light.GREEN:
            green_cases.append(facts)

    assert sum(counts.values()) == 48
    assert counts[Light.RED] == 28
    assert counts[Light.WHITE] == 15
    assert counts[Light.YELLOW] == 4
    assert counts[Light.GREEN] == 1
    assert green_cases == [Facts(required_by="none", user_data="false", recovery="automatic")]


def test_specific_key_decisions() -> None:
    # Unrecoverable user data -> RED
    assert derive_light(Facts("none", "true", "impossible")).light == Light.RED
    assert derive_light(Facts("none", "true", "unknown")).light == Light.RED

    # Non-user, non-required, unrecoverable -> YELLOW (per user decision: recycle bin allows recovery)
    res_unrec = derive_light(Facts("none", "false", "impossible"))
    assert res_unrec.light == Light.YELLOW
    assert res_unrec.reason_code == "NOT_RECOVERABLE"

    # Manual rebuild non-user data (e.g. node_modules) -> YELLOW
    res_manual = derive_light(Facts("none", "false", "manual"))
    assert res_manual.light == Light.YELLOW
    assert res_manual.reason_code == "MANUAL_REBUILD"

    # Recoverable user data (manual with independent backup) -> YELLOW
    res_rec_user = derive_light(Facts("none", "true", "manual"))
    assert res_rec_user.light == Light.YELLOW
    assert res_rec_user.reason_code == "RECOVERABLE_USER_DATA"

    # Contradictory combo must never produce GREEN at runtime
    res_contra = derive_light(Facts("none", "true", "automatic"))
    assert res_contra.light == Light.YELLOW
    assert res_contra.reason_code == "CONTRADICTORY_FACTS"


def test_hard_protected_overrides_everything() -> None:
    green_facts = Facts("none", "false", "automatic")
    res = derive_light(green_facts, hard_protected=True)
    assert res.light == Light.RED
    assert res.reason_code == "HARD_PROTECTED"


def test_invalid_facts_fail_closed_to_white() -> None:
    res = derive_light(Facts("alien", "false", "automatic"))
    assert res.light == Light.WHITE
    assert res.reason_code == "INVALID_FACTS"


def test_conflict_precedence_order() -> None:
    assert (
        LIGHT_PRIORITY[Light.RED]
        > LIGHT_PRIORITY[Light.WHITE]
        > LIGHT_PRIORITY[Light.YELLOW]
        > LIGHT_PRIORITY[Light.GREEN]
    )
