"""CLI entry point for DirTome validator."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from validator.aliases import load_aliases_from_dir
from validator.builder import build_dist
from validator.derive import LIGHT_EMOJI, derive_light
from validator.matcher import RuleMatcher
from validator.scanner import run_readonly_scan, write_reports
from validator.schema import load_rules_from_dir
from validator.signing import sign_manifest_file
from validator.win_paths import resolve_known_folders


def cmd_validate_rules(rules_dir: Path) -> int:
    rules, errors = load_rules_from_dir(rules_dir, fail_closed=False)
    if errors:
        print(f"FAILED: {len(errors)} schema error(s) found:")
        for err in errors:
            print(f"  - {err}")
        return 1

    counts = {"red": 0, "yellow": 0, "green": 0, "white": 0}
    for r in rules:
        res = derive_light(r.facts)
        counts[res.light.value] += 1

    print(
        f"OK: {len(rules)} active rules validated "
        f"(🔴 {counts['red']} | 🟡 {counts['yellow']} | 🟢 {counts['green']} | ⚪ {counts['white']})"
    )
    return 0


def cmd_scan(rules_dir: Path, out_dir: Path) -> int:
    rules, errors = load_rules_from_dir(rules_dir, fail_closed=False)
    if errors:
        print(f"FAILED: cannot scan because {len(errors)} rule schema error(s) exist:")
        for err in errors:
            print(f"  - {err}")
        return 1

    known_folders = resolve_known_folders()
    matcher = RuleMatcher(rules, known_folders)
    report = run_readonly_scan(matcher, known_folders)
    md_path, json_path = write_reports(report, out_dir)

    core_zones = [
        z for z in report.zones if z.zone in ("LocalAppData", "RoamingAppData", "UserProfile")
    ]
    core_total = sum(z.total_first_level for z in core_zones)
    core_rule = sum(z.rule_matched for z in core_zones)
    core_probe = sum(z.rule_or_probe_matched for z in core_zones)
    rule_pct = (core_rule / core_total * 100.0) if core_total else 0.0
    probe_pct = (core_probe / core_total * 100.0) if core_total else 0.0

    all_entries = report.entries + report.anchored_deep_entries
    green_hits = [e for e in all_entries if e.evaluation.light.value == "green"]
    personal_hits = [
        e
        for e in report.entries
        if e.zone_kind == "personal" and e.evaluation.primary_rule is not None
    ]

    print(f"Scan finished in {report.elapsed_ms:.1f} ms ({report.rules_loaded} rules)")
    print(
        f"Core 3 zones (LocalAppData/RoamingAppData/UserProfile): "
        f"rules={core_rule}/{core_total} ({rule_pct:.1f}%), "
        f"rules+LocalProbe={core_probe}/{core_total} ({probe_pct:.1f}%)"
    )
    print(f"Personal zones (Documents/Downloads) rule hits: {len(personal_hits)}")
    print(f"Green hits to human-verify: {len(green_hits)}")
    for e in green_hits:
        rid = e.evaluation.primary_rule.id if e.evaluation.primary_rule else ""
        print(f"  {LIGHT_EMOJI[e.evaluation.light]} {e.anon_path} [{rid}]")
    print(f"Reports written:")
    print(f"  Markdown: {md_path}")
    print(f"  JSON:     {json_path}")
    return 0


def cmd_validate_aliases(aliases_dir: Path) -> int:
    try:
        pack, errors = load_aliases_from_dir(aliases_dir)
    except ImportError as exc:
        print(f"FAILED: {exc}")
        return 1
    if errors:
        print(f"FAILED: {len(errors)} alias schema error(s) found:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print(
        f"OK: {len(pack.folders)} folder aliases + {len(pack.files)} file aliases validated "
        f"(total {len(pack.folders) + len(pack.files)}, glossary {len(pack.glossary)})"
    )
    return 0


def cmd_build(
    rules_dir: Path,
    out_dir: Path,
    revision: int,
    aliases_dir: Path | None = None,
    *,
    no_aliases: bool = False,
    android_rules_dir: Path | None = None,
    no_android: bool = False,
) -> int:
    effective_aliases: Path | None = None
    explicit_aliases = aliases_dir is not None
    if not no_aliases:
        if aliases_dir is not None:
            effective_aliases = aliases_dir
        else:
            default_aliases = Path("aliases")
            if default_aliases.is_dir():
                effective_aliases = default_aliases

    extra_platforms: dict[str, Path] = {}
    if not no_android:
        if android_rules_dir is not None:
            extra_platforms["android"] = android_rules_dir
        else:
            default_android = Path("rules/android")
            if default_android.is_dir() and any(default_android.rglob("*.yaml")):
                extra_platforms["android"] = default_android

    try:
        manifest_path, bundles = build_dist(
            rules_dir,
            out_dir,
            revision=revision,
            aliases_dir=effective_aliases,
            extra_platforms=extra_platforms or None,
        )
    except ImportError as exc:
        if explicit_aliases:
            print(f"FAILED: {exc}")
            return 1
        print(f"NOTE: skipping alias bundles ({exc})")
        try:
            manifest_path, bundles = build_dist(
                rules_dir,
                out_dir,
                revision=revision,
                aliases_dir=None,
                extra_platforms=extra_platforms or None,
            )
        except ValueError as val_exc:
            print(f"FAILED: {val_exc}")
            return 1
    except ValueError as exc:
        print(f"FAILED: {exc}")
        return 1
    print(f"Built {len(bundles)} bundle(s) at revision {revision}:")
    for b in bundles:
        print(f"  - {b} ({b.stat().st_size} bytes)")
    print(f"Manifest: {manifest_path}")
    return 0


def cmd_sign_manifest(manifest: Path, out_path: Path, expected_public_key: str | None) -> int:
    try:
        pub = sign_manifest_file(manifest, out_path, expected_public_key=expected_public_key)
    except Exception as exc:
        print(f"FAILED: {exc}")
        return 1
    print(f"Signed {manifest} -> {out_path} (public key: {pub.hex()})")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure") and sys.stdout.encoding != "utf-8":
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(prog="dirtome-validator")
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate-rules", help="Validate all rule YAML files strictly")
    p_val.add_argument("--rules-dir", type=Path, default=Path("rules/windows"))

    p_val_alias = sub.add_parser(
        "validate-aliases", help="Validate all Chinese display alias YAML files strictly"
    )
    p_val_alias.add_argument("--aliases-dir", type=Path, default=Path("aliases"))

    p_build = sub.add_parser("build", help="Compile rules into .json.gz bundles + manifest.json")
    p_build.add_argument("--rules-dir", type=Path, default=Path("rules/windows"))
    p_build.add_argument("--android-rules-dir", type=Path, default=None)
    p_build.add_argument("--no-android", action="store_true")
    p_build.add_argument("--aliases-dir", type=Path, default=None)
    p_build.add_argument("--no-aliases", action="store_true")
    p_build.add_argument("--out-dir", type=Path, default=Path("dist"))
    p_build.add_argument("--revision", type=int, default=1)

    p_scan = sub.add_parser("scan", help="Run read-only Stage 1 verification scan on this PC")
    p_scan.add_argument("--rules-dir", type=Path, default=Path("rules/windows"))
    p_scan.add_argument("--out-dir", type=Path, default=Path("reports"))

    p_sign = sub.add_parser("sign-manifest", help="Sign manifest.json with Ed25519 key from env")
    p_sign.add_argument("--manifest", type=Path, default=Path("dist/manifest.json"))
    p_sign.add_argument("--out", type=Path, default=Path("dist/manifest.json.sig"))
    p_sign.add_argument("--expected-public-key", type=str, default=None)

    args = parser.parse_args(argv)
    if args.command == "validate-rules":
        return cmd_validate_rules(args.rules_dir)
    if args.command == "validate-aliases":
        return cmd_validate_aliases(args.aliases_dir)
    if args.command == "build":
        return cmd_build(
            args.rules_dir,
            args.out_dir,
            args.revision,
            aliases_dir=args.aliases_dir,
            no_aliases=args.no_aliases,
            android_rules_dir=args.android_rules_dir,
            no_android=args.no_android,
        )
    if args.command == "scan":
        return cmd_scan(args.rules_dir, args.out_dir)
    if args.command == "sign-manifest":
        return cmd_sign_manifest(args.manifest, args.out, args.expected_public_key)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
