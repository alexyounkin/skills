#!/usr/bin/env python3
"""Copy a real HTML page into an output test so it is safe to load in a browser.

The source file is only read. The copy gets three changes:
  1. Analytics and tracking removed: <script>, <noscript>, <iframe>, <img> and <link>
     tags that match a tracker signature (GTM, GA, Meta pixel, Termly,
     page-open.js, Clarity,
     Hotjar, PostHog, Segment, Vercel insights...). Mocks must never fire real analytics.
  2. Relative asset paths (src, srcset, poster, data-src, <link href>, url() in <style>
     and style="") rewritten to root-relative, from the page's place under --site-root,
     so the copy still works from r1/A.html. <a href> links stay as they are.
  3. Each top-level folder of --site-root symlinked into the test root, so root-relative
     paths (/images/x.png) resolve when serve.py serves the test folder.
With --origin (a page saved from a running app with shoot.py --save-html), step 2
rewrites to absolute URLs on that origin and step 3 is skipped.

Usage:
  web_copy.py SRC DEST [--site-root DIR] [--test-root DIR] [--drop TEXT ...]
  web_copy.py SRC DEST --origin http://localhost:3000 [--page-path /pricing]
  web_copy.py --check FILE [FILE ...]    exit 1 if any file still holds a tracker

gallery.py and shoot.py import the signature lists from here, so add new trackers once.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

# Hosts and URL paths that only ever serve tracking. shoot.py blocks requests to these.
TRACKER_URL_PARTS = (
    "googletagmanager.com",
    "google-analytics.com",
    "googleadservices.com",
    "doubleclick.net",
    "connect.facebook.net",
    "facebook.com/tr",
    "termly.io",
    "page-open.js",
    "/api/page-open",
    "clarity.ms",
    "hotjar.com",
    "posthog.com",
    "plausible.io",
    "cdn.segment.com",
    "api.segment.io",
    "mixpanel.com",
    "cdn.amplitude.com",
    "analytics.tiktok.com",
    "snap.licdn.com",
    "static.ads-twitter.com",
    "redditstatic.com/ads",
    "js.hs-scripts.com",
    "js.hs-analytics.net",
    "_vercel/insights",
    "va.vercel-scripts.com",
)
# Inline-code markers for trackers that ship as a pasted snippet instead of a URL.
TRACKER_CODE_MARKERS = (
    "fbq(",
    "gtag(",
    "GTM-",
    "dataLayer.push",
    "Termly.",
    "posthog.init",
    "clarity(",
)
TRACKER_SIGNATURES = TRACKER_URL_PARTS + TRACKER_CODE_MARKERS

ELEMENT_PATTERNS = (
    re.compile(r"<script\b[^>]*>.*?</script\s*>", re.I | re.S),
    re.compile(r"<noscript\b[^>]*>.*?</noscript\s*>", re.I | re.S),
    re.compile(r"<iframe\b[^>]*>.*?</iframe\s*>", re.I | re.S),
    re.compile(r"<img\b[^>]*>", re.I),
    re.compile(r"<link\b[^>]*>", re.I),
)
SCRIPT_SRC = re.compile(r"<script\b[^>]*\ssrc\s*=\s*([\"'])(.*?)\1", re.I)
ASSET_ATTR = re.compile(r"(\s(?:src|poster|data-src)\s*=\s*)([\"'])(.*?)\2", re.I)
SRCSET_ATTR = re.compile(r"(\s(?:srcset|data-srcset)\s*=\s*)([\"'])(.*?)\2", re.I)
LINK_TAG = re.compile(r"<link\b[^>]*>", re.I)
HREF_ATTR = re.compile(r"(\shref\s*=\s*)([\"'])(.*?)\2", re.I)
STYLE_BLOCK = re.compile(r"(<style\b[^>]*>)(.*?)(</style\s*>)", re.I | re.S)
STYLE_ATTR = re.compile(r"(\sstyle\s*=\s*)([\"'])(.*?)\2", re.I | re.S)
CSS_URL = re.compile(r"url\(\s*([\"']?)(.*?)\1\s*\)", re.I)
SCRIPT_ELEMENT = re.compile(r"(<script\b[^>]*>)(.*?)(</script\s*>)", re.I | re.S)
CODE_CHARACTERS = ("'", '"', "`", "<", ">", "${", " + ")
UNTOUCHED_PREFIXES = ("#", "data:", "mailto:", "tel:", "javascript:", "blob:", "about:", "{", "//")
ROUND_DIR = re.compile(r"^r\d+$")
RESERVED_NAMES = {"shots", "index.html", "manifest.json"}
SNIPPET_CHARS = 90


def matched_signature(text: str) -> str | None:
    lowered = text.lower()
    for signature in TRACKER_SIGNATURES:
        if signature.lower() in lowered:
            return signature
    return None


def find_trackers(html: str) -> list[tuple[str, str]]:
    """Return (signature, snippet) for every element in the page that looks like tracking."""
    found = []
    for pattern in ELEMENT_PATTERNS:
        for match in pattern.finditer(html):
            signature = matched_signature(match.group(0))
            if signature:
                snippet = " ".join(match.group(0).split())[:SNIPPET_CHARS]
                found.append((signature, snippet))
    return found


def strip_trackers(html: str, extra: tuple[str, ...] = ()) -> tuple[str, list[str]]:
    removed: list[str] = []
    extra_lowered = tuple(text.lower() for text in extra)

    def drop_if_tracker(match: re.Match) -> str:
        element = match.group(0)
        signature = matched_signature(element)
        if not signature:
            signature = next((text for text in extra_lowered if text in element.lower()), None)
        if not signature:
            return element
        removed.append(f"{signature}: {' '.join(element.split())[:SNIPPET_CHARS]}")
        return ""

    for pattern in ELEMENT_PATTERNS:
        html = pattern.sub(drop_if_tracker, html)
    return html, removed


def is_rewritable(ref: str) -> bool:
    ref = ref.strip()
    if not ref or ref.lower().startswith(UNTOUCHED_PREFIXES):
        return False
    if any(chars in ref for chars in CODE_CHARACTERS):
        return False
    return not re.match(r"^[a-z][a-z0-9+.-]*:", ref, re.I)


def rewrite_ref(ref: str, base: str) -> str:
    return urljoin(base, ref.strip()) if is_rewritable(ref) else ref


def rewrite_srcset(value: str, base: str) -> str:
    if "data:" in value:
        return value
    candidates = []
    for candidate in value.split(","):
        parts = candidate.strip().split(None, 1)
        if parts:
            parts[0] = rewrite_ref(parts[0], base)
            candidates.append(" ".join(parts))
    return ", ".join(candidates)


def rewrite_css_urls(css: str, base: str) -> str:
    return CSS_URL.sub(lambda m: f"url({m.group(1)}{rewrite_ref(m.group(2), base)}{m.group(1)})", css)


def rewrite_markup(html: str, base: str) -> str:
    def attr(m: re.Match) -> str:
        return f"{m.group(1)}{m.group(2)}{rewrite_ref(m.group(3), base)}{m.group(2)}"

    def srcset(m: re.Match) -> str:
        return f"{m.group(1)}{m.group(2)}{rewrite_srcset(m.group(3), base)}{m.group(2)}"

    def style_attr(m: re.Match) -> str:
        return f"{m.group(1)}{m.group(2)}{rewrite_css_urls(m.group(3), base)}{m.group(2)}"

    html = ASSET_ATTR.sub(attr, html)
    html = SRCSET_ATTR.sub(srcset, html)
    html = LINK_TAG.sub(lambda m: HREF_ATTR.sub(attr, m.group(0)), html)
    html = STYLE_BLOCK.sub(lambda m: m.group(1) + rewrite_css_urls(m.group(2), base) + m.group(3), html)
    return STYLE_ATTR.sub(style_attr, html)


def rewrite_asset_paths(html: str, base: str) -> str:
    """Rewrite markup only. Script bodies build HTML strings ('src="' + x) that must stay as written."""
    pieces, last = [], 0
    for match in SCRIPT_ELEMENT.finditer(html):
        pieces.append(rewrite_markup(html[last : match.start()], base))
        pieces.append(rewrite_markup(match.group(1), base) + match.group(2) + match.group(3))
        last = match.end()
    pieces.append(rewrite_markup(html[last:], base))
    return "".join(pieces)


def page_base(src: Path, site_root: Path, origin: str | None, page_path: str | None) -> str:
    if origin:
        return urljoin(origin.rstrip("/") + "/", (page_path or "/").lstrip("/"))
    try:
        page_dir = src.resolve().parent.relative_to(site_root.resolve()).as_posix()
    except ValueError as error:
        raise SystemExit(f"{src} is not under --site-root {site_root}") from error
    return "/" if page_dir == "." else f"/{page_dir}/"


def default_test_root(dest: Path) -> Path:
    return dest.parent.parent if ROUND_DIR.match(dest.parent.name) else dest.parent


def link_asset_folders(site_root: Path, test_root: Path) -> list[str]:
    notes = []
    for child in sorted(site_root.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        link = test_root / child.name
        if child.name in RESERVED_NAMES or ROUND_DIR.match(child.name):
            notes.append(f"SKIPPED {child.name}: name is reserved in the test folder")
        elif link.is_symlink() and link.resolve() == child.resolve():
            continue
        elif link.exists() or link.is_symlink():
            notes.append(f"SKIPPED {child.name}: {link} already exists and points elsewhere")
        else:
            link.symlink_to(child.resolve())
            notes.append(f"linked {link} -> {child.resolve()}")
    return notes


def external_scripts(html: str) -> list[str]:
    return [m.group(2) for m in SCRIPT_SRC.finditer(html)]


def copy_page(args: argparse.Namespace) -> int:
    src, dest = Path(args.src), Path(args.dest)
    if not src.is_file():
        raise SystemExit(f"source page not found: {src}")
    site_root = Path(args.site_root) if args.site_root else src.parent
    html = src.read_text(encoding="utf-8", errors="replace")
    html, removed = strip_trackers(html, tuple(args.drop))
    html = rewrite_asset_paths(html, page_base(src, site_root, args.origin, args.page_path))
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    print(f"wrote {dest}")
    print(f"removed {len(removed)} tracker element(s)")
    for line in removed:
        print(f"  - {line}")
    if not args.origin:
        test_root = Path(args.test_root) if args.test_root else default_test_root(dest)
        for note in link_asset_folders(site_root, test_root):
            print(f"  {note}")
    print("scripts still loaded (check none of these track):")
    for script in external_scripts(html) or ["(none)"]:
        print(f"  {script}")
    return 0


def check_files(paths: list[str]) -> int:
    dirty = 0
    for path in paths:
        hits = find_trackers(Path(path).read_text(encoding="utf-8", errors="replace"))
        for signature, snippet in hits:
            print(f"{path}: {signature}: {snippet}")
        dirty += bool(hits)
    print(f"{dirty} of {len(paths)} file(s) still hold trackers" if dirty else "clean")
    return 1 if dirty else 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("src", nargs="?", help="real page to copy (read only)")
    parser.add_argument("dest", nargs="?", help="where the copy goes, e.g. <test>/r1/0.html")
    parser.add_argument("--site-root", help="folder the site is served from (default: the page's folder)")
    parser.add_argument("--test-root", help="output-test folder for the symlinks (default: from dest)")
    parser.add_argument("--origin", help="running app origin; makes asset paths absolute, no symlinks")
    parser.add_argument("--page-path", help="URL path the page was saved from, with --origin")
    parser.add_argument("--drop", action="append", default=[], help="extra text that marks an element to remove")
    parser.add_argument("--check", nargs="+", metavar="FILE", help="only report trackers left in these files")
    args = parser.parse_args(argv)
    if not args.check and not (args.src and args.dest):
        parser.error("give SRC and DEST, or --check FILE")
    return args


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    return check_files(args.check) if args.check else copy_page(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
