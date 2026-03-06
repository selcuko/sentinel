# Session Prompts

Structured task lists for common development sessions. Each prompt guides
a PM agent (or a human operator) through a multi-step workflow with
explicit ordering, verification steps, and close checks.

---

## The dilution/conflict problem

A PM agent typically has one authoritative source for routing decisions:
the project's codebase index file (commonly `CLAUDE.md`). This file
defines which files own which concerns, where to add new endpoints, which
patterns to follow, and which filenames are banned.

When you inject a session prompt as additional system context alongside
the codebase index, you create two competing authorities. The index says
"add all GET endpoints to history.py." The session prompt might reference
a different file, use a different naming convention, or describe a workflow
that implies a different file structure. The PM now has to reconcile two
sources of truth on every decision. In practice, it does not reconcile —
it picks whichever instruction is closer to the current context window
and follows it. This is unpredictable and leads to misdirected agents.

The conflict is especially dangerous when the session prompt contains
file paths. If the codebase index lists `dashboard/api/history.py` as the
owner of read endpoints, but the session prompt references `api/routes.py`
(a generic example), the PM may dispatch an agent to a nonexistent file.
The agent then creates `api/routes.py`, which violates the codebase's
module registry. This is exactly the failure mode described in FL-04 and
FL-07: phantom files and dispatching to wrong locations.

The problem is not that session prompts are bad. The problem is that
session prompts serve a different purpose than the codebase index. The
index is a routing table. The session prompt is a task list. When both
are injected as system context, the PM treats both as routing tables
and the routing becomes inconsistent.

---

## The correct pattern

The session prompt is a file in the repository that the PM reads from
disk at the start of a session. It is NOT injected as system context.

```
Correct:
  System context: CLAUDE.md (codebase index, routing rules)
  Task: "Read session_prompts/audit_session.md and follow it as your
         task list for this session."

Incorrect:
  System context: CLAUDE.md + audit_session.md (both injected)
  Task: "Run an audit."
```

In the correct pattern:
- CLAUDE.md is the authoritative routing source (injected as context)
- The session prompt is a task file (read from disk during execution)
- When the session prompt says "dispatch an agent to fix file X," the PM
  looks up file X in CLAUDE.md to confirm it exists and is the right
  target
- CLAUDE.md always wins on routing conflicts

In the incorrect pattern:
- Both files compete for authority
- The PM may follow the session prompt's file references without
  validating against CLAUDE.md
- The session prompt effectively overrides the codebase index on any
  point where they disagree

This distinction matters most when the session prompt is generalized
(like the templates in this directory) and contains placeholder paths
that may not match the project's actual structure. If the PM reads
the template from disk and encounters `{{ HOOKS_DIR }}`, it will try
to resolve the placeholder. If the template is injected as context,
the PM may treat the placeholder as a literal path.

---

## The rule-change-first ordering

Some sessions include tasks that modify the rules themselves: updating
agent definitions, adding hook checks, correcting the codebase index.
These tasks change the environment that all subsequent agents operate in.

If you dispatch a code-writing agent and a hook-writing agent in the same
batch, the code-writing agent runs against the OLD hooks. The new hook
(being written in a parallel worktree) does not exist on the default
branch yet. The code-writing agent can commit code that violates the new
hook because the new hook is not installed.

When the hook worktree merges first and the code worktree merges second,
the merge succeeds — but the code contains a violation that the hook was
designed to prevent. The enforcement gap existed during the window between
agent dispatch and hook merge.

The rule is:

> If a session includes tasks that modify agent definitions, hooks,
> the codebase index, or LESSONS_LEARNED.md, those tasks MUST complete
> and merge to the default branch BEFORE any agent is dispatched that
> depends on the new rules.

In practice, this means enforcement tasks go in Batch 0. All other tasks
go in Batch 1 or later. Batch 0 merges to the default branch before
Batch 1 agents are dispatched.

This ordering feels slower because it serializes what could otherwise
be parallel. It is slower. It is also correct. The alternative — parallel
dispatch with stale rules — produces code that passes verification
during the session but fails the next session when the new hooks are
active. This is the worst kind of tech debt: it looks correct now and
breaks later.

---

## How to sequence sessions

The four session types form a cycle. Each session type produces outputs
that feed the next session type.

### 1. Audit session (understand what is wrong)

Run a cross-family audit to discover structural issues, semantic bugs,
enforcement gaps, and process failures. The output is a synthesis document
with findings ranked by convergence level (how many model families
independently identified the same issue).

When to run: Periodically (monthly or after major changes), after
incidents, or when the team suspects structural issues.

Template: `session_prompts/audit_session.md`

### 2. Backlog session (fix what is wrong)

Convert audit findings into prioritized tasks, group them into batches,
and execute them with parallel agents and verification. The output is
a set of commits on the default branch that address the findings.

When to run: After every audit session. Can also be run independently
when there is a backlog of known issues from other sources (bug reports,
feature requests, code review comments).

Template: `session_prompts/backlog_session.md`

### 3. Enforcement session (prevent recurrence)

Audit the enforcement coverage of all known failure classes. For each
lesson that lacks enforcement, determine the appropriate mechanism (hook,
simulation test, deploy gate, agent rule) and implement it. The output
is a hardened enforcement layer that prevents known bugs from recurring.

When to run: After every backlog session (to enforce what was just fixed),
and periodically to close enforcement gaps that accumulate over time.

Template: `session_prompts/enforcement_session.md`

### 4. Simulation session (test domain correctness)

Build simulation test infrastructure that exercises the full system with
fake external inputs and asserts on domain outcomes. The output is a
simulation test suite that catches semantic bugs (pricing errors, PnL
inversions, state machine violations) that unit tests cannot detect.

When to run: After identifying expensive domain-semantic bugs (from audits
or incidents). Also run when adding new domain-critical features to ensure
they have behavioral coverage from the start.

Template: `session_prompts/simulation_session.md`

### The cycle

```
Audit session
    |
    v
Backlog session (fix findings)
    |
    v
Enforcement session (prevent recurrence)
    |
    v
Simulation session (test domain correctness)
    |
    v
[wait for next cycle trigger]
    |
    v
Audit session (discover new issues)
```

The cycle is not strictly sequential. You can run an enforcement session
without a preceding audit if you know your enforcement has gaps. You can
run a simulation session without a preceding backlog if you have a
specific bug you want to regression-test. The cycle is a recommended
default, not a rigid requirement.

However, the sequencing within a session IS rigid. Within an audit session,
Phase 1 must complete before Phase 2. Within a backlog session, Batch 0
must merge before Batch 1 dispatches. These ordering constraints exist
because violating them produces incorrect results, not just suboptimal
results.

### Recommended cadence

- **Monthly**: Full cycle (audit + backlog + enforcement + simulation)
- **After incidents**: Targeted simulation session for the incident's bug class,
  followed by enforcement session to add prevention
- **After major features**: Audit session focused on the new feature area,
  followed by whatever the audit reveals
- **Continuously**: Backlog sessions can run any time there is queued work

The overhead of the full cycle decreases with practice. The first cycle
is the most expensive because it discovers the most issues. Subsequent
cycles find fewer issues because the enforcement layer is catching more
problems before they accumulate.
