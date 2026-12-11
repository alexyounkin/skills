# Suppressions

Findings the user has rejected. Never report a finding matching a line here. One line per pattern: describe the general pattern, not the single instance. Grows only when the user rejects a finding.

Example format (delete it when you add your first real line):

- `<repo>` `<table.column>` holds X, not the Y its name suggests; readers that depend on X are correct. Do not flag reading it as "the wrong column". Refuted YYYY-MM-DD.
