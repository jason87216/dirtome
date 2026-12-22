"""Validator checks independent of the on-disk rule catalog."""

import io
import json
import sys
from dataclasses import replace

import pytest

from validator import cli, win_paths
from validator.builder import build_bundle_bytes
from validator.matcher import MemoryFileSystemView, RuleMatcher
from validator.schema import parse_rule_dict


@pytest.fixture
def raw_rule():
    return {
        "id": "windows.previous",
        "platform": ["windows"],
        "match": {"paths": ["{SystemDrive}/Windows.old"]},
        "facts": {"required_by": "none", "user_data": "unknown", "recovery": "unknown"},
        "text": {
            "en": {"name": "npm cache", "purpose": "Docker system data", "if_deleted": "Unknown"},
            "zh-TW": {"name": "快取", "purpose": "儲存套件", "if_deleted": "未知"},
        },
        "sources": ["https://example.com/"],
    }


def test_system_drive(raw_rule, monkeypatch):
    rule, errors = parse_rule_dict(raw_rule)
    assert rule and not errors
    monkeypatch.setenv("SYSTEMDRIVE", "d:\\")
    monkeypatch.setattr(win_paths, "KNOWN_FOLDER_GUIDS", {"Windows": "test"})
    monkeypatch.setattr(win_paths, "_get_known_folder_win32", lambda guid: r"C:\Windows")
    folders = win_paths.resolve_known_folders()
    assert folders["SystemDrive"] == "C:"
    matcher = RuleMatcher([rule], folders, MemoryFileSystemView(children={}))
    assert matcher.evaluate("C:/Windows.old").primary_rule == rule
    assert matcher.evaluate("D:/Windows.old").primary_rule is None
    assert matcher.evaluate("C:/Other/Windows.old").primary_rule is None

    monkeypatch.setattr(win_paths, "_get_known_folder_win32", lambda guid: None)
    assert win_paths.resolve_known_folders()["SystemDrive"] == "D:"
    monkeypatch.delenv("SYSTEMDRIVE")
    assert "SystemDrive" not in win_paths.resolve_known_folders()
    raw_rule["match"]["paths"] = ["Other/{SystemDrive}/Windows.old"]
    assert any("first segment" in e for e in parse_rule_dict(raw_rule)[1])


@pytest.mark.parametrize("locale,key,command", [
    ("en", "name", "npm cache clean"),
    ("en", "purpose", "pnpm store prune"),
    ("zh-TW", "if_deleted", "執行PIP  cache purge。"),
    ("zh-TW", "advice", "uv cache clean"),
    ("en", "advice", "dotnet nuget locals all --clear"),
    ("en", "advice", "docker system prune"),
    ("en", "advice", "rm -rf"),
    ("en", "advice", "del /q"),
    ("en", "advice", "rd /s"),
    ("en", "advice", "rmdir /s"),
    ("en", "advice", "Remove-Item"),
    ("en", "advice", "rustup toolchain uninstall"),
    ("en", "advice", "rustup toolchain list/uninstall"),
    ("en", "advice", "del *.tmp"),
    ("en", "advice", "rm cache/*"),
])
def test_cleanup_commands_strict_only(raw_rule, locale, key, command):
    raw_rule["text"][locale][key] = command
    rule, errors = parse_rule_dict(raw_rule)
    assert rule is None
    assert any(f"text.{locale}.{key} forbids cleanup command" in e for e in errors)
    rule, errors = parse_rule_dict(raw_rule, fail_closed=True)
    assert rule and not rule.disabled_fail_closed and not errors


def test_bundle_excludes_deprecated(raw_rule):
    active, errors = parse_rule_dict(raw_rule)
    assert active and not errors
    old = replace(active, id="windows.old", status="deprecated")
    raw, _ = build_bundle_bytes([old, active], platform="windows", locale="en", revision=1)
    assert [r["id"] for r in json.loads(raw)["rules"]] == [active.id]


def test_cli_cp950(monkeypatch):
    stream = io.TextIOWrapper(io.BytesIO(), encoding="cp950")
    monkeypatch.setattr(sys, "stdout", stream)
    monkeypatch.setattr(cli, "load_rules_from_dir", lambda *args, **kwargs: ([], []))
    assert cli.main(["validate-rules"]) == 0
    stream.flush()
    assert b"OK: 0 active rules" in stream.buffer.getvalue()
