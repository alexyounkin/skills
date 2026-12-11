# Rubric: code and PRs

The reader would reject a code change, PR, bot, or pipeline output if one of these lines is true. Score each line PASS, FAIL, or N/A. Any FAIL blocks a pass. A line still failing after round 3 goes to the user as unresolved.

The lines start as defaults from real rejected drafts. Replace or extend them with your own: the **Learned** section is where your edits become rules.

## Lines

- CP1. It says "robust" or "fixed" without checking every call site, running the full suite, and testing the hard case.
- CP2. It deletes or rewrites existing tests on an assumption instead of finding out why each test exists.
- CP3. It changes core business logic (pricing, signals, trades, billing) without saying so first, including inside a settings-tuning task.
- CP4. It changes a shared table or helper without checking every reader.
- CP5. A filter or prompt change that moves output volume ships without an old-against-new replay.
- CP6. A feature the user asked for ships off behind an environment variable instead of on by default.
- CP7. A hardcoded retry wait runs past a couple of minutes.
- CP8. A mobile change also moves the desktop layout.
- CP9. A label or timestamp comes from a planning note instead of the rendered data source.
- CP10. It adds cost or files with no need: a new artifact per run, five or more reviewer agents per PR.
- CP11. The value is plausible and wrong: a lookalike series or field, never checked by hand against the source.
- CP12. Testing posted, sent, or wrote to production, or the diff holds a credential.

## Learned

The feedback ledger. When the user rejects or edits an output of this type, add one line here. Never edit the lines above without the user.

Format: `- CP<n>. The user would reject this if <testable condition>. (YYYY-MM-DD, <source>, "<before>" -> "<after>")`

None yet.
