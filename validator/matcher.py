"""Deterministic rule matcher with Fail-Closed semantics and subtree inheritance."""

from __future__ import annotations

import fnmatch
import os
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from validator.derive import LIGHT_PRIORITY, Light, derive_light
from validator.schema import Rule, VAR_TOKEN_RE
from validator.win_paths import (
    build_hard_protected_roots,
    is_cloud_placeholder,
    is_hard_protected,
    is_reparse_point,
    normalize_path,
    path_key,
)


class TriState(str, Enum):
    TRUE = "true"
    FALSE = "false"
    UNKNOWN = "unknown"


class FileSystemView:
    """Abstract read-only filesystem metadata provider (never opens file content)."""

    def list_child_names(self, norm_dir: str) -> tuple[TriState, set[str]]:
        raise NotImplementedError

    def is_reparse(self, norm_path: str) -> bool:
        return False

    def is_cloud_only(self, norm_path: str) -> bool:
        return False


class RealFileSystemView(FileSystemView):
    """Real Windows read-only metadata view using os.scandir and Win32 attributes."""

    def __init__(self) -> None:
        self._cache: dict[str, tuple[TriState, set[str]]] = {}

    def list_child_names(self, norm_dir: str) -> tuple[TriState, set[str]]:
        key = path_key(norm_dir)
        if key in self._cache:
            return self._cache[key]
        if self.is_reparse(norm_dir) or self.is_cloud_only(norm_dir):
            res = (TriState.UNKNOWN, set())
            self._cache[key] = res
            return res
        try:
            names: set[str] = set()
            with os.scandir(norm_dir) as it:
                for entry in it:
                    names.add(entry.name.casefold())
            res = (TriState.TRUE, names)
        except (PermissionError, FileNotFoundError, OSError):
            res = (TriState.UNKNOWN, set())
        self._cache[key] = res
        return res

    def is_reparse(self, norm_path: str) -> bool:
        return is_reparse_point(norm_path)

    def is_cloud_only(self, norm_path: str) -> bool:
        return is_cloud_placeholder(norm_path)


class MemoryFileSystemView(FileSystemView):
    """In-memory filesystem view for deterministic unit testing."""

    def __init__(
        self,
        children: dict[str, set[str]] | None = None,
        *,
        unreadable: set[str] | None = None,
        reparse_points: set[str] | None = None,
        cloud_only: set[str] | None = None,
    ) -> None:
        self._children = {
            path_key(normalize_path(k) or k): {c.casefold() for c in v}
            for k, v in (children or {}).items()
        }
        self._unreadable = {path_key(normalize_path(p) or p) for p in (unreadable or set())}
        self._reparse = {path_key(normalize_path(p) or p) for p in (reparse_points or set())}
        self._cloud = {path_key(normalize_path(p) or p) for p in (cloud_only or set())}

    def list_child_names(self, norm_dir: str) -> tuple[TriState, set[str]]:
        key = path_key(norm_dir)
        if key in self._unreadable or key in self._reparse or key in self._cloud:
            return TriState.UNKNOWN, set()
        return TriState.TRUE, self._children.get(key, set())

    def is_reparse(self, norm_path: str) -> bool:
        return path_key(norm_path) in self._reparse

    def is_cloud_only(self, norm_path: str) -> bool:
        return path_key(norm_path) in self._cloud


@dataclass(frozen=True)
class _CompiledPattern:
    raw: str
    anchored: bool
    leading_globstar: bool
    segments: tuple[str, ...]  # lowercased segments (excluding leading **)
    literal_count: int
    wildcard_count: int


@dataclass(frozen=True)
class MatchedRuleCandidate:
    rule: Rule
    light: Light
    reason_code: str
    specificity_key: tuple[int, int, int, str]  # higher is better (except id asc handled separately)
    condition_unreadable: bool = False


@dataclass(frozen=True)
class MatchEvaluation:
    norm_path: str
    light: Light
    reason_code: str
    primary_rule: Rule | None = None
    all_matched_rule_ids: tuple[str, ...] = ()
    inherited_from: str | None = None
    parent_hint: str | None = None
    skipped_reason: str | None = None
    conflicts: tuple[str, ...] = field(default_factory=tuple)


def _split_segments(norm_path: str) -> tuple[str, ...]:
    trimmed = norm_path.rstrip("/")
    if not trimmed:
        return ()
    return tuple(seg.casefold() for seg in trimmed.split("/") if seg != "")


def _parent_of(norm_path: str) -> str | None:
    trimmed = norm_path.rstrip("/")
    if not trimmed or "/" not in trimmed:
        return None
    parent = trimmed.rsplit("/", 1)[0]
    if parent == "" and trimmed.startswith("/"):
        return "/"
    if len(parent) == 2 and parent[1] == ":":
        return parent + "/"
    return parent or None


def _ancestors_of(norm_path: str) -> list[str]:
    """Return ancestors from nearest parent up to root."""
    out: list[str] = []
    cur = _parent_of(norm_path)
    while cur:
        out.append(cur)
        nxt = _parent_of(cur)
        if nxt == cur:
            break
        cur = nxt
    return out


def _compile_pattern(pattern: str, known_folders: dict[str, str]) -> _CompiledPattern | None:
    norm = pattern.replace("\\", "/")
    raw_segs = [s for s in norm.split("/") if s != ""]
    if not raw_segs:
        return None

    leading_globstar = raw_segs[0] == "**"
    anchored = not leading_globstar

    expanded_segs: list[str] = []
    if leading_globstar:
        tail = raw_segs[1:]
        if not tail:
            return None
        expanded_segs.extend(s.casefold() for s in tail)
    else:
        first = raw_segs[0]
        m = VAR_TOKEN_RE.fullmatch(first)
        if m:
            var_name = m.group(1)
            resolved = known_folders.get(var_name)
            if not resolved:
                return None
            expanded_segs.extend(_split_segments(resolved))
            expanded_segs.extend(s.casefold() for s in raw_segs[1:])
        else:
            expanded_segs.extend(s.casefold() for s in raw_segs)

    wildcard_count = sum(1 for s in expanded_segs if "*" in s or "?" in s)
    literal_count = len(expanded_segs) - wildcard_count
    return _CompiledPattern(
        raw=pattern,
        anchored=anchored,
        leading_globstar=leading_globstar,
        segments=tuple(expanded_segs),
        literal_count=literal_count,
        wildcard_count=wildcard_count,
    )


def _pattern_matches(pat: _CompiledPattern, target_segs: tuple[str, ...]) -> bool:
    if pat.leading_globstar:
        n = len(pat.segments)
        if len(target_segs) < n:
            return False
        tail = target_segs[-n:]
        return all(fnmatch.fnmatchcase(t, p) for t, p in zip(tail, pat.segments))
    if len(target_segs) != len(pat.segments):
        return False
    return all(fnmatch.fnmatchcase(t, p) for t, p in zip(target_segs, pat.segments))


class RuleMatcher:
    def __init__(
        self,
        rules: list[Rule],
        known_folders: dict[str, str],
        fs_view: FileSystemView | None = None,
        *,
        platform: str = "windows",
    ) -> None:
        self.rules = rules
        self.known_folders = known_folders
        self.fs_view = fs_view or RealFileSystemView()
        self.platform = platform
        self.hard_roots = build_hard_protected_roots(known_folders, platform=platform)
        self._compiled: list[
            tuple[Rule, list[_CompiledPattern], list[_CompiledPattern]]
        ] = []
        for rule in rules:
            if platform not in rule.platform:
                continue
            inc = [
                cp
                for p in rule.match.paths
                if (cp := _compile_pattern(p, known_folders)) is not None
            ]
            exc = [
                cp
                for p in rule.match.exclude_paths
                if (cp := _compile_pattern(p, known_folders)) is not None
            ]
            if inc:
                self._compiled.append((rule, inc, exc))

    def _check_contains(self, target_dir: str | None, required: tuple[str, ...]) -> TriState:
        if not required:
            return TriState.TRUE
        if not target_dir:
            return TriState.FALSE
        state, names = self.fs_view.list_child_names(target_dir)
        if state != TriState.TRUE:
            return TriState.UNKNOWN
        if all(req.casefold() in names for req in required):
            return TriState.TRUE
        return TriState.FALSE

    def _evaluate_direct(
        self, norm_path: str, *, subtree_only: bool = False
    ) -> list[MatchedRuleCandidate]:
        target_segs = _split_segments(norm_path)
        parent = _parent_of(norm_path)
        candidates: list[MatchedRuleCandidate] = []

        for rule, inc_pats, exc_pats in self._compiled:
            if subtree_only and rule.applies_to != "subtree":
                continue
            matched_pats = [p for p in inc_pats if _pattern_matches(p, target_segs)]
            if not matched_pats:
                continue
            if any(_pattern_matches(ep, target_segs) for ep in exc_pats):
                continue

            best_pat = max(
                matched_pats,
                key=lambda p: (1 if p.anchored else 0, p.literal_count, -p.wildcard_count),
            )
            spec_key = (
                1 if best_pat.anchored else 0,
                best_pat.literal_count,
                -best_pat.wildcard_count,
                rule.id,
            )

            if rule.disabled_fail_closed:
                candidates.append(
                    MatchedRuleCandidate(
                        rule=rule,
                        light=Light.WHITE,
                        reason_code="FAIL_CLOSED_RULE",
                        specificity_key=spec_key,
                    )
                )
                continue

            p_state = self._check_contains(parent, rule.match.parent_contains)
            s_state = self._check_contains(norm_path, rule.match.self_contains)
            if p_state == TriState.FALSE or s_state == TriState.FALSE:
                continue
            if p_state == TriState.UNKNOWN or s_state == TriState.UNKNOWN:
                candidates.append(
                    MatchedRuleCandidate(
                        rule=rule,
                        light=Light.WHITE,
                        reason_code="CONDITION_UNREADABLE",
                        specificity_key=spec_key,
                        condition_unreadable=True,
                    )
                )
                continue

            derived = derive_light(rule.facts)
            candidates.append(
                MatchedRuleCandidate(
                    rule=rule,
                    light=derived.light,
                    reason_code=derived.reason_code,
                    specificity_key=spec_key,
                )
            )
        return candidates

    def evaluate(self, raw_path: str | Path) -> MatchEvaluation:
        norm = normalize_path(str(raw_path))
        if not norm:
            return MatchEvaluation(
                norm_path=str(raw_path),
                light=Light.WHITE,
                reason_code="INVALID_PATH",
                skipped_reason="invalid_path",
            )

        if self.fs_view.is_reparse(norm):
            return MatchEvaluation(
                norm_path=norm,
                light=Light.WHITE,
                reason_code="REPARSE_SKIPPED",
                skipped_reason="reparse_point",
            )

        hard_prot = is_hard_protected(norm, self.hard_roots)
        candidates = self._evaluate_direct(norm)
        all_ids = tuple(c.rule.id for c in candidates)

        if hard_prot:
            primary = None
            if candidates:
                primary = self._pick_best_candidate(candidates).rule
            return MatchEvaluation(
                norm_path=norm,
                light=Light.RED,
                reason_code="HARD_PROTECTED",
                primary_rule=primary,
                all_matched_rule_ids=all_ids,
            )

        winner = None
        conflicts: tuple[str, ...] = ()
        if candidates:
            top_priority = max(LIGHT_PRIORITY[c.light] for c in candidates)
            top_group = [c for c in candidates if LIGHT_PRIORITY[c.light] == top_priority]
            winner = self._pick_best_candidate(top_group)
            distinct_lights = {c.light for c in candidates}
            conflicts = (
                tuple(f"{c.rule.id}({c.light.value})" for c in candidates)
                if len(distinct_lights) > 1
                else ()
            )

        if winner is None or winner.light != Light.RED:
            sub_winner, hint = self._find_red_subtree_or_hint(norm, include_hint=winner is None)
            if sub_winner:
                return MatchEvaluation(
                    norm_path=norm,
                    light=Light.RED,
                    reason_code="INHERITED_RED_SUBTREE",
                    primary_rule=sub_winner.rule,
                    inherited_from=sub_winner.rule.id,
                    all_matched_rule_ids=all_ids,
                    conflicts=conflicts,
                )
            if winner is None:
                return MatchEvaluation(
                    norm_path=norm,
                    light=Light.WHITE,
                    reason_code="NO_RULE",
                    parent_hint=hint,
                )

        return MatchEvaluation(
            norm_path=norm,
            light=winner.light,
            reason_code=winner.reason_code,
            primary_rule=winner.rule,
            all_matched_rule_ids=all_ids,
            conflicts=conflicts,
        )

    def _find_red_subtree_or_hint(
        self, norm: str, *, include_hint: bool
    ) -> tuple[MatchedRuleCandidate | None, str | None]:
        """Find the nearest red subtree, keeping a fallback hint in the same pass."""
        nearest_hint: str | None = None
        for anc in _ancestors_of(norm):
            need_hint = include_hint and nearest_hint is None
            anc_cands = self._evaluate_direct(anc, subtree_only=not need_hint)
            subtree_reds = [
                c
                for c in anc_cands
                if c.light == Light.RED and c.rule.applies_to == "subtree"
            ]
            if subtree_reds:
                return self._pick_best_candidate(subtree_reds), None
            if need_hint and anc_cands:
                anc_top = max(LIGHT_PRIORITY[c.light] for c in anc_cands)
                anc_winner = self._pick_best_candidate(
                    [c for c in anc_cands if LIGHT_PRIORITY[c.light] == anc_top]
                )
                anc_text = anc_winner.rule.get_text("zh-TW")
                anc_label = anc_text.name if anc_text else anc_winner.rule.id
                if anc_winner.light == Light.GREEN:
                    nearest_hint = f"請整包處理上層：{anc_label}（{anc_winner.rule.id}）"
                else:
                    nearest_hint = (
                        f"位於 {anc_label}（{anc_winner.light.value}）內，本層無直接規則"
                    )

        return None, nearest_hint

    @staticmethod
    def _pick_best_candidate(group: list[MatchedRuleCandidate]) -> MatchedRuleCandidate:
        # Anchored desc, literal_count desc, -wildcard_count desc, rule.id asc
        return sorted(
            group,
            key=lambda c: (
                -c.specificity_key[0],
                -c.specificity_key[1],
                -c.specificity_key[2],
                c.specificity_key[3],
            ),
        )[0]

    def expand_anchored_targets(self) -> list[str]:
        """Return concrete existing directories for anchored non-wildcard rules (or 1-star patterns)."""
        found: list[str] = []
        seen: set[str] = set()
        for rule, inc_pats, _ in self._compiled:
            if rule.disabled_fail_closed:
                continue
            for pat in inc_pats:
                if not pat.anchored:
                    continue
                if pat.wildcard_count == 0:
                    candidate = "/".join(pat.segments)
                    # Restore drive casing e.g. c:/... -> C:/...
                    if len(candidate) >= 2 and candidate[1] == ":":
                        candidate = candidate[0].upper() + candidate[1:]
                    pk = path_key(candidate)
                    if pk not in seen and os.path.isdir(candidate) and not self.fs_view.is_reparse(candidate):
                        seen.add(pk)
                        found.append(candidate)
                elif pat.wildcard_count == 1:
                    # Expand a single wildcard segment safely without deep recursion
                    wc_idx = next(
                        i for i, s in enumerate(pat.segments) if "*" in s or "?" in s
                    )
                    base = "/".join(pat.segments[:wc_idx])
                    if len(base) >= 2 and base[1] == ":":
                        base = base[0].upper() + base[1:]
                    if not base or not os.path.isdir(base) or self.fs_view.is_reparse(base):
                        continue
                    wc_pat = pat.segments[wc_idx]
                    rest = pat.segments[wc_idx + 1 :]
                    try:
                        with os.scandir(base) as it:
                            for entry in it:
                                if not entry.is_dir(follow_symlinks=False):
                                    continue
                                if not fnmatch.fnmatchcase(entry.name.casefold(), wc_pat):
                                    continue
                                candidate = normalize_path(
                                    os.path.join(entry.path, *rest) if rest else entry.path
                                )
                                if not candidate:
                                    continue
                                pk = path_key(candidate)
                                if (
                                    pk not in seen
                                    and os.path.isdir(candidate)
                                    and not self.fs_view.is_reparse(candidate)
                                ):
                                    seen.add(pk)
                                    found.append(candidate)
                    except (PermissionError, OSError):
                        continue
        return found
