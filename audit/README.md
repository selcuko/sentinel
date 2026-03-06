# Audit Framework

A multi-model, multi-phase audit process for AI-assisted codebases. Designed
to exploit the fact that different AI model families have different blind spots.
By running independent audits and cross-referencing the results, you get signal
that no single model can produce alone.

---

## Why Multi-Model Audits

When the same model family writes and reviews code, certain bug classes pass
through systematically. The reviewer shares the author's assumptions, blind
spots, and definition of "looks correct." This is not a flaw in any specific
model -- it is a structural property of same-family review.

The fix is adversarial diversity. Different model families have different
training data, different reasoning patterns, and different failure modes.
A bug that looks plausible to Family A may look obviously wrong to Family B.

The audit framework formalizes this insight into a repeatable process.

---

## Directory Structure

```
audit/
  SHARED_CONTEXT.md     -- Template: fill in before every audit run
  README.md             -- This file: process documentation
  prompts/
    forensic_audit.md   -- Phase 1: git forensics, violations, hook gaps
    systemic_audit.md   -- Phase 1: defense layers, failure modes, process
    architectural_audit.md -- Phase 1: self-critique, layering, domain safety
    followup_audit.md   -- Phase 2: cross-audit response template
    crossref_synthesis.md -- Phase 3: synthesis across all outputs
```

---

## The Three Phases

### Phase 1 -- Independent Audits

**Critical rule: DO NOT share Phase 1 outputs between auditors.**

Each model family runs one audit prompt independently, with access only to
the codebase and SHARED_CONTEXT.md. They must not see each other's outputs.
This isolation is what makes cross-referencing valuable -- if the auditors
see each other's work, they anchor to it instead of producing independent
analysis.

Run three audits, one per model family:

| Audit | Prompt | Lens | What It Finds |
|-------|--------|------|---------------|
| Forensic | `forensic_audit.md` | Adversarial process analysis | Violations, commit forensics, hook gaps, documentation drift, verification quality |
| Systemic | `systemic_audit.md` | Behavioral defense analysis | Defense layer effectiveness, AI blind spots, failure taxonomy, agent roster gaps, process maturity |
| Architectural | `architectural_audit.md` | Self-critical structural analysis | Same-family blind spots, layering violations, domain safety, agent system architecture |

Each audit produces a standalone document with findings, evidence, and a
verdict (CLEAN / MINOR ISSUES / PAUSE AND FIX / STOP).

**What each model gets:**
- The full codebase (read access)
- SHARED_CONTEXT.md (filled in by the operator)
- Their specific audit prompt
- Nothing else. No other audit outputs. No hints about what to look for.

**Why isolation matters:**

AI models are highly susceptible to anchoring. If Model B sees Model A's
output before running its own audit, Model B will:
1. Confirm most of Model A's findings (even incorrect ones)
2. Use Model A's framing instead of its own
3. Miss findings that Model A missed (because it stops looking once it
   has "enough" findings from the anchor)

The entire value of multi-model auditing comes from independent analysis.
If you break isolation, you get three copies of one audit instead of three
different perspectives.

### Phase 2 -- Informed Response

After all three Phase 1 audits are complete, each model family receives:
- Their own Phase 1 output
- The other two families' Phase 1 outputs
- The `followup_audit.md` prompt

Each family then produces a follow-up response that:
1. Independently verifies each finding from the other families
2. Classifies each as CONFIRMED / DISPUTED / EXTENDED / NARROWED / NOT EVALUATED
3. Adds new findings triggered by the cross-reading
4. Rates each agent role in the project
5. Proposes agent and process changes

**Phase 2 rules:**
- Each family must go back to the codebase to verify -- not just agree
- Disagreements must be explicit and evidence-based
- Confidence levels must be stated for every assessment
- New findings are expected -- the cross-reading should trigger investigation
  of areas not covered in Phase 1

Phase 2 produces three more documents (one per family), for a total of six
audit documents.

### Phase 3 -- Cross-Reference Synthesis

A synthesizer (a fourth model, or the most neutral available model) reads
all six documents and produces a single synthesis using the
`crossref_synthesis.md` prompt.

The synthesis produces:
1. **Finding inventory**: Master table of all unique findings, deduplicated
2. **Convergence table**: Agreement level per finding across families
3. **Priority backlog**: Actionable remediation items, ordered by confidence
4. **Meta-analysis**: Which families found the most, which had false positives,
   confirmation vs. echo assessment

**The second cross-reference rule:**

If you run a second synthesis pass (recommended for high-stakes projects),
the second synthesizer MUST start with a Section 0 that critiques the first
synthesis. Without this, the second pass anchors to the first and adds no
signal. This is convergence bias applied to the synthesis layer itself.

---

## Interpreting Results

### Agreement Levels

| Agreement | Interpretation | Action |
|-----------|---------------|--------|
| 3-family agreement | Near-certainty. All three families found this independently. | Remediate immediately. Do not investigate further -- act. |
| 2-family agreement | High probability. Two families confirmed, one did not address or partially confirmed. | Verify the specific claim, then remediate. |
| 1-family finding | Uncertain. Could be unique insight or false positive. | Investigate the premise before acting. Read the evidence. If the evidence is solid, treat as real. If the evidence is thin, deprioritize. |
| Disagreement | Most valuable signal. Two or more families have contradictory assessments. | Investigate why they disagree. Never resolve by majority vote. The minority may be correct. |

### Why Disagreement Is Valuable

When families disagree, it usually means one of:
- **Different definitions**: They are measuring different things with the same
  words. Resolution: clarify what is actually being assessed.
- **Genuine uncertainty**: The evidence is ambiguous and supports multiple
  interpretations. Resolution: gather more evidence.
- **Expertise gap**: One family lacks the domain knowledge to assess correctly.
  Resolution: defer to the family with stronger domain evidence.
- **Correct minority**: One family is right and the others are wrong. This
  happens more often than you expect. Resolution: follow the evidence, not
  the count.

### Verdict Interpretation

| Verdict | Meaning | Required Action |
|---------|---------|----------------|
| CLEAN | No critical or high findings. Process is working. | Continue normal development. Schedule next audit. |
| MINOR ISSUES | High findings exist but are contained. | Fix before next release. No need to stop feature work. |
| PAUSE AND FIX | Critical findings exist. | Stop feature work. Remediate critical items. Re-audit after fixes. |
| STOP | Systemic process failure detected. | Do not deploy. Structural fixes required before resuming. |

If the three Phase 1 audits produce different verdicts, the synthesis should
explain the disagreement. Generally:
- If any audit says STOP, take it seriously regardless of the others
- If two say PAUSE AND FIX and one says MINOR ISSUES, treat as PAUSE AND FIX
- The synthesis verdict is not a vote -- it is a judgment based on evidence

---

## Model Family Recommendations

Different model families bring different strengths to auditing. These
recommendations are based on observed performance and will evolve over time.

### Current Recommendations (update as experience accumulates)

| Lens | Recommended Family | Why |
|------|--------------------|-----|
| Forensic | Codex / GPT-4 family | Strong at pattern matching, git forensics, quantitative analysis. Good at counting violations and producing metrics. |
| Systemic | Gemini family | Strong at behavioral analysis, failure mode reasoning, process assessment. Good at identifying what defense layers miss. |
| Architectural | Claude / Opus family | Strong at self-critique, layering analysis, domain reasoning. The self-family audit section is most honest when the auditor shares the original author's tendencies. |
| Synthesis | Any family not used in Phase 1 | Independence matters. If all three families are used in Phase 1, use the family with the best analytical/summarization capability for synthesis. |

### Choosing Families

The key criterion is diversity, not capability. Three audits from the same
family (even a strong family) produce less signal than three audits from
different families with varying strengths.

If you only have access to two families:
- Run two Phase 1 audits with different families
- Use one of them for Phase 2 cross-response
- Use the other for synthesis
- Accept that coverage will be narrower

If you only have access to one family:
- Run all three prompts with the same family
- The self-family critique (architectural audit) will still provide value
- Cross-referencing will show less disagreement (shared blind spots)
- Consider having a human domain expert fill one of the three roles

---

## Running an Audit

### Prerequisites

1. Fill in `SHARED_CONTEXT.md` completely. Do not skip sections.
2. Ensure the codebase is in a clean git state (no uncommitted changes).
3. Decide on the audit window (how far back in git history to examine).
4. Choose three model families (or as many as available).

### Step-by-Step

```
1. Fill in SHARED_CONTEXT.md
   - Project overview, critical invariants, recent git history
   - Domain-specific configuration values
   - Files to read, files to skip

2. Phase 1 -- Run independently, DO NOT share outputs
   a. Give Family A: codebase + SHARED_CONTEXT.md + forensic_audit.md
   b. Give Family B: codebase + SHARED_CONTEXT.md + systemic_audit.md
   c. Give Family C: codebase + SHARED_CONTEXT.md + architectural_audit.md
   d. Collect outputs: forensic_phase1.md, systemic_phase1.md, architectural_phase1.md

3. Phase 2 -- Share outputs, run independently
   a. Give Family A: their Phase 1 output + other two outputs + followup_audit.md
   b. Give Family B: their Phase 1 output + other two outputs + followup_audit.md
   c. Give Family C: their Phase 1 output + other two outputs + followup_audit.md
   d. Collect outputs: forensic_phase2.md, systemic_phase2.md, architectural_phase2.md

4. Phase 3 -- Synthesis
   a. Give synthesizer: all 6 documents + crossref_synthesis.md
   b. Collect output: synthesis_v1.md

5. Optional: Second synthesis pass
   a. Give a different synthesizer: all 6 documents + synthesis_v1.md + crossref_synthesis.md
   b. They MUST include Section 0 critiquing synthesis_v1.md
   c. Collect output: synthesis_v2.md

6. Act on the priority backlog from the synthesis
```

### Timing

Expect each Phase 1 audit to take 30-60 minutes of model time, depending
on codebase size. Phase 2 is typically faster (15-30 minutes) because the
context is established. Synthesis takes 20-40 minutes.

Total wall time for a full audit cycle: 3-5 hours if run sequentially,
1-2 hours if Phase 1 audits run in parallel.

### Frequency

- **High-risk projects** (financial, safety-critical): After every major
  feature or refactor. At least weekly during active development.
- **Medium-risk projects**: After every release candidate. Every 2-4 weeks
  during active development.
- **Low-risk projects**: Monthly, or after major milestones.

---

## Customization

### Adding Domain-Specific Checks

Each prompt contains placeholder sections (marked with `{{ }}`) that should
be filled in for your domain. The most important customizations:

1. **SHARED_CONTEXT.md**: Fill in all placeholders with your project's
   actual values. This is not optional.

2. **Domain Correctness (forensic_audit.md, Section 6)**: Add checks
   specific to your domain. The template includes common checks (sign
   errors, state machines, fee chains), but your domain may have unique
   correctness requirements.

3. **Domain Safety (architectural_audit.md, Part 4)**: Add risk scenarios
   specific to your domain. A trading system has different risks than a
   healthcare system.

4. **Defense Layers (systemic_audit.md, Section 1)**: Add defense layers
   specific to your project. The template lists common layers, but your
   project may have additional ones (e.g., rate limiters, circuit breakers,
   feature flags).

### Adapting for Non-AI Codebases

The audit prompts are designed for AI-assisted codebases, but most sections
apply to any codebase. For purely human-written code:

- Skip Section 2 of systemic_audit.md (AI blind spots)
- Skip Part 1 of architectural_audit.md (self-family audit)
- The remaining sections (defense layers, failure modes, architecture,
  domain safety) are universally applicable

---

## Anti-Patterns

### Things That Reduce Audit Value

1. **Sharing Phase 1 outputs early.** This is the most common mistake.
   The entire value of the process depends on independent analysis.

2. **Using the same model for all three Phase 1 audits.** You get three
   copies of one perspective instead of three different perspectives.

3. **Skipping SHARED_CONTEXT.md.** Auditors without context produce
   generic findings instead of project-specific ones.

4. **Treating the synthesis as final.** The synthesis is an input to
   remediation, not an end in itself. Act on it.

5. **Running audits but not acting on findings.** An audit that produces
   findings but no remediation is worse than no audit -- it creates a
   false sense of diligence.

6. **Resolving disagreements by majority vote.** The minority finding
   may be the most important one. Investigate before dismissing.

7. **Auditing too infrequently.** Findings accumulate between audits.
   A monthly audit of a fast-moving codebase will always find problems.
   That does not mean the process is failing -- it means the interval
   is too long.
