"""Rule YAML schema validation, Fail-Closed parsing, and content hashing."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from validator.derive import (
    Facts,
    Light,
    RECOVERY_VALUES,
    REQUIRED_BY_VALUES,
    USER_DATA_VALUES,
    derive_light,
)

RULE_ID_RE = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")
VAR_TOKEN_RE = re.compile(r"\{([A-Za-z0-9_]+)\}")
CLEANUP_COMMAND_RE = re.compile(
    r"(?<![a-z0-9_-])(?:"
    r"(?:npm\s+cache\s+clean|pnpm\s+store\s+prune|pip\s+cache\s+purge|"
    r"uv\s+cache\s+clean|dotnet\s+nuget\s+locals|docker\s+system\s+prune|"
    r"rustup\s+toolchain\s+(?:list/)?uninstall|Remove-Item|"
    r"rm\s+-(?:rf|fr|r|f)|(?:rd|rmdir)\s+/s)(?![a-z0-9_-])|"
    r"del\s+/|(?:rm|del|erase|rd|rmdir)\s+\S*[*?])",
    re.IGNORECASE,
)

WINDOWS_KNOWN_FOLDERS = frozenset(
    {
        "LocalAppData",
        "LocalAppDataLow",
        "RoamingAppData",
        "UserProfile",
        "Documents",
        "Downloads",
        "Desktop",
        "SavedGames",
        "ProgramFiles",
        "ProgramFilesX86",
        "ProgramData",
        "Windows",
        "Temp",
        "SystemDrive",
    }
)
ANDROID_KNOWN_FOLDERS = frozenset({"InternalStorage"})
KNOWN_FOLDERS_BY_PLATFORM: dict[str, frozenset[str]] = {
    "windows": WINDOWS_KNOWN_FOLDERS,
    "android": ANDROID_KNOWN_FOLDERS,
}
ALLOWED_KNOWN_FOLDERS = WINDOWS_KNOWN_FOLDERS | ANDROID_KNOWN_FOLDERS

ALLOWED_FILE_KEYS = frozenset({"schema", "rules"})
ALLOWED_RULE_KEYS = frozenset(
    {
        "id",
        "platform",
        "status",
        "applies_to",
        "match",
        "stop_descend",
        "facts",
        "text",
        "sources",
    }
)
ALLOWED_MATCH_KEYS = frozenset(
    {"paths", "exclude_paths", "parent_contains", "self_contains"}
)
ALLOWED_FACTS_KEYS = frozenset({"required_by", "user_data", "recovery"})
ALLOWED_TEXT_LOCALE_KEYS = frozenset({"name", "purpose", "if_deleted", "advice"})
ALLOWED_PLATFORMS = frozenset({"windows", "android"})
ALLOWED_STATUSES = frozenset({"active", "deprecated"})
ALLOWED_APPLIES_TO = frozenset({"self", "subtree"})


@dataclass(frozen=True)
class MatchSpec:
    paths: tuple[str, ...]
    exclude_paths: tuple[str, ...] = ()
    parent_contains: tuple[str, ...] = ()
    self_contains: tuple[str, ...] = ()


@dataclass(frozen=True)
class LocalizedText:
    name: str
    purpose: str
    if_deleted: str
    advice: str = ""


@dataclass(frozen=True)
class SourceRef:
    url: str
    accessed: str = ""


@dataclass(frozen=True)
class Rule:
    id: str
    platform: tuple[str, ...]
    status: str
    applies_to: str
    match: MatchSpec
    stop_descend: bool
    facts: Facts
    text: dict[str, LocalizedText]
    sources: tuple[SourceRef, ...]
    source_file: str = ""
    disabled_fail_closed: bool = False
    disabled_reason: str = ""
    content_hash: str = field(default="", compare=False)

    def get_text(self, locale: str = "zh-TW") -> LocalizedText | None:
        return self.text.get(locale) or self.text.get("en")


def compute_content_hash(match: MatchSpec, facts: Facts, applies_to: str) -> str:
    """Compute stable SHA-256 over semantic rule fields using sorted JSON."""
    payload = {
        "applies_to": applies_to,
        "facts": {
            "recovery": facts.recovery,
            "required_by": facts.required_by,
            "user_data": facts.user_data,
        },
        "match": {
            "exclude_paths": list(match.exclude_paths),
            "parent_contains": list(match.parent_contains),
            "paths": list(match.paths),
            "self_contains": list(match.self_contains),
        },
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _validate_pattern(
    pattern: str,
    field_name: str,
    *,
    allowed_vars: frozenset[str] = ALLOWED_KNOWN_FOLDERS,
) -> list[str]:
    errors: list[str] = []
    if not isinstance(pattern, str) or not pattern.strip():
        return [f"{field_name} must be a non-empty string"]
    norm = pattern.replace("\\", "/")
    if norm.startswith("//") or norm.startswith("\\\\?\\"):
        errors.append(f"{field_name} rejects device/UNC path: {pattern!r}")
    segments = [s for s in norm.split("/") if s != ""]
    if not segments:
        errors.append(f"{field_name} has no path segments: {pattern!r}")
        return errors
    for idx, seg in enumerate(segments):
        if seg == "..":
            errors.append(f"{field_name} forbids '..' segment: {pattern!r}")
        if "**" in seg:
            if seg != "**" or idx != 0:
                errors.append(
                    f"{field_name} only allows '**' as the leading segment: {pattern!r}"
                )
        for var in VAR_TOKEN_RE.findall(seg):
            if var not in allowed_vars:
                errors.append(f"{field_name} uses unknown variable '{{{var}}}'")
            if idx != 0 or seg != f"{{{var}}}":
                errors.append(
                    f"{field_name} variable '{{{var}}}' must occupy the first segment: {pattern!r}"
                )
    return errors


def _coerce_bool_fact(val: Any) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, str):
        return val
    return repr(val)


def parse_rule_dict(
    raw: Any, *, source_file: str = "", fail_closed: bool = False
) -> tuple[Rule | None, list[str]]:
    """Parse one rule dictionary.

    In strict mode (fail_closed=False), returns (None, errors) on any violation.
    In runtime mode (fail_closed=True), unknown keys/enums disable the rule with
    disabled_fail_closed=True if `paths` are still parseable, so it participates
    as WHITE and blocks looser rules.
    """
    errors: list[str] = []
    if not isinstance(raw, dict):
        return None, [f"{source_file}: rule entry must be a mapping"]

    rule_id = raw.get("id", "<missing-id>")
    prefix = f"{source_file} [{rule_id}]"

    unknown_top = set(raw.keys()) - ALLOWED_RULE_KEYS
    if unknown_top:
        errors.append(f"{prefix}: unknown rule keys: {sorted(unknown_top)}")

    if not isinstance(rule_id, str) or not RULE_ID_RE.match(rule_id):
        errors.append(f"{prefix}: invalid rule id format")

    platform_raw = raw.get("platform")
    if (
        not isinstance(platform_raw, list)
        or not platform_raw
        or not all(isinstance(p, str) and p in ALLOWED_PLATFORMS for p in platform_raw)
    ):
        errors.append(f"{prefix}: platform must be non-empty list in {sorted(ALLOWED_PLATFORMS)}")
        platform = ("windows",)
    else:
        platform = tuple(platform_raw)

    status = raw.get("status", "active")
    if status not in ALLOWED_STATUSES:
        errors.append(f"{prefix}: invalid status {status!r}")

    applies_to = raw.get("applies_to", "self")
    if applies_to not in ALLOWED_APPLIES_TO:
        errors.append(f"{prefix}: invalid applies_to {applies_to!r}")

    stop_descend = raw.get("stop_descend", False)
    if not isinstance(stop_descend, bool):
        errors.append(f"{prefix}: stop_descend must be bool")
        stop_descend = False

    # Match section
    match_raw = raw.get("match")
    paths: list[str] = []
    exclude_paths: list[str] = []
    parent_contains: list[str] = []
    self_contains: list[str] = []
    paths_unparseable = False

    if not isinstance(match_raw, dict):
        errors.append(f"{prefix}: match must be a mapping")
        paths_unparseable = True
    else:
        unknown_match = set(match_raw.keys()) - ALLOWED_MATCH_KEYS
        if unknown_match:
            errors.append(f"{prefix}: unknown match keys: {sorted(unknown_match)}")

        allowed_vars = frozenset.intersection(
            *(KNOWN_FOLDERS_BY_PLATFORM.get(p, frozenset()) for p in platform)
        )
        raw_paths = match_raw.get("paths")
        if not isinstance(raw_paths, list) or not raw_paths:
            errors.append(f"{prefix}: match.paths must be a non-empty list")
            paths_unparseable = True
        else:
            for p in raw_paths:
                p_errs = _validate_pattern(
                    p, f"{prefix}: match.paths", allowed_vars=allowed_vars
                )
                if p_errs:
                    errors.extend(p_errs)
                    paths_unparseable = True
                else:
                    paths.append(p)

        for opt_key, target_list, validate_pat in (
            ("exclude_paths", exclude_paths, True),
            ("parent_contains", parent_contains, False),
            ("self_contains", self_contains, False),
        ):
            val = match_raw.get(opt_key, [])
            if val is None:
                val = []
            if not isinstance(val, list) or not all(isinstance(x, str) and x.strip() for x in val):
                errors.append(f"{prefix}: match.{opt_key} must be list of non-empty strings")
            else:
                for item in val:
                    if validate_pat:
                        errors.extend(
                            _validate_pattern(
                                item, f"{prefix}: match.{opt_key}", allowed_vars=allowed_vars
                            )
                        )
                    target_list.append(item)

    # Facts section
    facts_raw = raw.get("facts")
    facts = Facts("unknown", "unknown", "unknown")
    if not isinstance(facts_raw, dict):
        errors.append(f"{prefix}: facts must be a mapping")
    else:
        unknown_facts = set(facts_raw.keys()) - ALLOWED_FACTS_KEYS
        if unknown_facts:
            errors.append(f"{prefix}: unknown facts keys: {sorted(unknown_facts)}")
        missing_facts = ALLOWED_FACTS_KEYS - set(facts_raw.keys())
        if missing_facts:
            errors.append(f"{prefix}: missing required facts keys: {sorted(missing_facts)}")
        req = str(facts_raw.get("required_by", ""))
        udata = _coerce_bool_fact(facts_raw.get("user_data", ""))
        rec = str(facts_raw.get("recovery", ""))
        facts = Facts(required_by=req, user_data=udata, recovery=rec)
        for ferr in facts.validate():
            errors.append(f"{prefix}: {ferr}")
        if facts.is_contradictory():
            errors.append(
                f"{prefix}: contradictory facts (user_data=true with recovery=automatic)"
            )

    # Check applies_to == subtree invariant (only RED rules allowed)
    if not errors and applies_to == "subtree":
        derived = derive_light(facts)
        if derived.light != Light.RED:
            errors.append(
                f"{prefix}: applies_to='subtree' is only allowed for RED rules (derived {derived.light.value})"
            )

    # Text section (unknown locale fields ignored per spec, but required fields checked in strict mode)
    text_map: dict[str, LocalizedText] = {}
    text_raw = raw.get("text")
    if not isinstance(text_raw, dict) or not text_raw:
        if not fail_closed:
            errors.append(f"{prefix}: text must be a non-empty locale mapping")
    else:
        for loc, entry in text_raw.items():
            if not isinstance(entry, dict):
                if not fail_closed:
                    errors.append(f"{prefix}: text.{loc} must be a mapping")
                continue
            name = entry.get("name", "")
            purpose = entry.get("purpose", "")
            if_deleted = entry.get("if_deleted", "")
            advice = entry.get("advice", "") or ""
            if not fail_closed and not (
                isinstance(name, str)
                and name.strip()
                and isinstance(purpose, str)
                and purpose.strip()
                and isinstance(if_deleted, str)
                and if_deleted.strip()
            ):
                errors.append(
                    f"{prefix}: text.{loc} requires non-empty name, purpose, if_deleted"
                )
            text_map[str(loc)] = LocalizedText(
                name=str(name),
                purpose=str(purpose),
                if_deleted=str(if_deleted),
                advice=str(advice),
            )
            if not fail_closed:
                for key, value in vars(text_map[str(loc)]).items():
                    command = CLEANUP_COMMAND_RE.search(value)
                    if command:
                        errors.append(
                            f"{prefix}: text.{loc}.{key} forbids cleanup command "
                            f"{command.group()!r}"
                        )
        if not fail_closed:
            for req_loc in ("en", "zh-TW"):
                if req_loc not in text_map:
                    errors.append(f"{prefix}: missing required locale text.{req_loc}")

    # Sources section
    sources_list: list[SourceRef] = []
    sources_raw = raw.get("sources")
    if not isinstance(sources_raw, list) or not sources_raw:
        if not fail_closed:
            errors.append(f"{prefix}: sources must contain at least one HTTPS source")
    else:
        for s in sources_raw:
            if isinstance(s, str):
                url, accessed = s, ""
            elif isinstance(s, dict):
                url = str(s.get("url", ""))
                accessed = str(s.get("accessed", ""))
            else:
                url, accessed = "", ""
            if not url.startswith("https://"):
                if not fail_closed:
                    errors.append(f"{prefix}: source url must start with https:// ({url!r})")
            else:
                sources_list.append(SourceRef(url=url, accessed=accessed))

    match_spec = MatchSpec(
        paths=tuple(paths),
        exclude_paths=tuple(exclude_paths),
        parent_contains=tuple(parent_contains),
        self_contains=tuple(self_contains),
    )

    if errors:
        if fail_closed and not paths_unparseable and paths:
            # Fail-Closed disabled rule: retains paths so it participates as WHITE
            disabled_rule = Rule(
                id=str(rule_id),
                platform=platform,
                status="active",
                applies_to="self",
                match=MatchSpec(paths=tuple(paths), exclude_paths=tuple(exclude_paths)),
                stop_descend=False,
                facts=Facts("unknown", "unknown", "unknown"),
                text=text_map,
                sources=tuple(sources_list),
                source_file=source_file,
                disabled_fail_closed=True,
                disabled_reason="; ".join(errors),
                content_hash="",
            )
            return disabled_rule, errors
        return None, errors

    rule = Rule(
        id=rule_id,
        platform=platform,
        status=status,
        applies_to=applies_to,
        match=match_spec,
        stop_descend=stop_descend,
        facts=facts,
        text=text_map,
        sources=tuple(sources_list),
        source_file=source_file,
        disabled_fail_closed=False,
        disabled_reason="",
        content_hash=compute_content_hash(match_spec, facts, applies_to),
    )
    return rule, []


def load_rules_from_bundle_dict(
    bundle: dict[str, Any], *, fail_closed: bool = True
) -> tuple[list[Rule], list[str]]:
    """Load rules from a compiled single-locale JSON bundle (client-side contract)."""
    errors: list[str] = []
    if not isinstance(bundle, dict) or bundle.get("schema") != 1:
        return [], ["invalid bundle schema"]
    platform = str(bundle.get("platform", "windows"))
    locale = str(bundle.get("locale", "en"))
    raw_rules = bundle.get("rules")
    if not isinstance(raw_rules, list):
        return [], ["bundle.rules must be a list"]

    rules: list[Rule] = []
    for raw in raw_rules:
        if not isinstance(raw, dict):
            errors.append("bundle rule entry must be a mapping")
            continue
        # Adapt compiled single-locale bundle rule back to canonical parser input
        text_obj = raw.get("text")
        text_locale = (
            str(text_obj.get("locale", locale)) if isinstance(text_obj, dict) else locale
        )
        adapted: dict[str, Any] = {
            k: v for k, v in raw.items() if k not in ("text", "content_hash")
        }
        adapted["platform"] = [platform]
        adapted["status"] = "active"
        if isinstance(text_obj, dict):
            adapted["text"] = {
                text_locale: {
                    k: v for k, v in text_obj.items() if k != "locale"
                }
            }
        rule, r_errs = parse_rule_dict(adapted, source_file="<bundle>", fail_closed=fail_closed)
        errors.extend(r_errs)
        if rule is not None:
            rules.append(rule)
    return rules, errors


def load_rules_from_dir(
    rules_dir: Path, *, fail_closed: bool = False
) -> tuple[list[Rule], list[str]]:
    """Load all *.yaml rule files under rules_dir."""
    rules: list[Rule] = []
    errors: list[str] = []
    seen_ids: dict[str, str] = {}

    yaml_files = sorted(rules_dir.rglob("*.yaml"))
    if not yaml_files:
        return [], [f"no .yaml files found under {rules_dir}"]

    for path in yaml_files:
        rel = str(path.relative_to(rules_dir))
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{rel}: YAML parse error: {exc}")
            continue

        if not isinstance(doc, dict):
            errors.append(f"{rel}: root document must be a mapping")
            continue

        unknown_doc = set(doc.keys()) - ALLOWED_FILE_KEYS
        if unknown_doc:
            errors.append(f"{rel}: unknown top-level keys: {sorted(unknown_doc)}")

        if doc.get("schema") != 1:
            errors.append(f"{rel}: schema must be 1 (got {doc.get('schema')!r})")

        raw_rules = doc.get("rules")
        if not isinstance(raw_rules, list):
            errors.append(f"{rel}: 'rules' must be a list")
            continue

        for raw_rule in raw_rules:
            rule, r_errs = parse_rule_dict(raw_rule, source_file=rel, fail_closed=fail_closed)
            errors.extend(r_errs)
            if rule is None:
                continue
            if rule.id in seen_ids:
                errors.append(
                    f"{rel}: duplicate rule id {rule.id!r} (already defined in {seen_ids[rule.id]})"
                )
                continue
            seen_ids[rule.id] = rel
            if rule.status == "active":
                rules.append(rule)

    return rules, errors
