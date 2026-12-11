---
name: commit-push
description: Full git workflow. Batch commit, push, open a PR, run the pr-review skill, apply fixes, loop until clean, then create the next branch after the user confirms the PR merged. Needs the pr-review skill installed next to it.
---

# Commit, Push, PR, and Branch Workflow

End-to-end git workflow from uncommitted changes to a merged PR with a fresh branch ready to go.

Review is handled by the in-house **`pr-review` skill**: one strong session reviews the diff with full repo context, every candidate finding goes through a fresh-context refuter, and only verified findings are reported — in this workflow's exact recommended/all/none format. It starts immediately on PR open, uses the observed hosted review state, and waits only for an active review on the current head. Known absent or unavailable reviewers add no discovery delay; the full local review and fresh-context refutation still run. Human reviewer comments still fold into the same loop (Phase 4 step 2).

## Cardinal Rule: Never Lose Uncommitted Work

**This is the top priority — above commit hygiene, PR quality, everything.** The user's uncommitted work must be recoverable at every step. Several agent sessions can share the same checkout, so a branch switch or rescue can never be allowed to drop changes.

**Before ANY operation that moves `HEAD`, switches/creates a branch, rebases, resets, or could discard or refuse changes** (every branch move in Phase 0b, Phase 3, Phase 6), take a non-intrusive snapshot of the **entire** working tree first — tracked AND untracked — to a recoverable ref. It uses a throwaway index, so it never touches the user's files, index, or branch:

```bash
SNAP_IDX=$(mktemp)
GIT_INDEX_FILE="$SNAP_IDX" git -C "$REPO" read-tree HEAD
GIT_INDEX_FILE="$SNAP_IDX" git -C "$REPO" add -A
TREE=$(GIT_INDEX_FILE="$SNAP_IDX" git -C "$REPO" write-tree)
SNAP=$(git -C "$REPO" commit-tree "$TREE" -p HEAD -m "wip-safety $(date +%Y%m%d-%H%M%S)")
git -C "$REPO" update-ref "refs/wip/safety/$(date +%Y%m%d-%H%M%S)" "$SNAP"
rm -f "$SNAP_IDX"
```

Recovery if anything ever goes wrong: `git -C "$REPO" log --oneline refs/wip/safety/*` to find the snapshot, then `git -C "$REPO" checkout <snap-sha> -- .` restores the exact tree.

Rules that follow from this:
- **Never** run `git checkout`, `git reset --hard`, `git clean`, or `git stash drop` that could discard the user's changes without a fresh `refs/wip/safety/` snapshot taken first.
- If a git op **refuses** because of local changes (e.g. checkout would overwrite), STOP and show the user — do not force it.
- When moving work to a new branch (Phase 0b rescue), snapshot first, then `git checkout -b <new> origin/main` (which carries the changes), then verify the changes are present on the new branch before continuing.

## When to Activate

- User says `/commit-push` or asks to "commit and push"
- User wants to open a PR and handle review
- User says "PR complete" after merging — triggers next-branch creation

---

## Phase 0: Resolve Target Repo

Before doing anything, determine which repo to operate on:

1. **If the user named a repo in their message** (e.g. `/commit-push api-server`, "commit-push on api-server") — find that repo's path from the known working directories and `cd` to it for all subsequent commands.
2. **If only one working directory has uncommitted changes** — use it, tell the user which repo you're targeting.
3. **If multiple working directories have changes, or none obviously match** — ask:
   > "Which repo should I commit? (e.g. api-server, web-app, infra)"
   Wait for the answer before proceeding.

Never silently default to the primary working directory when the session has spanned multiple repos.

---

## Phase 0b: Branch Safety Gate

**Run this BEFORE staging or committing anything.** The danger this skill must prevent: committing the entire working tree onto whatever branch `HEAD` happens to point at — which may not be the branch the user thinks they're on. On a shared checkout, another actor (e.g. the CortexOS engineer, triggered separately) can leave the checkout parked on its own branch, or a branch's PR may already be merged. Committing the user's uncommitted work there silently lands it in the wrong place — the engineer's PR, or a dead merged branch.

So before touching files, check **what branch we're on and whether it's safe to commit there:**

```bash
BR=$(git -C "$REPO" branch --show-current)
gh pr list --repo "<owner>/<repo>" --head "$BR" --state all --json number,state,title,author 2>/dev/null
```

Then classify the branch and act:

| Branch condition | Action |
|---|---|
| **PR on this branch is MERGED** | **STOP.** Tell the user: "`$BR`'s PR already merged — committing here stacks your work on a dead branch." Offer to cut a fresh branch off `origin/main` and carry the working-tree changes over (`git checkout -b <new> origin/main`), then continue on that branch. |
| **PR on this branch is OPEN** | **STOP + confirm.** "`$BR` has open PR #N (\"title\"). Commit your whole working tree onto that PR, or move it to a new branch?" Wait for the answer. |
| **Branch matches an automation pattern** — `agent/*`, `devin/*`, `claude/*`, or a `feat/*` the user did **not** create earlier in this session | **STOP + confirm.** "`$BR` looks like an engineer/automation branch, not your working branch. Move your work to a fresh branch off main first?" |
| **Clean working branch** — the user's normal pattern (`botsv*`, `alexv*`, etc.) with no foreign PR | **Proceed.** |

Always, even on the clean path, print one line before staging: **"Committing to `$BR`."** It must never be silent.

When the user confirms a move: **take a `refs/wip/safety/` snapshot first (Cardinal Rule)**, then `git fetch origin` and cut the new branch off `origin/main` (`git checkout -b <new> origin/main`) so the carried-over changes land on top of the latest main. **Verify the changes are actually present on the new branch** (`git -C "$REPO" status --short`) before continuing the rest of the skill on that branch.

---

## Phase 0c: Fast Path Check

Most runs are a few files with no drama, and the full six-phase ceremony is overhead on those. After the branch gate passes, check:

- under ~10 changed files **and** under ~500 changed lines, **and**
- no open PR on this branch, **and**
- nothing on the Phase 1 exclusion list, **and**
- the Phase 1b pass finds nothing

If all four hold: commit, push, open the PR, run the review, and skip the per-phase narration. Say **"Fast path — <N> files, <M> commits."** so the user knows which route ran.

Anything else — a big diff, an open PR, a foreign branch, excluded files, a Phase 1b finding — takes the full path. When in doubt, take the full path.

**What the fast path skips is narration, never inspection.** You still read the full diff, still read changed files whole, still run Phase 1b, still run the review, still take the Cardinal Rule snapshot and still clear the branch gate. It saves the user from reading a six-phase play-by-play for a three-file change; it does not save you from looking.

---

## Phase 1: Inspect

Run these in parallel inside the target repo — one block, not four round-trips. Fold the Phase 0b branch and PR lookup into the same block; none of it depends on anything else:
```bash
git status --short
git branch --show-current
git diff --stat HEAD
git stash list
git status --porcelain | awk '{print $NF}' | xargs ls -ldT 2>/dev/null   # mtimes: is another agent mid-write?
```

**Then read the full diff. All of it.**
```bash
git diff HEAD
git diff --cached
```

Do not skim, sample, or summarize it, and do not talk yourself into a "budget" because the diff looks big. A 15k-line diff is on the order of 200k tokens against a 1M context — affordable, and the cost of missing a bug is far higher than the cost of reading. If a diff is genuinely too large to read in one pass, read it in sequential chunks until you have seen every line.

**The one exception is machine-generated content**, which carries no review signal:
- lockfiles (`package-lock.json`, `poetry.lock`, `yarn.lock`, `uv.lock`, `Cargo.lock`)
- minified or bundled output, vendored dependency trees
- generated clients, snapshots, and large generated fixtures

Those get `--stat` only. Note them in the PR body as churn, and open one only if the stat looks wrong (a lockfile changing when no dependency did, a fixture moving when no behavior did).

**Then read the changed code files in full** — not just their hunks. This is where bugs actually hide: a hunk can look perfectly correct while being wrong in relation to code the diff never shows. The defect worth catching is usually the *relationship* between new lines and existing ones — a value read defensively in one place and subscripted directly three lines away, a new caller that violates an invariant the callee assumed. You cannot see either from a hunk. For any file with a substantial change, and every newly added source file, read the whole thing.

Identify:
- Current branch name
- All untracked files and modified files
- Whether there are already staged changes

**Exclude from any commit:**
- `*.png`, `*.jpg`, `*.jpeg`, `*.gif`, `*.svg`, `*.ico`, `*.webp`
- `*.pem`, `*.key`, `*.env`, `.env.*`
- `node_modules/`, `__pycache__/`, `*.pyc`, `.DS_Store`
- Any file whose path looks like a secret or binary asset

---

## Phase 1b: Light Review

After reading the diff, do a quick pass on every changed file looking for:

- Obvious bugs: broken logic, missing return, wrong variable, off-by-one
- Leftover debug artifacts: `console.log`, `print(`, `pdb.set_trace`, `debugger`, hardcoded test values
- Security red flags: API keys, passwords, tokens, `.env` contents in source
- Broken imports or references to deleted files
- Syntax errors or clearly incomplete code blocks

**Do NOT flag:**
- Style preferences
- Things that are working-as-intended even if unfamiliar
- Anything you're uncertain about

**Report format** — present a numbered list in chat before doing anything:

```
Found 2 things to flag before committing:

1. [bug] api/routes.py:42 — `user_id` is used before it's assigned in the error branch
2. [debug] models/signals.py:88 — `print("debug signal")` left in

Confirm changes for any of these? (reply with the numbers, or "none" to skip)
```

If nothing found, say "No issues found. Proceeding to commit." and move on.

Wait for the user's reply before touching any files. Only fix the items the user confirms by number. After fixes, re-read the changed lines to verify the fix looks right, then proceed to Phase 2.

---

## Phase 2: Batch Commit

**Commit the ENTIRE working tree, not just the files you touched this session.** The whole point of this skill is to clear all uncommitted work into clean, separate commits and push. Pre-existing or unrelated changes (e.g. a chart label fixed earlier, a scratch test file, a reset data file) are NOT yours to silently skip — they each get their own logical commit on the current branch and go up in the same batch. The only files you ever leave out are the ones on the exclusion list in Phase 1 (PNGs/binaries/secrets/etc.). Never decide a non-excluded change "isn't related to my task" and drop it — if it's genuinely sensitive or you're unsure whether it should be committed at all, surface it in the Phase 1b report and ask, don't omit it on your own.

Group files by **what changed together and why** — not by file type or commit type.

**The right question for each file:** "What other files share the same reason for changing?" If two files changed for different reasons, they go in different commits — even if both are Python, both are docs, or both are fixes.

**Grouping rules:**
- One commit per distinct concern. If 10 things changed for 10 different reasons, make 10 commits.
- No artificial cap on commit count. More granular is better than lumping.
- Files that always travel together (e.g. a model file + its migration, a route + its test) belong in the same commit.
- Config/env/lock files belong with the feature that required them, not in a separate chore commit — unless they're truly standalone housekeeping.
- Docs for a feature belong with that feature commit if they were written at the same time.

**Splitting by scope, not type:**
Good: `feat(signals): add RSI alert logic` + `feat(portfolio): add position sizing helper` (two commits, same type, different areas)
Bad: lumping both into one `feat: various additions` commit

**Commit format (follow the repo's AGENTS.md or CLAUDE.md if it sets one):**
```
<type>(<scope>): <short description>

[optional body — explain WHY not WHAT]

[optional co-author trailer, if your agent adds one]
```

The `scope` should be the specific area of the codebase (e.g. `signals`, `auth`, `portfolio`, `slack`, `db`), not a generic word like `misc` or `various`.

For each group:
1. Stage only those files: `git add <specific files>` — never `git add -A`
2. Commit with the message via HEREDOC

**Batch 2-4 groups per Bash call** under `set -e`, rather than one call per commit with a `git status` between. `set -e` aborts the whole call the moment a stage or commit fails, so nothing lands half-done and you keep the per-commit safety without paying a round-trip for it. Fifteen commits should cost about six calls, not thirty.

```bash
cd "$REPO" && set -e
git add <files for group 1>
git commit -q -F - <<'EOF'
<message>
EOF
git add <files for group 2>
git commit -q -F - <<'EOF'
<message>
EOF
echo "--- done"; git log --oneline -2
```

After all commits, verify once:
```bash
git status --short                 # must be empty (minus excluded files)
git log --oneline -<N>
git diff --name-only <base>..HEAD | grep -iE '\.(png|jpe?g|gif|svg|ico|webp|pem|key)$|\.env'   # exclusion check
```
Each log line should be readable on its own and tell a clear, distinct story.

---

## Phase 3: Push and Open PR

Push to the remote branch:
```bash
git push -u origin <branch-name>
```

> If on `main`: do not push code straight to main when you want a review. Create a feature branch first (`git checkout -b <branch>`), then push that and open the PR.

Create the PR targeting `main`. The body must be detailed — pull from the actual diff, commit messages, and context:

```bash
gh pr create --title "<concise title under 70 chars>" --body "$(cat <<'EOF'
## Context
<1-2 sentences explaining WHY this work is happening — the motivation, the problem it solves, or the phase/milestone it belongs to>

## Summary
- <bullet 1 — what changed at a high level>
- <bullet 2>
- <bullet 3 if needed>

## Changes by area
<!-- Mirror the logical commit groups from Phase 2 -->
**<scope 1>** (e.g. `feat(auth)`)
- <specific file or behavior change>

**<scope 2>** (e.g. `docs`)
- <specific file or behavior change>

## Key decisions
- <any non-obvious choice made and why — omit if nothing notable>

## Test plan
- [ ] <thing to manually verify>
- [ ] <edge case or regression check>
- [ ] <any data migration or env var needed>

## Notes for reviewer
<anything a reviewer should know before reading the diff — e.g. "ignore the lock file churn", "models/foo.py was moved not rewritten", "env var API_KEY must be set">

EOF
)"
```

**Write the body once, and never claim a check you did not run.** A test plan item you actually ran and verified is `- [x]` with the result; anything unrun stays `- [ ]`. If you could not run the suite, say so in that line and in Notes for reviewer — "pytest is not installed in `.venv`; the N test files were import-checked only" is useful, a checked box you did not earn is worse than no box.

When the review or a later fix changes those facts, **patch the affected lines** with `gh pr edit --body-file`, don't regenerate the whole body. Rewriting it costs the same long prose twice and tends to drop detail that was right the first time.

After creating the PR, extract the PR number and repo owner/name, then show the user the link:

```
PR #<number> is open:
- GitHub: https://github.com/<owner>/<repo>/pull/<number>
```

The review runs via the `pr-review` skill immediately after the PR opens. See Phase 4.

To get the owner and repo name if not already known:
```bash
gh repo view --json owner,name -q '"\(.owner.login)/\(.name)"'
```

---

## Phase 4: PR Review Loop (in-house /pr-review skill)

Review starts immediately. Read hosted review state once when the PR opens; run the local review alongside an active current-head review, without waiting for known absent or unavailable reviewers:

1. **Invoke the `pr-review` skill** on PR #<number> (dry-run — findings go to chat, nothing posts to GitHub unless the user asks). The skill does the whole job: gathers the diff + repo rules + blame history, reviews with all lenses in one strong session, sends every candidate finding through a fresh-context refuter, and reports **only what survives** — already in this workflow's exact format (numbered findings with verdict + evidence + per-item `Fix` / `Reply-intentional` / `Skip` recommendation, ending with the four-way choice line: **recommended / all / none / specific numbers**).

2. If the user pastes reviewer comments in chat (human reviewers, or any external tool), hand them to the same review as additional candidates — investigate each against the actual code before presenting, same verdicts, same format. Never relay a reviewer comment verbatim without checking it.

Read the hosted review context described in `pr-review` while gathering PR facts. Import existing bot findings into the same verified fix loop and reuse that head's GitHub snapshot; refresh it only after a new push, completion callback or other new evidence. After every push, compare each hosted review's reviewed SHA with the current PR head. Report local review, hosted review, and required checks separately; a local clean result must not imply the GitHub bot reviewed the latest head. Do not post review-trigger comments or change hosted settings without explicit authorization.

**Wait only for an active current-head review (AL, 2026-11-28).** Follow `pr-review` → "Wait only for an active review on the current head". Skip the two-minute discovery wait when a reviewer is already known to be absent, not triggered, stale, out of credits or trial-expired. After a push, inspect hosted state once and start a background wait only when the new head has an active review. Import and independently verify earlier findings, keep the full local review/fresh-context refutation, and never trigger a paid review or change integrations without authorization.

Before reporting ready, give one receipt: exact head SHA; local checks/results and unrun checks; each hosted reviewer's state and reviewed SHA; effective rule blocker (or none/unknown); deployment verification and rollback next step (or not applicable). Absent checks are not pending. Keep every change in a PR and leave merges and production actions to explicit approval.

**If zero findings survive:** say "Review clean — <K> candidates raised, all refuted." and move to Phase 5.

**If findings survive**, the report is already in front of the user. Then:

3. Wait for the user's reply (**recommended / all / none / specific numbers**). Only act on confirmed items.
4. Apply the confirmed **Fix** items using Edit/Write tools.
5. Stage and commit the fixes:
   ```
   fix(review): address review findings
   ```
6. Push:
   ```bash
   git push
   ```
7. For items resolved as **Reply-intentional**, post the reasoning to the PR so human reviewers see the judgment call:
   ```bash
   gh pr comment <PR_NUMBER> --body "Intentional - <reason>"
   ```
8. If code changed, re-run the `pr-review` skill scoped to the new commits (its re-review mode examines only the new diff and reports Important findings only — no fresh round of nits).
9. Repeat until no open findings remain. If every remaining finding was resolved as **Reply-intentional** with no code changes, there's nothing to re-review — move to Phase 5.

---

## Phase 5: Awaiting Merge Confirmation

Once the PR is open and pushed, say:

> "PR #<number> is open:
> - GitHub: https://github.com/<owner>/<repo>/pull/<number>
>
> The review already ran (findings above, if any). Paste any human reviewer comments in chat and I'll fold them into the same loop.
> Say **PR complete** after merging and I'll cut the next branch."

Do NOT merge the PR yourself. Do NOT poll automatically beyond the scheduled checks — wait for the user.

---

## Phase 6: Next Branch Creation (triggered by "PR complete")

When the user says "PR complete":

1. Pull latest main:
   ```bash
   git checkout main && git pull origin main
   ```

2. Determine the next branch name by reading all existing branches:
   ```bash
   git branch -a
   ```

   Find the repo's naming pattern by looking at existing branches. Common patterns seen:
   - `alexv2`, `alexv46` → pattern is `alexv{N}`, next is `alexv{N+1}`
   - `botsv3`, `botsv7` → pattern is `botsv{N}`
   - `feature/auth-1`, `feature/auth-2` → pattern is `feature/{name}-{N}`

   Extract the highest N across all branches (local + remote), increment by 1.

3. Create and push the new branch:
   ```bash
   git checkout -b <next-branch-name>
   git push -u origin <next-branch-name>
   ```

4. Confirm:
   > "New branch `<name>` created off `main` and pushed. Ready for your next round of work."

---

## Error Handling

| Situation | Action |
|---|---|
| Push rejected (not up to date) | `git pull --rebase origin main` then push again |
| PR already exists for this branch | Skip `gh pr create`, use existing PR number |
| pr-review skill unavailable or errors | Report it, ask whether to proceed without review (never block the git flow on the review step) |
| Review taking unusually long (huge PR) | Tell user; offer to proceed and review post-push |
| Merge conflicts on rebase | Stop, show the conflicts, ask user how to resolve |
| `gh` not authenticated | Stop and tell user: `gh auth login` |

---

## Quick Reference

```
CARDINAL RULE: never lose uncommitted work — snapshot the full tree to refs/wip/safety/ before ANY branch move/reset/checkout
Phase 0:  Resolve target repo
Phase 0b: Branch safety gate (verify current branch is safe to commit to — STOP if merged/foreign PR or automation branch)
Phase 0c: Fast path check (<10 files, <500 lines, no open PR, no exclusions, clean 1b → skip the ceremony)
Phase 1:  Inspect (one parallel block; FULL diff, every line, + changed code files read whole; only generated blobs get --stat)
Phase 1b: Light review
Phase 2:  Batch commit (grouped, no PNGs, 2-4 commits per Bash call under set -e)
Phase 3:  Push + PR to main
Phase 4:  /pr-review loop (starts immediately, waits only for an active current-head review, skips known absent/unavailable reviewers, one combined report, refutation-verified findings in recommended/all/none/specific format, fix confirmed, comment intentional on the rest, re-review new commits only, repeat)
Phase 5:  Wait for user to say "PR complete"
Phase 6:  Create next branch off main
```

## pr-review cheat sheet

- Invoke: the `pr-review` skill on the PR number (or `local` for working tree vs origin/main)
- Dry-run by default — say "post it" to publish the review to GitHub (one atomic review, `<!-- pr-review-skill -->` marker)
- Re-review after new commits examines only the new diff (Important findings only)
- Rejected finding -> one line in the skill's `references/suppressions.md` (won't re-flag); new team rule -> `references/review-rules.md`
- Train it: thumbs-up/thumbs-down react on comments; reply with context to teach reasoning
