#!/bin/bash
# Check: silent_failure
# Blocks exception handlers that return empty data instead of propagating errors.
#
# Why this matters: In systems where operators monitor dashboards or APIs,
# returning [] or {} on exception makes the system look healthy when it's broken.
# The operator sees "no data" instead of "system error" and may not investigate.
#
# Configuration (from sentinel.yaml):
#   enforcement.hooks.silent_failure.monitored_paths: paths to check
#   enforcement.hooks.silent_failure.blocked_return_patterns: patterns to block
#
# Usage: bash silent_failure.sh /path/to/sentinel.yaml
# Exit: 0 if clean, 1 if violations found

SENTINEL_CONFIG="${1:-sentinel.yaml}"
REPO_ROOT="$(git rev-parse --show-toplevel)"

# Parse config
CONFIG=$(python3 -c "
import yaml, json
with open('$SENTINEL_CONFIG') as f:
    cfg = yaml.safe_load(f)
check = cfg.get('enforcement', {}).get('hooks', {}).get('silent_failure', {})
print(json.dumps(check))
" 2>/dev/null)

MONITORED_PATHS=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
for p in cfg.get('monitored_paths', []):
    print(p)
" 2>/dev/null)

LESSON_REF=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
print(cfg.get('lesson_ref', 'FL-XX'))
" 2>/dev/null)

SUGGESTION=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
print(cfg.get('suggestion', 'Raise an error instead of returning empty data'))
" 2>/dev/null)

# Check staged diff for the pattern
FOUND=""
for path_pattern in $MONITORED_PATHS; do
  MATCH=$(git diff --cached -- "$path_pattern" 2>/dev/null | \
    grep -A3 '^\+.*except.*Exception' | \
    grep -E '^\+.*return \[\]|^\+.*return \{\}' || true)
  if [ -n "$MATCH" ]; then
    FOUND="$FOUND$MATCH"
  fi
done

if [ -n "$FOUND" ]; then
  echo ""
  echo "ERROR [sentinel/$LESSON_REF]: Silent empty-response pattern detected"
  echo ""
  echo "  You are catching an exception and returning [] or {}."
  echo "  $SUGGESTION"
  echo ""
  echo "  See: LESSONS_LEARNED.md $LESSON_REF"
  echo ""
  exit 1
fi

exit 0
