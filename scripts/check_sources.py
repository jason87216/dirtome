"""Fast concurrent checker for DirTome rule source URLs and E2 commit permalinks.

Read-only maintainer utility: validates that every `sources[].url` in rules YAML
1. Does not point to isolated/incompatible-license sources.
2. Uses 40-char commit SHA for GitHub/GitLab blob/tree permalinks (no floating branches).
3. Flags bare homepage URLs (empty path) for manual review.
4. Concurrently checks HTTP reachability with a standard browser User-Agent.
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from validator.schema import Rule, load_rules_from_dir  # noqa: E402

ISOLATED_PATTERNS = (
    "winapp2",
    "ludusavi",
    "sdmaid",
    "sd-maid",
    "pcgamingwiki",
    "bleachbit",
)

GITHUB_BLOB_RE = re.compile(
    r"^https://github\.com/[^/]+/[^/]+/(?:blob|tree)/([^/]+)/"
)
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


def check_static_url(rule_id: str, url: str) -> list[str]:
    issues: list[str] = []
    lower = url.lower()
    for bad in ISOLATED_PATTERNS:
        if bad in lower:
            issues.append(f"[ISOLATED_SOURCE] {rule_id}: {url}")

    parsed = urlparse(url)
    if parsed.scheme != "https":
        issues.append(f"[NON_HTTPS] {rule_id}: {url}")
    if parsed.path in ("", "/"):
        issues.append(f"[BARE_HOMEPAGE] {rule_id}: {url}")

    m = GITHUB_BLOB_RE.match(url)
    if m and not HEX40_RE.match(m.group(1)):
        issues.append(f"[FLOATING_GH_REF:{m.group(1)}] {rule_id}: {url}")
    return issues


def fetch_status(url: str, timeout: float = 12.0) -> tuple[str, int | None, str]:
    clean_url = url.split("#", 1)[0]
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(clean_url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return url, resp.status, resp.geturl()
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (403, 405, 406, 429, 500, 501):
                continue
            return url, exc.code, str(exc.reason)
        except Exception as exc:  # noqa: BLE001
            if method == "HEAD":
                continue
            return url, None, f"{type(exc).__name__}: {exc}"
    return url, None, "unreachable"


def select_rules(rules: list[Rule], files: list[str] | None, ids: set[str] | None) -> list[Rule]:
    out = rules
    if files:
        norm_files = {Path(f).name for f in files}
        out = [r for r in out if Path(r.source_file).name in norm_files]
    if ids:
        out = [r for r in out if r.id in ids]
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Fast concurrent source URL checker for DirTome rules.")
    parser.add_argument("--rules-dir", default="rules/windows", help="Rules directory (default: rules/windows)")
    parser.add_argument("--file", action="append", help="Filter by YAML basename (repeatable)")
    parser.add_argument("--id", action="append", help="Filter by rule id (repeatable)")
    parser.add_argument("--static-only", action="store_true", help="Skip live HTTP checks")
    parser.add_argument("--workers", type=int, default=20, help="Concurrent HTTP workers")
    parser.add_argument("--timeout", type=float, default=12.0, help="Per-request timeout seconds")
    args = parser.parse_args()

    rules, errors = load_rules_from_dir(Path(args.rules_dir), fail_closed=False)
    if errors:
        print(f"Schema errors ({len(errors)}):", file=sys.stderr)
        for e in errors[:10]:
            print(f"  - {e}", file=sys.stderr)
        return 2

    target_rules = select_rules(rules, args.file, set(args.id) if args.id else None)
    static_issues: list[str] = []
    url_to_rules: dict[str, list[str]] = {}
    for r in target_rules:
        for s in r.sources:
            static_issues.extend(check_static_url(r.id, s.url))
            url_to_rules.setdefault(s.url, []).append(r.id)

    print(f"Checked {len(target_rules)} rule(s), {len(url_to_rules)} unique URL(s).")
    if static_issues:
        print(f"Static issues ({len(static_issues)}):")
        for issue in static_issues:
            print(f"  ! {issue}")

    if args.static_only:
        return 1 if static_issues else 0

    http_failures: list[tuple[str, int | None, str, list[str]]] = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(fetch_status, u, args.timeout) for u in url_to_rules]
        for fut in as_completed(futs):
            url, status, info = fut.result()
            if status is None or status >= 400:
                http_failures.append((url, status, info, url_to_rules[url]))

    if http_failures:
        print(f"HTTP issues ({len(http_failures)}):")
        for url, status, info, rids in sorted(http_failures):
            print(f"  ! [{status}] {url} ({info}) <- {', '.join(rids)}")
    else:
        print("All unique URLs returned HTTP < 400.")

    return 1 if (static_issues or http_failures) else 0


if __name__ == "__main__":
    raise SystemExit(main())
