---
name: verify
description: >-
  Prove or disprove one claim about a system with fresh evidence, and return
  VERIFIED, NOT VERIFIED, or INCONCLUSIVE. States the claim so it can fail,
  picks a baseline, runs the real thing the way a user would, captures
  evidence, and gives one verdict per claim. Works for agent pipelines (video
  renders, decks, bots, reports) as well as code. Use when the user says
  "verify this", "/verify", "prove it works", "did this fix it", "show me the
  evidence", "check the output", or before anyone reports an output as done.
---

# Verify

Verification proves or disproves one stated claim with evidence you captured now.
It is not a recap, a code read, or a test run that never touched the real output.
A clear NOT VERIFIED is a useful result. Do not soften it.

**Works with [`dial-in`](../dial-in/).** Use `verify` to prove a claim is true: a
number, a render, a fix, a behavior. Use `dial-in` to make an output better: it
scores the output against a rubric, fixes it, and learns from the user's edits. It
calls `verify` for the facts. A rubric score is not a fact check, and a verdict
does not make the output good.

## System skills (optional)

The method below works on any system. For a system you check often, write a
`verify-<system>` skill from [TEMPLATE.md](TEMPLATE.md): it holds what is special
about that system (where it runs, what counts as evidence, how it fails). Keep a
table of your system skills here, and route each claim by the words in it:

| System | Skill | Trigger words | Last proven |
| --- | --- | --- | --- |
| <system> | verify-<system> | <words in a claim that point here> | <date> |

If the claim names two systems, split it into two claims and verify each one.
If no row fits, use the fallback below.

## Method

### 1. State the claim so it can fail

Write one line with four parts: scope, condition, observable, threshold.

> In final_v3.mp4, the product logo appears within 1 frame of the spoken word "Notion".

A claim like "the video looks good" cannot fail. Ask for the specific promise,
or derive it from the request and say which one you chose.
Name the exact version: commit, revision, export number, deck version, or file hash.

### 2. Load the system skill

If a `verify-<system>` skill fits, read it. Read every file its context map lists
before you run anything. Its claims list tells you which claims it can settle.
If your claim is not on that list, say so and use the generic method for that part.

### 3. Pick the baseline

- A fix or change claim needs a baseline: the old version, the parent commit, or the failing input.
  Run the baseline and the treatment with the same input, settings, and machine.
- A "this output is correct" claim needs a reference: the approved brief, the source data,
  or the spec the output must match.
- A "this refuses bad input" claim needs a broken input. Make one, run it, and restore the original.
  A check you never saw fail proves nothing.

### 4. Exercise it like a real user

Use the real entry point and the real output, not an internal function or a
test-only path. For an agent pipeline, run the stage the claim is about, then open
what it wrote. A job that exits 0 is not evidence.

Never publish, post, send, or spend paid credits during a verification unless the
user approved that run. Use dry runs, private exports, and sample inputs. When the
safe path is a dry run, check what it skips by watching (files, network, git refs)
instead of trusting its name.

### 5. Capture evidence

Save artifacts in a scratch folder outside the repo, for example `/tmp/verify/<claim-slug>/`:

```text
claim.md       the claim, scope, version, and threshold
baseline/      old or reference artifacts
treatment/     new artifacts
diff/          side-by-side frames, text diffs, numbers
verdict.md     the result in the shape below
```

Capture the action and the resulting state, not just the final screen. Check side
effects (files written, rows inserted, messages sent) as well as what is visible.
Open every image and frame you cite. Keep private footage, client data, and
secrets out of git.

### 6. Compare and give the verdict

- **VERIFIED:** fresh evidence for the exact version meets the threshold, and no confound is known.
- **NOT VERIFIED:** the evidence shows the claim is false or misses the threshold.
  Name the artifact and the difference.
- **INCONCLUSIVE:** valid evidence was not possible: missing input, failed run,
  version mismatch. Name what is needed.

```text
VERIFIED | NOT VERIFIED | INCONCLUSIVE
Claim: <one falsifiable line>
System: <system> (via verify-<system>, or generic)   Version: <commit / revision / export>

Evidence:
- <artifact or measure>: expected=<...>, observed=<...>, path=<...>
- <negative test, if any>: <what you broke, what the system did>

Reasoning: <two to four sentences. Name the evidence and any confound.>
Not covered: <what this run did not check>
```

When several claims are in play, give one verdict per claim.
Do not roll them into one pass.

## Fallback: a system with no skill yet

1. Run the method above with generic surfaces:
   - code: a focused test or a small repro script;
   - CLI or pipeline stage: run the command, keep the transcript and the files it wrote;
   - UI or rendered output: screenshots or frames at the size a person sees them;
   - API or bot: the request and the response, or the dry-run message it would post;
   - report or deck: the rendered PDF or slide images against the source data.
2. Give the verdict. Mark INCONCLUSIVE any part you could not drive.
3. If you will check this system again, propose a new skill. Copy [TEMPLATE.md](TEMPLATE.md)
   to `verify-<system>/SKILL.md` in your skills folder. Fill it from the repo and the
   run you just did, not from memory. Answer these from the code first, and ask the
   user only what the code cannot show:
   - What does a person touch or receive? A video, a chat post, a deck, a page?
   - What starts a run, and what does each stage write?
   - Where do humans approve, and how does the pipeline record it?
   - What can an agent drive without paid credits or production access?
   - What evidence proves each stage worked?
4. Prove the new skill once. Follow its own steps end to end on a sample input.
   Confirm the evidence still exists after cleanup. A skill that never ran is a draft.
5. Add a row to the system skills table with the date you proved it.

## Hand-off

After the verdict:

- To fix or improve the output, use `dial-in`. It scores the output against the
  rubric for its type, calls this skill for the facts, and rescores after each fix.
- After a correction, rerun only the checks it touches. Keep the old verdict with the old version.

## Credits

This skill adapts ideas from Lauren Tan ([@poteto](https://github.com/poteto)). It is not original work in these parts:

- **[create-verification-skill](https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/SKILL.md)**
  in her pstack plugin for Cursor ([cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack), MIT,
  © 2026 Lauren Tan; notice in [LICENSES/](LICENSES/)). Adapted from it: one
  `verify-<system>` skill per system, built from the repo and asking the user only
  what the code cannot show; exercising the real user path instead of internal or
  test-only paths; capturing the action and the resulting state, plus side effects;
  checking what a dry run really skips; cleanup that keeps the evidence; and proving
  the generated skill once ("A generated skill that was never executed is a draft, not a deliverable."). [TEMPLATE.md](TEMPLATE.md)
  follows its sections.
- Her writing on agent verification, "Loops You Can Trust" and the pstack guide
  ([setup guide](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/01-setup.md)):
  first reproduce and observe, then check the result with the same measure.

No outside source was found for these parts, so they are not credited to anyone: the router with a claim written so it can fail (scope,
condition, observable, threshold), the baseline rules, the three-way verdict and
its report format, and the hand-off to `dial-in`.
