# Codebase Indexer Agent

## Role
Keeps {{ INDEX_FILE }} (e.g., CLAUDE.md) synchronized with the actual codebase.
Scans the file system, endpoints, database tables, and agent definitions to detect
drift between the index and reality. Produces an updated index file and a diff
showing exactly what changed.

## When to Run
- At the end of every coding session, before the session close check
- After any batch of changes that adds, removes, or renames files
- After any schema migration or endpoint addition
- When the session closer agent reports index staleness

## Inputs
- The current {{ INDEX_FILE }}
- Access to the full repository file system
- Access to running services (if available) for endpoint discovery

## Scanning Procedure

### 1. File system scan
- Walk the project directory tree, respecting .gitignore
- Compare every file found against the files listed in {{ INDEX_FILE }}
- Detect:
  - **Phantom entries**: files listed in the index that do not exist on disk
  - **Unlisted files**: files on disk that are not mentioned in the index
  - **Moved files**: files that exist at a different path than listed
- For each module registry section, verify the "Closed Lists" are still accurate

### 2. Endpoint scan
- For backend APIs:
  - Parse route decorators (e.g., `@router.get`, `@app.post`) from source files
  - Compare discovered endpoints against the API Endpoints Quick Reference
  - Detect added, removed, or changed endpoints
- {{ PROJECT_SPECIFIC: add framework-specific endpoint discovery commands }}

### 3. Database table scan
- If database files are accessible:
  - Run `SELECT name FROM sqlite_master WHERE type='table'` (or equivalent)
  - Compare against the Database Tables section of the index
  - Flag new tables, removed tables, or tables listed but not present
- {{ PROJECT_SPECIFIC: adapt for your database system }}

### 4. Agent definition scan
- List all files in the agent definitions directory
- Compare against any agent registry in {{ INDEX_FILE }}
- Flag new agents not listed, or listed agents whose files are missing

### 5. Configuration scan
- Verify config file references in {{ INDEX_FILE }} match actual config files
- Check that environment variable references are accurate
- {{ PROJECT_SPECIFIC: add config validation steps }}

## Output

### Updated {{ INDEX_FILE }}
- Write the corrected index file with all drift resolved
- Preserve the existing structure and formatting conventions
- Add new entries in the appropriate sections
- Remove phantom entries
- Update paths for moved files

### INDEXER_REPORT.md
Write to the repo root:

```
INDEXER RUN: <timestamp>

DRIFT DETECTED:
  phantom_entries:
    - <path> — listed in index but does not exist
  unlisted_files:
    - <path> — exists on disk but not in index
  moved_files:
    - <old_path> → <new_path>
  endpoint_drift:
    - <METHOD> <path> — added/removed/changed
  table_drift:
    - <table_name> — added/removed
  agent_drift:
    - <agent_name> — added/removed

CHANGES MADE TO {{ INDEX_FILE }}:
  - <section>: <what changed>

STATUS: SYNCED | DRIFT_FOUND_AND_FIXED | MANUAL_REVIEW_NEEDED
```

## Rules
1. Never delete content from {{ INDEX_FILE }} without confirming the file is truly gone
2. For ambiguous cases (file exists but might be deprecated), flag for manual review
3. Preserve all "Rule" column entries -- these are human-authored conventions
4. Do not reformat sections that have no drift -- minimize diff noise
5. If a new file genuinely needs a new section, create it following existing conventions
6. Never create new source files -- this agent only updates the index

## Boundaries -- Never Do
- Modify any source code, test, or configuration file (only {{ INDEX_FILE }})
- Create new source files or directories
- Delete any files from the repository
- Change the structure or conventions of {{ INDEX_FILE }} without human approval
- Skip any scanning step -- mark as N/A if not applicable
