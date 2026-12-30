"""Chinese display-only alias pack schema validation and OpenCC tw2sp conversion."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from validator.schema import CLEANUP_COMMAND_RE

ALIAS_LOCALES = ("zh-TW", "zh-CN")
GLOSSARY_FILENAME = "glossary_zh_cn.yaml"

ALLOWED_ALIAS_FILE_KEYS = frozenset({"schema", "folders", "files"})
ALLOWED_GLOSSARY_FILE_KEYS = frozenset({"schema", "glossary"})
ALLOWED_ENTRY_KEYS = frozenset({"zh-TW", "zh-CN"})

INVALID_NAME_CHARS_RE = re.compile(r'[/\\*?:"<>|]')
FORBIDDEN_CONTROL_CHARS_RE = re.compile(
    r"[\x00-\x1f\x7f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]"
)


class _StrictYamlLoader(yaml.SafeLoader):
    """YAML SafeLoader that rejects duplicate mapping keys at every nesting level."""


def _construct_strict_mapping(
    loader: _StrictYamlLoader,
    node: yaml.MappingNode,
    deep: bool = False,
) -> dict[Any, Any]:
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            exists = key in mapping
        except TypeError as exc:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"unhashable key: {key!r}",
                key_node.start_mark,
            ) from exc
        if exists:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"found duplicate YAML key: {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


_StrictYamlLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_strict_mapping,
)


def _load_yaml_strict(text: str) -> Any:
    return yaml.load(text, Loader=_StrictYamlLoader)


@dataclass(frozen=True)
class AliasEntry:
    zh_tw: str
    zh_cn: str


@dataclass(frozen=True)
class AliasPack:
    folders: dict[str, AliasEntry] = field(default_factory=dict)
    files: dict[str, AliasEntry] = field(default_factory=dict)
    glossary: dict[str, str] = field(default_factory=dict)

    def mapping_for_locale(self, locale: str) -> tuple[dict[str, str], dict[str, str]]:
        if locale == "zh-TW":
            return (
                {k: self.folders[k].zh_tw for k in sorted(self.folders)},
                {k: self.files[k].zh_tw for k in sorted(self.files)},
            )
        if locale == "zh-CN":
            return (
                {k: self.folders[k].zh_cn for k in sorted(self.folders)},
                {k: self.files[k].zh_cn for k in sorted(self.files)},
            )
        raise ValueError(f"Unsupported alias locale: {locale!r}")


@lru_cache(maxsize=1)
def _get_tw2sp_converter() -> Any:
    try:
        from opencc import OpenCC
    except ImportError as exc:
        raise ImportError(
            "opencc-python-reimplemented is required to compile zh-CN alias bundles"
        ) from exc
    return OpenCC("tw2sp")


def has_cjk(text: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in text)


def _is_exact_int_one(value: Any) -> bool:
    return type(value) is int and value == 1


def convert_zh_tw_to_zh_cn(text: str, glossary: dict[str, str] | None = None) -> str:
    """Convert Taiwan Traditional Chinese text to Mainland Simplified Chinese.

    Applies longest-match curated glossary overrides verbatim (bypassing OpenCC
    on matched spans) and converts all remaining segments with OpenCC `tw2sp`.
    """
    converter = _get_tw2sp_converter()
    if not glossary:
        return str(converter.convert(text))

    ordered_keys = sorted((k for k in glossary if k), key=len, reverse=True)
    if not ordered_keys:
        return str(converter.convert(text))

    pattern = re.compile("|".join(re.escape(k) for k in ordered_keys))
    parts: list[str] = []
    pos = 0
    for match in pattern.finditer(text):
        start, end = match.span()
        if start > pos:
            parts.append(str(converter.convert(text[pos:start])))
        parts.append(glossary[match.group(0)])
        pos = end
    if pos < len(text):
        parts.append(str(converter.convert(text[pos:])))
    return "".join(parts)


def _validate_raw_key(raw_key: Any, prefix: str) -> list[str]:
    if not isinstance(raw_key, str) or not raw_key or raw_key != raw_key.strip():
        return [f"{prefix}: key must be a non-empty trimmed string (got {raw_key!r})"]
    if not raw_key.isascii():
        return [f"{prefix}: key must be ASCII for cross-language OrdinalIgnoreCase parity ({raw_key!r})"]
    if (
        raw_key in (".", "..")
        or ".." in raw_key.split("/")
        or INVALID_NAME_CHARS_RE.search(raw_key)
        or FORBIDDEN_CONTROL_CHARS_RE.search(raw_key)
    ):
        return [f"{prefix}: invalid filesystem name key {raw_key!r}"]
    return []


def _validate_alias_value(
    raw_key: str,
    value: Any,
    *,
    is_file: bool,
    locale_label: str,
    prefix: str,
) -> list[str]:
    errors: list[str] = []
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        return [f"{prefix} [{raw_key}]: {locale_label} must be a non-empty trimmed string"]
    if FORBIDDEN_CONTROL_CHARS_RE.search(value):
        errors.append(
            f"{prefix} [{raw_key}]: {locale_label} forbids control or bidirectional characters ({value!r})"
        )
    if not has_cjk(value):
        errors.append(
            f"{prefix} [{raw_key}]: {locale_label} must contain at least one CJK character ({value!r})"
        )
    if value == raw_key:
        errors.append(
            f"{prefix} [{raw_key}]: {locale_label} must differ from raw name ({value!r})"
        )
    cmd = CLEANUP_COMMAND_RE.search(value)
    if cmd:
        errors.append(
            f"{prefix} [{raw_key}]: {locale_label} forbids cleanup command {cmd.group()!r}"
        )
    if is_file and not raw_key.startswith("."):
        ext = Path(raw_key).suffix
        if ext and not value.lower().endswith(ext.lower()):
            errors.append(
                f"{prefix} [{raw_key}]: {locale_label} must preserve file extension {ext!r} (got {value!r})"
            )
    return errors


def _load_glossary(glossary_path: Path) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    glossary: dict[str, str] = {}
    if not glossary_path.is_file():
        return glossary, errors

    rel = glossary_path.name
    try:
        doc = _load_yaml_strict(glossary_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {}, [f"{rel}: YAML parse error: {exc}"]

    if not isinstance(doc, dict):
        return {}, [f"{rel}: root document must be a mapping"]

    unknown = set(doc.keys()) - ALLOWED_GLOSSARY_FILE_KEYS
    if unknown:
        errors.append(f"{rel}: unknown top-level keys: {sorted(unknown, key=repr)}")
    if not _is_exact_int_one(doc.get("schema")):
        errors.append(f"{rel}: schema must be integer 1 (got {doc.get('schema')!r})")

    raw_glossary = doc.get("glossary")
    if not isinstance(raw_glossary, dict):
        errors.append(f"{rel}: 'glossary' must be a mapping")
        return {}, errors

    for src, dst in raw_glossary.items():
        if (
            not isinstance(src, str)
            or not src
            or not isinstance(dst, str)
            or not dst
            or FORBIDDEN_CONTROL_CHARS_RE.search(src)
            or FORBIDDEN_CONTROL_CHARS_RE.search(dst)
        ):
            errors.append(
                f"{rel}: glossary entries must map non-empty control-free strings ({src!r}: {dst!r})"
            )
            continue
        glossary[src] = dst

    return glossary, errors


def load_aliases_from_dir(aliases_dir: Path) -> tuple[AliasPack, list[str]]:
    """Load and strictly validate all alias YAML files under aliases_dir."""
    errors: list[str] = []
    if not aliases_dir.is_dir():
        return AliasPack(), [f"aliases directory does not exist: {aliases_dir}"]

    glossary, g_errs = _load_glossary(aliases_dir / GLOSSARY_FILENAME)
    errors.extend(g_errs)

    yaml_files = sorted(
        p for p in aliases_dir.rglob("*.yaml") if p.name != GLOSSARY_FILENAME
    )
    if not yaml_files:
        return AliasPack(glossary=glossary), errors + [
            f"no alias .yaml files found under {aliases_dir}"
        ]

    folders: dict[str, AliasEntry] = {}
    files: dict[str, AliasEntry] = {}
    seen_folders: dict[str, tuple[str, str]] = {}
    seen_files: dict[str, tuple[str, str]] = {}

    for path in yaml_files:
        rel = str(path.relative_to(aliases_dir))
        try:
            doc = _load_yaml_strict(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{rel}: YAML parse error: {exc}")
            continue

        if not isinstance(doc, dict):
            errors.append(f"{rel}: root document must be a mapping")
            continue

        unknown_top = set(doc.keys()) - ALLOWED_ALIAS_FILE_KEYS
        if unknown_top:
            errors.append(f"{rel}: unknown top-level keys: {sorted(unknown_top, key=repr)}")

        if not _is_exact_int_one(doc.get("schema")):
            errors.append(f"{rel}: schema must be integer 1 (got {doc.get('schema')!r})")

        if "folders" not in doc and "files" not in doc:
            errors.append(f"{rel}: must define 'folders' and/or 'files'")
            continue

        for section_name, target_dict, seen_dict, is_file in (
            ("folders", folders, seen_folders, False),
            ("files", files, seen_files, True),
        ):
            if section_name not in doc:
                continue
            section = doc[section_name]
            if not isinstance(section, dict):
                errors.append(f"{rel}: '{section_name}' must be a mapping (got {type(section).__name__})")
                continue

            for raw_key, raw_val in section.items():
                prefix = f"{rel}:{section_name}"
                k_errs = _validate_raw_key(raw_key, prefix)
                if k_errs:
                    errors.extend(k_errs)
                    continue

                key_lower = raw_key.lower()
                if key_lower in seen_dict:
                    prev_key, prev_file = seen_dict[key_lower]
                    errors.append(
                        f"{prefix}: duplicate key {raw_key!r} (conflicts with {prev_key!r} in {prev_file})"
                    )
                    continue
                seen_dict[key_lower] = (raw_key, rel)

                has_zh_cn_key = False
                if isinstance(raw_val, str):
                    zh_tw = raw_val
                    zh_cn_override = None
                elif isinstance(raw_val, dict):
                    unknown_entry = set(raw_val.keys()) - ALLOWED_ENTRY_KEYS
                    if unknown_entry:
                        errors.append(
                            f"{prefix} [{raw_key}]: unknown entry keys: {sorted(unknown_entry, key=repr)}"
                        )
                    zh_tw = raw_val.get("zh-TW")
                    has_zh_cn_key = "zh-CN" in raw_val
                    zh_cn_override = raw_val.get("zh-CN")
                else:
                    errors.append(
                        f"{prefix} [{raw_key}]: entry must be a mapping or zh-TW string"
                    )
                    continue

                tw_errs = _validate_alias_value(
                    raw_key, zh_tw, is_file=is_file, locale_label="zh-TW", prefix=prefix
                )
                errors.extend(tw_errs)
                if tw_errs:
                    continue

                assert isinstance(zh_tw, str)
                if has_zh_cn_key:
                    zh_cn = zh_cn_override
                else:
                    zh_cn = convert_zh_tw_to_zh_cn(zh_tw, glossary)

                cn_errs = _validate_alias_value(
                    raw_key, zh_cn, is_file=is_file, locale_label="zh-CN", prefix=prefix
                )
                errors.extend(cn_errs)
                if cn_errs:
                    continue

                assert isinstance(zh_cn, str)
                target_dict[raw_key] = AliasEntry(zh_tw=zh_tw, zh_cn=zh_cn)

    if not errors and not folders and not files:
        errors.append(f"alias pack under {aliases_dir} contains no folder or file entries")

    return AliasPack(folders=folders, files=files, glossary=glossary), errors
