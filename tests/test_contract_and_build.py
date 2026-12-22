"""Contract tests: deterministic .json.gz build + cross-language fixture verification."""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

from validator.builder import build_dist
from validator.derive import Facts, Light, derive_light
from validator.matcher import MemoryFileSystemView, RuleMatcher
from validator.schema import load_rules_from_bundle_dict

REPO_ROOT = Path(__file__).resolve().parent.parent
RULES_DIR = REPO_ROOT / "rules" / "windows"
FIXTURE_PATH = Path(__file__).resolve().parent / "fixtures" / "windows-v1-cases.json"


def test_build_dist_deterministic_and_matches_manifest(tmp_path: Path) -> None:
    manifest_path, bundles = build_dist(RULES_DIR, tmp_path / "run1", revision=7)
    _, bundles_2 = build_dist(RULES_DIR, tmp_path / "run2", revision=7)

    assert len(bundles) == 2
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["manifest_schema"] == 1
    assert manifest["schema"] == 1
    assert manifest["revision"] == 7
    assert len(manifest["artifacts"]) == 2

    for b1, b2, art in zip(bundles, bundles_2, manifest["artifacts"]):
        bytes1 = b1.read_bytes()
        bytes2 = b2.read_bytes()
        # Deterministic gzip output (mtime=0)
        assert bytes1 == bytes2
        assert len(bytes1) == art["gzip_bytes"]
        assert hashlib.sha256(bytes1).hexdigest() == art["sha256"]

        raw = gzip.decompress(bytes1)
        assert len(raw) == art["raw_bytes"]
        doc = json.loads(raw.decode("utf-8"))
        assert doc["schema"] == 1
        assert doc["revision"] == 7
        assert doc["platform"] == "windows"
        assert len(doc["rules"]) >= 50

        # Contract invariant: compiled JSON must NOT include derived light,
        # and facts.user_data must be a string enum ("true"|"false"|"unknown").
        for r in doc["rules"]:
            assert "light" not in r
            assert isinstance(r["facts"]["user_data"], str)
            assert r["facts"]["user_data"] in ("true", "false", "unknown")
            assert len(r["content_hash"]) == 64


def test_cross_language_fixture_against_compiled_bundle(tmp_path: Path) -> None:
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    assert fixture["fixture_schema"] == 1

    # 1. Verify all 48 truth table combinations
    tt_cases = fixture["truth_table_cases"]
    assert len(tt_cases) == 48
    for case in tt_cases:
        facts = Facts(
            required_by=case["required_by"],
            user_data=case["user_data"],
            recovery=case["recovery"],
        )
        res = derive_light(facts)
        assert res.light.value == case["expected_light"], f"mismatch on {case}"
        assert res.reason_code == case["expected_reason_code"], f"reason mismatch on {case}"

    # 2. Verify match_cases against the compiled zh-TW .json.gz bundle
    _, bundles = build_dist(RULES_DIR, tmp_path / "dist", revision=1)
    zh_bundle_path = next(p for p in bundles if "zh-TW" in p.name)
    bundle_dict = json.loads(gzip.decompress(zh_bundle_path.read_bytes()).decode("utf-8"))
    rules, errs = load_rules_from_bundle_dict(bundle_dict, fail_closed=True)
    assert errs == []

    fs = MemoryFileSystemView(
        children={k: set(v) for k, v in fixture["fs_children"].items()},
        unreadable=set(fixture["unreadable_dirs"]),
        reparse_points=set(fixture["reparse_points"]),
    )
    matcher = RuleMatcher(rules, fixture["known_folders"], fs)

    for mc in fixture["match_cases"]:
        ev = matcher.evaluate(mc["path"])
        assert ev.light.value == mc["expected_light"], f"light mismatch on {mc['name']}: got {ev}"
        if "expected_rule_id" in mc:
            actual_id = ev.primary_rule.id if ev.primary_rule else None
            assert actual_id == mc["expected_rule_id"], f"rule_id mismatch on {mc['name']}"
        if "expected_reason_code" in mc:
            assert ev.reason_code == mc["expected_reason_code"], f"reason mismatch on {mc['name']}"
        if "expected_inherited_from" in mc:
            assert ev.inherited_from == mc["expected_inherited_from"], f"inherit mismatch on {mc['name']}"
        if mc.get("expect_parent_hint_contains"):
            assert ev.parent_hint and mc["expect_parent_hint_contains"] in ev.parent_hint

    # 3. Verify fail_closed_cases (unknown keys & unreadable conditions block looser green rules)
    for fc in fixture["fail_closed_cases"]:
        fc_rules, _ = load_rules_from_bundle_dict(fc["bundle"], fail_closed=True)
        fc_fs = MemoryFileSystemView(
            children={k: set(v) for k, v in fc.get("fs_children", {}).items()},
            unreadable=set(fc.get("unreadable_dirs", [])),
        )
        fc_matcher = RuleMatcher(fc_rules, fixture["known_folders"], fc_fs)
        ev = fc_matcher.evaluate(fc["target_path"])
        assert ev.light == Light(fc["expected_light"]), f"fail_closed light mismatch on {fc['name']}"
        assert ev.reason_code == fc["expected_reason_code"], f"fail_closed reason mismatch on {fc['name']}"
        if "expected_rule_id" in fc:
            actual_id = ev.primary_rule.id if ev.primary_rule else None
            assert actual_id == fc["expected_rule_id"], f"fail_closed rule_id mismatch on {fc['name']}"
        if "expected_inherited_from" in fc:
            assert ev.inherited_from == fc["expected_inherited_from"], f"fail_closed inherited_from mismatch on {fc['name']}"
