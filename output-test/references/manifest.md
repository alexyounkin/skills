# manifest.json

One file per test, next to `index.html`. `gallery.py` reads it; every reply from
the user updates it. Paths are relative to the test folder. A `web` or `data` file can
also be a `http://localhost` URL (a running app or a worktree).

```json
{
  "title": "Track record: year navigation",
  "kind": "web",
  "source": ["site/track-record.html", "site/css/site.css"],
  "bar": [
    "A reader on a phone reaches 2024 in one tap from anywhere on the page",
    "The site header stays the real site header"
  ],
  "rounds": [
    {
      "round": 1,
      "note": "Five ways to jump between years.",
      "recommend": "A",
      "why": "One tap from anywhere, and it reuses the page's pill style.",
      "reply": "A, but quieter",
      "variants": [
        {"key": "0", "name": "Current", "what": "Years only in the header nav, hidden on phones.", "file": "r1/0.html"},
        {"key": "A", "name": "Sticky year chips", "what": "Year pills stick under the header after the hero.",
         "tradeoff": "A second sticky bar: 110px of header on a phone.", "file": "r1/A.html"}
      ]
    }
  ],
  "applied": {
    "pick": "r2 B",
    "files": ["site/track-record.html"],
    "shots": ["shots/applied-desktop.png", "shots/applied-phone.png"],
    "note": "Matches r2 B; the rail sits 4px lower on a phone because of the real header height."
  }
}
```

## Top level

| Field | Required | Meaning |
|---|---|---|
| `title` | yes (warns) | what's under test, shown in the gallery bar |
| `kind` | no (default `web`) | default kind for every variant |
| `source` | yes (warns) | the real files the change will touch |
| `bar` | yes (warns) | 1-3 checkable lines for "good" |
| `sender`, `subject` | text only | default Slack sender name and email subject |
| `rounds` | yes | the newest round has the highest `round` number |
| `applied` | after step 7 | `pick`, `files`, `shots`, `note` (what matches, what differs) |

## Per round

| Field | Meaning |
|---|---|
| `round` | 1, 2, 3... Files live in `r<round>/` |
| `note` | what this round explores; for a retry, the directions it avoids |
| `recommend`, `why` | The agent's pick and the reason, shown on the round and the card |
| `reply` | The user's reply to this round, word for word |
| `variants` | Current (`key` `"0"`) first, then A, B, C... with no F |

## Per variant

| Field | Kinds | Meaning |
|---|---|---|
| `key` | all | `"0"` for Current, then letters; never `F` |
| `name` | all | 3-6 words |
| `what` | all but Current | one line on what changes |
| `tradeoff` | all but Current | one honest cost |
| `kind` | all | overrides the top-level kind |
| `file` | web, image, text | the variant file (`.html`, `.png`, `.txt`, `.md`) or a localhost URL |
| `text` | text | inline text instead of `file` |
| `frame` | text | `slack` (default), `email`, or `plain` |
| `pages` | doc | page PNGs in order (or `file` for one page) |
| `views` | data | `[{"label": "Short: 3 rows", "file": "r1/E-short.html"}, {"label": "Long: 80 rows", "file": "r1/E-long.png"}]` |

## How each reply changes it

- **Pick (`C`):** set `reply`, run step 7, fill `applied`.
- **Note on one (`B, but quieter`):** set `reply`, add round N+1 with Current plus
  3 variants around B in `r<N+1>/`.
- **Splice (`A header + D colors`):** set `reply`, add round N+1 with Current plus
  one variant named for the splice.
- **Retry (`F`):** set `reply`, add round N+1 with a fresh set; its `note` lists the
  rejected directions.
- **Keep current (`0`):** set `reply`, no new round, no `applied`.

Rebuild with `gallery.py` after every change. The old prototype format (top-level
`round` and `variants`, no `rounds`) still loads as one round.
