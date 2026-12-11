#!/usr/bin/env python3
"""Build an output test's review page (index.html) from its manifest.json.

Usage:
  gallery.py [TEST_DIR_OR_MANIFEST] [--out PATH]

Reads <test>/manifest.json, checks every variant, and writes <test>/index.html.
Fails loud (exit 1, nothing written) on a missing file, a duplicate or "F" key, a
missing name/what/tradeoff, or a local web page that still holds a tracker (run
web_copy.py on it). Warnings print but still build.

Kinds and how each renders (schema: references/manifest.md):
  web    desktop frame (1440x900 scaled to fit) + phone frame (390x844) + open link
  image  grid card at true aspect ratio, click to zoom
  doc    page PNGs side by side, click to zoom
  text   Slack-style dark card, email card, or plain card, plus the raw text
  data   labeled views side by side (short and long datasets), HTML or PNG

Rounds render newest first; older rounds start collapsed so their iframes don't load.
Keys 0-9 jump to a variant in the newest round.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlparse

from web_copy import find_trackers

KINDS = ("web", "image", "doc", "text", "data")
TEXT_FRAMES = ("slack", "email", "plain")
CURRENT_KEY = "0"
RETRY_KEY = "F"
NAME_WORDS = (3, 6)
LOCAL_HOSTS = ("localhost", "127.0.0.1", "0.0.0.0")
HTML_SUFFIXES = (".html", ".htm")
MAX_JUMP_KEY = 9


class ManifestError(Exception):
    pass


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def url_of(path: str) -> str:
    return path if is_url(path) else quote(path, safe="/#?=&%.:-_~")


def is_url(path: str) -> bool:
    return path.startswith(("http://", "https://"))


# ---------- manifest ----------


def load_manifest(target: Path) -> tuple[dict, Path]:
    manifest_path = target / "manifest.json" if target.is_dir() else target
    if not manifest_path.is_file():
        raise ManifestError(f"no manifest at {manifest_path}")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ManifestError(f"{manifest_path} is not valid JSON: {error}") from error
    if "rounds" not in manifest and "variants" in manifest:
        manifest["rounds"] = [{"round": manifest.get("round", 1), "variants": manifest["variants"]}]
    if not manifest.get("rounds"):
        raise ManifestError("manifest has no rounds")
    manifest["rounds"] = sorted(manifest["rounds"], key=lambda r: r.get("round", 0), reverse=True)
    return manifest, manifest_path.parent


def variant_kind(variant: dict, manifest: dict) -> str:
    return variant.get("kind") or manifest.get("kind") or "web"


def variant_files(variant: dict, kind: str) -> list[str]:
    if kind == "doc":
        return variant.get("pages") or [variant.get("file", "")]
    if kind == "data":
        return [view.get("file", "") for view in variant.get("views", [])]
    if kind == "text" and "text" in variant:
        return []
    return [variant.get("file", "")]


def check_file(path: str, root: Path, where: str, errors: list, warnings: list) -> None:
    if not path:
        errors.append(f"{where}: no file given")
        return
    if is_url(path):
        if urlparse(path).hostname not in LOCAL_HOSTS:
            warnings.append(f"{where}: remote page in an iframe fires its analytics and may refuse framing")
        return
    local = root / path
    if not local.is_file():
        errors.append(f"{where}: file not found: {local}")
    elif local.suffix.lower() in HTML_SUFFIXES:
        trackers = find_trackers(local.read_text(encoding="utf-8", errors="replace"))
        if trackers:
            signatures = ", ".join(sorted({signature for signature, _ in trackers}))
            errors.append(f"{where}: {len(trackers)} tracker element(s) left in {path} ({signatures}). Run web_copy.py")


def check_variant(variant: dict, manifest: dict, root: Path, where: str, errors: list, warnings: list) -> None:
    kind = variant_kind(variant, manifest)
    key = str(variant.get("key", ""))
    if kind not in KINDS:
        errors.append(f"{where}: kind '{kind}' is not one of {', '.join(KINDS)}")
        return
    if not variant.get("name"):
        errors.append(f"{where}: no name")
    elif key != CURRENT_KEY and not NAME_WORDS[0] <= len(variant["name"].split()) <= NAME_WORDS[1]:
        warnings.append(f"{where}: name '{variant['name']}' is outside 3-6 words")
    for field in ("what", "tradeoff"):
        if key != CURRENT_KEY and not variant.get(field):
            errors.append(f"{where}: no '{field}'")
    if kind == "text" and variant.get("frame", "slack") not in TEXT_FRAMES:
        errors.append(f"{where}: frame must be one of {', '.join(TEXT_FRAMES)}")
    if kind == "data" and not variant.get("views"):
        errors.append(f"{where}: data needs 'views' (a short and a long dataset)")
    for path in variant_files(variant, kind):
        check_file(path, root, where, errors, warnings)


def validate(manifest: dict, root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for field in ("title", "source", "bar"):
        if not manifest.get(field):
            warnings.append(f"manifest has no '{field}'")
    for rnd in manifest["rounds"]:
        label = f"round {rnd.get('round', '?')}"
        keys = [str(v.get("key", "")) for v in rnd.get("variants", [])]
        if not keys:
            errors.append(f"{label}: no variants")
        if "" in keys:
            errors.append(f"{label}: a variant has no key")
        if len(keys) != len(set(keys)):
            errors.append(f"{label}: duplicate keys {keys}")
        if RETRY_KEY in (k.upper() for k in keys):
            errors.append(f"{label}: no variant may use key F (F means retry); skip to G")
        if CURRENT_KEY not in keys:
            warnings.append(f"{label}: no option 0 (Current) to compare against")
        for variant in rnd.get("variants", []):
            where = f"{label} {variant.get('key', '?')}"
            check_variant(variant, manifest, root, where, errors, warnings)
    return errors, warnings


# ---------- kind bodies ----------


def zoom_image(path: str, alt: str) -> str:
    src = esc(url_of(path))
    return f'<button class="zoom" data-full="{src}"><img loading="lazy" src="{src}" alt="{esc(alt)}"></button>'


def body_web(variant: dict, _manifest: dict) -> str:
    src, title = esc(url_of(variant["file"])), esc(variant["name"])
    return (
        '<div class="frames">'
        '<figure class="desk"><figcaption>Desktop 1440 &middot; scroll inside the frame</figcaption>'
        f'<div class="screen desk-screen"><iframe loading="lazy" src="{src}" title="{title}, desktop"></iframe></div></figure>'
        '<figure class="phone"><figcaption>Phone 390</figcaption>'
        f'<div class="screen phone-screen"><iframe loading="lazy" src="{src}" title="{title}, phone"></iframe></div></figure>'
        "</div>"
    )


def body_image(variant: dict, _manifest: dict) -> str:
    return f'<div class="shot">{zoom_image(variant["file"], variant["name"])}</div>'


def body_doc(variant: dict, _manifest: dict) -> str:
    pages = variant.get("pages") or [variant["file"]]
    figures = "".join(
        f"<figure>{zoom_image(page, f'Page {n}')}<figcaption>Page {n}</figcaption></figure>"
        for n, page in enumerate(pages, 1)
    )
    return f'<div class="pages">{figures}</div>'


def body_data(variant: dict, _manifest: dict) -> str:
    figures = []
    for view in variant.get("views", []):
        path, label = view["file"], esc(view.get("label", ""))
        if path.lower().endswith(HTML_SUFFIXES) or is_url(path):
            inner = f'<iframe class="data-frame" loading="lazy" src="{esc(url_of(path))}" title="{label}"></iframe>'
        else:
            inner = zoom_image(path, label)
        figures.append(f"<figure><figcaption>{label}</figcaption>{inner}</figure>")
    return f'<div class="views">{"".join(figures)}</div>'


def read_text(variant: dict, root: Path) -> str:
    if "text" in variant:
        return str(variant["text"])
    return (root / variant["file"]).read_text(encoding="utf-8", errors="replace")


def slack_mrkdwn(text: str) -> str:
    blocks: list[str] = []

    def stash(m: re.Match) -> str:
        blocks.append(f"<pre>{m.group(1).strip(chr(10))}</pre>")
        return f"\x00{len(blocks) - 1}\x00"

    out = re.sub(r"```(.*?)```", stash, esc(text), flags=re.S)
    out = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", out)
    out = re.sub(r"&lt;([^|\s]+?)\|(.+?)&gt;", r'<a href="#" title="\1">\2</a>', out)
    out = re.sub(r"&lt;(https?://\S+?)&gt;", r'<a href="#">\1</a>', out)
    out = re.sub(r"(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\w*])", r"<b>\1</b>", out)
    out = re.sub(r"(?<![\w])_(?!\s)([^_\n]+?)(?<!\s)_(?![\w])", r"<i>\1</i>", out)
    out = re.sub(r"(?<![\w~])~(?!\s)([^~\n]+?)(?<!\s)~(?![\w~])", r"<s>\1</s>", out)
    out = re.sub(r"^&gt; ?(.*)$", r'<span class="quote">\1</span>', out, flags=re.M)
    out = out.replace("\n", "<br>")
    return re.sub(r"\x00(\d+)\x00", lambda m: blocks[int(m.group(1))], out)


def paragraphs(text: str) -> str:
    chunks = [chunk.strip() for chunk in re.split(r"\n\s*\n", text) if chunk.strip()]
    return "".join(f"<p>{esc(chunk).replace(chr(10), '<br>')}</p>" for chunk in chunks)


def raw_text(text: str) -> str:
    words, chars = len(text.split()), len(text)
    return (
        f'<details class="raw"><summary>Raw text &middot; {words} words &middot; {chars} characters</summary>'
        f"<pre>{esc(text)}</pre></details>"
    )


def body_text(variant: dict, manifest: dict, root: Path) -> str:
    frame = variant.get("frame", "slack")
    sender_name = str(variant.get("sender") or manifest.get("sender") or "Bot")
    sender = esc(sender_name)
    path = variant.get("file", "")
    if frame == "email" and path.lower().endswith(HTML_SUFFIXES):
        subject = esc(variant.get("subject") or manifest.get("subject"))
        return (
            f'<div class="email"><div class="email-head"><b>{subject}</b><span>From {sender}</span></div>'
            f'<iframe class="email-frame" loading="lazy" src="{esc(url_of(path))}" title="email"></iframe></div>'
        )
    text = read_text(variant, root)
    if frame == "slack":
        card = (
            f'<div class="slack"><div class="avatar">{esc(sender_name[:1])}</div><div class="msg">'
            f'<div class="who"><b>{sender}</b><span class="app">APP</span><span class="time">9:41 AM</span></div>'
            f'<div class="body">{slack_mrkdwn(text)}</div></div></div>'
        )
    elif frame == "email":
        subject = esc(variant.get("subject") or manifest.get("subject"))
        card = (
            f'<div class="email"><div class="email-head"><b>{subject}</b><span>From {sender}</span></div>'
            f'<div class="email-body">{paragraphs(text)}</div></div>'
        )
    else:
        card = f'<div class="plain">{paragraphs(text)}</div>'
    return card + raw_text(text)


BODIES = {"web": body_web, "image": body_image, "doc": body_doc, "data": body_data}


# ---------- page ----------


def width_class(variant: dict, kind: str) -> str:
    """Web, data and multi-page docs take the full row; text gets room for a real email or Slack width."""
    if kind in ("web", "data") or (kind == "doc" and len(variant.get("pages", [])) > 1):
        return "wide"
    return "text-card" if kind == "text" else ""


def jump_positions(variants: list[dict]) -> list[int]:
    """Current is key 0; the rest count up from 1 in page order."""
    positions, next_position = [], 1
    for variant in variants:
        if str(variant.get("key")) == CURRENT_KEY:
            positions.append(0)
        else:
            positions.append(next_position)
            next_position += 1
    return positions


def render_variant(variant: dict, manifest: dict, root: Path, rnd: dict, pos: int) -> str:
    kind, key = variant_kind(variant, manifest), str(variant["key"])
    is_pick = key == str(rnd.get("recommend", ""))
    body = body_text(variant, manifest, root) if kind == "text" else BODIES[kind](variant, manifest)
    path = variant.get("file") or (variant.get("pages") or [""])[0]
    open_link = (
        f'<a class="open" href="{esc(url_of(path))}" target="_blank" rel="noopener">Open full page &#8599;</a>'
        if kind == "web" and path
        else ""
    )
    tradeoff = f'<p class="trade"><span>Tradeoff</span> {esc(variant["tradeoff"])}</p>' if variant.get("tradeoff") else ""
    classes = " ".join(c for c in ("card", width_class(variant, kind), "pick" if is_pick else "") if c)
    badge_class = "badge current" if key == CURRENT_KEY else "badge"
    key_hint = f'<span class="keyhint">key {pos}</span>' if pos <= MAX_JUMP_KEY else ""
    return (
        f'<article class="{classes}" id="r{rnd.get("round", 1)}-{esc(key)}" data-pos="{pos}">'
        f'<header><div class="badge-col"><span class="{badge_class}">{esc(key)}</span>{key_hint}</div>'
        f'<div class="text"><h3>{esc(variant["name"])}{" <em>Agent&#39;s pick</em>" if is_pick else ""}</h3>'
        f'<p class="what">{esc(variant.get("what"))}</p>{tradeoff}</div>{open_link}</header>'
        f"{body}</article>"
    )


def render_round(rnd: dict, manifest: dict, root: Path, is_newest: bool) -> str:
    variants = rnd.get("variants", [])
    positions = jump_positions(variants)
    cards = "".join(render_variant(v, manifest, root, rnd, pos) for v, pos in zip(variants, positions, strict=True))
    number = rnd.get("round", 1)
    lines = [f'<p class="note">{esc(rnd["note"])}</p>'] if rnd.get("note") else []
    if rnd.get("recommend"):
        lines.append(f'<p class="note">Agent recommends <b>{esc(rnd["recommend"])}</b>: {esc(rnd.get("why"))}</p>')
    if rnd.get("reply"):
        lines.append(f'<p class="reply">Reply: &ldquo;{esc(rnd["reply"])}&rdquo;</p>')
    summary = f'<h2>Round {esc(number)}</h2><span class="count">{len(variants)} options</span>'
    if rnd.get("reply"):
        summary += f'<span class="count">Reply: &ldquo;{esc(rnd["reply"])}&rdquo;</span>'
    newest = " newest" if is_newest else ""
    all_text = all(variant_kind(v, manifest) == "text" for v in variants)
    grid = "grid text-grid" if all_text else "grid"
    return (
        f'<details class="round{newest}" id="round-{esc(number)}"{" open" if is_newest else ""}>'
        f'<summary>{summary}</summary>{"".join(lines)}<div class="{grid}">{cards}</div></details>'
    )


def render_applied(manifest: dict) -> str:
    applied = manifest.get("applied")
    if not applied:
        return ""
    shots = "".join(f"<figure>{zoom_image(s, 'applied')}</figure>" for s in applied.get("shots", []))
    files = ", ".join(esc(f) for f in applied.get("files", []))
    return (
        f'<section class="applied"><h2>Applied: {esc(applied.get("pick"))}</h2>'
        f'<p class="note">{esc(applied.get("note"))}</p><p class="note">Files: {files}</p>'
        f'<div class="views">{shots}</div></section>'
    )


def render_intro(manifest: dict) -> str:
    sources = ", ".join(f"<code>{esc(s)}</code>" for s in manifest.get("source", []))
    bar = "".join(f"<li>{esc(line)}</li>" for line in manifest.get("bar", []))
    source_note = f" &middot; Source: {sources}" if sources else ""
    parts = [f'<p class="note">Kind: {esc(manifest.get("kind", "web"))}{source_note}</p>']
    if bar:
        parts.append(f'<div class="bar"><span>Good means</span><ul>{bar}</ul></div>')
    parts.append(
        '<p class="hint">Reply in chat: a letter (<b>C</b>), a splice (<b>A header + D colors</b>), '
        "a note on one (<b>B, but quieter</b>), or <b>retry</b> / <b>F</b>. Bare letters mean the newest round; "
        "older ones take a prefix (<b>r1 C</b>).</p>"
    )
    return f'<section class="intro">{"".join(parts)}</section>'


def render_page(manifest: dict, root: Path) -> str:
    rounds = manifest["rounds"]
    newest = rounds[0]
    chips = "".join(
        f'<a href="#r{newest.get("round", 1)}-{esc(v["key"])}">{esc(v["key"])}</a>' for v in newest.get("variants", [])
    )
    title = esc(manifest.get("title", "Output test"))
    body = "".join(render_round(r, manifest, root, i == 0) for i, r in enumerate(rounds))
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>Review: {title}</title><style>{CSS}</style></head><body>"
        f'<div class="top"><span class="review">REVIEW</span><h1>{title}</h1>'
        f'<span class="round-tag">round {esc(newest.get("round", 1))}</span><nav>{chips}</nav></div>'
        f"<main>{render_intro(manifest)}{render_applied(manifest)}{body}</main>"
        f'<div id="lightbox" hidden><img alt=""></div><script>{JS}</script></body></html>'
    )


CSS = """
:root{--bg:#1c1c1e;--panel:#262628;--panel2:#2f2f32;--line:#3c3c40;--fg:#e8e8e8;--dim:#a0a0a6;--review:#f2c94c}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
code{font:13px ui-monospace,Menlo,monospace;color:var(--fg)}
.top{position:sticky;top:0;z-index:10;display:flex;align-items:center;gap:14px;padding:10px 24px;background:#141416;border-bottom:1px solid var(--line)}
.review{font:600 11px/1 ui-monospace,Menlo,monospace;letter-spacing:.16em;color:var(--review);border:1px solid var(--review);border-radius:3px;padding:4px 7px}
.top h1{margin:0;font-size:16px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.round-tag{color:var(--dim);font-size:13px}
.top nav{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
.top nav a{color:var(--fg);text-decoration:none;border:1px solid var(--line);border-radius:6px;padding:3px 10px;font-weight:700;font-family:ui-monospace,Menlo,monospace}
.top nav a:hover{border-color:var(--dim)}
main{max-width:1320px;margin:0 auto;padding:16px 24px 64px}
.intro{color:var(--dim);margin-bottom:8px}
.intro b{color:var(--fg)}
.note,.hint,.reply{margin:4px 0;color:var(--dim)}
.reply{color:var(--fg)}
.bar{display:flex;gap:12px;margin:6px 0}
.bar span{flex:none;font:600 11px/22px ui-monospace,Menlo,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--dim)}
.bar ul{margin:0;padding-left:18px}
.round{margin-top:22px;border-top:1px solid var(--line);padding-top:10px}
.round>summary{display:flex;align-items:baseline;gap:14px;cursor:pointer;list-style:none;padding:6px 0}
.round>summary::-webkit-details-marker{display:none}
.round>summary h2{margin:0;font-size:18px}
.round>summary h2::before{content:"\\25B8  ";color:var(--dim)}
.round[open]>summary h2::before{content:"\\25BE  "}
.count{color:var(--dim);font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(380px,1fr));gap:20px;margin-top:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 20px 20px;min-width:0;scroll-margin-top:64px}
.card.wide{grid-column:1/-1}
.grid:not(.text-grid) .card.text-card{grid-column:span 2}
.grid.text-grid{grid-template-columns:repeat(auto-fill,minmax(640px,1fr))}
.card.pick{border-color:var(--review)}
.card header{display:flex;gap:16px;align-items:flex-start;margin-bottom:14px}
.badge-col{flex:none;display:flex;flex-direction:column;align-items:center;gap:4px}
.badge{display:grid;place-items:center;width:56px;height:56px;border-radius:10px;background:var(--fg);color:var(--bg);font:800 30px/1 ui-monospace,Menlo,monospace}
.badge.current{background:transparent;color:var(--dim);border:2px solid var(--line)}
.keyhint{font:11px ui-monospace,Menlo,monospace;color:var(--dim)}
.card .text{min-width:0}
.card h3{margin:2px 0 4px;font-size:19px}
.card h3 em{font:600 11px/1 ui-monospace,Menlo,monospace;font-style:normal;letter-spacing:.08em;color:var(--review);border:1px solid var(--review);border-radius:3px;padding:3px 6px;margin-left:10px;vertical-align:3px}
.what{margin:0 0 4px}
.trade{margin:0;color:var(--dim)}
.trade span{font:600 11px ui-monospace,Menlo,monospace;letter-spacing:.08em;text-transform:uppercase;margin-right:6px}
.open{margin-left:auto;flex:none;color:var(--fg);border:1px solid var(--line);border-radius:8px;padding:6px 12px;text-decoration:none;white-space:nowrap;font-size:14px}
.open:hover{border-color:var(--dim)}
figure{margin:0;min-width:0}
figcaption{color:var(--dim);font:12px ui-monospace,Menlo,monospace;margin:0 0 6px}
.frames{display:flex;gap:24px;align-items:flex-start}
.desk{flex:1;min-width:0}
.phone{flex:none;width:294px}
.screen{position:relative;overflow:hidden;border:1px dashed #55555c;background:#fff}
.desk-screen{width:100%;aspect-ratio:1440/900}
.desk-screen iframe{position:absolute;top:0;left:0;width:1440px;height:900px;border:0;transform:scale(var(--s,.5));transform-origin:0 0}
.phone-screen{width:294px;height:634px}
.phone-screen iframe{width:390px;height:844px;border:0;transform:scale(.75);transform-origin:0 0}
.zoom{display:block;width:100%;padding:0;border:1px dashed #55555c;background:none;cursor:zoom-in}
.zoom img{display:block;width:100%;height:auto}
.pages,.views{display:flex;gap:16px;align-items:flex-start}
.pages figure,.views figure{flex:1 1 0}
.data-frame{width:100%;height:520px;border:1px dashed #55555c;background:#fff}
.slack{display:flex;gap:10px;background:#1a1d21;color:#d1d2d3;border:1px dashed #55555c;border-radius:6px;padding:14px 16px;font:15px/1.46 Lato,-apple-system,"Helvetica Neue",sans-serif}
.slack .avatar{flex:none;width:36px;height:36px;border-radius:6px;background:#4a154b;color:#fff;display:grid;place-items:center;font-weight:700}
.slack .msg{min-width:0;overflow-wrap:anywhere}
.slack .who{display:flex;align-items:baseline;gap:6px}
.slack .who b{color:#fff}
.slack .app{font-size:10px;background:#35373b;color:#abacae;padding:1px 4px;border-radius:2px}
.slack .time{font-size:12px;color:#abacae}
.slack a{color:#1d9bd1;text-decoration:none}
.slack code{background:#2c2d30;border:1px solid #3d3f43;border-radius:3px;padding:1px 3px;color:#e8912d;font-size:12px}
.slack pre{background:#232529;border:1px solid #3d3f43;border-radius:4px;padding:8px;white-space:pre-wrap;margin:4px 0;font:12px ui-monospace,Menlo,monospace}
.slack .quote{display:block;border-left:4px solid #545454;padding-left:10px}
.email{max-width:600px;background:#fff;color:#202124;border:1px dashed #55555c;border-radius:6px;overflow:hidden;font:15px/1.55 Arial,Helvetica,sans-serif}
.email-head{display:flex;flex-direction:column;padding:12px 18px;border-bottom:1px solid #e3e3e3;background:#f6f7f8}
.email-head span{font-size:12px;color:#5f6368}
.email-body{padding:6px 18px 14px}
.email-frame{width:100%;height:640px;border:0}
.plain{max-width:680px;background:#fafafa;color:#1d1d1f;border:1px dashed #55555c;border-radius:6px;padding:6px 20px;font:16px/1.6 Georgia,serif}
.raw{margin-top:10px}
.raw summary{cursor:pointer;color:var(--dim);font:12px ui-monospace,Menlo,monospace}
.raw pre{white-space:pre-wrap;background:#161618;border:1px solid var(--line);border-radius:6px;padding:10px;font:12px/1.5 ui-monospace,Menlo,monospace;color:var(--fg)}
.applied{margin-top:16px;border:1px solid var(--line);border-radius:12px;padding:14px 18px;background:var(--panel2)}
.applied h2{margin:0 0 4px;font-size:17px}
.applied .views figure{flex:0 1 auto}.applied .zoom{width:auto}.applied .zoom img{width:auto;max-width:100%;max-height:480px}
#lightbox{position:fixed;inset:0;z-index:50;background:rgba(10,10,12,.94);display:grid;place-items:center;cursor:zoom-out}
#lightbox[hidden]{display:none}
#lightbox img{max-width:96vw;max-height:94vh;object-fit:contain;background:#fff}
.round-tag{white-space:nowrap}
@media (max-width:600px){main{padding:12px 16px 48px}.top{padding:10px 16px}.card{padding:14px}.card header{flex-wrap:wrap}.open{margin-left:72px}}
@media (max-width:900px){.frames,.pages,.views{flex-direction:column}.phone{width:294px}.grid,.grid.text-grid{grid-template-columns:1fr}.grid .card.text-card{grid-column:auto}.top nav{display:none}}
"""

JS = """
const DESKTOP_WIDTH = 1440;
const fit = el => el.style.setProperty('--s', el.clientWidth / DESKTOP_WIDTH);
const observer = new ResizeObserver(entries => entries.forEach(e => fit(e.target)));
document.querySelectorAll('.desk-screen').forEach(el => { fit(el); observer.observe(el); });
const lightbox = document.getElementById('lightbox');
document.addEventListener('click', e => {
  const zoom = e.target.closest('.zoom');
  if (zoom) { lightbox.querySelector('img').src = zoom.dataset.full; lightbox.hidden = false; return; }
  if (e.target.closest('#lightbox')) lightbox.hidden = true;
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') { lightbox.hidden = true; return; }
  if (e.metaKey || e.ctrlKey || e.altKey || !/^[0-9]$/.test(e.key)) return;
  const card = document.querySelector(`.round.newest .card[data-pos="${e.key}"]`);
  if (card) card.scrollIntoView({behavior: 'smooth', block: 'start'});
});
"""


def build(target: Path, out: Path | None) -> int:
    try:
        manifest, root = load_manifest(target)
    except ManifestError as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 1
    errors, warnings = validate(manifest, root)
    for warning in warnings:
        print(f"WARN  {warning}")
    if errors:
        for error in errors:
            print(f"ERROR {error}", file=sys.stderr)
        print(f"{len(errors)} error(s); index.html not written", file=sys.stderr)
        return 1
    out_path = out or root / "index.html"
    out_path.write_text(render_page(manifest, root), encoding="utf-8")
    rounds = manifest["rounds"]
    count = sum(len(r.get("variants", [])) for r in rounds)
    print(f"wrote {out_path}: {len(rounds)} round(s), {count} variant(s), newest round {rounds[0].get('round', 1)}")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", nargs="?", default=".", help="test folder or its manifest.json (default: .)")
    parser.add_argument("--out", type=Path, help="where to write the page (default: <test>/index.html)")
    args = parser.parse_args(argv)
    return build(Path(args.target).expanduser(), args.out)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
