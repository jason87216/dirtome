"""Stage 1 read-only real-machine scanner and anonymized report generator."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from validator.derive import LIGHT_EMOJI, Light
from validator.local_probe import LocalProbe, ProbeHit
from validator.matcher import MatchEvaluation, RuleMatcher
from validator.win_paths import (
    anonymize_path,
    is_cloud_placeholder,
    is_reparse_point,
    normalize_path,
    path_key,
)

HOT_ZONES: tuple[tuple[str, str], ...] = (
    ("LocalAppData", "software"),
    ("RoamingAppData", "software"),
    ("UserProfile", "software"),
    ("ProgramData", "software"),
    ("Documents", "personal"),
    ("Downloads", "personal"),
)


@dataclass
class ScannedEntry:
    zone: str
    zone_kind: str
    anon_path: str
    folder_name_anon: str
    evaluation: MatchEvaluation
    probe_hit: ProbeHit | None = None
    is_deep_probe: bool = False


@dataclass
class ZoneSummary:
    zone: str
    zone_kind: str
    root_anon: str
    total_first_level: int = 0
    rule_matched: int = 0
    rule_or_probe_matched: int = 0
    skipped_reparse: int = 0
    skipped_cloud: int = 0
    light_counts: dict[str, int] = field(
        default_factory=lambda: {"red": 0, "yellow": 0, "green": 0, "white": 0}
    )


@dataclass
class ScanReport:
    generated_utc: str
    elapsed_ms: float
    rules_loaded: int
    zones: list[ZoneSummary]
    entries: list[ScannedEntry]
    anchored_deep_entries: list[ScannedEntry]
    skipped_reparse_total: int
    skipped_cloud_total: int


def run_readonly_scan(
    matcher: RuleMatcher,
    known_folders: dict[str, str],
    *,
    local_probe: LocalProbe | None = None,
) -> ScanReport:
    """Scan the 6 hot zones strictly read-only (1st level + existing anchored rule targets)."""
    t0 = time.perf_counter()
    probe = local_probe or LocalProbe.from_windows_registry(known_folders)

    zone_summaries: list[ZoneSummary] = []
    entries: list[ScannedEntry] = []
    seen_first_level: set[str] = set()
    skipped_reparse_total = 0
    skipped_cloud_total = 0

    for zone_var, zone_kind in HOT_ZONES:
        root = known_folders.get(zone_var)
        if not root or not os.path.isdir(root):
            zone_summaries.append(
                ZoneSummary(zone=zone_var, zone_kind=zone_kind, root_anon="<missing>")
            )
            continue

        summary = ZoneSummary(
            zone=zone_var,
            zone_kind=zone_kind,
            root_anon=anonymize_path(root),
        )
        try:
            with os.scandir(root) as it:
                for entry in it:
                    if not entry.is_dir(follow_symlinks=False):
                        continue
                    norm = normalize_path(entry.path)
                    if not norm:
                        continue
                    if is_reparse_point(norm):
                        summary.skipped_reparse += 1
                        skipped_reparse_total += 1
                        continue
                    if is_cloud_placeholder(norm):
                        summary.skipped_cloud += 1
                        skipped_cloud_total += 1
                        continue

                    summary.total_first_level += 1
                    seen_first_level.add(path_key(norm))

                    ev = matcher.evaluate(norm)
                    summary.light_counts[ev.light.value] += 1
                    is_rule_hit = ev.light != Light.WHITE and ev.primary_rule is not None
                    if is_rule_hit:
                        summary.rule_matched += 1

                    ph = probe.lookup(norm) if zone_kind == "software" else None
                    if is_rule_hit or ph is not None:
                        summary.rule_or_probe_matched += 1

                    anon = anonymize_path(norm)
                    entries.append(
                        ScannedEntry(
                            zone=zone_var,
                            zone_kind=zone_kind,
                            anon_path=anon,
                            folder_name_anon=anon.rstrip("/").rsplit("/", 1)[-1],
                            evaluation=ev,
                            probe_hit=ph,
                        )
                    )
        except (PermissionError, OSError):
            pass

        zone_summaries.append(summary)

    # Probe existing anchored rule paths (e.g. Chrome/Edge/npm/pip caches deeper than level 1)
    # without doing any unbounded recursive directory crawl.
    deep_entries: list[ScannedEntry] = []
    for target in matcher.expand_anchored_targets():
        if path_key(target) in seen_first_level:
            continue
        if is_reparse_point(target):
            skipped_reparse_total += 1
            continue
        if is_cloud_placeholder(target):
            skipped_cloud_total += 1
            continue
        ev = matcher.evaluate(target)
        anon = anonymize_path(target)
        deep_entries.append(
            ScannedEntry(
                zone="AnchoredTarget",
                zone_kind="software",
                anon_path=anon,
                folder_name_anon=anon.rstrip("/").rsplit("/", 1)[-1],
                evaluation=ev,
                is_deep_probe=True,
            )
        )

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return ScanReport(
        generated_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        elapsed_ms=round(elapsed_ms, 2),
        rules_loaded=len(matcher.rules),
        zones=zone_summaries,
        entries=entries,
        anchored_deep_entries=deep_entries,
        skipped_reparse_total=skipped_reparse_total,
        skipped_cloud_total=skipped_cloud_total,
    )


def _entry_to_dict(e: ScannedEntry) -> dict[str, Any]:
    rule = e.evaluation.primary_rule
    text = rule.get_text("zh-TW") if rule else None
    return {
        "zone": e.zone,
        "zone_kind": e.zone_kind,
        "anon_path": e.anon_path,
        "light": e.evaluation.light.value,
        "reason_code": e.evaluation.reason_code,
        "rule_id": rule.id if rule else None,
        "rule_name": text.name if text else None,
        "inherited_from": e.evaluation.inherited_from,
        "parent_hint": e.evaluation.parent_hint,
        "conflicts": list(e.evaluation.conflicts),
        "local_probe": (
            {
                "kind": e.probe_hit.kind,
                "display_name": e.probe_hit.display_name,
                "publisher": e.probe_hit.publisher,
            }
            if e.probe_hit
            else None
        ),
        "human_review": "",
    }


def write_reports(report: ScanReport, out_dir: Path) -> tuple[Path, Path]:
    """Write anonymized Markdown and JSON reports to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = out_dir / f"scan_{stamp}.json"
    md_path = out_dir / f"scan_{stamp}.md"

    json_payload = {
        "generated_utc": report.generated_utc,
        "elapsed_ms": report.elapsed_ms,
        "rules_loaded": report.rules_loaded,
        "skipped_reparse_total": report.skipped_reparse_total,
        "skipped_cloud_total": report.skipped_cloud_total,
        "zones": [
            {
                "zone": z.zone,
                "zone_kind": z.zone_kind,
                "root_anon": z.root_anon,
                "total_first_level": z.total_first_level,
                "rule_matched": z.rule_matched,
                "rule_or_probe_matched": z.rule_or_probe_matched,
                "skipped_reparse": z.skipped_reparse,
                "skipped_cloud": z.skipped_cloud,
                "light_counts": z.light_counts,
            }
            for z in report.zones
        ],
        "entries": [_entry_to_dict(e) for e in report.entries],
        "anchored_deep_entries": [_entry_to_dict(e) for e in report.anchored_deep_entries],
    }
    json_path.write_text(
        json.dumps(json_payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Aggregate core software zones metric (LocalAppData + RoamingAppData + UserProfile)
    core_zones = [z for z in report.zones if z.zone in ("LocalAppData", "RoamingAppData", "UserProfile")]
    core_total = sum(z.total_first_level for z in core_zones)
    core_rule = sum(z.rule_matched for z in core_zones)
    core_probe = sum(z.rule_or_probe_matched for z in core_zones)
    core_rule_pct = (core_rule / core_total * 100.0) if core_total else 0.0
    core_probe_pct = (core_probe / core_total * 100.0) if core_total else 0.0

    all_entries = report.entries + report.anchored_deep_entries
    green_hits = [e for e in all_entries if e.evaluation.light == Light.GREEN]
    personal_hits = [
        e
        for e in report.entries
        if e.zone_kind == "personal" and e.evaluation.primary_rule is not None
    ]
    conflicts = [e for e in all_entries if e.evaluation.conflicts]

    lines: list[str] = [
        "# FolderAtlas Stage 1 真機唯讀驗證報告（已去識別化）",
        "",
        f"- 產生時間（UTC）：`{report.generated_utc}`",
        f"- 載入規則數：`{report.rules_loaded}`",
        f"- 掃描耗時：`{report.elapsed_ms:.1f} ms`（門檻 < 5000 ms）",
        f"- 略過 Symlink/Junction：`{report.skipped_reparse_total}`｜略過雲端佔位目錄：`{report.skipped_cloud_total}`",
        f"- **核心軟體三區覆蓋率（LocalAppData + RoamingAppData + UserProfile）**：",
        f"  - 純規則命中：`{core_rule} / {core_total}`（**{core_rule_pct:.1f}%**，目標 ≥ 40%）",
        f"  - 規則 + LocalProbe：`{core_probe} / {core_total}`（**{core_probe_pct:.1f}%**）",
        f"- **個人區（Documents / Downloads）誤命中規則數**：`{len(personal_hits)}`（門檻 = 0）",
        f"- **總綠燈命中數（需人工確認 False Green = 0）**：`{len(green_hits)}`",
        "",
        "## 1. 各熱區統計（第一層）",
        "",
        "| 熱區 | 類型 | 第一層目錄數 | 純規則命中 | 規則+LocalProbe | 🔴 | 🟡 | 🟢 | ⚪ | 略過連結 | 略過雲端 |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for z in report.zones:
        pct = (z.rule_matched / z.total_first_level * 100.0) if z.total_first_level else 0.0
        pct_p = (
            (z.rule_or_probe_matched / z.total_first_level * 100.0)
            if z.total_first_level
            else 0.0
        )
        lines.append(
            f"| `{z.zone}` | {z.zone_kind} | {z.total_first_level} | "
            f"{z.rule_matched} ({pct:.0f}%) | {z.rule_or_probe_matched} ({pct_p:.0f}%) | "
            f"{z.light_counts['red']} | {z.light_counts['yellow']} | "
            f"{z.light_counts['green']} | {z.light_counts['white']} | "
            f"{z.skipped_reparse} | {z.skipped_cloud} |"
        )

    lines.extend(["", "## 2. 全部 🟢 綠燈命中清單（附白話說明，人工覆核錯誤綠燈必為 0）", ""])
    if not green_hits:
        lines.append("_本次掃描未命中任何綠燈目錄。_")
    else:
        lines.append("| 路徑（去識別化） | 這是什麼 | 刪了會怎樣 | 規則 ID |")
        lines.append("| :--- | :--- | :--- | :--- |")
        for e in green_hits:
            rule = e.evaluation.primary_rule
            t = rule.get_text("zh-TW") if rule else None
            what = f"**{t.name}**：{t.purpose}" if t else ""
            impact = t.if_deleted if t else ""
            lines.append(
                f"| `{e.anon_path}` | {what} | {impact} | `{rule.id if rule else ''}` |"
            )

    matched_core = [
        e
        for e in report.entries
        if e.zone in ("LocalAppData", "RoamingAppData", "UserProfile")
        and e.evaluation.primary_rule is not None
    ]
    lines.extend(["", "## 2.5 核心三區已辨識目錄一覽（白話翻譯結果）", ""])
    if not matched_core:
        lines.append("_尚無命中項目。_")
    else:
        lines.append("| 燈號 | 熱區 | 資料夾 | 這是什麼 | 刪了會怎樣 |")
        lines.append("| :-: | :--- | :--- | :--- | :--- |")
        for e in sorted(matched_core, key=lambda x: (x.zone, x.folder_name_anon.casefold())):
            rule = e.evaluation.primary_rule
            t = rule.get_text("zh-TW") if rule else None
            what = f"**{t.name}**：{t.purpose}" if t else ""
            impact = t.if_deleted if t else ""
            lines.append(
                f"| {LIGHT_EMOJI[e.evaluation.light]} | `{e.zone}` | `{e.folder_name_anon}` | {what} | {impact} |"
            )

    lines.extend(["", "## 3. 個人區（Documents / Downloads）命中檢查（門檻 = 0）", ""])
    if not personal_hits:
        lines.append("✅ 個人區無任何目錄誤命中軟體規則。")
    else:
        for e in personal_hits:
            rid = e.evaluation.primary_rule.id if e.evaluation.primary_rule else ""
            lines.append(f"- `{e.anon_path}` → {LIGHT_EMOJI[e.evaluation.light]} `{rid}`")

    lines.extend(["", "## 4. 同層規則衝突檢查", ""])
    if not conflicts:
        lines.append("✅ 本次掃描無跨燈號規則衝突。")
    else:
        for e in conflicts:
            lines.append(f"- `{e.anon_path}`：{', '.join(e.evaluation.conflicts)}")

    lines.extend(["", "## 5. 核心三區未命中清單（作為補規則與 LocalProbe 評估依據）", ""])
    unmatched = [
        e
        for e in report.entries
        if e.zone in ("LocalAppData", "RoamingAppData", "UserProfile")
        and e.evaluation.primary_rule is None
    ]
    if not unmatched:
        lines.append("_核心三區第一層已全部命中。_")
    else:
        lines.append("| 熱區 | 目錄名 | LocalProbe 線索 |")
        lines.append("| :--- | :--- | :--- |")
        for e in sorted(unmatched, key=lambda x: (x.zone, x.folder_name_anon.casefold())):
            hint = (
                f"{e.probe_hit.display_name} ({e.probe_hit.publisher})"
                if e.probe_hit
                else "—"
            )
            lines.append(f"| `{e.zone}` | `{e.folder_name_anon}` | {hint} |")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path, json_path
