# DEPLOY GATES

A production deployment MUST NOT proceed if ANY gate below fails.
Run the check script at the bottom. All lines must show PASS.

---

## G-01 -- No open escalations
{{ ISSUE_TRACKER_FILE }} must have no items with status OPEN.
Rationale: An open escalation means a known risk has not been resolved
or explicitly deferred with human sign-off.

## G-02 -- {{ FILL IN: second gate }}
{{ Description }}
Rationale: {{ Why this matters }}

## G-03 -- {{ FILL IN: third gate }}
{{ Description }}
Rationale: {{ Why this matters }}

## G-04 -- {{ FILL IN: fourth gate }}
{{ Description }}
Rationale: {{ Why this matters }}

---

## Pre-deployment gate check script

Run before every production deployment. All lines must show PASS.

```bash
#!/bin/bash
# Deploy gate check — run before production deployment
# Usage: bash scripts/deploy_gate_check.sh

PASS=0
FAIL=0
ISSUE_FILE="{{ ISSUE_TRACKER_FILE }}"  # e.g., ESCALATIONS.md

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

echo "=== DEPLOY GATE CHECK $(date '+%Y-%m-%d %H:%M') ==="
echo ""

# G-01: No open escalations
check "G-01: No open escalations" \
  "! grep -qiE 'status.*open' $ISSUE_FILE"

# G-02 through G-04: Add your gates here
# check "G-02: {{ label }}" "{{ command }}"

echo ""
echo "Result: $PASS passed, $FAIL failed"

if [ "$FAIL" -gt 0 ]; then
  echo "DEPLOY BLOCKED. Fix failures before proceeding."
  exit 1
else
  echo "All gates passed. Safe to deploy."
  exit 0
fi
```
