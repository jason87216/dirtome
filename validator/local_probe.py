"""Lightweight read-only LocalProbe using Windows Uninstall registry keys.

Provides ownership clues ONLY (app name / publisher / InstallLocation).
NEVER downgrades safety risk or assigns a green light.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass

from validator.win_paths import build_hard_protected_roots, normalize_path, path_key


@dataclass(frozen=True)
class InstalledAppEntry:
    display_name: str
    publisher: str
    install_location: str | None  # normalized path if clean


@dataclass(frozen=True)
class ProbeHit:
    kind: str  # "install_location" | "name_or_publisher"
    display_name: str
    publisher: str


_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def _norm_token(text: str) -> str:
    return _NON_ALNUM_RE.sub("", text.casefold())


class LocalProbe:
    def __init__(
        self,
        entries: list[InstalledAppEntry],
        known_folders: dict[str, str],
    ) -> None:
        self.entries = entries
        hard_roots = build_hard_protected_roots(known_folders)
        # Also ignore Known Folder roots themselves as dirty InstallLocation values
        dirty_roots = set(hard_roots) | {path_key(v) for v in known_folders.values()}

        self._by_install_loc: dict[str, InstalledAppEntry] = {}
        self._by_token: dict[str, InstalledAppEntry] = {}

        for entry in entries:
            if entry.install_location:
                pk = path_key(entry.install_location)
                if pk not in dirty_roots:
                    self._by_install_loc.setdefault(pk, entry)

            for raw in (entry.display_name, entry.publisher):
                tok = _norm_token(raw)
                if len(tok) >= 4:
                    self._by_token.setdefault(tok, entry)

    @classmethod
    def from_windows_registry(cls, known_folders: dict[str, str]) -> LocalProbe:
        entries: list[InstalledAppEntry] = []
        if sys.platform != "win32":
            return cls(entries, known_folders)

        import winreg

        hives = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
            ),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]
        for hive, subkey in hives:
            try:
                with winreg.OpenKey(hive, subkey) as root:
                    count, _, _ = winreg.QueryInfoKey(root)
                    for idx in range(count):
                        try:
                            name = winreg.EnumKey(root, idx)
                            with winreg.OpenKey(root, name) as app_key:
                                display_name = _read_reg_str(app_key, "DisplayName")
                                if not display_name:
                                    continue
                                publisher = _read_reg_str(app_key, "Publisher")
                                raw_loc = _read_reg_str(app_key, "InstallLocation")
                                norm_loc = normalize_path(raw_loc) if raw_loc else None
                                entries.append(
                                    InstalledAppEntry(
                                        display_name=display_name,
                                        publisher=publisher,
                                        install_location=norm_loc,
                                    )
                                )
                        except OSError:
                            continue
            except OSError:
                continue
        return cls(entries, known_folders)

    def lookup(self, norm_path: str) -> ProbeHit | None:
        pk = path_key(norm_path)
        if pk in self._by_install_loc:
            e = self._by_install_loc[pk]
            return ProbeHit("install_location", e.display_name, e.publisher)

        # Conservative folder-name match only (min 4 alnum chars)
        folder_name = norm_path.rstrip("/").rsplit("/", 1)[-1]
        tok = _norm_token(folder_name)
        if len(tok) >= 4 and tok in self._by_token:
            e = self._by_token[tok]
            return ProbeHit("name_or_publisher", e.display_name, e.publisher)
        return None


def _read_reg_str(key: object, value_name: str) -> str:
    import winreg

    try:
        val, _ = winreg.QueryValueEx(key, value_name)
        return str(val).strip() if val else ""
    except OSError:
        return ""
