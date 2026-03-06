# Follow-Up Audit Prompt

## Context

You previously conducted a {{ LENS_TYPE }} audit (Phase 1). You produced
findings based solely on your own analysis of the codebase.

You have now been given the outputs of the other two audits, conducted by
different model families with different lenses. Your task is to re-engage
with the codebase in light of their findings -- not to simply agree or
disagree, but to independently verify and extend.

Read your own Phase 1 output first to refresh your context, then read the
other two audits.

---

## Rules

1. **Do NOT simply agree with the other audits.** For each finding from
   another family, go back to the codebase and verify independently.
   "The other audit says X, and that sounds right" is not verification.
   "The other audit says X, and I confirmed at file:line" is verification.

2. **Do NOT anchor to the other audits' framing.** They may have found the
   right symptom but diagnosed the wrong cause. Or they may have found a
   cause but underestimated its severity. Your job is to bring your own
   judgment.

3. **Be explicit about your confidence level.** For each assessment, state:
   - HIGH: You verified the finding against the codebase with specific evidence.
   - MEDIUM: The finding is plausible and consistent with what you observed,
     but you did not verify the specific claim.
   - LOW: You cannot confirm or deny -- outside your scope or expertise.

4. **Add new findings.** The other audits will trigger you to look at parts
   of the codebase you did not examine in Phase 1. Report anything new you
   find.

5. **Disagree when warranted.** If you find evidence that contradicts another
   audit's finding, say so clearly with your counter-evidence. Disagreement
   between families is the most valuable signal in the entire process.

---

## Sections

### 1. Cross-Audit Verification

For each finding from the other two audits, produce a row:

| Finding (summarized) | Source Audit | Your Verdict | Confidence | Evidence |
|----------------------|-------------|--------------|------------|----------|

Verdict options:
- **CONFIRMED**: You independently verified this finding against the codebase.
  Include your own evidence (file:line, commit SHA, or behavioral observation).
- **DISPUTED**: You found evidence that contradicts this finding. State your
  counter-evidence explicitly.
- **EXTENDED**: The finding is correct, but the implication is deeper or broader
  than stated. Explain what the original audit missed.
- **NARROWED**: The finding is correct in a limited sense, but overstated in
  scope or severity. Explain the actual boundary.
- **NOT EVALUATED**: Outside your expertise or scope. You cannot confirm or
  deny. State why.

### 2. Severity Reassessment

For any finding where you believe the original audit over- or under-rated
the severity:

| Finding | Original Severity | Your Severity | Justification |
|---------|-------------------|---------------|---------------|

Explain what evidence changes the assessment. Be specific -- "I think it is
worse" is not a justification.

### 3. Agent Qualification Assessment

Rate each agent role in the project's roster:

| Agent Role | Rating | Justification |
|------------|--------|---------------|

Rating options:
- **QUALIFIED**: Agent definition is clear, scope is appropriate, the agent
  is likely to perform well in practice. Weaknesses exist but are manageable.
- **MARGINAL**: Significant weakness in definition, scope, or verification
  capability. Usable with active oversight, but likely to produce errors
  without it.
- **UNDERQUALIFIED**: Definition is insufficient, scope is too broad or too
  narrow, or the agent's role duplicates another without adding value. Should
  be restructured or removed.

For each rating, include:
- The agent's strongest capability
- The agent's weakest capability
- One concrete scenario where the agent would fail
- One specific improvement that would raise the rating

### 4. New Findings

List any findings not covered in your Phase 1 audit that the cross-reading
revealed. These are findings that you would not have produced on your own,
but that the other audits' findings led you to investigate.

For each new finding:
- **What**: The specific issue.
- **Triggered by**: Which finding from another audit led you to this.
- **Evidence**: File:line, commit SHA, or behavioral observation.
- **Severity**: CRITICAL / HIGH / MEDIUM / LOW.
- **Impact**: What goes wrong if not addressed.

### 5. Disagreements

If you disagree with any finding from another audit, this section is mandatory.
Silence is not an option -- if you have no disagreements, state explicitly that
you reviewed all findings and found no counter-evidence.

For each disagreement:
- The finding you disagree with (quote or summarize precisely)
- The audit it came from
- Their evidence (summarize what they cited)
- Your counter-evidence (what you found that contradicts them)
- Your assessment of why the disagreement exists:
  - Different lens? (forensic vs. systemic vs. architectural)
  - Different assumptions? (stated or implicit)
  - Different expertise? (one family has domain knowledge the other lacks)
  - One of you is wrong? (state which and why you believe so)

Disagreements are the most valuable output of the cross-audit process. Do not
soften them. Do not diplomatically agree. State your position with evidence.

### 6. Proposed Agent Changes

Based on your full analysis (Phase 1 + Phase 2), recommend changes to the
agent roster:

#### Agents to remove or merge
- Which agents have overlapping scope?
- Which agents are not pulling their weight?
- What consolidation would improve the system without losing coverage?

#### New agent roles needed
- What coverage gaps exist that no current agent addresses?
- What would each new agent do that no existing agent covers?
- What is the minimum viable definition for each new agent?
- What is the verification mechanism for each new agent's output?

#### Rule changes for existing agents
- Which agent rules are too weak? (Violations are common.)
- Which agent rules are too strict? (They block legitimate work.)
- Which agent rules are ambiguous? (Different interpretations are possible.)
- What specific rule changes would address the findings from this audit?

For each proposed change, estimate the impact:
- What failure mode does it address?
- What is the expected reduction in that failure mode?
- What new risks does the change introduce?

### 7. Follow-Up Audits Recommended

List specific deep-dive audits that should be conducted next. For each:
- **Focus area**: What specifically should be audited?
- **Why now**: What finding triggered this recommendation?
- **Scope**: How many files or components are involved?
- **Recommended lens**: Which audit type (forensic, systemic, architectural)
  is most appropriate?
- **Expected output**: What should the deep-dive produce?
- **Who should conduct it**: Which model family, or does it require a human?

### 8. Updated Verdict

Revisit your Phase 1 verdict in light of the cross-audit findings.

- **Phase 1 verdict**: {{ your original verdict }}
- **Phase 2 verdict**: {{ your updated verdict }}
- **Change justification**: If your verdict changed, explain what new evidence
  changed your assessment. If your verdict did not change, explain what
  evidence from the other audits confirmed your original assessment.
- **Remaining uncertainty**: What would you need to see to change your verdict
  in either direction? What evidence would move you toward CLEAN, and what
  evidence would move you toward STOP?

---

## Formatting Notes

- Reference specific files and line numbers whenever possible.
- Reference specific commit SHAs when discussing git history findings.
- When confirming another audit's finding, use your own evidence -- do not
  restate theirs.
- When disputing, be precise about what is wrong and why.
- Maintain your audit's lens ({{ LENS_TYPE }}) even when evaluating findings
  from other lenses. Your perspective is valuable precisely because it is
  different.
- Label all confidence levels explicitly. The synthesis pass needs to know
  which of your assessments are verified and which are impressions.
