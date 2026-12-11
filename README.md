# Skills

Agent skills for writing, reviewing, and shipping work with AI. Each folder is one skill in the standard `SKILL.md` format (YAML frontmatter with `name` and `description`, then the instructions), so it works in Claude Code, Codex, and any agent that reads skill folders.

## Skills

| Skill | What it does |
|---|---|
| [anti-ai-slop](anti-ai-slop/) | Finds and removes AI writing tells so prose reads like a person wrote it. |
| [copy-editor](copy-editor/) | Rewrites text with 4 options per line; you pick, mix, or ask for a retry. |
| [core](core/) | Strips an argument down to the one claim it rests on, then tests whether it holds. |
| [go-deeper](go-deeper/) | Turns a task into the deeper version of itself and waits for your go before work starts. |
| [dial-in](dial-in/) | A score, fix, and rescore loop against a rubric of real rejections, with a fact check. |
| [output-test](output-test/) | Builds several real versions of a page, chart, or message on one review page so you pick before anything changes. |
| [pr-review](pr-review/) | Reviews a PR or local diff and reports only findings that survive a fresh-context refutation. |
| [commit-push](commit-push/) | Commit, push, open a PR, run `pr-review`, fix, and loop until clean, without losing uncommitted work. |

Some skills use others. Install them together:

- `commit-push` needs `pr-review`.
- `dial-in` uses `anti-ai-slop`, and `pr-review` for code.
- `output-test` uses `anti-ai-slop` and `copy-editor`, and hands the pick to `dial-in`.
- `core` and `go-deeper` follow the `anti-ai-slop` rules.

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

`anti-ai-slop` merges word lists and rules from four MIT-licensed projects. Their notices are in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and in [anti-ai-slop/LICENSES/](anti-ai-slop/LICENSES/). `go-deeper` quotes one prompt from an essay by Felix Rieseberg, with credit.

## License

TODO: no license yet. Until a LICENSE file is added, all rights are reserved, except the third-party parts, which keep their own MIT licenses.
