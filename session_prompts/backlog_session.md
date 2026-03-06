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

# Backlog Session Prompt

Goal: Convert audit findings into a prioritized task backlog, then execute
tasks in parallel batches with verification, merging clean results to
{{ DEFAULT_BRANCH }} between batches.

---

## Step 0: Prerequisites

1. Read `{{ LESSONS_LEARNED_FILE }}` in full. Every agent you dispatch this
   session must also read it. Include the read instruction in every agent
   prompt.
2. Read the latest audit synthesis output. This is your input for triage.
3. Verify git state is clean: `git status` shows no uncommitted changes
   on `{{ DEFAULT_BRANCH }}`.
4. Confirm `{{ INDEX_FILE }}` is up to date. Run `ls` on any file you plan
   to reference before dispatching an agent to it. Do not dispatch to
   phantom files.

---

## Step 1: Triage findings by convergence level

Sort all findings from the audit synthesis into three tiers:

### Tier 1: Three-family convergent (highest priority)
These findings were independently identified by all three model families.
False positive rate is near zero. Execute all of these unless explicitly
deferred by human decision.

### Tier 2: Two-family convergent (high priority)
These findings were identified by two families. False positive rate is low
but nonzero. Execute unless scope is large or risk is high, in which case
flag for human review.

### Tier 3: Single-family findings (medium priority)
These were identified by only one model. Higher false positive rate.
Investigate before committing to execution. Some may be model-specific
biases rather than real issues.

Within each tier, sort by severity: CRITICAL > HIGH > MEDIUM > LOW.

---

## Step 2: Create tasks from findings

For each finding that passes triage, create a task entry with ALL of the
following fields. Missing fields cause agent misdirection.

```
Task ID: BL-NNN
Source: AUDIT-NNN (reference to the audit finding)
Summary: <one line>
Acceptance criteria:
  - <specific, testable criterion>
  - <specific, testable criterion>
Target file(s):
  - <absolute path, verified with ls>
Agent type: code-writer | enforcement | simulation | documentation
Verification method:
  - For code changes: pytest <test_path> OR curl <endpoint> — must produce runtime evidence
  - For hook changes: stage a file that violates the rule, verify hook rejects it
  - For documentation: verify referenced files/paths exist
Estimated files touched: <count>
Risk level: LOW | MEDIUM | HIGH
Dependencies: <list of BL-NNN IDs that must complete first, or "none">
```

### CRITICAL: Rule-change-first ordering

If ANY task modifies agent definitions, hooks, `{{ INDEX_FILE }}`, or
`{{ LESSONS_LEARNED_FILE }}`, that task MUST be in the earliest possible
batch and MUST complete and merge to `{{ DEFAULT_BRANCH }}` before any
task that depends on the new rules.

Why: If you dispatch a code-writing agent while a hook change is still
in a worktree, the code-writing agent runs against stale hooks. The new
hook cannot catch violations in the code-writing agent's output because
the hook does not exist on `{{ DEFAULT_BRANCH }}` yet.

Ordering rule: enforcement tasks and index updates go in Batch 0.
All other tasks go in Batch 1 or later.

---

## Step 3: Group tasks into batches

### Batch constraints

- Maximum {{ MAX_BATCH_SIZE }} tasks per batch (recommended: 3-5)
- Within a batch, NO two tasks may modify the same file. Check target
  file lists for conflicts. If two tasks touch the same file, they must
  be in different batches with the earlier one merging first.
- Between batches, all worktrees must be merged to `{{ DEFAULT_BRANCH }}`
  and verified before the next batch starts. Clean git state is required.
- Dependency order between batches: if BL-003 depends on BL-001, BL-001
  must be in an earlier batch.

### Batch 0: Rule changes (if any)
- Hook updates
- Agent definition changes
- `{{ INDEX_FILE }}` corrections
- `{{ LESSONS_LEARNED_FILE }}` updates

### Batch 1+: Implementation tasks
- Code fixes
- New endpoints
- New simulation tests
- Documentation updates

---

## Step 4: Execute batches

For each batch, follow this exact sequence:

### 4a. Dispatch agents in parallel

For each task in the batch:

1. Create a worktree: `git worktree add /tmp/{{ PROJECT_NAME }}-BL-NNN {{ DEFAULT_BRANCH }}`
2. Write the agent prompt. The prompt MUST include:
   - The worktree path (agents must only write inside their worktree)
   - Instruction to read `{{ LESSONS_LEARNED_FILE }}` first
   - The task ID, summary, acceptance criteria, and target files
   - The verification method
   - Explicit instruction: "Do NOT write to {{ DEFAULT_BRANCH }} directly"
3. Dispatch the agent

All agents in a batch run in parallel. They do not see each other's work.

### 4b. Verify each agent's output

For each completed agent:

1. Dispatch a verifier agent to the same worktree
2. The verifier MUST produce runtime evidence (pytest output, curl output,
   hook test output). Compilation-only verification is not acceptable
   (see {{ LESSONS_LEARNED_FILE }} FL-03 / FL-08).
3. Dispatch a code-reviewer agent in parallel with the verifier
4. Both must pass. If either flags an issue, the work goes back to the
   original agent for rework, then re-verification.

### 4c. Merge clean results

For each verified task:

1. Merge the worktree to `{{ DEFAULT_BRANCH }}`
2. Delete the worktree: `git worktree remove /tmp/{{ PROJECT_NAME }}-BL-NNN`
3. Verify `{{ DEFAULT_BRANCH }}` is clean after merge

If merge conflicts occur between tasks in the same batch, dispatch a
merge-integrator agent to resolve. The merge-integrator understands both
tasks and can reconcile changes. Do not resolve conflicts manually without
understanding both sides.

### 4d. Gate check before next batch

Before starting the next batch:

- `git status` is clean on `{{ DEFAULT_BRANCH }}`
- All worktrees from the current batch are removed
- Any new hooks from the current batch are installed and active
- `{{ INDEX_FILE }}` reflects any structural changes from the current batch

---

## Step 5: Session close check

After all batches are complete:

- [ ] All tasks have been executed, verified, and merged
- [ ] `{{ LESSONS_LEARNED_FILE }}` is up to date with any new lessons
      from this session
- [ ] `{{ INDEX_FILE }}` accurately reflects the current file structure
- [ ] No orphaned worktrees remain: `git worktree list`
- [ ] Git log shows one commit per task (no batch commits)
- [ ] All changes are pushed to origin: `git push origin {{ DEFAULT_BRANCH }}`
- [ ] Session state file cleaned up (if using `memory/session-state.md`)

---

## Failure recovery

### Agent produces incorrect output
Re-dispatch with the verifier's feedback included in the prompt. Do not
attempt to fix the agent's output yourself — dispatch a fresh agent with
more context.

### Merge conflict between batch tasks
This means the batch was incorrectly constructed (two tasks touched the
same file). Resolve the current conflict with a merge-integrator, then
review remaining batches for similar conflicts.

### Verification loop (agent fails verification 3+ times)
Escalate to human. The task may be ambiguous, the acceptance criteria may
be wrong, or the finding may be a false positive. Do not keep dispatching
agents at a task that repeatedly fails verification.

### Hook blocks a commit from a code-writing agent
This is the enforcement system working correctly. The agent must fix the
violation, not bypass the hook. If the hook is wrong, fix the hook first
(in a separate task in an earlier batch).
