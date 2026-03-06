# Philosophy

This document explains why Sentinel exists and the principles behind its
design. If you only read one file in this repository, read this one.

---

## 1. The core problem: same-family review creates convergence, not independence

When Model A writes code and Model A reviews code, you do not get independent
verification. You get convergent approval.

This is not a hypothetical concern. It is a measured, observed phenomenon.
The same training distribution that causes a model to write a particular bug
also causes it to approve that bug during review. The reviewer and the writer
share priors. They share blind spots. They share the specific ways they
pattern-match "correct-looking code."

Consider a concrete example from a production trading system (internally
tracked as ESC-001). The system needed to calculate a closing price for a
position. When a position is opened LONG, the closing side is a SELL, and
the relevant price is the bid. When opened SHORT, the closing side is a BUY,
and the relevant price is the ask. The code looked like this:

```python
if side == "BUY":
    close_price = orderbook.best_bid
else:
    close_price = orderbook.best_ask
```

This is backwards. The `side` variable refers to the *opening* side, not the
closing side. A BUY open should close at the bid (correct), but the code
checks `side == "BUY"` and returns `best_bid` -- which happens to be correct
for the BUY case but inverts the logic for the SELL case. The correct code is:

```python
if side == "BUY":
    close_price = orderbook.best_bid   # closing a long = selling at bid
else:
    close_price = orderbook.best_ask   # closing a short = buying at ask
```

Wait -- that looks identical. And that is precisely the problem. The bug was
not in this function. The bug was in the *caller*, which passed the wrong
`side` value in one code path. The function itself was symmetric with the
correct version. A reviewer looking at the function in isolation would approve
it. The bug was a semantic inversion at a higher level that propagated through
a chain of correct-looking functions.

The code-reviewer agent (same Claude family) approved this code across
multiple review sessions. It approved it because the *pattern* was right --
the if/else structure, the field names, the variable naming -- even though
the *semantics* were wrong in a specific call path. The reviewer was looking
for syntactic patterns of incorrectness. The bug was a semantic inversion
that looked syntactically identical to the correct code.

This is the fundamental problem: same-family review optimizes for the same
features that same-family generation optimizes for. When the bug is in a
feature dimension that the family under-weights, neither generation nor review
will catch it.

---

## 2. Why cross-family auditing works

Different model families have genuinely different training distributions.
This is not a marketing claim -- it is an observable property. Give the same
codebase to three different model families with the same audit prompt, and
you will get materially different findings. Not just different wording of the
same findings. Different findings entirely.

In the production audit that motivated Sentinel, three model families were
given independent audit prompts:

- **Forensic auditor (Codex/OpenAI):** Focused on git history patterns,
  commit velocity anomalies, and hook coverage gaps. Found that 43 `fix:`
  commits in a 24-hour window had no corresponding test additions. Identified
  that the pre-commit hook had no check for silent exception swallowing.

- **Systemic auditor (Gemini/Google):** Analyzed defense layer completeness
  and system-level invariant coverage. Found that the pricing pipeline had
  no end-to-end assertion on the sign of PnL relative to the direction of
  the trade. Identified that the monitoring layer could not distinguish
  between "no data" and "zero value."

- **Architectural auditor (Opus/Anthropic):** Critiqued its own family's
  tendencies -- the specific patterns that Claude-family models over-generate.
  Found that the verifier agent was producing "verification theater" -- commits
  that claimed to verify but had no runtime evidence. Identified structural
  coupling between the order manager and the pricing engine.

None of these perspectives was complete alone. The forensic auditor found
process anomalies but not domain bugs. The systemic auditor found invariant
gaps but not process issues. The architectural auditor found structural
problems but was blind to the git history patterns.

The value is in the intersection. When two or more families independently
identify the same issue, the confidence is high. In the production audit,
7 findings had three-family convergence. These 7 turned out to be the most
structurally significant issues in the codebase.

Single-family findings are not worthless -- they still warrant investigation.
But the signal-to-noise ratio of cross-family convergent findings is
dramatically higher than single-family findings. This is the core insight
that makes the methodology work.

---

## 3. The critical workflow rule: independence at audit, synthesis at cross-reference

The most common mistake when running a cross-family audit is sharing outputs
between models during the initial audit phase.

It seems helpful. "Let me give Model B the findings from Model A so it can
build on them." This is exactly wrong. The moment you share Model A's output
with Model B, you anchor Model B. Model B's "independent" findings are now
contaminated by Model A's framing, Model A's categories, Model A's priorities.
You have turned a cross-family audit into a single-family audit with extra
steps.

The rule is absolute:

> **Phase 1 audits MUST be independent.** Do not share outputs between models
> during the initial audit phase. Each model receives only the shared context
> document and its specific audit prompt. Nothing else.

> **Phase 2 synthesis combines outputs.** Only after all Phase 1 audits are
> complete do you feed all outputs into the cross-reference synthesis prompt.
> The synthesis model (which can be any family) receives all outputs
> simultaneously and identifies convergence.

This is non-negotiable because the entire value of cross-family auditing
depends on independent priors meeting at synthesis. If the priors are not
independent, the synthesis is meaningless. You are just getting one model's
opinion validated by another model that was told what to look for.

The analogy is simple: in a criminal trial, witnesses are sequestered. They
give testimony independently. The jury synthesizes. If Witness B hears
Witness A's testimony before taking the stand, Witness B's testimony is
contaminated. The same principle applies to model auditors.

There is a second, subtler version of this mistake: using the same shared
context document but with different emphases or annotations for different
models. The shared context must be identical across all models. Any
model-specific instruction goes in the audit prompt, not the shared context.
The shared context is the "crime scene" -- it must be the same crime scene
for all investigators.

---

## 4. Why enforcement matters more than better prompts

Finding a bug once is cheap. Preventing its recurrence is the hard part.

Between sessions, all context is lost. The model that found the bug last
session does not remember it this session. The human who was told about the
bug may not remember the specific pattern. The codebase has moved on. New
code is being written in the same area. The conditions for the same bug
class to recur are present.

Better prompts do not solve this problem. You can write the perfect system
prompt that says "never introduce pricing side inversions." But the model
that would introduce the bug is the same model reading the prompt. If it
does not recognize the pattern as a pricing side inversion *while writing
the code*, the prompt instruction is inert. The model does not think "I am
about to write a pricing side inversion, let me check the prompt." It thinks
"this code looks correct" and writes it.

The only things that survive between sessions are:

1. **Files in the repository.** Code, configuration, documentation.
2. **Hooks that run at commit time.** Pre-commit checks, CI checks.
3. **Documentation that agents read at session start.** LESSONS_LEARNED.md,
   CLAUDE.md, README.md.

These are the three persistence mechanisms. Everything else -- verbal
instructions, chat history, session context -- is ephemeral. If a lesson
is not encoded in one of these three mechanisms, it will be lost.

This leads to a clear priority order for enforcement:

### Hooks (commit time) -- highest priority

A pre-commit hook that greps for `float(` in monetary calculation files will
catch the bug *before it enters the repository*. It does not depend on the
model remembering the lesson. It does not depend on the human reviewing the
diff. It runs automatically, every time, on every commit.

Hook checks are the strongest enforcement mechanism because they are
involuntary. The developer (human or AI) cannot forget to run them. They
cannot be skipped by accident. They require a conscious `--no-verify` to
bypass, which is an auditable event.

The limitation of hooks is that they can only catch pattern-matchable issues.
A grep-based hook can catch `float(` in a monetary file. It cannot catch a
semantic inversion that looks syntactically identical to correct code. This
is why hooks are necessary but not sufficient.

### LESSONS_LEARNED.md (session start) -- high priority

A LESSONS_LEARNED.md file that the agent reads at session start injects
institutional memory into every session. The entry does not need to be
long. It needs to be specific:

```markdown
## ESC-001: Pricing side inversion

The `side` parameter in close_price calculations refers to the OPENING side.
When closing a LONG (opened with BUY), the close price is the BID.
When closing a SHORT (opened with SELL), the close price is the ASK.

Any function that takes `side` and returns a price must document whether
`side` refers to the opening or closing side.

Hook: grep for close_price assignments without a comment specifying side
semantics.
```

This is not a prompt. It is a file in the repository. It persists across
sessions. It is read at session start because the project's CLAUDE.md says
"read LESSONS_LEARNED.md before starting any task." The agent reads it not
because it remembers to, but because it is instructed to as part of its
mandatory startup sequence.

The limitation of LESSONS_LEARNED.md is that it depends on the agent
actually following the instruction to read it. If the startup sequence is
not enforced, the file is ignored. This is why the session management
templates in `session_prompts/` exist -- to provide a structured startup
sequence that includes reading LESSONS_LEARNED.md.

### Deploy gates (before production) -- medium priority

A deploy gate script that runs a checklist before any production deployment
catches issues that survive through development and testing. It checks for
the presence of required files, the absence of known anti-patterns, the
completion of required verification steps.

Deploy gates are weaker than hooks because they run less frequently. A bug
can exist in the codebase for days before a deploy gate catches it. But they
catch a class of issue that hooks cannot: process failures. "Did a human
review the audit findings?" "Are all simulation tests passing?" "Has the
LESSONS_LEARNED.md been updated?" These are not pattern-matchable -- they
are checklist items that require attestation.

### The enforcement hierarchy

```
Hooks          -- involuntary, automatic, pattern-matchable issues
LESSONS_LEARNED -- voluntary-ish, session start, semantic awareness
Deploy gates   -- periodic, pre-production, process verification
Audit cycle    -- scheduled, cross-family, structural discovery
```

Each layer catches what the previous layer misses. The loop is only as
strong as its weakest link. And the weakest link is usually "lessons learned
that are not enforced by a hook." Every entry in LESSONS_LEARNED.md should
include a note on whether a hook check is feasible. If it is, the hook
should be written. If it is not, the entry should explain why and what
alternative enforcement exists.

---

## 5. Why simulation tests catch what unit tests miss

Unit tests with mocks prove internal consistency. They prove "the function
does what the function says." They do not prove "what the function says is
right."

This distinction is critical in domains with semantic invariants. Financial
arithmetic, state machines, protocol compliance, physical simulations --
these domains have correctness criteria that exist outside the code. The
code can be internally consistent and still wrong.

The ESC-001 pricing bug passed all unit tests. The unit tests mocked the
orderbook, called the function, and verified that the return value matched
the expected mock value. The tests proved that the function returned
`best_bid` when `side == "BUY"` and `best_ask` when `side != "BUY"`. This
is exactly what the function did. The tests passed. The function was wrong.

The tests were wrong because the expected values were wrong. The test author
(an AI agent) wrote the expected values by reading the function and encoding
its behavior as the expected behavior. This is circular verification: the
test verifies that the code does what the code does. It does not verify that
the code does what the domain requires.

Simulation tests break this circularity by testing at the system boundary:

1. **Fake event source at the boundary.** Instead of mocking internal
   components, inject fake events at the system's external interface. For a
   trading system, this means fake market data events (orderbook updates,
   trade events, funding rate changes) injected through the same channel
   that real events use.

2. **Real engine processing.** The engine processes fake events through the
   real code path. No mocks, no stubs, no shortcuts. The event enters at the
   boundary and flows through every layer of the system.

3. **Assertions on final state.** Assert on the final database state, the
   final position state, the final PnL. These assertions encode domain
   knowledge, not code knowledge. "A REVERSE entry from LONG should result
   in negative PnL if the close price is lower than the open price." This
   assertion is true regardless of how the code implements it.

The ESC-001 bug would have been caught by a simulation test with a simple
scenario:

```
Given: A LONG position opened at price 100
When:  A REVERSE entry triggers at price 95
Then:  Realized PnL should be negative (sold lower than bought)
```

This test does not care about the internal implementation. It does not care
whether the function uses `best_bid` or `best_ask` or calculates the price
from first principles. It cares about the domain-level outcome: did the
system correctly compute that selling at a loss produces negative PnL?

The simulation test pattern in `simulation/` provides the scaffolding for
this approach:

- **`fake_source.py`** defines an abstract event source that can be
  implemented for any transport (ZMQ, HTTP, Redis, in-process).
- **`scenario_template.py`** provides a base class for scenarios with
  setup, event injection, and assertion phases.
- **`adapters/`** contains concrete implementations for common transports.
- **`conftest.py`** provides pytest fixtures for database setup, engine
  initialization, and teardown.

The key design decision is that the fake source operates at the system
boundary, not at an internal interface. This means simulation tests are
slower than unit tests (they exercise the full stack), but they test what
actually matters: does the system produce correct domain outcomes?

---

## 6. The feedback loop

The components of Sentinel are not independent tools. They form a feedback
loop where each component reinforces the others:

```
Session start
    |
    v
LESSONS_LEARNED.md (memory injection)
    |
    v
Development (with institutional memory)
    |
    v
Pre-commit hooks (pattern enforcement at commit time)
    |
    v
Verifier agent (behavioral verification at merge time)
    |
    v
Simulation tests (domain correctness on critical paths)
    |
    v
Session close check (completeness verification at session end)
    |
    v
Deploy gate check (process verification before production)
    |
    v
Periodic audit cycle (cross-family structural discovery)
    |
    v
New findings
    |
    v
New enforcement entries (hooks, lessons, tests)
    |
    v
[loop back to session start]
```

Each component feeds the next:

- **Audit findings** become **LESSONS_LEARNED entries** and **hook checks**.
- **Hook checks** prevent known patterns from **recurring in commits**.
- **LESSONS_LEARNED** gives agents **context to avoid known mistakes**.
- **Simulation tests** verify that **domain-critical behavior is correct**.
- **Session close checks** ensure that **nothing was left incomplete**.
- **Deploy gates** verify that **all process steps were followed**.
- **The next audit cycle** finds **new issues** that the current enforcement
  does not cover.

The loop is only as strong as its weakest link. In practice, the weakest
link is almost always the same: **lessons learned that are not enforced by
a hook**.

A LESSONS_LEARNED entry without a corresponding hook is a suggestion. The
agent may read it. The agent may remember it while coding. But the agent
will not be *prevented* from violating it. The entry says "don't do X" but
nothing stops X from being committed.

The remedy is simple: for every LESSONS_LEARNED entry, ask "can this be
detected by a pattern match at commit time?" If yes, write the hook. If
no, document why not and what alternative enforcement exists (simulation
test, deploy gate check, manual review checklist).

The goal is not to eliminate all bugs. The goal is to eliminate *recurrence*
of known bug classes. Every bug that makes it to production should produce:

1. A fix.
2. A LESSONS_LEARNED entry.
3. A hook check (if pattern-matchable).
4. A simulation test (if domain-critical).

If all four are done, that specific bug class cannot recur silently. It will
be caught by the hook, the lesson, or the simulation. The only bugs that
reach production are *novel* bugs -- bug classes that have not been seen
before. And those are what the periodic audit cycle is designed to find.

This is the Sentinel philosophy: not perfection, but ratcheting. Each
failure makes the system stronger. Each audit cycle closes gaps. The
codebase does not get perfect -- it gets progressively harder to break in
the ways it has been broken before.

---

## Summary

| Principle | Mechanism |
|---|---|
| Same-family review is convergent, not independent | Cross-family auditing |
| Different training distributions produce different priors | Multi-model Phase 1, single synthesis Phase 2 |
| Independence at audit time is non-negotiable | No output sharing between Phase 1 auditors |
| Lessons that are not enforced will be forgotten | Hooks > LESSONS_LEARNED > deploy gates |
| Unit tests prove internal consistency, not domain correctness | Simulation tests at the system boundary |
| Each failure should make recurrence harder | The enforcement feedback loop |
