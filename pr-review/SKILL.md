---
name: pr-review
description: Review a PR (or local diff) with one strong-model session plus fresh-context refutation of every finding. A self-hosted alternative to paid review bots: report only verified findings, in the same recommended/all/none format as commit-push Phase 4. Dry-run by default; posts to GitHub only when asked.
---

# PR Review

One strong reviewer, independent skeptics, report only what survives.

**The shape:** this session (run it on your strongest model) does the whole review itself — reads the diff, chases callers, applies every lens. No cheap finder agents; a single strong model that reads the actual code beats five cheap ones pattern-matching on a diff. The only subagents are **refuters**: one fresh-context agent per candidate finding whose only job is to kill it. Findings that survive get reported. A clean PR costs exactly one session; refutation cost scales with findings, not PR size.

**Dry-run by default.** Findings go to chat. Nothing is posted to GitHub unless the user says "post it" (or asked for posting up front).

## When to Activate

- User says `/pr-review <PR number | PR URL | repo name>`
- Called from the commit-push workflow as the review step (instead of waiting for a review bot)
- User says `/pr-review local` — review the working tree + unpushed commits vs `origin/main`, no GitHub involved

## Phase 0: Resolve Target and Eligibility

1. Resolve the repo the same way commit-push does: named repo > single repo with changes > ask.
2. For a PR target, check eligibility before doing any work:
   ```bash
   gh pr view <N> --json state,isDraft,title,author,files,additions,deletions
   ```
   Skip (and say why) if: closed or merged, draft (unless the user asked anyway), or trivial (docs/config-only with a tiny diff — nothing a review would catch).
3. Check for a prior review by this skill (a review comment containing `<!-- pr-review-skill -->`). If one exists and no new commits since, report "already reviewed at <sha>" and stop.

## Phase 1: Gather Context

Collect facts only — no judgments yet. Run in parallel where possible:

```bash
gh pr diff <N> --name-only                            # scope first
gh pr diff <N>                                        # then the full diff — every line, no sampling
gh pr view <N> --json commits --jq '.commits[-1].oid' # head SHA — pin it, reviews anchor to it
gh api repos/<o>/<r>/pulls/<N>/comments --jq '.[] | {path, line, body, user: .user.login}'   # existing comments
```

Plus, from the checkout:
- Relevant `CLAUDE.md` / `AGENTS.md` files: repo root + every directory the PR touches.
- `git log --oneline -15 -- <touched files>`. Only when that log shows a `fix` commit on a line the PR modifies, also run `git blame` on that hunk (with Codex as the deep reviewer, history digging is on demand, not every run).
- Past review comments on these files from earlier PRs, **only on a GitHub PR where Codex is ABSENT or UNAVAILABLE** (then this pass is the only reviewer and needs the institutional memory):
  ```bash
  gh api "repos/<o>/<r>/pulls/comments?sort=created&direction=desc&per_page=100" \
    --jq '[.[] | select(.path as $p | ["<file1>","<file2>"] | index($p)) | {path, body, created_at}] | .[:20]'
  ```
- The two rule files bundled with this skill — read both every run:
  - `references/review-rules.md` — team review rules. Violations of these are findings.
  - `references/suppressions.md` — patterns the user has rejected before. **Never report a finding matching a suppression line.**

For `local` mode: `git diff origin/main...HEAD` + `git diff HEAD` replaces the `gh pr` calls; skip anything GitHub-specific.

### Hosted review context

When reviewing a GitHub PR, read review submissions, inline comments, and the Codex summary comment (`<!-- codex-pull-request-review-summary -->`) using read-only GitHub calls. Record each reviewer source, its reviewed SHA, completion state, findings, and evidence link separately from this skill's local review.

Use a review submission's `commit_id` to identify the reviewed revision. An inline comment's current `commit_id` or position can move when GitHub relocates it after a push; that does not prove the newer head was reviewed. Resolve abbreviated summary SHAs against the PR's commit list, and mark ambiguous revisions unknown. Treat older-head reviews as stale for coverage while investigating their findings against current code; a push does not resolve an outstanding finding.

Import human and bot findings as candidates for the existing verification and refutation pass. Deduplicate repeated claims by root cause. Hosted completion or a thumbs-up does not replace the local review, imply passing checks, or prove current-head coverage. A trial-expired notice means unavailable review, not a clean result. This skill's own duplicate-review marker applies only to reviews produced by this skill.

Do not post `@codex review`, request security review, change review settings, or reactivate a paid reviewer without explicit authorization. Report hosted review as current, stale, pending, absent, or unavailable with its evidence.

### Wait only for an active review on the current head (AL, 2026-11-28)

Read GitHub once while gathering the head SHA and hosted review evidence. Record each reviewer's state and reviewed SHA. Do not start a discovery timer or repeat a two-minute wait when the reviewer is already known to be absent, not triggered on this head, out of credits, trial-expired or otherwise unavailable. Keep that evidence for the PR; revisit it only when new activity or a configuration change makes it stale. Absence means no review was observed, not proof that an integration is unconfigured.

- **Current-head review running:** do the local review and refutation alongside it, then combine the results when it finishes. Prefer its completion callback. If callbacks are unavailable, the existing `scripts/wait_for_codex.sh <owner/repo> <N>` helper may run in the background for this active review; never sleep in the foreground.
- **Completed at this head:** import the review and every inline comment. Recheck older-head findings against current code; a push does not resolve them.
- **Absent / NOT_TRIGGERED / stale:** report the observed state and earlier reviewed SHA, if any, without waiting or requesting a new review. Run the local review at full depth when no independent hosted review covers the head.
- **Unavailable:** report the quota, trial or error evidence without treating it as clean. Finish the full local review and fresh-context refutation; do not wait, retry the paid service or change integrations.
- **Active review times out:** report the completed local result and the still-running review's SHA honestly. Fold its eventual findings in when they arrive.

After a push, inspect the new head's hosted state once. Re-review the changed commits locally and recheck every earlier finding. Start a wait only when there is evidence that a review is running on that new head. Never post `@codex review` or `@codex security review` without explicit authorization.

The final readiness receipt records the exact head SHA, local checks/results (including unrun checks), hosted review state and reviewed SHA, effective rule blocker (or none/unknown), and deployment verification/rollback next step (or not applicable). Missing checks are absent, not pending. Preserve independent review and all PR, merge and production approval boundaries.

## Phase 2: The Review (this session, all lenses)

**Weight: a quality scan, run in parallel with Codex.** On a PR where Codex is running, Codex is the deep reviewer and this pass is the agent's own scan beside it: not heavy, but never skimmed. What stays: the full diff, every changed source file read whole, the lenses below, and refutation of every candidate from either source. What goes: history digging on every run (see Phase 1) and chasing long chains of distant callers. Open a caller when the changed function's contract changed, not by default. Where Codex is ABSENT or UNAVAILABLE, this pass is the only reviewer, so run it at full depth.

Read the full diff — every line, no sampling, machine-generated files excepted. Then **read each substantially-changed file in full, and every newly added source file in full.** The hunk is not enough and reviewing from hunks is how real bugs get waved through: a changed line can be locally correct and wrong in relation to code the diff never shows you. Open the callers, the types, the tests. Never judge a changed function without knowing who calls it.

Two patterns to look for that only whole-file reading exposes:
- **Inconsistent handling of the same value.** One site guards it (`.get(k, default)`), another subscripts it directly (`[k]`), often in the same file within a few lines. One of them is wrong, and the diff usually shows only one of the two.
- **Validation whose result is discarded.** `Model.validate(x)` called as an assertion while the raw `x` is what gets stored or passed on, so defaults and normalization silently never apply.

Apply each lens in turn:

1. **Bugs** — broken logic, wrong variable, off-by-one, unhandled None/undefined, wrong operator, dead branch that should be live.
2. **Silent failures** — new/changed catch blocks that swallow errors, fallbacks that mask problems, errors logged-and-ignored on paths that should fail loud.
3. **History regressions** — does the change undo a past fix? Check the blame/log gathered in Phase 1 for "fix" commits on the lines being modified.
4. **Recurrence** — does the change repeat something a past PR comment already called out on these files?
5. **Rules compliance** — violations of `review-rules.md`, or of a CLAUDE.md/AGENTS.md instruction that names the issue specifically.
6. **Security** (only when the diff touches auth, user input, secrets, SQL, or money) — injection, secrets in source, missing authorization, unsafe deserialization.

**Every candidate finding must have:**
- `file:line` anchor on a line the PR modified
- The evidence — the exact code that makes it wrong
- A concrete failure scenario: "when X happens, Y breaks"

**Do NOT flag (false-positive blocklist — hard rules):**
- Pre-existing issues on lines the PR did not modify
- Anything a linter, typechecker, or CI would catch (imports, types, formatting)
- Pedantic nitpicks a senior engineer would not raise
- Changes in behavior that are clearly the point of the PR
- Issues explicitly silenced in code (lint-ignore comments)
- General wishes (more tests, more docs) unless a rules file demands it specifically
- Anything matching a `suppressions.md` line

Cap style/taste findings at 3 per review; prefer one strong finding over five weak ones.

## Phase 3: Refutation Pass

Every candidate goes to a fresh-context subagent before it can be reported. Fresh matters: this session is invested in its own findings; the refuter has no stake. Never skip refutation by pre-scoring your own findings — the bias it exists to correct is exactly the one you cannot see from here.

**First, group candidates by root cause.** Two findings that trace to the same defect are one claim wearing two hats, and sending each to its own agent buys a second opinion on nothing while paying twice for it. Before spawning anything, ask of each pair: *would one edit fix both?* If yes, they are one claim — refute them together and let the refuter rule on every symptom.

Spawn **one Agent per root cause** (parallel, same model tier as the session), not one per symptom. Prompt template:

> You are reviewing a claim about code, with no prior context. Your only job is to try to REFUTE it. Do not propose fixes or improvements — diagnosis only.
>
> Repo: <path>. Claim: <finding text, file:line, failure scenario>.
>
> <If the claim has several symptoms: list each with its own file:line and failure scenario. **Score every symptom separately, then give the claim's score as the HIGHEST of them, not an average.** A weak symptom must never drag down a strong one — if one path is a trivial nitpick and another is a reachable crash, the claim scores as the crash. Say explicitly which symptoms hold and which do not.>
>
> <State the strongest counter-evidence you already know, e.g. "the HTTP path normalizes this first, so the claim depends on a non-service caller being real." Handing over what you already found keeps the refuter from re-deriving it and pushes it toward the part actually in doubt.>
>
> Read the actual code — the flagged lines, the callers, the guards around it. Then score your confidence the claim is REAL, 0-100:
> - 0: false positive — does not survive scrutiny, or is pre-existing behavior
> - 25: might be real, but you could not verify the failure can occur
> - 50: real but a nitpick — rarely hit in practice, low impact
> - 75: verified real — the failure scenario is reachable and matters
> - 100: certain — evidence directly confirms it, will happen in practice
>
> Return: score, one-paragraph justification citing file:line, and verdict REAL or REFUTED.

**Drop everything under 80.** No exceptions, no "but it felt important." If nothing survives, that is the result — a clean report is a valid outcome, not a failure to find things.

**Dropped is not the same as disproven, and the report should say which.** A refuter that scores 45 because the claim collapsed under scrutiny and one that scores 70 because it *reproduced the crash* but the trigger needs an undocumented path are telling you different things. Both drop. But when a refuter verified the mechanism and scored low on reachability alone, add one line under the clean report saying so, with the fix if it is small:

```
Clean — 2 candidates, both refuted (70, 45).
Below the bar but verified: both trace to <file:line>; the refuters reproduced the failure
and scored low on reachability, not truth. One-line fix if you want it: <the fix>.
```

Do not promote it to a finding, do not push it, and do not let this become a loophole for reporting everything you dropped — it applies only where a refuter independently reproduced the failure.

## Phase 4: Report

Present in chat using the commit-push Phase 4 format, so the workflow downstream is identical:

```
Reviewed PR #<N> at <short-sha>. <M> findings survived refutation (of <K> candidates):

1. [P1] src/api.py:55 — 500 instead of 404 when the row is absent
   → Evidence: the error branch at :55 raises HTTPException(500); caller in routes.py:12 expects 404.
   → Refuter: 90 — verified reachable.
   → Recommend: **Fix**

2. [nit] models/signals.py:88 — leftover debug print
   → Refuter: 85.
   → Recommend: **Fix**

Reply: **"recommended"** · **"all"** · **"none"** · specific numbers · or **"post it"** to publish this to the PR
```

If zero findings survive: "Clean. <K> candidates raised, all refuted (<one-line reasons>)." and stop.

**Posting (only on request):** one atomic review, never comment-spam:

```bash
gh api repos/<o>/<r>/pulls/<N>/reviews --method POST --input review.json
```

`review.json` shape:
```json
{
  "commit_id": "<the head SHA pinned in Phase 1>",
  "event": "COMMENT",
  "body": "<!-- pr-review-skill -->\n### Review\n<one-paragraph summary>\n\n<sub>React 👍/👎 on comments — 👎 teaches the suppression list.</sub>",
  "comments": [
    {"path": "src/api.py", "line": 55, "side": "RIGHT", "body": "<finding + evidence>"}
  ]
}
```

Rules for posting:
- `event` is always `COMMENT`. This skill never blocks or approves.
- Validate every `path`+`line` against the diff hunks first; a line outside a hunk 422s. Findings that cannot anchor go into the review `body` under "Additional findings" instead.
- Use ` ```suggestion ` blocks in a comment body when the fix is a clean line replacement.
- Multi-line suggestion: add `start_line` + `start_side` to the comment object.

Fixing confirmed items, committing (`fix(review): address review findings`), and pushing follow the commit-push skill's existing flow.

## Phase 5: Feedback Loop

When the user rejects a finding as wrong or unwanted ("that's intentional", "stop flagging X", a 👎 on a posted comment they mention):

1. Append ONE line to `references/suppressions.md` describing the pattern generally, not the instance:
   ```
   - Fallback-to-cached-value on fetch failure in the price fetchers is intentional; do not flag as silent failure.
   ```
2. Confirm in chat: "Won't flag that again — added to suppressions."

When the user states a rule the review should enforce ("always flag X"), append it to `references/review-rules.md` the same way. These two files ARE the system's memory. They live inside the skill folder — no work repo ever gains a file from this skill.

## Cost Guardrails

- Never auto-run on a schedule or hook; user-triggered only.
- One session does the review; subagent count = distinct **root causes** among candidates (typically 0-3), not candidate count. Two symptoms of one defect cost one refuter.
- Read the whole diff and the whole of every substantially-changed file. This is the one place never to economize — refuters and re-reviews are the adjustable costs, detection is not.
- Trivial PRs exit at Phase 0 before any real work.
- Re-review after new commits examines only the new commits' diff, and reports Important findings only — no fresh round of nits.

## Quick Reference

```
Phase 0: resolve target + eligibility gate (skip closed/draft/trivial/already-reviewed)
Phase 1: gather facts — diff, head SHA, CLAUDE.mds, blame, past PR comments, rules + suppressions
Phase 2: single-session review, 6 lenses, FP blocklist, evidence + failure scenario required
Phase 1b: read hosted state once; wait only for an active current-head review; skip known absent/unavailable/stale reviewers without a discovery delay
Phase 3: group candidates by root cause, one fresh refuter per CAUSE (not per symptom), 0-100 rubric, drop <80
Phase 4: report in recommended/all/none format; post one atomic review only on request
Phase 5: rejected finding → one suppression line; new rule → review-rules.md
```
