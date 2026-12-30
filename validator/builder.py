"""Compile validated YAML rules into deterministic .json.gz bundles and manifest.json."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from validator.aliases import ALIAS_LOCALES, AliasPack, load_aliases_from_dir
from validator.schema import Rule, load_rules_from_dir

SUPPORTED_LOCALES = ("zh-TW", "en")


def serialize_rule_for_bundle(rule: Rule, locale: str) -> dict[str, Any]:
    """Serialize one active rule for a single-locale compiled bundle.

    Intentionally omits derived `light` so clients always derive lights locally
    from `facts`. All three `facts` values are serialized as strings
    ("true"|"false"|"unknown", etc.) for clean strongly-typed C#/Kotlin parsing.
    """
    loc_text = rule.text.get(locale)
    actual_locale = locale if loc_text is not None else "en"
    if loc_text is None:
        loc_text = rule.text["en"]

    return {
        "id": rule.id,
        "applies_to": rule.applies_to,
        "match": {
            "paths": list(rule.match.paths),
            "exclude_paths": list(rule.match.exclude_paths),
            "parent_contains": list(rule.match.parent_contains),
            "self_contains": list(rule.match.self_contains),
        },
        "stop_descend": rule.stop_descend,
        "facts": {
            "required_by": rule.facts.required_by,
            "user_data": rule.facts.user_data,
            "recovery": rule.facts.recovery,
        },
        "text": {
            "name": loc_text.name,
            "purpose": loc_text.purpose,
            "if_deleted": loc_text.if_deleted,
            "advice": loc_text.advice,
            "locale": actual_locale,
        },
        "sources": [s.url for s in rule.sources],
        "content_hash": rule.content_hash,
    }


def build_bundle_bytes(
    rules: list[Rule],
    *,
    platform: str,
    locale: str,
    revision: int,
) -> tuple[bytes, bytes]:
    """Return (raw_json_bytes, deterministic_gzip_bytes) for one platform+locale bundle."""
    platform_rules = sorted(
        (
            r for r in rules
            if r.status == "active" and platform in r.platform and not r.disabled_fail_closed
        ),
        key=lambda r: r.id,
    )
    bundle = {
        "schema": 1,
        "revision": revision,
        "platform": platform,
        "locale": locale,
        "rules": [serialize_rule_for_bundle(r, locale) for r in platform_rules],
    }
    raw_bytes = json.dumps(
        bundle,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=False,
    ).encode("utf-8")

    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=9) as gz:
        gz.write(raw_bytes)
    gz_bytes = buf.getvalue()
    return raw_bytes, gz_bytes


def build_alias_bundle_bytes(
    pack: AliasPack,
    *,
    locale: str,
    revision: int,
) -> tuple[bytes, bytes]:
    """Return (raw_json_bytes, deterministic_gzip_bytes) for one Chinese alias bundle."""
    folders, files = pack.mapping_for_locale(locale)
    bundle = {
        "schema": 1,
        "kind": "aliases",
        "revision": revision,
        "locale": locale,
        "folders": folders,
        "files": files,
    }
    raw_bytes = json.dumps(
        bundle,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=False,
    ).encode("utf-8")

    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=9) as gz:
        gz.write(raw_bytes)
    gz_bytes = buf.getvalue()
    return raw_bytes, gz_bytes


def build_dist(
    rules_dir: Path,
    out_dir: Path,
    *,
    platform: str = "windows",
    locales: tuple[str, ...] = SUPPORTED_LOCALES,
    revision: int = 1,
    aliases_dir: Path | None = None,
    alias_locales: tuple[str, ...] = ALIAS_LOCALES,
    extra_platforms: dict[str, Path] | None = None,
) -> tuple[Path, list[Path]]:
    """Validate rules (and optional aliases) strictly and compile .json.gz bundles + manifest.json."""
    platform_sources: list[tuple[str, list[Rule]]] = []
    rules, errors = load_rules_from_dir(rules_dir, fail_closed=False)
    if errors:
        raise ValueError(f"Cannot build: {len(errors)} rule validation error(s): {errors[:3]}")
    if not any(r.status == "active" and platform in r.platform for r in rules):
        raise ValueError(f"Cannot build ({platform}): no active rules for platform in {rules_dir}")
    platform_sources.append((platform, rules))

    for extra_plat, extra_dir in (extra_platforms or {}).items():
        if extra_plat == platform:
            raise ValueError(f"Cannot build: duplicate platform {extra_plat!r}")
        extra_rules, extra_errors = load_rules_from_dir(extra_dir, fail_closed=False)
        if extra_errors:
            raise ValueError(
                f"Cannot build ({extra_plat}): {len(extra_errors)} rule validation error(s): {extra_errors[:3]}"
            )
        if not any(r.status == "active" and extra_plat in r.platform for r in extra_rules):
            raise ValueError(
                f"Cannot build ({extra_plat}): no active rules for platform in {extra_dir}"
            )
        platform_sources.append((extra_plat, extra_rules))

    alias_pack: AliasPack | None = None
    if aliases_dir is not None:
        alias_pack, alias_errors = load_aliases_from_dir(aliases_dir)
        if alias_errors:
            raise ValueError(
                f"Cannot build: {len(alias_errors)} alias validation error(s): {alias_errors[:3]}"
            )

    out_dir.mkdir(parents=True, exist_ok=True)
    artifacts: list[dict[str, Any]] = []
    written_bundles: list[Path] = []

    for plat, plat_rules in platform_sources:
        for locale in locales:
            raw_bytes, gz_bytes = build_bundle_bytes(
                plat_rules, platform=plat, locale=locale, revision=revision
            )
            filename = f"rules.{plat}.{locale}.v1.json.gz"
            bundle_path = out_dir / filename
            bundle_path.write_bytes(gz_bytes)
            written_bundles.append(bundle_path)
            artifacts.append(
                {
                    "platform": plat,
                    "locale": locale,
                    "file": filename,
                    "gzip_bytes": len(gz_bytes),
                    "raw_bytes": len(raw_bytes),
                    "sha256": hashlib.sha256(gz_bytes).hexdigest(),
                }
            )

    if alias_pack is not None:
        for locale in alias_locales:
            raw_bytes, gz_bytes = build_alias_bundle_bytes(
                alias_pack, locale=locale, revision=revision
            )
            filename = f"aliases.{locale}.v1.json.gz"
            bundle_path = out_dir / filename
            bundle_path.write_bytes(gz_bytes)
            written_bundles.append(bundle_path)
            artifacts.append(
                {
                    "kind": "aliases",
                    "platform": "common",
                    "locale": locale,
                    "file": filename,
                    "gzip_bytes": len(gz_bytes),
                    "raw_bytes": len(raw_bytes),
                    "sha256": hashlib.sha256(gz_bytes).hexdigest(),
                }
            )

    manifest = {
        "manifest_schema": 1,
        "schema": 1,
        "revision": revision,
        "min_app_version": "0.1.0",
        "published_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "artifacts": artifacts,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return manifest_path, written_bundles
