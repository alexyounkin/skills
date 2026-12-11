---
name: dial-in
description: >-
  One quality loop for anything a person will see. Scores the output against
  the rubric for its type ("the reader would reject this if..." lines built from
  real feedback), checks every fact against its source, fixes and rescores up to
  three rounds, and hands over with the score. The user's edits become new
  rubric lines. Use for "dial this in", "double check this", "fresh eyes",
  "review this", "no slop", "make sure it's robust", /dial-in, and before
  calling a reel script, slide, sales copy, research note, code change, or text
  in the user's voice done.
---

# Dial-In

One loop: freeze, score, fix, rescore, hand over, learn. The target is an output
the user would ship as if they made it. The rubric is their past rejections, so the
score shows how close it is. If the user finds the em dash or the wrong number, the
loop failed. An open direction goes to `output-test` first; this loop polishes the pick.

**Works with [`verify`](../verify/).** Use `dial-in` to make an output better and to
improve the process: it scores, fixes, and turns the user's edits into rubric lines.
Use `verify` to prove a claim is true: a number, a render, a fix, a behavior. Step 3
below calls `verify` for the facts. A rubric score is not a fact check.

## Pick the rubric

| Output | Rubric | Facts check |
| --- | --- | --- |
| Reel script, hook, caption | `rubrics/reel-script.md` | Source file per number; watch the render if there is one |
| Sales copy: page, ad, email, DM, VSL | `rubrics/sales-copy.md` | Offer and proof sources |
| Research note, market update, report, slide | `rubrics/research-note.md` | Live web search, contract below |
| Code, PR, bot, pipeline | `rubrics/code-pr.md` | `verify` on the behavior, then your review step |
| Text in the user's own voice | `rubrics/writing.md` | Live web search on hard numbers |

Every output also scores `rubrics/all.md`. A mixed output scores every rubric
that fits. Add a rubric file for any other output type you ship often. Writing
rules: the `anti-ai-slop` skill, plus the user's voice guide if they keep one.

## 1. Freeze the output

Save exactly what the reader gets in a scratch folder (for example
`/tmp/dial-in/<slug>/`): `draft-1.md` for text, or the rendered
PNG, dry-run payload, or diff in its own format. Reading the
code is not looking. Render visuals at both ends (short and long, narrow and
wide); run code on the smallest real scope. Never post, send, or run production.
If it cannot run, write `not locally verified: <reason>`.
Then write the reader in one line: who, where, register.

## 2. Score

1. **Rubric, fresh eyes.** A new subagent (or a fresh session) gets the prompt below with only the
   frozen output, the reader line, the rubrics, and the slop rules. Never the
   request, the conversation, or the sources: the author's intent hides the line
   that fails. A new reviewer every round.
2. **Gate.** If you have a mechanical slop checker (a banned-word or em dash
   linter), run it on reader-facing text.
3. **Facts.** You hold the sources, so check every claim on the reviewer's TO
   VERIFY list with the `verify` method: VERIFIED, NOT VERIFIED, or INCONCLUSIVE. Then
   read the sources for what the draft leaves out: a dropped cost, risk, or date
   that changes the reader's picture counts as a failed fact (and fails RS10 for
   reels). Cut a claim you cannot verify; never leave a marker in the output.
   List what you cut under unresolved.

**Score** = rubric lines passed / lines that apply, plus facts verified / checked.
**Pass** = a POINT, no failed line, and every fact VERIFIED. Check each finding
against the output before acting on it; a reviewer can be wrong.

## 3. Fix and rescore

Fix each failed line with the smallest edit. Add no new facts, except to restore
an omission from its source. Use `anti-ai-slop` for slop lines. Rescore with a
new reviewer. Stop at a pass or after round 3; more rounds churn the text. Only a
missing point, a failed line, or a failed fact starts a new round. Apply polish
and taste picks once and list them.

## 4. Hand over

Lead with the output. Under it:

- Final score: `rubric 22/22, facts 6/6, round 2 of 3`.
- One line per round: the score and the lines that failed.
- Unresolved lines, each with its reason.
- Taste calls with your pick made. Use `copy-editor` only when the user asks for options.

## 5. Learn from the user

When the user rejects or edits a handed-over output, add one line to the **Learned**
section of the matching rubric, or `all.md` if it holds for every type:

`- <ID>. The user would reject this if <testable condition>. (YYYY-MM-DD, <source>, "<before>" -> "<after>")`

The source is the thread, file, or message where they said it. For their own
writing, also add the pair to their rewordings list if they keep one.

Learned sections are the feedback ledger. Only rubric lines grow. Feedback never
rewrites steps 1 to 5; a change to the steps is a separate edit the user approves.
Remove or merge a rubric line only when the user says so.

## Reviewer prompt

```
You are reading this output cold. You did not make it and know nothing about why
it was made. Read it the way its reader will.

Output: <path>   Reader: <one line>
Rubrics: <all.md and type rubric paths>   Slop rules: <anti-ai-slop SKILL.md path>
Read the rubrics and rules in full, not from memory.

1. Read the output once. Write its point in one sentence; if you can't, say so.
2. Score every rubric line PASS, FAIL, or N/A. For each FAIL, quote the text and
   give the smallest fix. Add no new facts.
3. List every number, date, name, and quote under TO VERIFY.

Return exactly:
POINT: <one sentence, or none>
SCORE: <passed>/<applicable>
FAILS:
- <ID> "<quoted text>" -> "<fix>"
TO VERIFY:
- "<claim as written>"
POLISH (does not fail the round):
- "<before>" -> "<after>"
```

## Fact-check contract

For research notes and the user's own writing, one block per checkable claim:
`CLAIM: "<quote>" | VERDICT: VERIFIED / NOT VERIFIED / INCONCLUSIVE | TRUTH: <what
the source says> | FIX: "<replacement or keep>" | SOURCE: <path:line or outlet, date>`
