# Shared Audit Context

Fill in this template before running any audit. Every auditor reads this
as their starting context. The quality of audit output is directly proportional
to the quality of context provided here.

Do not skip sections. If a section does not apply, write "N/A" with a brief
explanation of why.

---

## Project Overview

- **Project name:** {{ PROJECT_NAME }}
- **Type:** {{ e.g., web application, trading system, API service, CLI tool }}
- **Primary stack:** {{ e.g., Python/FastAPI + TypeScript/Next.js }}
- **Production status:** {{ development / staging / production }}
- **Primary risk domain:** {{ e.g., financial correctness, data integrity, security, user safety }}
- **AI development platform:** {{ e.g., Claude Code, Cursor, GitHub Copilot, Codex }}
- **Team size:** {{ number of human developers + AI agent types }}
- **Repository age:** {{ approximate age and total commit count }}

---

## Repository Structure

Paste your project's index file (CLAUDE.md, AGENTS.md, or equivalent) here,
or summarize the key entry points. The auditors need to know where to look
without exploring blindly.

- **Index file:** {{ path to CLAUDE.md or equivalent }}
- **Main entry point:** {{ path }}
- **Domain layer:** {{ path }}
- **API layer:** {{ path }}
- **Frontend:** {{ path }}
- **Tests:** {{ path }}
- **Agent definitions:** {{ path to agent definition files, if any }}
- **Lessons learned / known issues:** {{ path }}

If your project has a module registry or file ownership table, paste it here.
This prevents auditors from misattributing responsibility.

---

## Critical Invariants

List the rules that must ALWAYS be true in your codebase. These are the
invariants that the auditors will scan for violations of.

Be specific. "Code should be clean" is not an invariant. "All monetary
values are Decimal, never float" is an invariant.

1. {{ e.g., "All monetary values are serialized as strings (str(Decimal)) -- never floats" }}
2. {{ e.g., "All API error responses return structured errors, never empty data" }}
3. {{ e.g., "State transitions are validated against an allow-list in the domain layer" }}
4. {{ e.g., "All database access goes through repository classes, never raw SQL in handlers" }}
5. {{ e.g., "Format helpers in lib/format.ts are the only way to display monetary values" }}
6. {{ Add more as needed }}

---

## Precision Invariant Detail

If your project has a specific precision/type invariant (e.g., Decimal vs float,
BigNumber vs number), describe it in detail here:

- **What type must be used:** {{ e.g., Python Decimal, TypeScript string }}
- **What type must NOT be used:** {{ e.g., Python float, JavaScript number }}
- **Where this applies:** {{ e.g., all monetary calculations, all API serialization }}
- **Known violation patterns:** {{ e.g., float() cast on price fields, Number() on currency strings }}
- **Hook enforcement:** {{ does a pre-commit hook check for this? pattern? }}

---

## Domain Enums and State Machines

List the key enums and state machines in your domain. The auditors will check
for completeness of handling.

| Enum/State Machine | Values | Where Defined | Where Used |
|--------------------|--------|---------------|------------|
| {{ e.g., OrderStatus }} | {{ PENDING, FILLED, CANCELLED, REJECTED }} | {{ path }} | {{ paths where it is matched/switched }} |
| {{ e.g., Direction }} | {{ FORWARD, REVERSE }} | {{ path }} | {{ paths }} |

---

## External Dependencies

List external services, APIs, or systems that the project integrates with.
The auditors will trace error handling for each.

| Dependency | Integration Point | Error Handling Strategy |
|------------|-------------------|------------------------|
| {{ e.g., Binance API }} | {{ path to client }} | {{ e.g., retry with backoff, raise on failure }} |
| {{ e.g., PostgreSQL }} | {{ path to repository }} | {{ e.g., transaction rollback }} |

---

## Event Transport

If your project uses an event/message system, describe it here:

- **Transport:** {{ e.g., ZMQ PUB/SUB, Kafka, Redis Pub/Sub, WebSocket }}
- **Serialization:** {{ e.g., msgpack, JSON, protobuf }}
- **Key event types:** {{ list the main event/topic types }}
- **Where published:** {{ path }}
- **Where consumed:** {{ path }}

---

## Recent Git History

Paste the output of:

```bash
git log --oneline --since="{{ AUDIT_START_DATE }}" | head -80
```

This gives auditors the commit window to analyze. If the audit window is
different from the git log range, note that.

```
{{ paste output here }}
```

---

## Known Open Issues

List any known bugs, escalations, or deferred work. The auditors should not
"discover" issues you already know about -- that wastes their time.

1. {{ issue description -- status (OPEN / IN PROGRESS / DEFERRED) }}
2. {{ issue description -- status }}
3. {{ Add more as needed }}

---

## Files to Read Before Starting

These files contain the most context for an auditor. List them in priority
order -- the auditor should read file 1 first, then file 2, etc.

1. {{ LESSONS_LEARNED.md or equivalent -- contains known failure patterns }}
2. {{ Index file (CLAUDE.md) -- contains module registry and file ownership }}
3. {{ Agent definitions directory -- contains agent roles and rules }}
4. {{ Most recent audit output, if any -- establishes baseline }}
5. {{ Pre-commit hook file -- contains enforcement patterns }}

---

## Audit Configuration

These values are referenced in the audit prompts via placeholders:

| Placeholder | Value |
|-------------|-------|
| `{{ AUDIT_WINDOW }}` | {{ e.g., "7 days", "2 weeks", "since last audit" }} |
| `{{ DEFAULT_BRANCH }}` | {{ e.g., "main", "master" }} |
| `{{ DOMAIN }}` | {{ e.g., "trading", "healthcare", "fintech" }} |
| `{{ INDEX_FILE }}` | {{ e.g., "CLAUDE.md", "AGENTS.md" }} |
| `{{ VERIFICATION_ARTIFACT }}` | {{ e.g., "RESULT.md", "verify.log" }} |
| `{{ ISSUE_TRACKER_FILE }}` | {{ e.g., "ESCALATIONS.md", "ISSUES.md" }} |
| `{{ CRITICAL_DOMAIN_FILES }}` | {{ e.g., "spread.py, risk_service.py" }} |
| `{{ PRECISION_INVARIANT }}` | {{ e.g., "float() on monetary values" }} |
| `{{ DOMAIN_ENUMS }}` | {{ e.g., "BasisDirection, OpportunityStatus" }} |
| `{{ EXTERNAL_DEPENDENCY }}` | {{ e.g., "Binance", "Stripe", "AWS" }} |
| `{{ EVENT_TRANSPORT }}` | {{ e.g., "ZMQ/msgpack", "Kafka/protobuf" }} |
| `{{ API_LAYER }}` | {{ e.g., "dashboard/api", "src/api" }} |
| `{{ DOMAIN_LAYER }}` | {{ e.g., "trading/domain", "src/domain" }} |

---

## What NOT to Read

List directories and file patterns that auditors should skip. This saves
time and prevents confusion from build artifacts or dependency code.

- {{ e.g., node_modules/, .next/, __pycache__/, .venv/, build/ }}
- {{ e.g., *.lock files, *.db files }}
- {{ Add more as needed }}
