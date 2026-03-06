# Enforcement Infrastructure

Automated guardrails that prevent known failure classes from recurring.
These tools are extracted from production systems where each check exists
because the corresponding bug already shipped at least once.

## Quick Start

### 1. Install the pre-commit hook

```bash
# From your project root:
cp enforcement/hooks/pre-commit.sh .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

The hook reads `sentinel.yaml` for configuration. If the file does not exist,
the hook exits silently (zero friction for new clones).

### 2. Create your sentinel.yaml

```bash
cp config/sentinel.example.yaml sentinel.yaml
```

Edit `sentinel.yaml` to match your project:

- Set `project.name` to your project name
- Set `project.critical_paths` to directories where bugs are most expensive
- Set `project.issue_tracker_file` to your escalation/issue tracking file
- Set `project.index_file` to your codebase index (e.g., CLAUDE.md)
- Enable the hooks that apply to your project

The example config has `silent_failure` enabled by default. Enable
`raw_string_enum` and `monetary_precision` if they apply to your domain.

### 3. Add your first LESSONS_LEARNED entry

```bash
cp enforcement/templates/LESSONS_LEARNED.md LESSONS_LEARNED.md
```

Open the file and add your first entry. Every project has at least one bug
that should never happen again. Write it down with:
- The code pattern that caused it
- Where it happened
- What went wrong in production
- The rule that prevents recurrence

If the failure can be caught by pattern matching, add a corresponding check
script in `enforcement/hooks/checks/`.

### 4. Add your first deploy gate

```bash
cp enforcement/templates/DEPLOY_GATES.md DEPLOY_GATES.md
```

Fill in gates G-02 through G-04 with checks specific to your project.
Common examples:
- All tests pass
- No TODO/FIXME in critical paths
- Documentation is up to date
- No known security vulnerabilities

Extract the gate check script from the template into `scripts/deploy_gate_check.sh`
and run it before every production deployment.

### 5. Run your first session close check

```bash
cp enforcement/templates/session_close_check.sh scripts/session_close_check.sh
chmod +x scripts/session_close_check.sh
bash scripts/session_close_check.sh
```

Customize the checks for your project:
- Uncomment and fill in the index file phantom entry check
- Uncomment and fill in the escalation check
- Add any project-specific session hygiene checks

## Directory Structure

```
enforcement/
  hooks/
    pre-commit.sh              # Main hook — reads sentinel.yaml, dispatches checks
    checks/
      silent_failure.sh        # Blocks except→return [] patterns
      raw_string_enum.sh       # Blocks raw string comparisons vs enums
      monetary_precision.sh    # Blocks float() on monetary variables
  templates/
    LESSONS_LEARNED.md         # Template for tracking failure classes
    DEPLOY_GATES.md            # Template for pre-deployment gates
    session_close_check.sh     # Template for session close integrity check
  agent_definitions/
    verifier.md                # Post-completion conformance checker
    codebase_indexer.md        # Keeps the codebase index synchronized
    session_closer.md          # Runs session close check before exit
    safety_reviewer.md         # Domain-specific safety review
```

## Adding a Custom Check

1. Create a new shell script in `enforcement/hooks/checks/your_check.sh`
2. The script receives the sentinel.yaml path as its first argument
3. Parse your configuration from sentinel.yaml using the same Python/YAML pattern
   as the existing checks
4. Exit 0 if clean, exit 1 if violations found
5. Add the check name to `enforcement.hooks` in sentinel.yaml with `enabled: true`
6. The pre-commit hook will automatically discover and run it

Template for a custom check:

```bash
#!/bin/bash
# Check: your_check_name
# Description of what this blocks and why

SENTINEL_CONFIG="${1:-sentinel.yaml}"

CONFIG=$(python3 -c "
import yaml, json
with open('$SENTINEL_CONFIG') as f:
    cfg = yaml.safe_load(f)
check = cfg.get('enforcement', {}).get('hooks', {}).get('your_check_name', {})
print(json.dumps(check))
" 2>/dev/null)

# Parse your config fields from $CONFIG
# Check staged diff: git diff --cached -- <paths>
# Exit 1 with descriptive error if violation found

exit 0
```

## Agent Definitions

The agent definitions in `enforcement/agent_definitions/` are prompt templates
for AI coding agents. They define roles, rules, and output contracts for:

- **Verifier**: Runs after code changes to verify correctness (static + runtime)
- **Codebase Indexer**: Keeps the project index file synchronized with reality
- **Session Closer**: Ensures clean session termination
- **Safety Reviewer**: Domain-specific review for critical business logic

Each definition contains `{{ PLACEHOLDER }}` markers where you fill in
project-specific values. Read the definition and replace all placeholders
before using it as an agent prompt.

## Dependencies

- `bash` (any modern version)
- `python3` with `PyYAML` installed (`pip install pyyaml`)
- `git` (for staged diff analysis in pre-commit hooks)

The hooks gracefully degrade if python3 is not available, printing a warning
instead of failing.
