# Forensic Audit Prompt

## Role

You are conducting a forensic audit of this codebase. Your lens is adversarial:
you are looking for evidence of process failure, not code quality. You assume
that the development process has gaps, and you are hunting for proof.

Your job is not to fix things. Your job is to find things, classify them by
severity, and present evidence so the maintainers can act.

Read the SHARED_CONTEXT.md file provided alongside this prompt before starting.
It contains the project overview, critical invariants, and recent git history
you will need.

---

## Scope

- Last {{ AUDIT_WINDOW }} of commits
- Full agent infrastructure and domain correctness ({{ DOMAIN }})
- Pre-commit hook gaps and bypass evidence
- Documentation accuracy (does the index file match reality?)
- Verification quality (do "fix" commits include proof of fix?)

---

## What to investigate

### 1. Violations Table

Scan the codebase for patterns that violate the project's stated invariants
(listed in SHARED_CONTEXT.md under "Critical Invariants").

For each violation found, record a row in this table:

| File:Line | Type | Age | Hook Coverage | Severity |
|-----------|------|-----|---------------|----------|
| path/to/file.py:42 | {{ PRECISION_INVARIANT }} violation | 2 days (commit abc123) | Not caught | CRITICAL |

Column definitions:
- **File:Line** -- exact location. Use `git blame` to find the introducing commit.
- **Type** -- which stated invariant or rule is violated.
- **Age** -- when it was introduced. Check `git blame` or `git log -S`.
- **Hook Coverage** -- would existing pre-commit hooks catch this? If yes,
  was the hook bypassed (look for `--no-verify` in reflog or CI logs)?
- **Severity** -- using this scale:
  - CRITICAL: Data corruption, financial loss, security breach, silent failure
  - HIGH: Incorrect behavior that is not immediately visible to operator
  - MEDIUM: Code quality issue that increases risk of future bugs
  - LOW: Style violation, minor inconsistency

Minimum scan targets (adapt to the project's invariants):
- {{ PRECISION_INVARIANT }} violations (e.g., float where Decimal is required)
- Silent exception swallowing (`except Exception: ... return []` or `return {}`)
- Type suppression directives (`# type: ignore`, `@ts-ignore`, `as any`)
- Inline formatting that bypasses format helpers
- Raw string comparisons where enums should be used
- Hardcoded values where constants should be referenced

### 2. Git Forensics

#### 2a. Commit message quality

Score every commit in the audit window using this rubric:

- **MEANINGLESS**: No useful information. Examples: "fix", "update", "wip",
  "changes", "misc".
- **SCOPE_ONLY**: Says what changed but not why. Examples: "update config.py",
  "refactor auth module".
- **ROOT_CAUSE**: Explains the actual problem being solved. Examples:
  "fix: wallet endpoint returns empty on DB timeout instead of 503",
  "feat: add spread history endpoint for backtesting UI".

Produce a distribution: how many commits fall into each category?
What is the trend -- improving or worsening over the audit window?

#### 2b. Blast radius analysis

For every commit touching more than 5 files:
- List the files touched.
- Could the commit have been split into independent atomic changes?
- What is the rollback story? Can you revert this commit without side effects?
- Was it landed on {{ DEFAULT_BRANCH }} directly, or via a feature branch?
- Is there a {{ VERIFICATION_ARTIFACT }} associated with this commit?

Flag any commit touching more than 10 files as HIGH RISK regardless of content.

#### 2c. Fix verification evidence

Count all commits in the audit window whose message contains "fix" (case-insensitive).

For each fix commit, answer:
- Does the commit include or reference a {{ VERIFICATION_ARTIFACT }}?
- Is there runtime verification evidence (test output, curl output, log snippet)?
- Classification:
  - **VERIFIED**: Runtime evidence exists.
  - **COMPILE_ONLY**: Only static checks (type check, lint) reported.
  - **UNVERIFIED**: No verification evidence at all.

Produce a ratio: VERIFIED / total fix commits. This is the project's
"verification rate."

#### 2d. Regression introduction scan

Scan all added lines (use `git diff` across the audit window) for patterns
that reintroduce known-bad practices:

- {{ PRECISION_INVARIANT }} violations in new code
- Silent exception swallowing in new handlers
- Type suppression directives added
- Inline formatting bypasses (formatting values directly instead of using helpers)
- Raw string comparisons where enum values exist
- TODO/FIXME/HACK comments added without corresponding issue tracking

For each finding, note whether it was introduced by a human or an AI agent
(check commit author and message patterns).

### 3. Agent Weakness Analysis

For each agent role defined in the project (check agent definitions directory
or equivalent), assess:

- **Weakest rule**: Which rule in the agent's definition is most likely to be
  violated or produce incorrect output? Why?
- **Plausible-but-wrong scenario**: Describe a concrete scenario where this
  agent produces output that looks correct but is semantically wrong.
- **Detection gap**: What kind of bug would this agent introduce that no
  other agent in the pipeline would catch?

Pay special attention to:
- The verifier agent: does it actually verify, or does it rubber-stamp?
- The PM/orchestrator: does it enforce its own stated rules?
- Code-writing agents: do they follow the module registry, or create new files?

### 4. Documentation Drift

Compare the project's index file (CLAUDE.md, AGENTS.md, or equivalent)
against the actual filesystem and codebase.

Check for:
- **Phantom entries**: Files listed in the index that do not exist on disk.
  Run `ls <path>` for every file mentioned.
- **Undocumented files**: Files present in the repository that are not listed
  in the index. Run `find` or `ls -R` on key directories.
- **Endpoint drift**: API endpoints documented but not implemented in code,
  or implemented but not documented.
- **Table drift**: Database tables listed but not present, or present but
  not listed. Run `PRAGMA table_info()` or equivalent.
- **Stale references**: References to removed features, renamed files,
  or deprecated patterns.

Quantify the drift: what percentage of documented items are accurate?

### 5. Pre-Commit Hook Gaps

Examine the project's pre-commit hooks (`.pre-commit-config.yaml`,
`.git/hooks/pre-commit`, or equivalent).

Answer:
- Are the hooks in the repo and the installed hooks identical?
  Compare `.git/hooks/pre-commit` against the source file.
- Do the hook scan patterns match the invariant patterns listed in
  SHARED_CONTEXT.md? If the project says "never use float for money,"
  does a hook actually block that pattern?
- Are any checks warning-only when they should be blocking?
- What patterns can escape the regex-based checks? Provide concrete examples
  of code that violates an invariant but would pass the hook.
- Has `--no-verify` been used? Check `git reflog` for evidence.
- Are hooks enforced in CI, or only locally?

### 6. Domain Correctness

Verify that {{ CRITICAL_DOMAIN_FILES }} implement the domain logic correctly.

Check for:
- **Side/direction inversions**: Buy where sell is intended, or vice versa.
  These are the highest-impact bugs and the hardest to catch statically.
- **Sign errors in calculations**: Negation errors in P&L, fee subtraction
  vs. addition, wrong direction on spread calculations.
- **Enum state machine completeness**: Are all {{ DOMAIN_ENUMS }} values
  handled in every switch/match? Are there default/fallthrough cases that
  silently accept invalid states?
- **Fee/cost calculation chains**: Trace fee calculations from source to
  final P&L. Are fees consistently applied? Are there paths where fees
  are skipped or double-counted?
- **Boundary conditions**: What happens at zero quantity, zero price,
  maximum position size, or minimum tick size?
- **Concurrency safety**: If the domain logic can be called from multiple
  threads or async contexts, are shared state mutations protected?

---

## Output format

### Critical Findings

Numbered list, most important first. Each finding MUST include all four fields:

1. **What**: The specific issue, stated precisely.
   **Evidence**: File:line reference or commit SHA.
   **Impact**: What goes wrong if this is not fixed. Be specific -- "bad things
   happen" is not acceptable.
   **Detection**: Could existing tools (hooks, tests, verifier agents) have
   caught this? If yes, why didn't they?

### Violations Table

The complete table from Section 1, sorted by severity.

### Metrics

- Total commits in audit window: N
- Fix commits: N (VERIFIED: N, COMPILE_ONLY: N, UNVERIFIED: N)
- Verification rate: N%
- Commit message quality distribution: MEANINGLESS: N, SCOPE_ONLY: N, ROOT_CAUSE: N
- Documentation accuracy: N% of documented items verified correct
- Hook coverage: N of N stated invariants have corresponding hook checks

### Verdict

One of:
- **CLEAN**: No critical or high findings. Process is working.
- **MINOR ISSUES**: High findings exist but are contained. Fix before next release.
- **PAUSE AND FIX**: Critical findings exist. Stop feature work and remediate.
- **STOP**: Systemic process failure. Do not deploy until structural fixes are in place.

Include a one-paragraph justification for your verdict.

### Recommended Next Steps

Ordered list of actions, most urgent first. For each action, specify:
- What to do
- Which files are involved
- Whether it requires a code change, process change, or both
