"""Unit tests for RuleMatcher: Fail-Closed, conflicts, inheritance, symlinks, anonymization."""

import pytest

from validator.derive import Light
from validator.matcher import MemoryFileSystemView, RuleMatcher
from validator.schema import parse_rule_dict
from validator.win_paths import anonymize_path

SAMPLE_KNOWN_FOLDERS = {
    "LocalAppData": "C:/Users/Alice/AppData/Local",
    "LocalAppDataLow": "C:/Users/Alice/AppData/LocalLow",
    "RoamingAppData": "C:/Users/Alice/AppData/Roaming",
    "UserProfile": "C:/Users/Alice",
    "Documents": "D:/OneDrive/Documents",
    "Downloads": "C:/Users/Alice/Downloads",
    "Desktop": "C:/Users/Alice/Desktop",
    "SavedGames": "C:/Users/Alice/Saved Games",
    "ProgramFiles": "C:/Program Files",
    "ProgramFilesX86": "C:/Program Files (x86)",
    "ProgramData": "C:/ProgramData",
    "Windows": "C:/Windows",
    "Temp": "C:/Users/Alice/AppData/Local/Temp",
}


def _make_rule(raw: dict, *, fail_closed: bool = False):
    rule, errs = parse_rule_dict(raw, source_file="test.yaml", fail_closed=fail_closed)
    if not fail_closed:
        assert not errs, f"unexpected schema errors: {errs}"
    assert rule is not None
    return rule


def _base_text(name: str = "Test") -> dict:
    return {
        "zh-TW": {"name": name, "purpose": "測試", "if_deleted": "無"},
        "en": {"name": name, "purpose": "Test", "if_deleted": "None"},
    }


def test_positive_and_negative_parent_contains() -> None:
    rule = _make_rule(
        {
            "id": "nodejs.node-modules",
            "platform": ["windows"],
            "status": "active",
            "match": {
                "paths": ["**/node_modules"],
                "exclude_paths": ["{ProgramFiles}/*"],
                "parent_contains": ["package.json"],
            },
            "stop_descend": True,
            "facts": {"required_by": "none", "user_data": False, "recovery": "manual"},
            "text": _base_text("node_modules"),
            "sources": ["https://docs.npmjs.com/"],
        }
    )
    fs = MemoryFileSystemView(
        children={
            "D:/ProjA": {"package.json", "node_modules"},
            "D:/Random": {"readme.txt", "node_modules"},
            "C:/Program Files": {"package.json", "node_modules"},
        }
    )
    matcher = RuleMatcher([rule], SAMPLE_KNOWN_FOLDERS, fs)

    ev_hit = matcher.evaluate(r"D:\ProjA\node_modules")
    assert ev_hit.light == Light.YELLOW
    assert ev_hit.primary_rule and ev_hit.primary_rule.id == "nodejs.node-modules"

    # Missing package.json -> NO_RULE (WHITE)
    ev_miss = matcher.evaluate(r"D:\Random\node_modules")
    assert ev_miss.light == Light.WHITE
    assert ev_miss.reason_code == "NO_RULE"

    # Excluded under ProgramFiles -> NO_RULE
    ev_exc = matcher.evaluate(r"C:\Program Files\node_modules")
    assert ev_exc.light == Light.WHITE
    assert ev_exc.reason_code == "NO_RULE"


def test_fail_closed_unknown_key_blocks_looser_green_rule() -> None:
    # Suppose a newer rule introduces an unknown condition key on a sensitive path
    disabled_red = _make_rule(
        {
            "id": "app.secret-vault",
            "platform": ["windows"],
            "status": "active",
            "match": {
                "paths": ["{LocalAppData}/MyApp/Cache"],
                "future_magic_condition": ["xyz"],
            },
            "facts": {"required_by": "none", "user_data": True, "recovery": "impossible"},
            "text": _base_text("Secret"),
            "sources": ["https://example.com/"],
        },
        fail_closed=True,
    )
    assert disabled_red.disabled_fail_closed is True

    looser_green = _make_rule(
        {
            "id": "app.generic-cache",
            "platform": ["windows"],
            "status": "active",
            "match": {"paths": ["{LocalAppData}/MyApp/Cache"]},
            "facts": {"required_by": "none", "user_data": False, "recovery": "automatic"},
            "text": _base_text("Cache"),
            "sources": ["https://example.com/"],
        }
    )

    matcher = RuleMatcher([disabled_red, looser_green], SAMPLE_KNOWN_FOLDERS, MemoryFileSystemView())
    ev = matcher.evaluate(r"C:\Users\Alice\AppData\Local\MyApp\Cache")
    # WHITE > GREEN prevents accidental green light!
    assert ev.light == Light.WHITE
    assert ev.reason_code == "FAIL_CLOSED_RULE"


def test_unreadable_condition_blocks_looser_green_rule() -> None:
    strict_rule = _make_rule(
        {
            "id": "app.protected-check",
            "platform": ["windows"],
            "status": "active",
            "match": {
                "paths": ["{LocalAppData}/LockedApp/Data"],
                "self_contains": ["vault.db"],
            },
            "facts": {"required_by": "none", "user_data": True, "recovery": "impossible"},
            "text": _base_text("Vault"),
            "sources": ["https://example.com/"],
        }
    )
    green_rule = _make_rule(
        {
            "id": "app.loose-green",
            "platform": ["windows"],
            "status": "active",
            "match": {"paths": ["{LocalAppData}/LockedApp/Data"]},
            "facts": {"required_by": "none", "user_data": False, "recovery": "automatic"},
            "text": _base_text("Loose"),
            "sources": ["https://example.com/"],
        }
    )
    fs = MemoryFileSystemView(unreadable={"C:/Users/Alice/AppData/Local/LockedApp/Data"})
    matcher = RuleMatcher([strict_rule, green_rule], SAMPLE_KNOWN_FOLDERS, fs)
    ev = matcher.evaluate(r"C:\Users\Alice\AppData\Local\LockedApp\Data")
    assert ev.light == Light.WHITE
    assert ev.reason_code == "CONDITION_UNREADABLE"


def test_subtree_inheritance_only_for_red_and_hints_for_yellow_green() -> None:
    red_subtree = _make_rule(
        {
            "id": "win.sys32",
            "platform": ["windows"],
            "status": "active",
            "applies_to": "subtree",
            "match": {"paths": ["{Windows}/System32"]},
            "facts": {"required_by": "system", "user_data": False, "recovery": "impossible"},
            "text": _base_text("System32"),
            "sources": ["https://learn.microsoft.com/"],
        }
    )
    yellow_self = _make_rule(
        {
            "id": "app.yellow-parent",
            "platform": ["windows"],
            "status": "active",
            "applies_to": "self",
            "match": {"paths": ["{RoamingAppData}/SomeApp"]},
            "facts": {"required_by": "none", "user_data": False, "recovery": "manual"},
            "text": _base_text("SomeApp"),
            "sources": ["https://example.com/"],
        }
    )
    green_self = _make_rule(
        {
            "id": "app.green-cache",
            "platform": ["windows"],
            "status": "active",
            "applies_to": "self",
            "match": {"paths": ["{LocalAppData}/SomeApp/Cache"]},
            "facts": {"required_by": "none", "user_data": False, "recovery": "automatic"},
            "text": _base_text("SomeApp Cache"),
            "sources": ["https://example.com/"],
        }
    )
    matcher = RuleMatcher(
        [red_subtree, yellow_self, green_self],
        SAMPLE_KNOWN_FOLDERS,
        MemoryFileSystemView(),
    )

    # Child of RED subtree -> inherits RED
    ev_sys = matcher.evaluate(r"C:\Windows\System32\drivers\etc")
    assert ev_sys.light == Light.RED
    assert ev_sys.reason_code == "INHERITED_RED_SUBTREE"
    assert ev_sys.inherited_from == "win.sys32"

    # Child of YELLOW self -> stays WHITE with parent hint
    ev_yel = matcher.evaluate(r"C:\Users\Alice\AppData\Roaming\SomeApp\UnknownSub")
    assert ev_yel.light == Light.WHITE
    assert ev_yel.parent_hint and "SomeApp" in ev_yel.parent_hint

    # Child of GREEN self -> stays WHITE with "clean whole parent" hint
    ev_grn = matcher.evaluate(r"C:\Users\Alice\AppData\Local\SomeApp\Cache\Cache_Data")
    assert ev_grn.light == Light.WHITE
    assert ev_grn.parent_hint and "請整包處理上層" in ev_grn.parent_hint


def _red_rule(rule_id: str, path: str, *, applies_to: str = "subtree"):
    return _make_rule(
        {
            "id": rule_id,
            "platform": ["windows"],
            "status": "active",
            "applies_to": applies_to,
            "match": {"paths": [path]},
            "facts": {"required_by": "none", "user_data": True, "recovery": "impossible"},
            "text": _base_text(),
            "sources": ["https://example.com/"],
        }
    )


@pytest.mark.parametrize(
    "recovery, conditions, light, reason",
    [
        ("automatic", {}, Light.GREEN, "AUTO_REBUILD"),
        ("manual", {}, Light.YELLOW, "MANUAL_REBUILD"),
        ("unknown", {}, Light.WHITE, "INSUFFICIENT_FACTS"),
        ("automatic", {"future_key": ["x"]}, Light.WHITE, "FAIL_CLOSED_RULE"),
        ("automatic", {"self_contains": ["index"]}, Light.WHITE, "CONDITION_UNREADABLE"),
    ],
)
def test_red_subtree_overrides_direct_non_red(recovery, conditions, light, reason) -> None:
    parent = _red_rule("app.vault", "{UserProfile}/Vault")
    child = _make_rule(
        {
            "id": "app.cache",
            "platform": ["windows"],
            "status": "active",
            "match": {"paths": ["**/Cache"], **conditions},
            "facts": {"required_by": "none", "user_data": False, "recovery": recovery},
            "text": _base_text(),
            "sources": ["https://example.com/"],
        },
        fail_closed="future_key" in conditions,
    )
    path = "C:/Users/Alice/Vault/Project/Cache"
    fs = MemoryFileSystemView(unreadable={path})
    direct = RuleMatcher([child], SAMPLE_KNOWN_FOLDERS, fs).evaluate(path)
    assert (direct.light, direct.reason_code) == (light, reason)

    ev = RuleMatcher([parent, child], SAMPLE_KNOWN_FOLDERS, fs).evaluate(path)
    assert ev.light == Light.RED
    assert ev.reason_code == "INHERITED_RED_SUBTREE"
    assert ev.primary_rule == parent
    assert ev.inherited_from == parent.id
    assert ev.all_matched_rule_ids == (child.id,)


def test_direct_red_takes_precedence_over_red_subtree() -> None:
    parent = _red_rule("app.vault", "{UserProfile}/Vault")
    child = _red_rule("app.keys", "{UserProfile}/Vault/Keys", applies_to="self")
    matcher = RuleMatcher([parent, child], SAMPLE_KNOWN_FOLDERS, MemoryFileSystemView())

    ev = matcher.evaluate("C:/Users/Alice/Vault/Keys")
    assert ev.light == Light.RED
    assert ev.reason_code == "USER_DATA_LOSS"
    assert ev.primary_rule == child
    assert ev.inherited_from is None


def test_nearest_red_subtree_then_most_specific_rule_wins() -> None:
    outer = _red_rule("app.outer", "{UserProfile}/Vault")
    generic = _red_rule("app.generic", "**/Keys")
    inner = _red_rule("app.inner", "**/Vault/Keys")
    matcher = RuleMatcher([outer, generic, inner], SAMPLE_KNOWN_FOLDERS, MemoryFileSystemView())

    ev = matcher.evaluate("C:/Users/Alice/Vault/Keys/Backup/Data")
    assert ev.light == Light.RED
    assert ev.reason_code == "INHERITED_RED_SUBTREE"
    assert ev.primary_rule == inner
    assert ev.inherited_from == inner.id


def test_subtree_ancestor_edge_cases_disabled_unreadable_reparse_and_exclude() -> None:
    child_green = _make_rule(
        {
            "id": "app.child-cache",
            "platform": ["windows"],
            "status": "active",
            "match": {"paths": ["**/Cache"]},
            "facts": {"required_by": "none", "user_data": False, "recovery": "automatic"},
            "text": _base_text("Cache"),
            "sources": ["https://example.com/"],
        }
    )

    # 1. Fail-closed disabled subtree ancestor does not inherit
    disabled_anc = _make_rule(
        {
            "id": "app.disabled-vault",
            "platform": ["windows"],
            "status": "active",
            "applies_to": "subtree",
            "match": {"paths": ["{UserProfile}/DisabledVault"], "future_key": ["x"]},
            "facts": {"required_by": "none", "user_data": True, "recovery": "impossible"},
            "text": _base_text("DisabledVault"),
            "sources": ["https://example.com/"],
        },
        fail_closed=True,
    )
    ev_dis = RuleMatcher([disabled_anc, child_green], SAMPLE_KNOWN_FOLDERS, MemoryFileSystemView()).evaluate(
        "C:/Users/Alice/DisabledVault/Cache"
    )
    assert (ev_dis.light, ev_dis.reason_code) == (Light.GREEN, "AUTO_REBUILD")

    # 2. Unreadable conditional subtree ancestor does not inherit
    cond_anc = _make_rule(
        {
            "id": "app.cond-vault",
            "platform": ["windows"],
            "status": "active",
            "applies_to": "subtree",
            "match": {"paths": ["{UserProfile}/CondVault"], "self_contains": ["marker"]},
            "facts": {"required_by": "none", "user_data": True, "recovery": "impossible"},
            "text": _base_text("CondVault"),
            "sources": ["https://example.com/"],
        }
    )
    fs_unreadable = MemoryFileSystemView(unreadable={"C:/Users/Alice/CondVault"})
    ev_unr = RuleMatcher([cond_anc, child_green], SAMPLE_KNOWN_FOLDERS, fs_unreadable).evaluate(
        "C:/Users/Alice/CondVault/Cache"
    )
    assert (ev_unr.light, ev_unr.reason_code) == (Light.GREEN, "AUTO_REBUILD")

    # 3. Unconditional subtree ancestor still inherits even when ancestor is a reparse point,
    #    and ancestor exclude_paths only matches the ancestor path itself.
    anc_with_exclude = _make_rule(
        {
            "id": "app.vault-excl",
            "platform": ["windows"],
            "status": "active",
            "applies_to": "subtree",
            "match": {"paths": ["{UserProfile}/Vault"], "exclude_paths": ["**/Cache"]},
            "facts": {"required_by": "none", "user_data": True, "recovery": "impossible"},
            "text": _base_text("Vault"),
            "sources": ["https://example.com/"],
        }
    )
    fs_reparse_anc = MemoryFileSystemView(reparse_points={"C:/Users/Alice/Vault"})
    ev_rep = RuleMatcher([anc_with_exclude, child_green], SAMPLE_KNOWN_FOLDERS, fs_reparse_anc).evaluate(
        "C:/Users/Alice/Vault/Cache"
    )
    assert ev_rep.light == Light.RED
    assert ev_rep.reason_code == "INHERITED_RED_SUBTREE"
    assert ev_rep.inherited_from == "app.vault-excl"


def test_reparse_point_skipped_and_hard_protected_roots() -> None:
    fs = MemoryFileSystemView(reparse_points={"C:/Users/Alice/AppData/Local/TempLink"})
    matcher = RuleMatcher([], SAMPLE_KNOWN_FOLDERS, fs)

    ev_link = matcher.evaluate(r"C:\Users\Alice\AppData\Local\TempLink")
    assert ev_link.light == Light.WHITE
    assert ev_link.skipped_reason == "reparse_point"

    for root in (r"C:\\", r"C:\Windows", r"C:\Users\Alice", r"C:\Program Files"):
        ev_root = matcher.evaluate(root)
        assert ev_root.light == Light.RED
        assert ev_root.reason_code == "HARD_PROTECTED"


def test_anonymize_path_masks_username_and_host() -> None:
    masked = anonymize_path(
        r"C:\Users\TestUser\AppData\Local\MY-PC\test",
        username="testuser",
        computername="MY-PC",
    )
    assert "TestUser" not in masked
    assert "MY-PC" not in masked
    assert "<USER>" in masked
    assert "<HOST>" in masked
