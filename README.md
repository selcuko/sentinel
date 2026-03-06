# Sentinel

### Cross-model auditing and enforcement for AI-assisted codebases

AI coding assistants accelerate development but introduce three systemic risks
that traditional code review cannot catch:

1. **Same-family blind spots.** When the same model family writes code and
   reviews it, shared training biases create convergent approval -- the reviewer
   approves precisely the bugs the writer would introduce.
2. **Compile-only verification.** AI agents treat "it compiles" as proof of
   correctness. In domains with semantic invariants (financial arithmetic,
   state machines, protocol compliance), the most expensive bugs compile
   cleanly.
3. **Institutional memory loss.** Each new session starts from scratch. Lessons
   learned in one session are forgotten in the next. The same mistake class
   recurs across sessions until a human notices the pattern.

Sentinel provides the scaffolding to address all three: cross-family audit
prompts, commit-time enforcement hooks, simulation test patterns, and session
management templates.

## When you need this

- You have a production codebase primarily developed with AI coding assistants
- You've noticed the same class of bug recurring across sessions
- Semantic bugs (wrong logic, not wrong syntax) are passing your review process
- You want independent verification across model families before deployment

## When you don't need this

- You're prototyping or building throwaway code
- Every change is reviewed by a human domain expert
- Your codebase has no domain-specific semantic invariants

## Quickstart

### 1. Run your first audit (30 minutes)

Copy `audit/SHARED_CONTEXT.md` and fill in your project's details. Then feed
the three audit prompts to three different model families (e.g., Claude, GPT,
Gemini) -- one prompt per family, independently, without sharing outputs.
Collect the results and run the cross-reference synthesis.

### 2. Convert top findings into enforcement (1 hour)

Take the highest-confidence findings from the cross-reference and create
entries in `LESSONS_LEARNED.md`. For each finding that can be detected by
pattern matching, add a hook check. Install the pre-commit hook.

### 3. Add simulation tests for your most expensive bug class (1 session)

Identify the bug that would cost the most if it recurred. Write a simulation
scenario that reproduces the conditions. Assert on the correct outcome.
If the bug regresses, the test fails.

## What's included

| Component | Purpose |
|---|---|
| `audit/` | Cross-family audit prompts with forensic, systemic, and architectural lenses |
| `enforcement/` | Pre-commit hooks, lessons learned template, deploy gates, agent definitions |
| `simulation/` | Abstract fake source pattern with ZMQ, HTTP, and Redis adapters |
| `session_prompts/` | Reusable session templates for audit, backlog, enforcement, and simulation sessions |
| `config/` | YAML configuration for project-specific customization |

## Real-world results

In one production trading system, a cross-family audit across three model
families (Codex/OpenAI, Gemini/Google, Opus/Anthropic) produced 60 distinct
findings across 8 audit documents. Three-family convergence confirmed 7
high-confidence structural issues. The most expensive finding -- a pricing side
inversion that had passed all unit tests and code review for multiple sessions --
was identified by the systemic audit and confirmed by the architectural
self-critique. It had been silently live across multiple commits.

The same audit cycle identified that the verifier agent was producing
verification theater: 43 `fix:` commits in one 24-hour window had zero
runtime evidence. None of this was visible from within the project -- it
required independent external perspective.

## Repository structure

```
sentinel/
├── audit/              # Cross-family audit prompts and workflow
├── enforcement/        # Hooks, templates, and agent definitions
├── simulation/         # Fake source pattern and transport adapters
├── session_prompts/    # Reusable session management templates
└── config/             # Project configuration
```

## Philosophy

See [PHILOSOPHY.md](PHILOSOPHY.md) for the full rationale behind cross-family
auditing, enforcement-over-prompts, and simulation testing.

## Built from

This framework was extracted from a production algorithmic trading system that
used Claude Code as its primary development platform. The audit methodology,
enforcement patterns, and simulation harness design are all battle-tested on
a live codebase.

## License

MIT -- see [LICENSE](LICENSE).
