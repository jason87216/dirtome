"""Android Phase 0 unit tests, multi-platform build tests, and Android v1 contract fixture tests."""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

from validator.builder import build_dist
from validator.derive import Facts, Light, derive_light
from validator.matcher import MemoryFileSystemView, RuleMatcher, _ancestors_of, _parent_of
from validator.schema import load_rules_from_bundle_dict, load_rules_from_dir, parse_rule_dict

ROOT = Path(__file__).resolve().parent.parent
WINDOWS_RULES_DIR = ROOT / "rules" / "windows"
ANDROID_RULES_DIR = ROOT / "rules" / "android"
ANDROID_FIXTURE_PATH = ROOT / "tests" / "fixtures" / "android-v1-cases.json"

ANDROID_KNOWN_FOLDERS = {
    "InternalStorage": "/storage/emulated/0",
}


def _sample_rule(
    rid: str,
    paths: list[str],
    *,
    platform: list[str] | None = None,
    applies_to: str = "self",
    facts: dict[str, object] | None = None,
    exclude_paths: list[str] | None = None,
    parent_contains: list[str] | None = None,
    self_contains: list[str] | None = None,
) -> dict[str, object]:
    return {
        "id": rid,
        "platform": platform or ["android"],
        "status": "active",
        "applies_to": applies_to,
        "match": {
            "paths": paths,
            "exclude_paths": exclude_paths or [],
            "parent_contains": parent_contains or [],
            "self_contains": self_contains or [],
        },
        "stop_descend": applies_to == "subtree",
        "facts": facts
        or {
            "required_by": "none",
            "user_data": True,
            "recovery": "unknown",
        },
        "text": {
            "zh-TW": {"name": rid, "purpose": "用途", "if_deleted": "影響"},
            "en": {"name": rid, "purpose": "Purpose", "if_deleted": "Impact"},
        },
        "sources": [{"url": "https://developer.android.com/training/data-storage", "accessed": "2026-12-30"}],
    }


def test_schema_platform_specific_known_folders() -> None:
    # Android rule using {InternalStorage} is valid
    rule_ok, errs_ok = parse_rule_dict(_sample_rule("android.dcim", ["{InternalStorage}/DCIM"]))
    assert errs_ok == []
    assert rule_ok is not None

    # Windows rule using {InternalStorage} must fail strict validation
    _, errs_win = parse_rule_dict(
        _sample_rule("win.bad-var", ["{InternalStorage}/DCIM"], platform=["windows"])
    )
    assert any("InternalStorage" in e for e in errs_win)

    # Android rule using Windows-only {LocalAppData} must fail strict validation
    _, errs_and = parse_rule_dict(
        _sample_rule("android.bad-var", ["{LocalAppData}/Foo"], platform=["android"])
    )
    assert any("LocalAppData" in e for e in errs_and)

    # Cross-platform globstar rule without OS-specific variables is valid
    rule_both, errs_both = parse_rule_dict(
        _sample_rule("common.thumbnails", ["**/.thumbnails"], platform=["windows", "android"])
    )
    assert errs_both == []
    assert rule_both is not None


def test_posix_parent_and_ancestors() -> None:
    assert _parent_of("/") is None
    assert _parent_of("/storage") == "/"
    assert _parent_of("/storage/emulated/0") == "/storage/emulated"
    assert _ancestors_of("/storage/emulated/0/DCIM") == [
        "/storage/emulated/0",
        "/storage/emulated",
        "/storage",
        "/",
    ]


def test_android_matcher_hard_protected_casefold_and_isolation() -> None:
    dcim_rule, errs1 = parse_rule_dict(_sample_rule("android.dcim", ["{InternalStorage}/DCIM"]))
    root_rule, errs2 = parse_rule_dict(_sample_rule("android.internal-storage", ["{InternalStorage}"]))
    win_rule, errs3 = parse_rule_dict(
        _sample_rule("win.only", ["{LocalAppData}/Foo"], platform=["windows"])
    )
    assert not errs1 and not errs2 and not errs3
    assert dcim_rule and root_rule and win_rule

    fs = MemoryFileSystemView(children={})
    matcher = RuleMatcher([dcim_rule, root_rule, win_rule], ANDROID_KNOWN_FOLDERS, fs, platform="android")

    # Hard-protected Android roots and ancestors
    for prot in ("/", "/system", "/data", "/storage", "/storage/emulated"):
        ev = matcher.evaluate(prot)
        assert ev.light == Light.RED
        assert ev.reason_code == "HARD_PROTECTED"

    # InternalStorage root is HARD_PROTECTED and attaches matching primary_rule
    ev_root = matcher.evaluate("/storage/emulated/0/")
    assert ev_root.light == Light.RED
    assert ev_root.reason_code == "HARD_PROTECTED"
    assert ev_root.primary_rule and ev_root.primary_rule.id == "android.internal-storage"

    # Case-insensitive matching on Android shared storage
    ev_dcim = matcher.evaluate("/storage/emulated/0/dcim")
    assert ev_dcim.light == Light.RED
    assert ev_dcim.reason_code == "USER_DATA_LOSS"
    assert ev_dcim.primary_rule and ev_dcim.primary_rule.id == "android.dcim"

    # Unrelated path stays WHITE
    ev_miss = matcher.evaluate("/storage/emulated/0/RandomFolder")
    assert ev_miss.light == Light.WHITE
    assert ev_miss.reason_code == "NO_RULE"


def test_multi_platform_build_dist_deterministic(tmp_path: Path) -> None:
    android_dir = tmp_path / "android_rules"
    android_dir.mkdir()
    (android_dir / "system.yaml").write_text(
        """schema: 1
rules:
  - id: android.dcim
    platform: [android]
    status: active
    applies_to: self
    match:
      paths:
        - "{InternalStorage}/DCIM"
    facts:
      required_by: none
      user_data: true
      recovery: unknown
    text:
      zh-TW:
        name: 相機照片與影片（DCIM）
        purpose: 系統相機保存照片與錄影的標準目錄。
        if_deleted: 未備份的照片與影片可能遺失。
      en:
        name: Camera Photos and Videos (DCIM)
        purpose: Standard directory where camera apps store photos and videos.
        if_deleted: Unbacked-up photos and videos may be lost.
    sources:
      - url: "https://developer.android.com/reference/android/os/Environment#DIRECTORY_DCIM"
        accessed: "2026-12-30"
""",
        encoding="utf-8",
    )

    out1 = tmp_path / "dist1"
    out2 = tmp_path / "dist2"
    m1, b1 = build_dist(
        WINDOWS_RULES_DIR,
        out1,
        revision=99,
        extra_platforms={"android": android_dir},
    )
    m2, b2 = build_dist(
        WINDOWS_RULES_DIR,
        out2,
        revision=99,
        extra_platforms={"android": android_dir},
    )

    names1 = [p.name for p in b1]
    assert names1 == [
        "rules.windows.zh-TW.v1.json.gz",
        "rules.windows.en.v1.json.gz",
        "rules.android.zh-TW.v1.json.gz",
        "rules.android.en.v1.json.gz",
    ]
    assert [p.name for p in b2] == names1

    # Byte-for-byte deterministic across runs
    for p1, p2 in zip(b1, b2):
        assert p1.read_bytes() == p2.read_bytes()

    manifest = json.loads(m1.read_text(encoding="utf-8"))
    by_file = {a["file"]: a for a in manifest["artifacts"]}
    assert by_file["rules.windows.zh-TW.v1.json.gz"]["platform"] == "windows"
    assert by_file["rules.android.zh-TW.v1.json.gz"]["platform"] == "android"
    for p in b1:
        raw_gz = p.read_bytes()
        assert hashlib.sha256(raw_gz).hexdigest() == by_file[p.name]["sha256"]


def test_real_android_rules_and_cross_language_fixture(tmp_path: Path) -> None:
    assert ANDROID_RULES_DIR.is_dir(), "rules/android/ directory must exist"
    assert ANDROID_FIXTURE_PATH.is_file(), "tests/fixtures/android-v1-cases.json must exist"

    rules, errors = load_rules_from_dir(ANDROID_RULES_DIR, fail_closed=False)
    assert errors == [], f"Android rule schema errors: {errors}"
    assert len(rules) >= 20, f"Expected at least 20 Wave A1 Android rules, got {len(rules)}"
    for r in rules:
        assert r.id.startswith("android."), f"Android rule ID must start with 'android.': {r.id}"
        if Path(r.source_file).name != "system.yaml":
            assert r.id.count(".") >= 2, f"Non-system Android rule ID must use android.<app>.<purpose>: {r.id}"

    _, bundles = build_dist(ANDROID_RULES_DIR, tmp_path / "dist", platform="android", revision=1)
    zh_bundle_path = next(p for p in bundles if "android.zh-TW" in p.name)
    bundle_dict = json.loads(gzip.decompress(zh_bundle_path.read_bytes()).decode("utf-8"))
    assert bundle_dict["platform"] == "android"
    loaded_rules, errs = load_rules_from_bundle_dict(bundle_dict, fail_closed=True)
    assert errs == []

    fixture = json.loads(ANDROID_FIXTURE_PATH.read_text(encoding="utf-8"))
    assert fixture["fixture_schema"] == 1
    assert fixture["platform"] == "android"

    for case in fixture["truth_table_cases"]:
        res = derive_light(Facts(case["required_by"], case["user_data"], case["recovery"]))
        assert res.light.value == case["expected_light"]
        assert res.reason_code == case["expected_reason_code"]

    fs = MemoryFileSystemView(
        children={k: set(v) for k, v in fixture["fs_children"].items()},
        unreadable=set(fixture["unreadable_dirs"]),
        reparse_points=set(fixture["reparse_points"]),
    )
    matcher = RuleMatcher(loaded_rules, fixture["known_folders"], fs, platform="android")

    for mc in fixture["match_cases"]:
        ev = matcher.evaluate(mc["path"])
        assert ev.light.value == mc["expected_light"], f"light mismatch on {mc['name']}: got {ev}"
        if "expected_rule_id" in mc:
            actual_id = ev.primary_rule.id if ev.primary_rule else None
            assert actual_id == mc["expected_rule_id"], f"rule_id mismatch on {mc['name']}: got {actual_id}"
        if "expected_reason_code" in mc:
            assert ev.reason_code == mc["expected_reason_code"], f"reason mismatch on {mc['name']}: got {ev.reason_code}"
        if "expected_inherited_from" in mc:
            assert ev.inherited_from == mc["expected_inherited_from"], f"inherit mismatch on {mc['name']}"

    for fc in fixture["fail_closed_cases"]:
        fc_rules, _ = load_rules_from_bundle_dict(fc["bundle"], fail_closed=True)
        fc_fs = MemoryFileSystemView(
            children={k: set(v) for k, v in fc.get("fs_children", {}).items()},
            unreadable=set(fc.get("unreadable_dirs", [])),
            reparse_points=set(fc.get("reparse_points", [])),
        )
        fc_matcher = RuleMatcher(fc_rules, fixture["known_folders"], fc_fs, platform="android")
        ev = fc_matcher.evaluate(fc["target_path"])
        assert ev.light.value == fc["expected_light"], f"fail_closed light mismatch on {fc['name']}"
        if "expected_reason_code" in fc:
            assert ev.reason_code == fc["expected_reason_code"], f"fail_closed reason mismatch on {fc['name']}"
        if "expected_rule_id" in fc:
            actual_id = ev.primary_rule.id if ev.primary_rule else None
            assert actual_id == fc["expected_rule_id"], f"fail_closed rule_id mismatch on {fc['name']}"
