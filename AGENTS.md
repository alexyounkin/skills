# AGENTS.md

How an agent uses this repo.

## Layout

- One folder per skill at the root. Each has a `SKILL.md` with `name` and `description` frontmatter. Some have `references/`, `rubrics/`, `scripts/`, or `LICENSES/` next to it.
- `secret-sauce/` lists the mental models in the alexyounkin/mental-models repo, with links. It holds links only, no skill.
- `THIRD-PARTY-NOTICES.md` lists the licenses of outside work used in a skill.

## Using a skill

1. Pick the skill whose `description` matches the task.
2. Read its whole `SKILL.md` before you start. Read a file under `references/` or `rubrics/` when the skill tells you to.
3. Follow the steps in order. The steps are the skill; do not swap them for your own process.
4. When a skill names another skill (for example `dial-in` calls `verify` for the facts), use that skill's folder in this repo.
5. Run scripts from the skill's own `scripts/` folder. They use Python 3; `output-test/scripts/shoot.py` also needs Playwright.

## Installing for a user

Copy the skill folder, with all its files, into the user's skills directory (`~/.claude/skills/<name>/` for Claude Code). Also copy any skill it depends on (see the README).

## Changing this repo

- Keep each skill generic: no personal names, client names, private paths, ticket codes, emails, or tokens.
- Keep `name` in the frontmatter equal to the folder name.
- If you add outside work, add its license to `THIRD-PARTY-NOTICES.md` and next to the skill.
- Rubric files in `dial-in/rubrics/` grow only in their **Learned** section.
