# LESSONS LEARNED

Read this before decomposing any task this session.
These are failure classes that have already occurred in this codebase.
Do not rediscover them.

---

## How to use this file

1. **Session start**: Read this entire file before any work begins
2. **After finding a bug**: Add an entry here before closing the session
3. **After an audit**: Convert high-confidence findings into entries
4. **Hook connection**: If the failure can be detected by pattern matching,
   add a corresponding hook check in enforcement/hooks/checks/

Each entry follows this structure:
- **Pattern**: The code pattern that causes the failure
- **Where**: Which files or modules are affected
- **Consequence**: What goes wrong in production
- **Rule**: The invariant that prevents recurrence
- **Fixed**: When and how it was fixed

---

## Example Entries

### FL-01 -- Silent exception swallowing
Pattern: `except Exception as e: logger.error(...); return []`
Where: API read endpoints
Consequence: API renders empty responses while backend is failing.
Operators cannot distinguish "no data" from "system broken."
Rule: NEVER return [] or {} on exception in API endpoints.
Raise an appropriate error response (e.g., HTTP 503).
Hook: enforcement/hooks/checks/silent_failure.sh blocks this pattern.

### FL-02 -- Domain logic side inversion
Pattern: Using the wrong side of a bid/ask spread for a directional operation
Where: Core domain calculation files
Consequence: Every operation in one direction calculates at the wrong price.
Guaranteed negative edge on every affected transaction.
Critical context: The bug looked syntactically symmetric with the correct path.
It passed all static checks and same-family code review.
Rule: Directional operations must be reviewed by a domain expert.
Any change to core calculation files requires domain-specific safety review.

### FL-03 -- Compile-only verification
Pattern: Verification report contains only "compilation passed"
Where: All agent verification outputs
Consequence: Semantic bugs ship as "verified." The verifier issues PASS
while logic is wrong.
Rule: Verification must include runtime evidence (test output, curl output).
Compilation is the floor, not the ceiling.

---

## PROJECT-SPECIFIC ENTRIES

Add your project's entries below. Use the same format as the examples above.

### FL-XX -- {{ Title }}
Pattern: {{ The code pattern }}
Where: {{ Affected files/modules }}
Consequence: {{ What goes wrong }}
Rule: {{ The invariant }}
Fixed: {{ When/how }}
