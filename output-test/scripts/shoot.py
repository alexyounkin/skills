#!/usr/bin/env python3
"""Screenshot pages at desktop 1440x900 and phone 390x844 with Playwright.

Run with a Python that has Playwright. For example:
  python3 shoot.py URL [URL ...] --out DIR [options]

Options:
  --viewport desktop|phone|both   default both
  --size WxH                      add a custom viewport, e.g. 1360x900 for a breakpoint;
                                  repeatable
  --full-page                     whole page instead of the first screen (scrolls first so
                                  lazy images and scroll animations render)
  --element SELECTOR              shoot one element instead of the page
  --at Y_OR_SELECTOR              scroll to a pixel offset or element first; repeat for one
                                  shot per position (sticky headers, scroll states)
  --wait MS                       extra wait after load (default 600)
  --remove SELECTOR               delete matching elements before each shot (cookie
                                  banners); repeatable
  --name NAME                     file prefix when shooting one URL
  --save-html PATH                also save the rendered DOM (one URL), for web_copy.py --origin

Files land at <out>/<name>-<viewport or WxH>[-at-<pos>].png; the name comes from the URL path
(r1/A.html -> r1-A). Every request to a tracker host is blocked, so a screenshot never
fires real analytics. Page errors and failed requests print after each shot.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import Page, Route, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from web_copy import TRACKER_URL_PARTS

VIEWPORTS = {
    "desktop": {"viewport": {"width": 1440, "height": 900}},
    "phone": {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True},
}
NETWORK_IDLE_MS = 15000
LOAD_TIMEOUT_MS = 45000
DEFAULT_WAIT_MS = 600
SCROLL_SETTLE_MS = 400
SIZE_PATTERN = re.compile(r"^(\d{3,4})x(\d{3,4})$")
CANCELLED = "ERR_ABORTED"
NO_SMOOTH_SCROLL = "html{scroll-behavior:auto !important}"
SCROLL_THROUGH = """async () => {
  const step = window.innerHeight;
  for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
    window.scrollTo(0, y);
    await new Promise(r => setTimeout(r, 120));
  }
  window.scrollTo(0, 0);
}"""
REMOVE = "sels => sels.forEach(s => document.querySelectorAll(s).forEach(e => e.remove()))"
SCROLL_TO_ELEMENT = "sel => { const e = document.querySelector(sel); if (e) e.scrollIntoView({block: 'start'}); return !!e; }"


def name_from_url(url: str) -> str:
    parsed = urlparse(url)
    path = re.sub(r"\.html?$", "", parsed.path.strip("/")) or "index"
    return re.sub(r"[^A-Za-z0-9_-]+", "-", path)


def is_tracker(url: str) -> bool:
    return any(part in url for part in TRACKER_URL_PARTS)


def record_failure(url: str, failure: str | None, problems: list[str]) -> None:
    """Blocked trackers and cancelled duplicates are expected; anything else is a broken asset."""
    if is_tracker(url) or CANCELLED in str(failure):
        return
    problems.append(f"failed {url} ({failure})")


def block_trackers(route: Route) -> None:
    if is_tracker(route.request.url):
        route.abort()
    else:
        route.continue_()


def load(page: Page, url: str, wait_ms: int) -> None:
    try:
        page.goto(url, wait_until="networkidle", timeout=NETWORK_IDLE_MS)
    except PlaywrightTimeout:
        page.goto(url, wait_until="load", timeout=LOAD_TIMEOUT_MS)
    page.add_style_tag(content=NO_SMOOTH_SCROLL)
    page.wait_for_timeout(wait_ms)


def scroll_to(page: Page, position: str) -> None:
    if position.isdigit():
        page.evaluate("y => window.scrollTo(0, y)", int(position))
    elif not page.evaluate(SCROLL_TO_ELEMENT, position):
        print(f"  WARN no element matches --at {position}", file=sys.stderr)
    page.wait_for_timeout(SCROLL_SETTLE_MS)


def shoot_position(page: Page, args: argparse.Namespace, path: Path, position: str | None) -> None:
    if args.remove:
        page.evaluate(REMOVE, args.remove)
    if position is not None:
        scroll_to(page, position)
    if args.element:
        page.locator(args.element).first.screenshot(path=str(path))
    else:
        page.screenshot(path=str(path), full_page=args.full_page)
    print(path)


def shot_path(out: Path, name: str, viewport: str, position: str | None) -> Path:
    suffix = "" if position is None else "-at-" + re.sub(r"[^A-Za-z0-9_-]+", "", position)
    return out / f"{name}-{viewport}{suffix}.png"


def context_options(viewport: str) -> dict:
    if viewport in VIEWPORTS:
        return VIEWPORTS[viewport]
    width, height = SIZE_PATTERN.match(viewport).groups()
    return {"viewport": {"width": int(width), "height": int(height)}}


def shoot_url(browser, url: str, name: str, viewport: str, args: argparse.Namespace) -> None:
    context = browser.new_context(**context_options(viewport))
    context.route("**/*", block_trackers)
    page = context.new_page()
    problems: list[str] = []
    page.on("pageerror", lambda error: problems.append(f"page error: {error}"))
    page.on("response", lambda r: problems.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.on("requestfailed", lambda r: record_failure(r.url, r.failure, problems))
    load(page, url, args.wait)
    if args.full_page:
        page.evaluate(SCROLL_THROUGH)
        page.wait_for_timeout(SCROLL_SETTLE_MS)
    for position in args.at or [None]:
        shoot_position(page, args, shot_path(args.out, name, viewport, position), position)
    if args.save_html and viewport == "desktop":
        Path(args.save_html).write_text(page.content(), encoding="utf-8")
        print(f"saved DOM to {args.save_html}")
    for problem in problems:
        print(f"  {problem}", file=sys.stderr)
    context.close()


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--viewport", choices=("desktop", "phone", "both"), default="both")
    parser.add_argument("--size", action="append", default=[])
    parser.add_argument("--full-page", action="store_true")
    parser.add_argument("--element")
    parser.add_argument("--at", action="append")
    parser.add_argument("--wait", type=int, default=DEFAULT_WAIT_MS)
    parser.add_argument("--remove", action="append", default=[])
    parser.add_argument("--name")
    parser.add_argument("--save-html")
    args = parser.parse_args(argv)
    if (args.name or args.save_html) and len(args.urls) > 1:
        parser.error("--name and --save-html take one URL")
    for size in args.size:
        if not SIZE_PATTERN.match(size):
            parser.error(f"--size takes WIDTHxHEIGHT, like 1360x900 (got {size})")
    return args


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    viewports = (("desktop", "phone") if args.viewport == "both" else (args.viewport,)) + tuple(args.size)
    if args.save_html and "desktop" not in viewports:
        raise SystemExit("--save-html needs the desktop viewport")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for url in args.urls:
            name = args.name or name_from_url(url)
            for viewport in viewports:
                shoot_url(browser, url, name, viewport, args)
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
