---
name: verify-<system>
description: <One paragraph. Which claims this skill verifies about <system>, which repo and outputs it covers, and its trigger words, for example "/verify <system>", "<output> looks wrong", "check the <output>".>
---

# Verify <system>

Use this with the `verify` router. The router owns the method and the verdict format.
This file owns what is special about <system>. Write in plain short sentences.
No secrets, tokens, or private data. Keep it under about 200 lines.

## 1. Context map

- Repo: `owner/name`. Entry points: the commands or files that start a run.
- Load first: the README, runbooks, fix logs, and any agent skill in the repo.
- Inputs: where approved inputs live (briefs, sources, configs) and who approves them.
- Outputs: where each stage writes, and the final artifact a person sees.
- Owners: who approves, who runs the pipeline, who verifies. The verifier is not the author.

## 2. Claims it verifies

List the claims this skill can settle. Write each so one observation can show it is false.
Give the threshold: a frame, a number, an exact string, a pixel bound.

- **<Claim name>:** <what must be true, and how to measure it>.

Say which claims it cannot settle, and send those to a person or another skill.

## 3. How to exercise it like a real user

Give exact commands, run from the repo root. Cover:

1. Setup: dependencies, models, env vars by name only, and the folder for scratch output.
2. A cheap sample run that needs no paid API and no production access.
3. The real run on a named input, stage by stage.
4. One negative test: break an input, run it, confirm the pipeline refuses, restore the input.
5. Cleanup: remove what this run made. Keep the evidence.

## 4. Evidence required

List the artifacts to capture for each claim: renders, frames at fixed times,
check sheets, transcripts, PDFs, screenshots, logs, exit codes, file hashes.
Say where they go (a scratch folder outside the repo, such as `/tmp/verify/<claim-slug>/`) and what to open by eye.

## 5. Verdict rules

- **VERIFIED:** <what must be true for this system, for the exact version>.
- **NOT VERIFIED:** <which observed defects fail it>.
- **INCONCLUSIVE:** <which missing inputs or failed runs leave it open>.

These can be stricter than the router's rules. They cannot be looser.

## 6. Known failure modes

List the ways this system has failed or misled a checker before.
Add one line each time a verification finds a new one.

## 7. Hand-off

After a verdict, use `dial-in` to fix and recheck the output. It also scores any prose the
system produced against the rubric for its type.
Rerun only the checks a correction touches.

<!-- Template sections follow create-verification-skill by Lauren Tan (cursor/plugins pstack, MIT). See SKILL.md, Credits. -->
