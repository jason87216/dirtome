"""Integrity and synthetic corpus tests over the real rules/windows/ catalog."""

from pathlib import Path

from validator.derive import Light
from validator.matcher import MemoryFileSystemView, RuleMatcher
from validator.schema import load_rules_from_dir, parse_rule_dict

RULES_DIR = Path(__file__).resolve().parent.parent / "rules" / "windows"

SYNTHETIC_KNOWN_FOLDERS = {
    "LocalAppData": "C:/Users/TestUser/AppData/Local",
    "LocalAppDataLow": "C:/Users/TestUser/AppData/LocalLow",
    "RoamingAppData": "C:/Users/TestUser/AppData/Roaming",
    "UserProfile": "C:/Users/TestUser",
    "Documents": "D:/OneDrive/Documents",
    "Downloads": "C:/Users/TestUser/Downloads",
    "Desktop": "C:/Users/TestUser/Desktop",
    "SavedGames": "C:/Users/TestUser/Saved Games",
    "ProgramFiles": "C:/Program Files",
    "ProgramFilesX86": "C:/Program Files (x86)",
    "ProgramData": "C:/ProgramData",
    "Windows": "C:/Windows",
    "Temp": "C:/Users/TestUser/AppData/Local/Temp",
}


def test_all_rules_strict_schema_and_minimum_count() -> None:
    rules, errors = load_rules_from_dir(RULES_DIR, fail_closed=False)
    assert errors == [], f"Rule schema validation errors: {errors}"
    assert len(rules) >= 50, f"Expected at least 50 original rules, got {len(rules)}"
    for r in rules:
        assert r.content_hash and len(r.content_hash) == 64
        assert not r.facts.is_contradictory()


def test_schema_rejects_invalid_subtree_and_midpath_globstar() -> None:
    # Non-RED rule using applies_to: subtree must fail strict validation
    _, errs_sub = parse_rule_dict(
        {
            "id": "bad.yellow-subtree",
            "platform": ["windows"],
            "status": "active",
            "applies_to": "subtree",
            "match": {"paths": ["{LocalAppData}/Foo"]},
            "facts": {"required_by": "none", "user_data": False, "recovery": "manual"},
            "text": {
                "zh-TW": {"name": "a", "purpose": "b", "if_deleted": "c"},
                "en": {"name": "a", "purpose": "b", "if_deleted": "c"},
            },
            "sources": ["https://example.com/"],
        }
    )
    assert any("subtree" in e for e in errs_sub)

    # Mid-path ** must be rejected
    _, errs_glob = parse_rule_dict(
        {
            "id": "bad.mid-glob",
            "platform": ["windows"],
            "status": "active",
            "match": {"paths": ["{UserProfile}/**/Cache"]},
            "facts": {"required_by": "none", "user_data": False, "recovery": "automatic"},
            "text": {
                "zh-TW": {"name": "a", "purpose": "b", "if_deleted": "c"},
                "en": {"name": "a", "purpose": "b", "if_deleted": "c"},
            },
            "sources": ["https://example.com/"],
        }
    )
    assert any("**" in e for e in errs_glob)


def test_synthetic_windows_corpus_against_real_rules() -> None:
    rules, errors = load_rules_from_dir(RULES_DIR, fail_closed=False)
    assert not errors

    fs = MemoryFileSystemView(
        children={
            "C:/Users/TestUser/AppData/Local/Google/Chrome/User Data/Default": {
                "Preferences",
                "Cache",
                "Code Cache",
            },
            "C:/Users/TestUser/AppData/Local/Google/Chrome/User Data/FakeProfile": {
                "Cache",  # No Preferences file -> negative case!
            },
            "D:/Code/my-web-app": {"package.json", "node_modules", ".git", ".venv"},
            "D:/Code/my-web-app/.git": {"HEAD", "config"},
            "D:/Code/my-web-app/.venv": {"pyvenv.cfg", "Scripts"},
            "C:/Users/TestUser/AppData/Roaming/Code": {"User", "Cache", "CachedData"},
        }
    )
    matcher = RuleMatcher(rules, SYNTHETIC_KNOWN_FOLDERS, fs)

    # Positive GREEN checks
    assert matcher.evaluate(r"C:\Users\TestUser\AppData\Local\Google\Chrome\User Data\Default\Cache").light == Light.GREEN
    assert matcher.evaluate(r"C:\Users\TestUser\AppData\Local\pip\Cache").light == Light.GREEN
    assert matcher.evaluate(r"C:\Users\TestUser\AppData\Local\uv\cache").light == Light.GREEN
    assert matcher.evaluate(r"C:\Users\TestUser\AppData\Local\NVIDIA\DXCache").light == Light.GREEN

    # Conservative WHITE check: VS Code Cache lacks single official auto-rebuild guarantee
    assert matcher.evaluate(r"C:\Users\TestUser\AppData\Roaming\Code\Cache").light == Light.WHITE

    # Negative check: Chrome Cache without Preferences must NOT be green
    assert matcher.evaluate(r"C:\Users\TestUser\AppData\Local\Google\Chrome\User Data\FakeProfile\Cache").light == Light.WHITE

    # Positive YELLOW checks
    assert matcher.evaluate(r"D:\Code\my-web-app\node_modules").light == Light.YELLOW
    assert matcher.evaluate(r"D:\Code\my-web-app\.venv").light == Light.YELLOW

    # Positive RED checks (including .vscode startup config argv.json, and subtree inheritance on .ssh and System32)
    assert matcher.evaluate(r"C:\Users\TestUser\.vscode").light == Light.RED
    assert matcher.evaluate(r"D:\Code\my-web-app\.git").light == Light.RED
    assert matcher.evaluate(r"C:\Users\TestUser\.ssh\keys").light == Light.RED
    assert matcher.evaluate(r"C:\Windows\System32\spool").light == Light.RED
    assert matcher.evaluate(r"D:\OneDrive\Documents\WeChat Files").light == Light.RED

    # Personal folders in Downloads / redirected Documents must remain WHITE (no false hits)
    assert matcher.evaluate(r"C:\Users\TestUser\Downloads\ClientInvoices").light == Light.WHITE
    assert matcher.evaluate(r"D:\OneDrive\Documents\MyNotes").light == Light.WHITE
