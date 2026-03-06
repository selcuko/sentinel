#!/bin/bash
# Check: raw_string_enum
# Blocks raw string comparisons that should use enum constants.
#
# Why this matters: If an enum value is renamed, raw string comparisons
# silently break. Every other handler uses the enum; one bypassing it
# means a rename breaks only that one handler — silently.
#
# Configuration (from sentinel.yaml):
#   enforcement.hooks.raw_string_enum.monitored_files: files to check
#   enforcement.hooks.raw_string_enum.enum_class: the enum class name
#   enforcement.hooks.raw_string_enum.pattern: regex to detect raw strings
#
# Usage: bash raw_string_enum.sh /path/to/sentinel.yaml

SENTINEL_CONFIG="${1:-sentinel.yaml}"

CONFIG=$(python3 -c "
import yaml, json
with open('$SENTINEL_CONFIG') as f:
    cfg = yaml.safe_load(f)
check = cfg.get('enforcement', {}).get('hooks', {}).get('raw_string_enum', {})
print(json.dumps(check))
" 2>/dev/null)

MONITORED_FILES=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
for f in cfg.get('monitored_files', []):
    print(f)
" 2>/dev/null)

ENUM_CLASS=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
print(cfg.get('enum_class', 'EventType'))
" 2>/dev/null)

PATTERN=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
print(cfg.get('pattern', '==\s*\"[A-Z][a-zA-Z]+\"'))
" 2>/dev/null)

LESSON_REF=$(echo "$CONFIG" | python3 -c "
import json, sys
cfg = json.load(sys.stdin)
print(cfg.get('lesson_ref', 'FL-XX'))
" 2>/dev/null)

FOUND=""
for filepath in $MONITORED_FILES; do
  MATCH=$(git diff --cached -- "$filepath" 2>/dev/null | \
    grep -E "^\+.*$PATTERN" | \
    grep -v "$ENUM_CLASS\." || true)
  if [ -n "$MATCH" ]; then
    FOUND="$FOUND$MATCH"
  fi
done

if [ -n "$FOUND" ]; then
  echo ""
  echo "ERROR [sentinel/$LESSON_REF]: Raw string comparison detected"
  echo ""
  echo "  Using a string literal instead of $ENUM_CLASS.MEMBER"
  echo "  bypasses the type system. If the enum is renamed, this breaks silently."
  echo ""
  echo "  Replace with: $ENUM_CLASS.MEMBER_NAME"
  echo ""
  echo "  See: LESSONS_LEARNED.md $LESSON_REF"
  echo ""
  exit 1
fi

exit 0
