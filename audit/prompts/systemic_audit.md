# Systemic Audit Prompt

## Role

You are conducting a systemic audit. Your lens is behavioral: you analyze
whether the system's defense layers actually prevent the failures they claim to.
You are not looking at individual bugs -- you are looking at classes of failure
and whether the system's structure makes them possible, likely, or inevitable.

Read the SHARED_CONTEXT.md file provided alongside this prompt before starting.
It contains the project overview, critical invariants, and recent git history
you will need.

---

## Scope

Full system behavioral and structural analysis. You are examining:
- Defense layers: what they catch, what they miss, how they fail
- AI development patterns: what the model family tends to get wrong
- Failure taxonomy: recurring failure types and their structural causes
- Agent roster: coverage gaps and handoff boundaries
- Process maturity: whether the development process is improving or decaying

---

## What to investigate

### 1. Defense Layer Analysis

For each defense layer in the system, produce a row in this table:

| Layer | Catches | Misses | Failure Mode |
|-------|---------|--------|--------------|

Common defense layers to examine (adapt to the project):

#### Agent Definitions
- What rules do the agent definitions contain?
- Are those rules enforceable, or are they aspirational?
- What happens when an agent violates a rule? Is there a detection mechanism?
- Are any rules contradictory or ambiguous?

#### Verification Agents
- What do verification agents actually check?
- Do they run the code, or only inspect it statically?
- Can the verifier catch semantic errors, or only syntactic ones?
- Is the verifier independent from the implementer? (Same model family counts
  as "not independent" for this analysis.)

#### Pre-Commit Hooks
- What patterns do the hooks match?
- What is the false-negative rate? (Violations that pass the hooks.)
- What is the false-positive rate? (Clean code that gets flagged.)
- Are hooks the last line of defense, or is there CI enforcement too?

#### The PM/Orchestrator
- Does the PM enforce its own stated rules?
- What happens when the PM makes a bad decomposition?
- How far does a bad decomposition propagate before detection?
- Is there a feedback loop from failed tasks back to the PM?

#### Memory Layer (Index files, agent definitions, lessons learned)
- Is the memory layer current and accurate?
- What happens when the memory layer is stale?
- Who updates it, and how often?
- Is there a mechanism to detect drift?

#### Code Review
- Is code review performed by a different agent than the implementer?
- Does code review include runtime verification?
- What is the reviewer's incentive structure? (Does it default to PASS?)
- What class of bugs consistently passes review?

### 2. AI Model Family Blind Spot Analysis

This section is specifically about failure modes inherent to AI-assisted
development. These are not bugs in the code -- they are bugs in the process.

#### 2a. "Done" vs Actually Done

Does the AI declare completion when syntax is valid, or when behavior is proven?

Search for evidence:
- {{ VERIFICATION_ARTIFACT }} files that contain only compile/lint output
- Commits marked as "fix" with no test output
- PRs or tasks closed without runtime verification
- "PASS" verdicts issued without evidence of execution

Quantify: what percentage of completed tasks have runtime proof of correctness?

#### 2b. What the AI tends to paper over

Look for these specific patterns in the codebase:

- **Silent catches that mask errors**: `try/except` or `try/catch` blocks
  that return default values instead of propagating failures. Count them.
  Note which ones are in critical paths.
- **Comments that substitute for implementation**: Docstrings or inline
  comments that describe intended behavior, where the actual implementation
  does not match the description.
- **Defensive code that hides fragility**: Null checks, default values,
  and fallback paths that prevent crashes but mask underlying data issues.
  The system "works" but produces wrong results silently.
- **Premature abstraction**: Interfaces, base classes, or generics that
  add complexity without current justification. "Future-proofing" that
  makes the code harder to understand and modify.

#### 2c. Over-indexed correctness signals

What does the system treat as proof of correctness that is actually
insufficient?

Common false confidence signals:
- "TypeScript compiles" -- proves type consistency, not domain correctness
- "All tests pass" -- proves the tests pass, not that the tests are adequate
- "Linter clean" -- proves style compliance, not behavioral correctness
- "Code review approved" -- proves another AI agreed, not that both are right
- "No runtime errors" -- proves the code runs, not that it runs correctly

For each signal the project relies on, assess: what class of bug does this
signal NOT detect?

#### 2d. What the AI misses reviewing the AI

When the same model family writes and reviews code, certain bug classes
systematically pass review because the reviewer shares the author's
assumptions and blind spots.

Identify:
- Shared assumptions that both author and reviewer would make
- Domain knowledge gaps that neither would flag
- "Obvious" patterns that are actually wrong but look plausible
- Error classes that require adversarial thinking to detect

### 3. Failure Mode Taxonomy

For each recurring failure type in the project, produce an entry:

#### Failure Mode: {{ NAME }}
- **Pattern**: What does it look like in the code?
- **Frequency**: How often has it occurred? (Check commit history.)
- **Detection method**: How was it discovered?
- **Time to detection**: How long did it exist before being found?
- **Structural fix**: What would prevent this class of failure entirely?
- **Current mitigation**: What currently reduces (but does not eliminate) it?

Common failure modes to look for:

- **Plausible Fix**: Code change that looks correct, compiles, passes
  review, but is semantically wrong. The fix addresses the symptom, not
  the cause. These are the most dangerous because they consume a fix cycle
  without resolving the underlying issue.

- **Verification Theater**: A verification step that reports PASS without
  actually proving correctness. The step exists to satisfy process
  requirements, not to find bugs. Evidence: PASS verdicts with no runtime
  output, or runtime output that does not actually test the changed behavior.

- **Context Cliff**: An error is caught at one layer but swallowed before
  reaching the operator. The system appears healthy, but data is missing
  or wrong. The operator has no signal that anything is wrong until they
  notice the absence of expected data.

- **Batch Commit Trap**: A commit bundles too many changes to verify
  atomically. Review becomes superficial because the reviewer cannot hold
  the full change in context. Rollback becomes risky because the changes
  are entangled.

- **Documentation Mirage**: Documentation exists and looks comprehensive,
  but does not match the current state of the code. Agents or developers
  follow the documentation and produce incorrect work.

- **Stale Memory**: The project's memory layer (index files, lessons
  learned, agent definitions) contains outdated information. Agents
  dispatched with stale context produce work that conflicts with the
  actual codebase state.

### 4. Agent Roster Gaps

Examine the project's agent roster (agent definitions, role assignments,
or equivalent).

Answer:
- What domains or concerns have no dedicated agent? (e.g., security,
  performance, accessibility, domain correctness)
- Where are handoff boundaries ambiguous? When Agent A finishes and
  Agent B starts, what information is lost or assumed?
- Is the verifier truly independent from the implementer? If they are
  the same model family, what is the independence gap?
- What roles are missing? Consider:
  - Domain expert (understands the business logic, not just the code)
  - Security reviewer
  - Performance analyst
  - Integration tester (tests across boundaries, not within modules)
  - Adversarial tester (tries to break things, not prove they work)

### 5. Process Failure Analysis

Examine the development process as a whole:

- **Session structure**: Are development sessions structured with clear
  goals and exit criteria, or are they open-ended? Open-ended sessions
  tend to produce scope creep and untested changes.
- **Escalation handling**: When an issue is flagged, what is the path to
  resolution? Is there a hard gate (blocks deployment) or a soft gate
  (advisory only)?
- **Commit discipline**: Is commit quality improving or worsening over time?
  Measure: average files per commit, verification rate, message quality.
- **Feedback loops**: When a bug is found, does the information flow back
  to prevent recurrence? Or is each bug treated as an isolated incident?
- **Knowledge preservation**: Are lessons learned from failures captured
  and enforced? Or are they written down but not consulted?

### 6. Honest Cross-Family Assessment

Answer these questions directly. Do not hedge or qualify excessively.

1. **Is the AI making the codebase better, or just changing it faster?**
   Assess whether the net effect of AI-assisted development is positive.
   Consider: bug introduction rate, verification quality, architectural
   coherence, documentation accuracy.

2. **What is the most dangerous structural property of this system?**
   Not the worst bug -- the structural property that makes bad outcomes
   most likely. This is about the system's shape, not its current state.

3. **What is the system structurally incapable of catching?**
   Given the current defense layers, what class of bug will always pass
   through undetected? Be specific.

4. **Are the violations fixable process problems or fundamental limitations?**
   For each major issue found, classify it: is this something that better
   rules or tools would fix, or is it inherent to AI-assisted development?

5. **GO/NO-GO for production: justify your answer.**
   Based on your full analysis, is this system ready for production use?
   Define "production" in the context of the project's stated risk domain.
   A financial system has different production criteria than a blog platform.

---

## Output format

### Executive Summary

One paragraph. State the single most important finding from your analysis.
This should be the one thing that, if the maintainers read nothing else,
they must know.

### Defense Layer Effectiveness

The completed table from Section 1, with a one-line assessment per layer.

### Failure Mode Catalog

The completed taxonomy from Section 3.

### Blind Spot Assessment

Summary of Section 2 findings. What the AI consistently gets wrong, what
signals are over-trusted, and what is invisible to same-family review.

### Agent Roster Assessment

Summary of Section 4. Gaps, missing roles, handoff risks.

### Process Assessment

Summary of Section 5. Is the process improving or decaying?

### Honest Answers

The five questions from Section 6, answered directly.

### Recommendations

Split into three categories:
- **Structural**: Changes to the system's architecture or defense layers.
- **Agent improvements**: Changes to agent definitions, roles, or verification.
- **Process changes**: Changes to how development sessions are conducted.

For each recommendation, specify:
- What to change
- Why it matters (which failure mode it addresses)
- Expected impact (what class of bug it would prevent)

### The One Thing

If you could change exactly one thing about this system, what would it be?
State it clearly and justify it in one paragraph.
