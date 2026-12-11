# Review Rules

Team rules the review enforces. A violation of a rule here is a finding. Keep each rule one line, concrete, and checkable against a diff.

## Correctness
- Fail fast and loud: no new catch/except block may swallow an error without logging it with context and surfacing it to the caller or user.
- No hardcoded credentials, API keys, or tokens in source. Ever. (`sk-`, `pk_`, `ghp_`, `xoxb-`, `AKIA`, connection strings with passwords.)
- Database access uses context managers (`with get_session() as session:`), never bare connections.

## Code shape
- No leftover debug artifacts: `print(`, `console.log`, `pdb.set_trace`, `debugger`, hardcoded test values.
- No commented-out code left in the diff.
- No magic numbers on load-bearing thresholds — named constants.
- Type hints on new public Python functions.

## Docs and prose in the diff
- No em dashes in user-facing copy or docs.
- No "X not Y" definition-by-negation constructions in member-facing text. This holds even when the repo's own style guide or shipped corpus is full of the construction: it reads as AI slop, and existing instances are the spread of the problem, not a precedent that excuses it. Do not let a refuter overturn this finding by citing house style.

## Git hygiene
- A migration file and the model change it supports travel in the same PR.
- New env vars referenced in code must appear in the PR body's test plan or a README/env example.
