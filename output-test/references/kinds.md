# Building and capturing each kind

Every variant in a round is built the same way as option 0, from the same inputs.
`$T` is the test folder, `$S` is this skill's `scripts/` folder, and
`$PW` is a Python that has Playwright installed.

## web: page, section, component, responsive layout

**Static site** (plain HTML, a `public/` folder, a built static page):

```bash
python3 $S/web_copy.py <site>/track-record.html $T/r1/0.html --site-root <site>
cp $T/r1/0.html $T/r1/A.html     # then edit A.html: markup, or a <style> block at the end of <head>
```

`--site-root` is the folder the site is served from, so `/images/...` resolves.
Read the "scripts still loaded" list it prints and confirm none of them track.

**Generated page** (a build script writes the HTML): run the build into a scratch
output folder if it takes one, or copy the built file, then `web_copy.py` it. Leave
the generator alone until the user picks.

**Running app** (Next.js, Vite): snapshot the rendered page, then copy it with the
app's origin so assets load from the dev server.

```bash
$PW $S/shoot.py http://localhost:3000/pricing --out $T/shots --name current --save-html $T/r1/0.raw.html
python3 $S/web_copy.py $T/r1/0.raw.html $T/r1/0.html --origin http://localhost:3000 --page-path /pricing \
  --drop /_next/static/chunks
```

The dev server stays up while the user reviews. `--drop /_next/static/chunks` removes
the JS bundles so the snapshot doesn't re-hydrate and blank out; CSS still loads.
The snapshot is static, so state and client routing don't work in it. When the
variant depends on behavior, run it for real from a detached worktree:
`git -C <repo> worktree add --detach $T/wt`, start the app from `$T/wt` on another
port, point the manifest's `file` at that URL, and remove the worktree after.
Not yet run against a live app: verify the first time and fix this section.

**A component** goes into the full page so the user sees it in context. A section
change that only shows below the fold still uses the full page; mention where to
scroll in the `what` line.

**Responsive work**: the gallery always shows desktop 1440 and phone 390. For a
breakpoint in between, add `--size 1360x900` to the self-check shots and tell
the user to drag the "Open full page" window to that width.

Self-check: `shoot.py` every variant at both viewports, plus `--at` for sticky or
scroll states. It prints 404s, failed requests, and page errors; a clean run
prints only the PNG paths.

## image: chart, social card, carousel slide, report figure

- Option 0: run the real render command to `$T/r1/0.png`.
- Variants: a small `build_variants.py` in the test folder that imports the real
  renderer and overrides only the style under test, writing `r1/A.png` and on.
  Same data for every variant, rendered at the size it ships.
- When the look depends on window length (most charts), make each variant a
  `data` variant with two PNG views, short and long, so the user sees both ends.
- Self-check: Read every PNG. Check the printed strings (title, labels, source
  line) against the `anti-ai-slop` rules.

## doc: PDF page, slide, deck page

- PDF to PNG (Homebrew poppler on this machine):
  `pdftoppm -png -r 80 -f 1 -l 2 variant.pdf $T/r1/A` writes `A-1.png`, `A-2.png`
  (zero-padded as `A-01.png` once the PDF passes 9 pages).
- Variants come from the real generator run with variant settings into the test
  folder. Pages to show: the first page plus the one the change affects most.
- Google Slides: export each slide's thumbnail through the Slides API
  (`presentations.pages.getThumbnail`). HTML decks: `shoot.py --element` per slide.

## text: Slack post, email, bot output, copy block

- Option 0: run the real generator in dry-run and save the finished text to
  `$T/r1/0.txt`. Never post to check it.
- Variants: change the prompt or template in a copy and regenerate (a prompt edit
  needs a fresh process), or write the text directly when only the copy changes.
- Keep Slack mrkdwn as it will post (`*bold*`, `<url|label>`, `>` quotes); the
  `slack` frame renders it. `email` shows a 600px card with `subject`; an `.html`
  body renders in an iframe. `plain` is a 680px reading column.
- Self-check: run the `anti-ai-slop` rules on every variant file. Read each one
  top to bottom the way the reader will.

## data: table, dashboard tile

- Real rows from the real query, read-only, with a `LIMIT`.
- Two views per variant: short (a typical handful of rows) and long or edge-case
  (many rows, the longest label, an empty or null cell, a negative number).
- HTML views scroll inside a 520px frame; PNG views click to zoom.
