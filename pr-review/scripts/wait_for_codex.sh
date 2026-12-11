#!/usr/bin/env bash
# Block until the hosted Codex review finishes on a PR's current head, then print
# one result line. Returns the moment Codex finishes; the cap only guards a hang.
#
#   wait_for_codex.sh <owner/repo> <pr-number> [max-seconds]
#
# Result line (stdout, last line):
#   CODEX <STATE> sha=<head7> elapsed=<s> inline=<n> inline_all=<n> reviews=<n> | <summary row>
# inline counts Codex comments on this head; inline_all counts every Codex inline
# comment on the PR. A push does not resolve a finding, so import inline_all.
# STATE: DONE (finished on head), ABSENT (Codex never posted on this PR),
#        NOT_TRIGGERED (Codex is on the PR but never started on this head, e.g.
#        after a push: its listed triggers are PR open, ready-for-review, and an
#        "@codex review" comment), UNAVAILABLE (quota/trial/error notice),
#        TIMEOUT (cap hit, still running).
# Exit code is 0 for DONE, 1 otherwise, so callers can branch on it.
set -uo pipefail

REPO="$1"; PR="$2"; MAX_SECONDS="${3:-1500}"
POLL_SECONDS=15
# Codex posts its summary comment within seconds of a PR opening or a push.
# No comment by then means Codex is not set up on this repo.
APPEAR_GRACE_SECONDS=120
BOT="chatgpt-codex-connector[bot]"
SUMMARY_MARKER="codex-pull-request-review-summary"
BUSY_PATTERN='Running|Queued|Pending|Starting|In progress'
UNAVAILABLE_PATTERN='usage limit|trial has ended|out of credits|quota|unable to review|Failed|Error'

HEAD_SHA=$(gh pr view "$PR" --repo "$REPO" --json headRefOid -q .headRefOid 2>/dev/null || true)
if [ -z "$HEAD_SHA" ]; then echo "CODEX ERROR could not read PR $PR in $REPO"; exit 2; fi
HEAD7=${HEAD_SHA:0:7}
START=$(date +%s)

summary_row() {
  gh api "repos/$REPO/issues/$PR/comments" --paginate \
    --jq ".[] | select(.user.login==\"$BOT\") | select(.body | contains(\"$SUMMARY_MARKER\")) | .body" 2>/dev/null \
    | grep -E '^\| (📝|🔒)' | grep "\`$HEAD7\`" | head -1
}
summary_exists() {
  # -1 when GitHub could not be reached, so a network blip never reads as
  # "Codex is not on this PR".
  local out
  if ! out=$(gh api "repos/$REPO/issues/$PR/comments" --paginate \
      --jq "[.[] | select(.user.login==\"$BOT\")] | length" 2>/dev/null); then
    echo -1; return
  fi
  echo "$out" | awk '{s+=$1} END {print s+0}'
}
head_reviews() {
  gh api "repos/$REPO/pulls/$PR/reviews" --paginate \
    --jq "[.[] | select(.user.login==\"$BOT\" and .commit_id==\"$HEAD_SHA\")] | length" 2>/dev/null | awk '{s+=$1} END {print s+0}'
}
head_inline() {
  gh api "repos/$REPO/pulls/$PR/comments" --paginate \
    --jq "[.[] | select(.user.login==\"$BOT\" and .original_commit_id==\"$HEAD_SHA\")] | length" 2>/dev/null | awk '{s+=$1} END {print s+0}'
}
all_inline() {
  gh api "repos/$REPO/pulls/$PR/comments" --paginate \
    --jq "[.[] | select(.user.login==\"$BOT\")] | length" 2>/dev/null | awk '{s+=$1} END {print s+0}'
}
report() {
  echo "CODEX $1 sha=$HEAD7 elapsed=$(( $(date +%s) - START ))s inline=$(head_inline) inline_all=$(all_inline) reviews=$(head_reviews) | ${2:-}"
}

while true; do
  elapsed=$(( $(date +%s) - START ))
  row=$(summary_row || true)
  reviews=$(head_reviews)
  if [ "$reviews" -gt 0 ] || { [ -n "$row" ] && ! echo "$row" | grep -qE "$BUSY_PATTERN"; }; then
    if echo "$row" | grep -qiE "$UNAVAILABLE_PATTERN"; then report UNAVAILABLE "$row"; exit 1; fi
    report DONE "$row"; exit 0
  fi
  if [ -z "$row" ] && [ "$elapsed" -ge "$APPEAR_GRACE_SECONDS" ]; then
    exists=$(summary_exists)
    if [ "$exists" -eq 0 ]; then
      report ABSENT "no Codex comment on this PR after ${APPEAR_GRACE_SECONDS}s"; exit 1
    elif [ "$exists" -gt 0 ]; then
      report NOT_TRIGGERED "Codex has not started on $HEAD7 after ${APPEAR_GRACE_SECONDS}s"; exit 1
    fi
  fi
  if [ "$elapsed" -ge "$MAX_SECONDS" ]; then report TIMEOUT "$row"; exit 1; fi
  sleep "$POLL_SECONDS"
done
