# Cross-Reference Synthesis Prompt

## Context

You have been given {{ N_AUDITS }} audit documents from {{ N_FAMILIES }}
different model families, comprising initial audits (Phase 1) and follow-up
responses (Phase 2).

Your job is to synthesize these into a single actionable document. You are
not another auditor -- you are a synthesizer. Your output is the input for
the project's enforcement and remediation sessions.

---

## The Second Cross-Reference Rule

If this is your second synthesis pass, you MUST include a **Section 0** that
critiques the first synthesis before running your own analysis.

Why: Without this, the second cross-ref will anchor to the first synthesis
and produce no new signal. This is convergence bias applied to the synthesis
layer itself. The second pass exists to catch what the first pass missed or
misweighted. It can only do that if it starts by challenging the first pass.

Section 0 must include:
- What the first synthesis got right
- What the first synthesis overweighted (findings that seemed critical but
  are actually contained)
- What the first synthesis underweighted (findings that seemed minor but
  have systemic implications)
- What the first synthesis missed entirely
- Whether the first synthesis's priority ordering is correct

If this is your first synthesis pass, skip Section 0.

---

## Your task

### 1. Finding Inventory

Create a master table of ALL unique findings across all audits. Deduplicate
findings that describe the same underlying issue from different angles.

| ID | Finding (condensed) | Source Audit(s) | Severity Claimed | Category |
|----|---------------------|-----------------|------------------|----------|
| F-001 | {{ description }} | Forensic Phase 1 | CRITICAL | {{ domain/process/architecture }} |
| F-002 | {{ description }} | Systemic Phase 1, Architectural Phase 1 | HIGH | {{ category }} |

Rules for deduplication:
- If two audits describe the same root cause with different symptoms, merge
  them into one finding and list both source audits.
- If two audits describe similar symptoms with different root causes, keep
  them as separate findings.
- If unsure whether two findings are the same, keep them separate and note
  the potential overlap.

The inventory must be exhaustive. Every finding from every audit must appear
in this table, either as its own row or merged into another row.

### 2. Convergence Analysis

For each finding in the inventory, determine the level of agreement across
model families:

- **3-family agreement**: All three model families identified this finding
  independently. This is near-certainty. Treat it as established fact.
  Prioritize remediation.

- **2-family agreement**: Two of three families identified this finding.
  High probability of being real. Verify the specific claim before acting,
  but allocate remediation resources.

- **1-family only**: Only one family identified this finding. Could be:
  - A genuine unique insight (the family spotted something others missed)
  - A false positive (the family over-interpreted the evidence)
  - A framing artifact (the finding is real but only visible through one lens)
  Investigate before acting. Do not dismiss, but do not prioritize over
  multi-family findings without cause.

- **Disagreement**: Two or more families produced contradictory assessments
  of the same aspect. This is the most valuable signal in the entire process.
  Disagreements usually indicate one of:
  - Different definitions (the families are measuring different things)
  - Genuine uncertainty (the evidence is ambiguous)
  - Expertise gap (one family lacks domain knowledge)
  - Correct minority finding (one family is right, the others are wrong)
  Always investigate disagreements. Never resolve them by majority vote.

### 3. Convergence Table

Produce a table showing each finding's status across all audit families.
Adapt the column headers to match the actual families and lenses used.

| Finding ID | Finding | Family A / Forensic | Family B / Systemic | Family C / Architectural | Agreement Level |
|------------|---------|---------------------|---------------------|--------------------------|-----------------|
| F-001 | {{ desc }} | CONFIRMED | CONFIRMED | CONFIRMED | 3-family |
| F-002 | {{ desc }} | CONFIRMED | NOT MENTIONED | EXTENDED | 2-family |
| F-003 | {{ desc }} | NOT MENTIONED | CONFIRMED | DISPUTED | Disagreement |

Status options per cell:
- **CONFIRMED**: The audit explicitly identified this finding.
- **EXTENDED**: The audit identified a broader version of this finding.
- **DISPUTED**: The audit explicitly disagreed with this finding.
- **NOT MENTIONED**: The audit did not address this finding.
- **PARTIAL**: The audit found related evidence but did not reach the same
  conclusion.

### 4. Priority Backlog

Extract actionable items from the finding inventory, ordered by:

1. Three-family convergence items (highest confidence, remediate first)
2. Two-family convergence items (high confidence, remediate second)
3. High-severity single-family items (investigate, then remediate if confirmed)
4. Disagreement items (investigate to resolve, then remediate if warranted)
5. Medium/low-severity items (batch for next maintenance cycle)

For each item in the backlog:

| Priority | Finding ID | Action | Files to Modify | Scope | Agent Type | Dependencies |
|----------|-----------|--------|-----------------|-------|------------|--------------|
| P1 | F-001 | {{ specific action }} | {{ file paths }} | {{ 1 file / 2-3 files / systemic }} | {{ agent type }} | {{ prerequisite items or "none" }} |

Rules for actionable items:
- Every action must be specific enough to dispatch to an agent without
  further decomposition. "Fix error handling" is too vague. "Replace
  silent catches in history.py endpoints with HTTPException(503)" is
  actionable.
- Include dependency ordering. If F-003's fix depends on F-001 being
  resolved first, state that.
- Estimate scope honestly. "1 file" means the change is contained.
  "2-3 files" means a small cross-cutting change. "Systemic" means the
  pattern exists across many files and the fix requires a sweep.
- Assign an agent type. Use the project's existing agent roles where
  possible. If no existing role fits, note that a new role is needed.

### 5. Meta-Analysis

Reflect on the audit process itself:

#### Which model family found the most unique insights?

Count findings that were identified by only one family and subsequently
confirmed (or at least not disputed) by others in Phase 2. Which family
produced the most? What does that say about their lens?

Also count findings unique to one family that were disputed. A family with
many unique-and-confirmed findings has a valuable perspective. A family with
many unique-and-disputed findings may be miscalibrated.

#### Which family had the highest false-positive rate?

Count findings from Phase 1 that were disputed or narrowed in Phase 2
cross-verification. Which family had the most? What does that say about
their calibration?

Note: a disputed finding is not necessarily a false positive. The disputing
family may be wrong. But a high dispute rate warrants investigation.

#### Confirmation vs. Echo

For each multi-family finding, determine whether the agreement is
genuine confirmation or echo:

- **Confirmation**: The families reached the same conclusion from
  different evidence or different reasoning paths. This is strong signal.
  Evidence: each family cites different files, different commits, or
  different symptoms that point to the same root cause.

- **Echo**: The families reached the same conclusion by restating the
  same surface-level observation. This is weak signal -- it may indicate
  that the finding is obvious, not that it is important.
  Evidence: each family cites the same files, same lines, same symptoms,
  with no additional depth.

- **Amplification**: One family's finding triggered deeper investigation
  by another family in Phase 2, producing a richer version of the same
  finding. This is valuable -- it means the cross-audit process is working.

How to classify:
- Different evidence paths = confirmation
- Same evidence, different interpretation = partial confirmation
- Same evidence, same interpretation = potential echo
- Different evidence, different interpretation, same conclusion = strong
  confirmation (highest value)

#### Systematic blind spots

Were there areas of the codebase or classes of concern that NO family
examined? These are the true blind spots of the audit process.

Common blind spots to check:
- Security (authentication, authorization, input validation, secrets)
- Performance (latency, throughput, resource consumption)
- Observability (logging, metrics, alerting)
- Recovery (what happens after a failure -- can the system resume?)
- Data integrity (are writes atomic? are reads consistent?)
- Deployment (how does code get from commit to production?)

#### Process improvement recommendations

Based on the meta-analysis:
- Should the audit prompts be modified? What should be added or removed?
- Should different model families be used? Which families provided the
  most value?
- Should the audit scope be expanded or narrowed?
- Should the Phase 1/Phase 2 structure be changed?
- Should the audit frequency change?

---

## Output format

Use the structure above. Be direct. Quantify everything possible.

The output of this document becomes the input for the project's enforcement
and remediation sessions. It must be actionable without requiring the reader
to go back to the original audit documents.

### Section 0 (second pass only)
Critique of first synthesis.

### Finding Inventory
Master table of all findings.

### Convergence Table
Agreement level for each finding across families.

### Priority Backlog
Ordered, actionable remediation items with scope and dependencies.

### Meta-Analysis
Process reflection and improvement recommendations.

### Final Assessment

One paragraph: based on the convergence analysis, what is the overall state
of the system? Use the same verdict scale as the individual audits:
- CLEAN / MINOR ISSUES / PAUSE AND FIX / STOP

State your confidence level in this assessment (HIGH / MEDIUM / LOW) and
the primary basis for your assessment. If the audits disagreed on the
verdict, explain how you resolved the disagreement and why.
