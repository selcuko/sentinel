---
# How to use this prompt
# 1. Fill in {{ PLACEHOLDERS }} with your project's values
# 2. Add to your project's prompts/ or docs/ directory
# 3. Feed to Claude Code as the session goal — NOT as injected context
#
# Why not as injected context: your CLAUDE.md is the authoritative
# source the PM uses for routing. Feeding a session prompt as context
# alongside CLAUDE.md creates competing instructions. Instead, the PM
# reads the prompt as a file from disk and follows it as a task list.
---

# Enforcement Session Prompt

Goal: Harden the enforcement infrastructure of {{ PROJECT_NAME }} so that
known failure classes cannot recur silently. Close the gap between
"documented lesson" and "enforced lesson."

---

## Step 0: Prerequisites

1. Read `{{ LESSONS_LEARNED_FILE }}` in full. This is the primary input
   for this session. Every entry represents a failure class that should
   ideally be enforced.
2. Read `{{ INDEX_FILE }}` to understand the file structure.
3. Identify the current enforcement inventory:
   - Pre-commit hooks: `ls {{ HOOKS_DIR }}` or `.git/hooks/pre-commit`
   - Deploy gates: `{{ DEPLOY_GATES_FILE }}` or equivalent
   - Simulation tests: `ls {{ SIMULATION_TEST_DIR }}`
   - Agent definition rules: `ls {{ AGENT_DEFINITIONS_DIR }}`
4. Run `git log --oneline -20` to understand recent enforcement changes.

---

## Step 1: Audit current enforcement coverage

Build a coverage matrix. For each entry in `{{ LESSONS_LEARNED_FILE }}`:

```
| Lesson ID | Description                    | Hook? | Test? | Gate? | Rule? | Gap? |
|-----------|--------------------------------|-------|-------|-------|-------|------|
| FL-01     | Silent exception swallowing    | Y     | N     | N     | Y     |      |
| FL-02     | Pricing side inversion         | N     | Y     | N     | Y     | HOOK |
| FL-03     | Compile-only verification      | N     | N     | N     | Y     | HOOK |
| ...       | ...                            | ...   | ...   | ...   | ...   | ...  |
```

Columns:
- **Hook?** — Is there a pre-commit hook that blocks this pattern?
- **Test?** — Is there a simulation test that catches this failure?
- **Gate?** — Is there a deploy gate that checks for this?
- **Rule?** — Is there an agent definition rule that addresses this?
- **Gap?** — What enforcement mechanism is missing? Leave blank if
  fully covered. Write the mechanism type (HOOK, TEST, GATE, RULE) if
  there is a gap.

The gap column is the work list for this session.

---

## Step 2: Classify enforcement feasibility

For each gap identified in Step 1, determine which enforcement mechanism
is appropriate. Not all lessons can be enforced the same way.

### Hook-enforceable (highest value)

The failure pattern can be detected by a regex or AST match on the staged
diff at commit time. Examples:

- `return []` or `return {}` in exception handlers in API files (FL-01)
- `float(` applied to monetary variable names (FL-XX)
- Raw string comparisons where an enum should be used (FL-06)
- Commit touching more than N files without justification (FL-05)

Hook checks run involuntarily on every commit. They are the strongest
enforcement mechanism. Prioritize these.

### Test-enforceable

The failure is semantic — it cannot be caught by pattern matching but
CAN be caught by a simulation test that asserts on domain outcomes.
Examples:

- Pricing side inversions (FL-02) — test that closing a LONG at a loss
  produces negative PnL
- PnL sign errors — test that profitable trades produce positive PnL
- Fee propagation — test that fees reduce realized PnL

Simulation tests run in CI or before merge. They are slower than hooks
but catch semantic bugs that hooks cannot.

### Gate-enforceable

The failure is a process gap — it cannot be detected in code but CAN be
checked as a precondition before deployment. Examples:

- "Has the simulation suite passed?" (check CI status)
- "Are there any open CRITICAL findings?" (grep issue tracker)
- "Has `{{ LESSONS_LEARNED_FILE }}` been updated this session?" (check git diff)

Deploy gates run before production deployment. They catch process failures.

### Rule-enforceable

The failure can be prevented by adding a rule to an agent definition.
The agent reads the rule at dispatch time and (ideally) follows it.
Examples:

- "Any change to {{ CRITICAL_PATH }} requires trading-safety-reviewer"
- "Verifier must produce RUNTIME: PASS, not just compile check"
- "PM must run `ls <target>` before dispatching"

Rules are the weakest enforcement because they depend on voluntary
compliance. They are better than nothing but should not be the only
enforcement for high-severity failures.

### Not enforceable

Some failures genuinely cannot be automated. Document why and what
the mitigation is (usually: periodic audit cycle + human review).

---

## Step 3: Implement enforcement for priority items

Work through the gap list from Step 1, starting with the highest-severity
lessons that have the weakest current enforcement.

### 3a. Write hook checks

For each hook-enforceable gap:

1. Write the check as a shell function or script in `{{ HOOKS_DIR }}`
2. The check must:
   - Operate on the staged diff only (`git diff --cached`)
   - Print a clear error message citing the lesson ID (e.g., "FL-01:
     returning empty on exception is blocked")
   - Exit nonzero to block the commit
   - Have zero false positives on the current codebase (test it against
     `git diff --cached` of a clean working tree)
3. Integrate the check into the pre-commit hook
4. Test the hook by staging a file that violates the rule and verifying
   the hook rejects it. Then unstage and restore.

### 3b. Write simulation tests

For each test-enforceable gap:

1. Write a simulation test in `{{ SIMULATION_TEST_DIR }}`
2. The test must:
   - Use the simulation harness (fake event source at system boundary)
   - Assert on domain outcomes, not internal implementation
   - Include a descriptive error message explaining the invariant
   - Pass on the current codebase
3. Verify the test catches the failure by temporarily introducing the
   bug and confirming the test fails. Then restore.

### 3c. Write deploy gates

For each gate-enforceable gap:

1. Add a gate entry to `{{ DEPLOY_GATES_FILE }}`
2. The gate must:
   - Have a unique ID (G-NNN)
   - Have a one-line description
   - Have a runnable shell check that exits 0 on pass, nonzero on fail
3. Verify the gate passes on the current codebase

### 3d. Update agent definitions

For each rule-enforceable gap:

1. Add the rule to the appropriate agent definition in
   `{{ AGENT_DEFINITIONS_DIR }}`
2. The rule must be specific and actionable. Bad: "be careful with pricing."
   Good: "any change to spread.py requires the trading-safety-reviewer
   agent to verify pricing side correctness."

### 3e. Update {{ LESSONS_LEARNED_FILE }}

For each lesson that now has new enforcement:

1. Add an "Enforcement:" line to the lesson entry citing the mechanism:
   `Enforcement: Hook (FL-01 check in pre-commit), Simulation (test_esc001.py)`
2. If a lesson still has no enforcement and none is feasible, add:
   `Enforcement: None feasible — mitigated by periodic audit cycle`

---

## Step 4: Verify hook parity

Pre-commit hooks have a subtle failure mode: the hook script in the repo
can diverge from the hook installed in `.git/hooks/`. This happens when:

- Someone updates the repo script but forgets to reinstall the hook
- The install script copies rather than symlinks
- Multiple hook files exist and the wrong one is active

Verify parity:

1. Compare the repo hook script with the installed hook:
   `diff {{ HOOKS_DIR }}/pre-commit .git/hooks/pre-commit`
2. If they differ, determine which is correct and reconcile
3. If the repo uses a symlink, verify it: `ls -la .git/hooks/pre-commit`
4. Run the hook manually against a clean working tree to verify it
   exits 0 (no false positives on current code)

---

## Step 5: Run full session close check

- [ ] Coverage matrix is complete for all `{{ LESSONS_LEARNED_FILE }}` entries
- [ ] All hook-enforceable gaps have hook checks written and tested
- [ ] All test-enforceable gaps have simulation tests written and passing
- [ ] All gate-enforceable gaps have deploy gate entries
- [ ] All rule-enforceable gaps have agent definition updates
- [ ] `{{ LESSONS_LEARNED_FILE }}` updated with enforcement references
- [ ] Hook parity verified (repo script == installed hook)
- [ ] Pre-commit hook runs clean on current codebase (no false positives)
- [ ] All changes committed with one commit per enforcement item
- [ ] Changes pushed to origin

---

## Priority guidance

If time is limited, focus in this order:

1. **CRITICAL lessons with no enforcement at all** — these are the most
   dangerous gaps. A known critical failure with no prevention mechanism.
2. **High-severity lessons with only rule enforcement** — rules are the
   weakest mechanism. Adding a hook or test dramatically increases
   protection.
3. **Hook parity verification** — if the installed hook differs from the
   repo hook, enforcement may be silently broken.
4. **Medium-severity lessons** — lower priority but still worth covering
   if time permits.

Do not spend time on LOW-severity lessons before all CRITICAL and HIGH
lessons are fully enforced.
