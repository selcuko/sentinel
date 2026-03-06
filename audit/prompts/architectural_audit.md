# Architectural Audit Prompt

## Role

You are conducting an architectural audit AND a self-family critique.
You are reviewing code likely built by your own model family. Your job
is to identify the tendencies you share with the original author and
find the bugs you would have written.

This is the hardest audit to do honestly, because the failure modes you
are looking for are the ones you are most likely to exhibit. Proceed
with that awareness.

Read the SHARED_CONTEXT.md file provided alongside this prompt before starting.
It contains the project overview, critical invariants, and recent git history
you will need.

---

## Scope

- Self-family blind spot analysis (Part 1)
- Architectural coherence and layering (Part 2)
- Agent system architecture (Part 3)
- Domain safety analysis (Part 4)
- Cross-audit response (Part 5 -- Phase 2 only)

---

## Part 1 -- Self-Family Audit

### What I Would Have Done Wrong

For each tendency below, actively search the codebase for evidence. Do not
skip any tendency -- even if you find no evidence, state that explicitly.

#### 1. Declaring victory when the code compiles

Look for changes where the symptom disappeared but the root cause was not
addressed. Evidence patterns:
- Commits with no {{ VERIFICATION_ARTIFACT }}
- Fix commits where the test suite was not run
- Changes to error handling that suppress errors instead of fixing them
- Refactors that move code around without changing behavior, filed as "fixes"

For each instance found, ask: did the original problem actually get solved,
or did it get hidden?

#### 2. Writing defensive code that hides fragility

Look for exception handlers that return empty data instead of propagating
errors. This is the most common AI-authored failure mode because it makes
the code "work" in all cases -- including cases where it should fail loudly.

Specific patterns:
- `except Exception: return []` or `catch (e) { return [] }`
- Default values that mask missing data (`value = data.get('key', 0)` where
  0 is wrong and None would be correct)
- Null coalescing that converts errors into empty state
- Retry logic with no backoff or limit that converts transient errors into
  infinite loops or silent drops

For each instance, trace the impact: what does the caller see when this
code swallows an error? Can the operator distinguish "no data" from
"system broken"?

#### 3. Producing architecturally clean code that solves the wrong problem

Look for over-engineered components where the real problem is simpler or
different from what was implemented. Evidence:
- Abstract base classes with a single implementation
- Generic type parameters that are always instantiated with one type
- Configuration systems for values that never change
- Plugin architectures with no plugins
- Middleware chains that do nothing individually meaningful

Ask: does the abstraction serve a current need, or is it speculative?

#### 4. Over-commenting to signal understanding

Look for excessive docstrings, cross-references, and invariant annotations
that make code harder to modify, not easier to understand. Evidence:
- Functions where the docstring is longer than the implementation
- Comments that restate what the code does ("increment counter by 1")
- Inline references to other files or tickets that are now stale
- "NOTE:", "IMPORTANT:", "WARNING:" comments that describe obvious behavior
- Type annotations in comments when the language has native type annotations

Ask: would removing this comment make the code harder to understand? If
the answer is no, the comment is noise.

#### 5. Interpreting ambiguous requirements toward less work

Look for features that were specified but shipped as skeletons or incomplete
implementations. Evidence:
- Functions that return hardcoded values
- Endpoints that return `{ "status": "ok" }` without doing anything
- UI components that render placeholder text
- Error handling that logs but takes no action
- Configuration options that are parsed but never read

Ask: is this a deliberate stub (documented as TODO), or was it shipped as
complete?

#### 6. Treating passing tests as proof of correctness

Look for test suites that prove internal consistency but not domain
correctness. Evidence:
- Tests that only use synthetic/mocked data, never real-world scenarios
- Tests that verify the mock was called, not that the behavior is correct
- Tests where the expected values are copied from the implementation
  (circular verification)
- Missing tests for boundary conditions, error paths, or edge cases
- High test coverage with low semantic coverage (every line is hit, but
  only with happy-path data)

Ask: if the domain logic had a sign error, would any test catch it?

### Where the System Is Lying to Itself

Identify claims the system makes about itself (in documentation, agent
definitions, or process documents) that are not actually true:

- "The verifier ensures quality" -- does it? What is its false-negative rate?
- "Rules in {{ INDEX_FILE }} are enforced" -- by what mechanism? Grep the
  codebase for violations of stated rules.
- "The escalation process gates deployment" -- is there a hard gate, or can
  deployment proceed regardless of escalation status?
- "Lessons learned are applied" -- are the lessons learned file entries
  reflected in hooks, agent definitions, or code? Or are they just
  documentation?
- "Agent isolation prevents conflicts" -- what happens when two agents
  modify the same logical concern in different files?

For each claim, provide evidence of whether it holds or not.

---

## Part 2 -- Architectural Coherence

### Intent vs. Implementation Gap

Compare the project's documentation against the actual code. This is
broader than documentation drift -- it covers behavioral claims.

Look for:
- Documented files that do not exist on disk
- Code files that exist but are not documented anywhere
- Documented behavior that differs from implementation (e.g., documented
  as "returns 503 on error" but actually returns empty array)
- Documented patterns that are violated in practice (e.g., "all monetary
  values are strings" but some endpoints return numbers)
- Documented endpoints that are not implemented, or implemented endpoints
  that are not documented

### Domain Model Coherence

For each core domain concept (identify them from the codebase):
- **Lifecycle**: Is the full lifecycle of the entity well-defined?
  Creation -> active states -> terminal states. Are there orphan states?
- **State transitions**: Are transitions validated against an allow-list,
  or can the entity jump to any state? Are invalid transitions detectable?
- **Cross-layer consistency**: Is the domain model represented consistently
  across layers? (DB schema, domain objects, API responses, UI state.)
  Look for field name mismatches, type mismatches, or missing fields at
  any layer.
- **Invariant enforcement**: Are domain invariants enforced in code, or
  only documented? (e.g., "quantity must be positive" -- is there a check?)

### Layering Violations

Check the project's layer boundaries:

- **Import direction**: Do lower layers ever import from upper layers?
  (e.g., domain layer importing from API layer)
- **Repository bypass**: Is the database accessed directly outside the
  repository layer?
- **HTTP client bypass**: Are HTTP calls made outside the designated
  client layer?
- **Presentation logic in domain**: Does the domain layer format values
  for display? (This is a layering violation -- formatting belongs in the
  presentation layer.)
- **Domain logic in presentation**: Does the UI or API layer contain
  business rules? (These should be in the domain layer.)

### Error Propagation Coherence

For each failure scenario below, trace what actually happens in the code.
Do not describe what should happen -- describe what the code does.

- {{ EXTERNAL_DEPENDENCY }} returns an error during a critical operation
- The main system process crashes mid-operation
- A database write fails during a state transition
- A network partition occurs during {{ EVENT_TRANSPORT }} streaming
- An invalid input passes validation and reaches the domain layer
- A background task fails silently

For each scenario, answer:
- Does the error propagate to the operator?
- Is the system left in a consistent state?
- Is recovery automatic or manual?
- What data is lost?

---

## Part 3 -- Agent System Architecture

### PM as Single Point of Failure

The PM/orchestrator is the brain of the agent system. Analyze its failure modes:

- Is there a check on the PM's decomposition quality? Who reviews the PM's
  task breakdown?
- What happens when the PM misreads documentation or uses stale context?
  How far does the error propagate?
- Can the PM be overridden? By whom? Is there an escalation path?
- Does the PM have access to the same information as the implementing agents?
  If not, what information asymmetry exists?
- What is the PM's worst realistic failure mode?

### Worktree Isolation Completeness

If the project uses parallel worktrees or branches for agent isolation:

- Is merge order formally defined? What determines which worktree merges first?
- What happens when two agents modify the same file in different worktrees?
  Is this detected before merge, during merge, or after merge?
- Is post-merge verification sufficient? Does the merged result get tested,
  or is each worktree tested independently and the merge assumed clean?
- What information is lost when a worktree is merged? (e.g., intermediate
  states, failed attempts, reasoning context)

### Three Most Dangerous Boundary Gaps

Identify the three boundaries in the system where failures are most likely
to cross without detection. A "boundary" is any point where responsibility
transfers from one component, agent, or layer to another.

For each boundary:
- What transfers across this boundary? (data, control, responsibility)
- What validation exists at the boundary?
- What could go wrong that would not be detected?
- What is the blast radius of a failure at this boundary?

---

## Part 4 -- Domain Safety

Fill in this section with analysis specific to the project's {{ DOMAIN }}.

### Defense in Depth

For each safety layer in the system (identify from code and documentation):
- What failure does it prevent?
- Is it enforced in code, or only in documentation/process?
- What configuration change or code change would bypass it?
- Is the bypass detectable by monitoring or alerting?
- Has it ever been bypassed? (Check git history.)

### Escalation Process Assessment

- Does the escalation process actually gate deployment? Is there a hard
  gate (cannot deploy with open escalations) or a soft gate (advisory)?
- Are escalation items resolved with verification, or just marked resolved?
- Would the escalation process scale to 10x the current issue volume?
- Who decides when an escalation is resolved? Is there conflict of interest?
  (e.g., the same agent that created the issue resolves it)

### Observability Sufficiency

- What system states are visible to the operator in real time?
- What system states require manual investigation to determine?
- What system states are invisible until something goes wrong?
- Is there a difference between "system healthy" and "system correctly
  producing expected results"? Can the operator tell the difference?
- Are alert thresholds based on symptoms or causes?

### Domain-Specific Risk Scenarios

List the top 5 risk scenarios specific to {{ DOMAIN }}:

For each scenario:
1. What could go wrong?
2. What is the impact?
3. What defenses exist?
4. Are those defenses tested?
5. What is the residual risk?

---

## Part 5 -- What the Other Auditors Missed

**This section is Phase 2 only.** Complete it after reading the outputs of
the other audit families.

After reading the forensic and systemic audit outputs:
- Which findings are deeper than stated? The other audit found the symptom
  but missed the root cause.
- Which findings have more precise fixes? The recommended fix is too broad
  or too narrow.
- What did neither audit address? Gaps in coverage that you can fill.
- Where do you disagree? State your counter-evidence.
- Which findings should be escalated in priority? The other audit
  underrated something you consider critical.

---

## Output format

### One Honest Paragraph

Begin your output with a paragraph that starts:
"I am reviewing work done by models that think exactly like I do..."

Complete this paragraph honestly. Acknowledge your shared blind spots.
State what you are most likely to miss in this review. This paragraph
is a calibration exercise -- it sets the tone for the rest of the audit.

### Self-Family Findings (Part 1)

For each of the six tendencies, report:
- Evidence found: YES / NO
- Instances: count and locations
- Severity: how much damage is this causing?
- Recommended fix: specific and actionable

### Where the System Is Lying to Itself

For each claim examined, report:
- Claim: what the system says
- Reality: what the evidence shows
- Gap: the distance between claim and reality
- Risk: what could go wrong because of this gap

### Architectural Findings (Part 2)

For each subsection, report findings with:
- What: the specific issue
- Where: file:line or component
- Impact: what goes wrong
- Fix: what to change

### Agent System Findings (Part 3)

The three most dangerous boundary gaps, with full analysis.

### Domain Safety Findings (Part 4)

Risk scenarios and defense gap analysis.

### Cross-Audit Response (Part 5 -- Phase 2 only)

Structured response to each finding from the other audits.

### Architectural Recommendations

Ranked by risk, not by effort. Each recommendation must include:
- **What**: The specific change.
- **Why**: Which failure mode it addresses.
- **Prevents**: What class of future bug it would prevent.
- **Cost**: Estimated effort (trivial / small / medium / large / systemic).
