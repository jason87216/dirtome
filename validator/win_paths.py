"""Windows Known Folders, safe metadata attribute checks, and path normalization."""

from __future__ import annotations

import ctypes
import os
import re
import string
import sys
import tempfile
import uuid
from pathlib import Path

# Win32 file attribute constants (winnt.h)
INVALID_FILE_ATTRIBUTES = 0xFFFFFFFF
FILE_ATTRIBUTE_REPARSE_POINT = 0x00000400
FILE_ATTRIBUTE_OFFLINE = 0x00001000
FILE_ATTRIBUTE_RECALL_ON_OPEN = 0x00040000
FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS = 0x00400000

CLOUD_PLACEHOLDER_MASK = (
    FILE_ATTRIBUTE_OFFLINE
    | FILE_ATTRIBUTE_RECALL_ON_OPEN
    | FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS
)

# Windows FOLDERID GUIDs (KnownFolders.h)
KNOWN_FOLDER_GUIDS: dict[str, str] = {
    "LocalAppData": "{F1B32785-6FBA-4FCF-9D55-7B8E7F157091}",
    "LocalAppDataLow": "{A520A1A4-1780-4FF6-BD18-167343C5AF16}",
    "RoamingAppData": "{3EB685DB-65F9-4CF6-A03A-E3EF65729F3D}",
    "UserProfile": "{5E6C858F-0E22-4760-9AFE-EA3317B67173}",
    "Documents": "{FDD39AD0-238F-46AF-ADB4-6C85480369C7}",
    "Downloads": "{374DE290-123F-4565-9164-39C4925E467B}",
    "Desktop": "{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}",
    "SavedGames": "{4C5C32FF-BB9D-43B0-B5B4-2D72E54EAAA4}",
    "ProgramFiles": "{6D809377-6AF0-444B-8957-A3773F02200E}",
    "ProgramFilesX86": "{7C5A40EF-A0FB-4BFC-874A-C0F2E0B9FA8E}",
    "ProgramData": "{62AB5D82-FDC1-4DC3-A9DD-070D1D495D97}",
    "Windows": "{F38BF404-1D43-42F2-9305-67DE0B28FC23}",
}


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", ctypes.c_ulong),
        ("Data2", ctypes.c_ushort),
        ("Data3", ctypes.c_ushort),
        ("Data4", ctypes.c_ubyte * 8),
    ]


def _guid_from_str(guid_str: str) -> _GUID:
    u = uuid.UUID(guid_str)
    g = _GUID()
    g.Data1 = u.time_low
    g.Data2 = u.time_mid
    g.Data3 = u.time_hi_version
    b = u.bytes[8:]
    for i in range(8):
        g.Data4[i] = b[i]
    return g


def _get_known_folder_win32(guid_str: str) -> str | None:
    if sys.platform != "win32":
        return None
    shell32 = ctypes.windll.shell32
    ole32 = ctypes.windll.ole32
    rfid = _guid_from_str(guid_str)
    out_ptr = ctypes.c_wchar_p()
    hr = shell32.SHGetKnownFolderPath(ctypes.byref(rfid), 0, None, ctypes.byref(out_ptr))
    if hr != 0 or not out_ptr.value:
        return None
    try:
        return out_ptr.value
    finally:
        ole32.CoTaskMemFree(out_ptr)


def resolve_known_folders() -> dict[str, str]:
    """Resolve Windows Known Folders via SHGetKnownFolderPath (fallback to env on non-Windows)."""
    resolved: dict[str, str] = {}
    for name, guid in KNOWN_FOLDER_GUIDS.items():
        val = _get_known_folder_win32(guid)
        if val:
            norm = normalize_path(val)
            if norm:
                resolved[name] = norm
    drive = resolved.get("Windows", "")[:2]
    if not re.fullmatch(r"[A-Z]:", drive):
        drive = os.environ.get("SYSTEMDRIVE", "").rstrip("\\/").upper()
    if re.fullmatch(r"[A-Z]:", drive):
        resolved["SystemDrive"] = drive
    temp_dir = normalize_path(tempfile.gettempdir())
    if temp_dir:
        resolved["Temp"] = temp_dir
    return resolved


def normalize_path(raw_path: str) -> str | None:
    """Normalize a Windows path to forward-slash canonical form without trailing slash.

    Returns None for invalid, relative '..', or unsupported device/UNC paths.
    Example: 'C:\\Users\\Alice\\AppData\\' -> 'C:/Users/Alice/AppData'
             'C:\\' -> 'C:/'
    """
    if not raw_path or not isinstance(raw_path, str):
        return None
    p = raw_path.strip()
    if p.startswith("\\\\?\\UNC\\") or p.startswith("\\\\.\\"):
        return None
    if p.startswith("\\\\?\\"):
        p = p[4:]
    p = p.replace("\\", "/")
    if p.startswith("//"):
        return None
    # Collapse duplicate slashes
    p = re.sub(r"/+", "/", p)
    parts = p.split("/")
    if any(seg == ".." for seg in parts):
        return None
    if len(p) >= 2 and p[1] == ":" and p[0] in string.ascii_letters:
        drive = p[0].upper() + ":"
        rest = p[2:].strip("/")
        if not rest:
            return drive + "/"
        return f"{drive}/{rest}"
    return p.rstrip("/") or "/"


def path_key(norm_path: str) -> str:
    """Case-insensitive comparison key (Windows OrdinalIgnoreCase equivalent)."""
    return norm_path.casefold()


def get_win32_attributes(path: str | Path) -> int | None:
    """Return Win32 file attributes without opening the file."""
    if sys.platform != "win32":
        return None
    attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
    if attrs == INVALID_FILE_ATTRIBUTES:
        return None
    return int(attrs)


def is_reparse_point(path: str | Path) -> bool:
    """Detect Windows symlinks / directory junctions safely via attributes."""
    attrs = get_win32_attributes(path)
    if attrs is not None:
        return bool(attrs & FILE_ATTRIBUTE_REPARSE_POINT)
    return os.path.islink(path)


def is_cloud_placeholder(path: str | Path) -> bool:
    """Detect OneDrive/cloud-only placeholder files/dirs without hydrating them."""
    attrs = get_win32_attributes(path)
    if attrs is None:
        return False
    return bool(attrs & CLOUD_PLACEHOLDER_MASK)


def build_hard_protected_roots(
    known_folders: dict[str, str], *, platform: str = "windows"
) -> set[str]:
    """Build normalized case-folded set of hard-protected system roots.

    Deleting these paths or any of their ancestors is strictly blocked.
    """
    roots: set[str] = set()
    if platform == "android":
        roots.update(("/", "/system", "/data"))
        internal = known_folders.get("InternalStorage")
        if internal:
            norm = normalize_path(internal)
            if norm:
                roots.add(path_key(norm))
        return roots

    for letter in string.ascii_uppercase:
        roots.add(path_key(f"{letter}:/"))
    for key in ("Windows", "UserProfile", "ProgramFiles", "ProgramFilesX86", "ProgramData"):
        val = known_folders.get(key)
        if val:
            roots.add(path_key(val))
    return roots


def is_hard_protected(norm_path: str, hard_roots: set[str]) -> bool:
    """Return True if norm_path IS a hard-protected root or an ancestor of one."""
    pk = path_key(norm_path)
    if pk in hard_roots:
        return True
    prefix = pk if pk.endswith("/") else pk + "/"
    return any(root.startswith(prefix) for root in hard_roots)


def anonymize_path(
    raw_path: str,
    *,
    username: str | None = None,
    computername: str | None = None,
) -> str:
    """Mask local username and computer name in paths for safe reporting."""
    user = username if username is not None else os.environ.get("USERNAME", "")
    comp = computername if computername is not None else os.environ.get("COMPUTERNAME", "")
    result = raw_path
    # Always mask the segment right after /Users/ or \Users\
    result = re.sub(r"(?i)([/\\]Users[/\\])([^/\\]+)", r"\1<USER>", result)
    if user:
        result = re.sub(re.escape(user), "<USER>", result, flags=re.IGNORECASE)
    if comp:
        result = re.sub(re.escape(comp), "<HOST>", result, flags=re.IGNORECASE)
    return result
