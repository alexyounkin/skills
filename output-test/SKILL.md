---
name: output-test
description: >-
  Build several real, distinct versions of an output a person will see, put them
  on one local review page next to the current version, and let the user pick before
  any source file changes. Use when the user says "show me options", "mock up a few
  versions", "give me N options", "output test this", "let me pick before you
  change it", or types /output-test, and before changing a page, chart, slide,
  PDF, Slack post, email, or dashboard tile when the direction is still open.
  Takes picks by letter ("C"), splice ("A header + D colors"), note ("B, but
  quieter"), or retry ("F"), then applies the pick with the smallest diff and
  checks it with a real screenshot. Polishing the chosen direction is /dial-in.
---

# Output Test

People judge visual work by looking at it. This skill puts real versions in front
of the user before any production code changes: the real page, chart, or message with
each variant applied, next to what ships today. They pick by letter, and only then
does the change touch the source.

`copy-editor` does this for lines of text (4 options, pick or retry). This is its
visual sibling and takes the same pick grammar. `/dial-in` is the quality loop
for a direction already chosen, so it runs after this one.

## What counts as an output

Anything a person reads or looks at that the change will alter.

| Kind | Examples | Each variant is | The gallery shows |
|---|---|---|---|
| `web` | page, section, component, responsive layout | a full-page copy of the real page with the variant applied | desktop frame (1440, scaled) + phone frame (390) + "Open full page"; scroll inside either |
| `image` | chart PNG, social card, carousel slide, report figure | a PNG rendered from the real data | grid at true aspect ratio, click to zoom |
| `doc` | PDF page, slide, deck page | one PNG per page | the pages side by side, click to zoom |
| `text` | Slack post, email, bot output, copy block | the finished text | a Slack-style dark card or a 600px email card, plus the raw text |
| `data` | table, dashboard tile | HTML or PNG with real rows, once short and once long or edge-case | both views side by side |

Option 0 is always "Current": the output as it ships today, captured the same way
as the variants. Build and capture recipes per kind: `references/kinds.md`.

## Where files go

```
~/output-tests/<YYYY-MM-DD>-<slug>/
  index.html       the gallery (gallery.py writes it)
  manifest.json    rounds, variants, the agent's pick, the user's replies, what got applied
  r1/0.html  r1/A.html  r1/B.png ...
  r2/...
  shots/           self-check and verify screenshots
  css/ images/     symlinks to the real asset folders (web_copy.py makes them)
```

Outside every repo. Nothing in it gets committed, deployed, or posted. Leave the
folder after the test: it records what the user picked and why. Manifest schema:
`references/manifest.md`.

## Tools

In this skill's `scripts/` folder. Stdlib Python except `shoot.py`.

| Script | Does |
|---|---|
| `web_copy.py SRC DEST` | copies a real HTML page into the test: strips analytics, rewrites relative asset paths, symlinks the asset folders. `--check FILE` exits 1 if a tracker is left |
| `gallery.py TEST_DIR` | builds `index.html` from `manifest.json`. Refuses a missing file, a key `F`, a variant with no name, what, or tradeoff, and any page that still holds a tracker |
| `serve.py TEST_DIR` | serves the folder on 127.0.0.1 from port 4190 up, no caching, logs 404s. Run it in the background |
| `shoot.py URL... --out DIR` | screenshots at desktop 1440x900 and phone 390x844. `--size WxH`, `--full-page`, `--at Y_OR_SELECTOR` (repeatable), `--element SEL`, `--remove SEL`, `--wait MS`. Blocks tracker requests; prints 404s, failed requests, and page errors |

`shoot.py` needs a Python with Playwright (`pip install playwright && playwright install chromium`).
Run it with that interpreter.

## Process

1. **Name the output.** One line each: what it is, its kind, and the source files
   the change will touch. Then 1-3 checkable lines for what "good" means, from the
   request plus any rules in the repo's AGENTS.md, a DEBUGGING.md near the code,
   and MEMORY.md. They go in the manifest's `bar` and print at the top of the
   gallery.
2. **Capture the current state as option 0.** Use the same path the variants
   will use: `web_copy.py` for a page, the real render command for a chart, the
   real generator in dry-run for a bot message.
3. **Build the variants.** Default 5; 3 for small things (one button, one label,
   one line). Each is a different approach to the problem. If two would get the
   same reply from the user, cut one. Each gets a letter, a 3-6 word name, one line on
   what changes, and one honest tradeoff. Letters run A to E; skip F, which means
   retry. Build from the real thing: real data, real assets, real copy, and change
   only what's under test. Work in the test folder; source files stay untouched.
4. **Self-check before showing.** Serve the folder and screenshot every variant
   with `shoot.py`: desktop and phone for web, plus `--at` positions for anything
   sticky or scroll-driven. Read every PNG. Fix anything broken, clipped,
   overlapping, or missing an asset. Run the text a reader will see through
   the `anti-ai-slop` rules. A broken variant never reaches the gallery: fix it or drop it.
5. **Show it.** Write the manifest, run `gallery.py`, start `serve.py` in the
   background, read the URL from its output, and `open` it. This skill is
   the exception to "don't reopen pages": the open gallery is the deliverable.
   Open it once per test; on later rounds, rebuild and tell the user to reload. Then
   reply in chat with a compact list and stop:

   ```
   Gallery: http://127.0.0.1:4190/  (round 1: current + 5)
   A  Sticky year chips       tradeoff: second sticky bar, 110px of header on a phone
   B  Years in the site nav   tradeoff: readers have to find the menu
   ...
   My pick: D. It's the only one that works one-handed on a phone without covering text.
   ```

6. **Take the reply.** Use the pick grammar below. Record the user's reply word for
   word in the round's `reply`. Old rounds stay in the manifest; the gallery shows
   rounds newest first with older ones collapsed.
7. **Apply and verify.** Apply the picked variant to the real source with the
   smallest diff that reproduces it. Rebuild or restart the real thing, screenshot
   it with `shoot.py` at the same viewports and positions as the variant, Read
   both, and compare. Write the result to the manifest's `applied` block and
   rebuild the gallery. Report the files changed, what matches, and anything that
   differs and why. Stop the server. Leave the folder. Polish goes to `/dial-in`.

## Pick grammar

Same as copy-editor. Bare letters mean the newest round; older rounds take a
prefix (`r1 C`).

| the user says | Do |
|---|---|
| `C` | apply C (step 7) |
| `A header + D colors` | build the splice as the next round (Current + one variant), show it, apply on their yes |
| `B, but quieter` | next round: 3 variants built around B, each a different reading of the note |
| `retry` / `F`, with or without a reason | a fresh set of N that avoids every rejected direction; list those directions in the new round's `note` |
| `none` / `0` / `keep it` | change nothing, record it, stop the server |
| a question about one | answer it, change nothing, wait |

## Gotchas

- **Tracking.** A mock must never fire real analytics. `web_copy.py` strips GTM,
  GA, the Meta pixel, Termly, Clarity, Hotjar, PostHog, Segment, Vercel insights,
  and `page-open.js`, then lists every script still
  loaded. Read that list. Add a new tracker once, to `TRACKER_URL_PARTS` or
  `TRACKER_CODE_MARKERS` in `web_copy.py`; gallery.py and shoot.py read the same
  lists. For a one-off, pass `--drop TEXT`.
- **Labeled reviewer chrome.** The gallery is neutral gray with a thin yellow
  REVIEW label so nobody mistakes it for the design. Never style it like the
  product, and never put review labels inside a variant page.
- **Heavy pages.** Gallery iframes lazy-load, and older rounds start collapsed so
  their iframes never load. Keep a round to Current plus 6 web variants at most.
- **Sticky and scroll behavior.** The variant page has to scroll inside its frame.
  Never set `overflow:hidden` or a fixed height on `html` or `body` in a variant.
  Check sticky parts with `shoot.py --at 0 --at "#some-section"`.
- **Root-relative paths.** `/images/x.png` resolves against the test root, so the
  asset folders get symlinked there. `web_copy.py` leaves script bodies as
  written: JS that builds `'<img src="' + x` breaks if a path rewrite touches it.
- **Scroll animations and lazy images** (Webflow IX, `loading="lazy"`) render
  blank in a full-page shot unless the page scrolls first. `shoot.py --full-page`
  scrolls through before shooting.
- **Honest variants.** Same content, same data, same viewport in every variant;
  only the thing under test changes. Option 0 is the real current state, changed
  only by tracker stripping. The recommended variant gets no better data and no
  nicer screenshot than the rest.
- **Text stays local.** Slack and email variants render in the gallery. Never send
  a test message to Slack or an inbox.
- **Port taken.** `serve.py` moves to the next free port and prints the URL it
  got. Read it from the task output before opening anything.

## Hard rules

- Source files stay untouched until the user picks.
- No variant in the gallery that you haven't screenshotted and read.
- Nothing from `~/output-tests/` gets committed, deployed, or posted.
- Option 0 is in every round.
