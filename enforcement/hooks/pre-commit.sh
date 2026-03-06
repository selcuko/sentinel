#!/bin/bash
# Sentinel pre-commit hook
# Reads sentinel.yaml for project-specific configuration
# Install: cp enforcement/hooks/pre-commit.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit

set -e

REPO_ROOT="$(git rev-parse --show-toplevel)"
SENTINEL_CONFIG="$REPO_ROOT/sentinel.yaml"

if [ ! -f "$SENTINEL_CONFIG" ]; then
  echo "[sentinel] No sentinel.yaml found — skipping enforcement checks"
  echo "[sentinel] Copy config/sentinel.example.yaml to sentinel.yaml to enable"
  exit 0
fi

CHECKS_DIR="$(dirname "$0")/../../enforcement/hooks/checks"
# Fallback: if installed in .git/hooks/, look for checks relative to repo root
if [ ! -d "$CHECKS_DIR" ]; then
  CHECKS_DIR="$REPO_ROOT/enforcement/hooks/checks"
fi

ERRORS=0

echo "[sentinel] Running enforcement checks..."

# Parse enabled checks from sentinel.yaml using Python
if command -v python3 &>/dev/null; then
  ENABLED=$(python3 -c "
import yaml, sys
try:
    with open('$SENTINEL_CONFIG') as f:
        cfg = yaml.safe_load(f)
    hooks = cfg.get('enforcement', {}).get('hooks', {})
    for name, conf in hooks.items():
        if conf.get('enabled', False):
            print(name)
except Exception as e:
    print(f'sentinel_config_error: {e}', file=sys.stderr)
" 2>/dev/null)

  if [ -z "$ENABLED" ]; then
    echo "[sentinel] No enabled checks found in sentinel.yaml"
    exit 0
  fi

  for check in $ENABLED; do
    if [ -f "$CHECKS_DIR/${check}.sh" ]; then
      echo "[sentinel] Running check: $check"
      if ! bash "$CHECKS_DIR/${check}.sh" "$SENTINEL_CONFIG"; then
        ERRORS=$((ERRORS + 1))
      fi
    else
      echo "[sentinel] WARN: Check script not found: $CHECKS_DIR/${check}.sh"
    fi
  done
else
  echo "[sentinel] WARN: python3 not found — cannot parse sentinel.yaml"
  echo "[sentinel] Install python3 and PyYAML, or run checks manually"
  exit 0
fi

if [ "$ERRORS" -gt "0" ]; then
  echo ""
  echo "[sentinel] Pre-commit checks failed with $ERRORS error(s)."
  echo "[sentinel] Fix the above before committing."
  echo "[sentinel] Emergency bypass: git commit --no-verify (document reason in commit message)"
  exit 1
fi

echo "[sentinel] All enforcement checks passed."
exit 0
