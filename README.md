# Skills

Agent skills for writing, reviewing, and shipping work with AI. Each folder is one skill in the standard `SKILL.md` format (YAML frontmatter with `name` and `description`, then the instructions), so it works in Claude Code, Codex, and any agent that reads skill folders.

## Skills

| Skill | What it does |
|---|---|
| [anti-ai-slop](anti-ai-slop/) | Finds and removes AI writing tells so prose reads like a person wrote it. |
| [copy-editor](copy-editor/) | Rewrites text with 4 options per line; you pick, mix, or ask for a retry. |
| [output-test](output-test/) | Builds several real versions of a page, chart, or message on one review page so you pick before anything changes. |
| [commit-push](commit-push/) | Commit, push, open a PR, run a review, fix, and loop until clean, without losing uncommitted work. |

### The quality pair: dial-in and verify

| Skill | What it does | Use it when |
|---|---|---|
| [dial-in](dial-in/) | Scores an output against a rubric of real rejections, fixes it, rescores, and turns your edits into new rubric lines. | You want the output better, and the process to learn. |
| [verify](verify/) | Proves or disproves one claim with fresh evidence and returns VERIFIED, NOT VERIFIED, or INCONCLUSIVE. | You need to know a claim is true: a number, a render, a fix, a behavior. |

dial-in calls verify for the facts. Install them together.

### Dependencies

- `dial-in` uses `verify` and `anti-ai-slop`.
- `output-test` uses `anti-ai-slop` and `copy-editor`, and hands the pick to `dial-in`.
- `commit-push` works alone. It uses your review tool if you have one, or its built-in checklist.

## Secret sauce

The mental models behind these skills live in my mental-models repo → https://github.com/alexyounkin/mental-models. The full list, by folder, is in [secret-sauce/](secret-sauce/).

## Install

Copy a skill folder into your agent's skills directory.

- Claude Code: `~/.claude/skills/<name>/` (all projects) or `.claude/skills/<name>/` (one project).
- Codex and other agents: the skills directory your agent reads (for example `~/.codex/skills/<name>/` or `.agents/skills/<name>/`).

```bash
git clone https://github.com/alexyounkin/skills.git
cp -R skills/anti-ai-slop ~/.claude/skills/
```

Or give this line to your AI:

> Install the skill at https://github.com/alexyounkin/skills/tree/main/<name>

Replace `<name>` with the folder name, for example `anti-ai-slop`.

## Credits

`anti-ai-slop` merges word lists and rules from four MIT-licensed projects. Their notices are in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and in [anti-ai-slop/LICENSES/](anti-ai-slop/LICENSES/). `verify` adapts parts of Lauren Tan's `create-verification-skill` (MIT); see its Credits section.

## License

TODO: no license yet. Until a LICENSE file is added, all rights are reserved, except the third-party parts, which keep their own MIT licenses.
