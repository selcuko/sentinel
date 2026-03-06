#!/bin/bash
# Check: monetary_precision
# Blocks float() wrapping variables with monetary name patterns.
#
# Why this matters: float() introduces IEEE 754 precision loss that
# accumulates across calculations. In financial applications, this
# can cause PnL miscalculation, fee rounding errors, and balance drift.
#
# Configuration (from sentinel.yaml):
#   enforcement.hooks.monetary_precision.monitored_paths
#   enforcement.hooks.monetary_precision.monetary_variable_pattern
#   enforcement.hooks.monetary_precision.safe_type
#   enforcement.hooks.monetary_precision.unsafe_call
#
# Usage: bash monetary_precision.sh /path/to/sentinel.yaml

SENTINEL_CONFIG="${1:-sentinel.yaml}"

CONFIG=$(python3 -c "
import yaml, json
with open('$SENTINEL_CONFIG') as f:
    cfg = yaml.safe_load(f)
check = cfg.get('enforcement', {}).get('hooks', {}).get('monetary_precision', {})
print(json.dumps(check))
" 2>/dev/null)

MONITORED_PATHS=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
for p in cfg.get('monitored_paths', []):
    print(p)
" 2>/dev/null)

MONETARY_PATTERN=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
print(cfg.get('monetary_variable_pattern', 'price|amount|fee|balance|cost|value'))
" 2>/dev/null)

UNSAFE_CALL=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
print(cfg.get('unsafe_call', 'float'))
" 2>/dev/null)

SAFE_TYPE=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
print(cfg.get('safe_type', 'Decimal'))
" 2>/dev/null)

LESSON_REF=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
print(cfg.get('lesson_ref', 'FL-XX'))
" 2>/dev/null)

FOUND=""
for path_pattern in $MONITORED_PATHS; do
  MATCH=$(git diff --cached -- "$path_pattern" 2>/dev/null | \
    grep -E "^\+.*${UNSAFE_CALL}\(" | \
    grep -iE "${UNSAFE_CALL}\(($MONETARY_PATTERN)" || true)
  if [ -n "$MATCH" ]; then
    FOUND="$FOUND$MATCH"
  fi
done

if [ -n "$FOUND" ]; then
  echo ""
  echo "ERROR [sentinel/$LESSON_REF]: $UNSAFE_CALL() on monetary variable detected"
  echo ""
  echo "  Monetary values must use $SAFE_TYPE throughout."
  echo "  $UNSAFE_CALL() introduces precision loss that accumulates."
  echo ""
  echo "  Replace with: $SAFE_TYPE(value)"
  echo ""
  echo "  See: LESSONS_LEARNED.md $LESSON_REF"
  echo ""
  exit 1
fi

exit 0
