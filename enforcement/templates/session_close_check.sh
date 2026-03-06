#!/bin/bash
# Session close integrity check
# Run before ending any AI coding session. Must exit 0.
# Usage: bash scripts/session_close_check.sh
#
# Why this matters: AI coding sessions accumulate state. If you exit
# with uncommitted changes, placeholder commits, or stale documentation,
# the next session starts with debt it doesn't know about.

PASS=0
FAIL=0

check() {
  local label="$1"
  local cmd="$2"
  if eval "$cmd" > /dev/null 2>&1; then
    echo "  PASS: $label"
    PASS=$((PASS + 1))
  else
    echo "  FAIL: $label"
    FAIL=$((FAIL + 1))
  fi
}

echo "=== SESSION CLOSE CHECK $(date '+%Y-%m-%d %H:%M') ==="
echo ""

# 1. No uncommitted changes
check "No uncommitted changes" \
  "git diff --quiet && git diff --cached --quiet"

# 2. Last commit message is not a placeholder
check "Last commit is not a placeholder (wip/temp/fixup)" \
  '! git log --format=%s -1 | grep -qiE "^(wip|temp|fixup|todo|asdf|xxx|test commit)"'

# 3. {{ INDEX_FILE }} has no known phantom entries
# Customize: add checks for files listed in your index that should exist
# check "{{ INDEX_FILE }}: no phantom entries" \
#   "! grep -q '{{ phantom_file }}' {{ INDEX_FILE }}"

# 4. Hook parity (if applicable)
# check "Pre-commit hook parity" \
#   "diff scripts/pre-commit.sh .git/hooks/pre-commit"

# 5. No open escalations
# check "No open escalations" \
#   '! grep -qiE "status.*open" {{ ISSUE_TRACKER_FILE }}'

# 6. LESSONS_LEARNED.md exists
check "LESSONS_LEARNED.md exists" \
  "test -f LESSONS_LEARNED.md"

echo ""
echo "Result: $PASS passed, $FAIL failed"
echo ""

if [ "$FAIL" -gt 0 ]; then
  echo "Session close BLOCKED. Fix failures before ending session."
  echo "Partial sessions accumulate debt. Close clean or escalate."
  exit 1
else
  echo "Session close OK. Safe to end session."
  exit 0
fi
