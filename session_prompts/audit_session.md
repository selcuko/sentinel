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

# Audit Session Prompt

Goal: Run a cross-family audit of {{ PROJECT_NAME }} to discover structural
issues, semantic bugs, enforcement gaps, and process failures that
same-family review has missed.

---

## Step 0: Prerequisites

Before starting any audit work:

1. Read `{{ LESSONS_LEARNED_FILE }}` in full. This contains failure classes
   already known. The audit should find NEW issues, not rediscover old ones.
2. Run `git log --oneline -30` to understand recent activity. Note any
   unusually large commits (5+ files), any commit velocity spikes, and any
   areas with repeated fixes (indicating instability).
3. Verify that the shared context template exists at `audit/SHARED_CONTEXT.md`.
   If not, create it from the template in Step 1.
4. Confirm you have access to three model families for Phase 1. The audit
   is meaningless with fewer than two families. Three is the standard.

---

## Step 1: Prepare SHARED_CONTEXT.md

Fill in the shared context document with project-specific values. This
document is given to ALL Phase 1 auditors identically. It must contain:

- **Project description**: What the system does, in 2-3 sentences.
- **Architecture overview**: Key components, their responsibilities, how
  they communicate (HTTP, ZMQ, WebSocket, DB, etc.).
- **Critical paths**: Files where semantic bugs are most expensive.
  Copy from `{{ INDEX_FILE }}` or `sentinel.yaml`.
- **Known failure classes**: Summary of `{{ LESSONS_LEARNED_FILE }}` entries
  with their IDs (FL-01, FL-02, etc.). Auditors should look for NEW issues,
  not variants of known ones.
- **Recent git history**: Output of `git log --oneline -30` and
  `git shortlog -sn --since="30 days ago"`.
- **Enforcement inventory**: List of current hooks, deploy gates, and
  simulation tests. Auditors should identify gaps in this inventory.
- **Database schema**: Table names and key columns. Run
  `PRAGMA table_info(<table>)` for each table if using SQLite.

Critical rule: The shared context document MUST be identical for all
Phase 1 auditors. Do not customize it per model. Model-specific
instructions go in the audit prompts, not the shared context.

---

## Step 2: Run Phase 1 audits (independent, parallel)

Dispatch three audits to three different model families. Each auditor
receives ONLY the shared context document and its specific audit prompt.

### CRITICAL WORKFLOW RULE

Phase 1 audits MUST be independent. Do NOT share outputs between models
during Phase 1. Do NOT tell Model B what Model A found. Do NOT give
Model C a "hint" based on Model A's findings. The value of cross-family
auditing depends entirely on independent priors. Sharing outputs during
Phase 1 destroys independence and reduces the audit to single-family
review with extra latency.

### Model A: Forensic audit (Codex/GPT family recommended)

Prompt: `audit/prompts/forensic_audit.md`

Focus areas:
- Git history anomalies (commit velocity spikes, large batch commits,
  repeated fixes to the same file)
- Hook coverage gaps (which `{{ LESSONS_LEARNED_FILE }}` entries have no
  corresponding hook check?)
- Verification quality (do RESULT.md files contain runtime evidence or
  only compile checks?)
- Dependency freshness and known CVEs
- Dead code, unreachable branches, phantom file references

### Model B: Systemic audit (Gemini family recommended)

Prompt: `audit/prompts/systemic_audit.md`

Focus areas:
- Defense layer completeness (can every failure class be detected before
  production?)
- System-level invariant coverage (are domain invariants asserted anywhere,
  or only implied?)
- Monitoring blind spots (can the system distinguish "no data" from
  "zero value" from "system broken"?)
- Error propagation paths (where does an error in component A become
  silent in component B?)
- State consistency across boundaries (DB state vs. cache state vs.
  API response)

### Model C: Architectural + self-critique (same family as primary dev tool)

Prompt: `audit/prompts/architectural_audit.md`

Focus areas:
- Patterns that this model family over-generates (boilerplate, abstraction
  layers, "verification theater")
- Structural coupling that makes testing hard
- Naming inconsistencies that cause confusion at integration boundaries
- Over-engineering vs. under-engineering balance
- Whether the codebase index (`{{ INDEX_FILE }}`) accurately reflects
  the actual file structure

---

## Step 3: Run Phase 2 followup audits

After ALL Phase 1 audits are complete, share each auditor's output with
the OTHER two auditors (not with itself). Each model reviews the other
two models' findings and provides:

1. **Confirmation**: "I independently agree with finding X because..."
2. **Contradiction**: "Finding Y is incorrect because..."
3. **Extension**: "Finding Z is partially correct but misses..."
4. **New discovery**: "Reading Model A's finding about X made me notice Y,
   which I missed in Phase 1"

Prompt: `audit/prompts/followup_audit.md`

This phase is where cross-pollination happens. It is deliberate and
structured, unlike the contamination that would occur if outputs were
shared during Phase 1.

---

## Step 4: Run Phase 3 cross-reference synthesis

Feed ALL Phase 1 outputs and ALL Phase 2 followup outputs into a single
synthesis prompt. The synthesis model (any family) produces:

1. **Three-family convergent findings**: Issues identified independently
   by all three models. These are highest confidence.
2. **Two-family convergent findings**: Issues identified by two models.
   High confidence.
3. **Single-family findings**: Issues identified by only one model.
   Medium confidence — warrant investigation but may be false positives.
4. **Contradictions**: Where models disagree. These need human judgment.
5. **Blind spots**: Areas that NO model examined. These are the most
   dangerous because they represent shared gaps across all families.

Prompt: `audit/prompts/crossref_synthesis.md`

---

## Step 5: Extract actionable backlog from synthesis

For each finding in the synthesis output:

1. Assign a severity: CRITICAL / HIGH / MEDIUM / LOW
2. Determine if it is actionable (can be fixed) or informational (awareness only)
3. For actionable findings, draft a one-line task description
4. Identify the target file(s) using `{{ INDEX_FILE }}`
5. Identify which agent type should handle it (code-writer, enforcement,
   simulation, documentation)
6. Estimate scope: files touched, risk level, dependencies

---

## Step 6: File findings in {{ ISSUE_TRACKER_FILE }}

For each actionable finding, create an entry in `{{ ISSUE_TRACKER_FILE }}`
with the following format:

```
## [AUDIT-NNN] <one-line summary>

Severity: CRITICAL | HIGH | MEDIUM | LOW
Convergence: 3-family | 2-family | 1-family (<which families>)
Source: Audit session <date>
Target: <file path(s)>
Agent: <agent type>

### Description
<2-3 sentences explaining the finding and its impact>

### Acceptance criteria
- [ ] <specific, verifiable criterion>
- [ ] <specific, verifiable criterion>

### Status: OPEN
```

Prioritize filing order: three-family convergent findings first, then
two-family, then single-family. Within each tier, CRITICAL before HIGH
before MEDIUM before LOW.

---

## Session close checklist

- [ ] All three Phase 1 audits completed independently (no cross-contamination)
- [ ] All three Phase 2 followups completed
- [ ] Cross-reference synthesis completed
- [ ] Findings filed in `{{ ISSUE_TRACKER_FILE }}`
- [ ] `{{ LESSONS_LEARNED_FILE }}` updated with any new failure classes discovered
- [ ] Shared context document archived with date stamp for future reference
