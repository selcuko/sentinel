# Contributing

Sentinel is a framework, not a product. Contributions that improve the
scaffolding, prompts, or patterns are welcome. Contributions that add
project-specific content belong in your own project, not here.

## Adding a new hook check

1. Create `enforcement/hooks/checks/your_check.sh`
2. The script must accept a sentinel.yaml path as its first argument
3. Parse your configuration section from sentinel.yaml using the same
   python3/yaml pattern as existing checks
4. Check only the staged diff (`git diff --cached`), not the full tree
5. Exit 0 if clean, exit 1 with a clear error message if violations found
6. Add configuration schema to `config/sentinel.example.yaml`
7. Document the failure class it prevents in the check's header comment
8. Add an example entry to `enforcement/templates/LESSONS_LEARNED.md`

## Adding a new transport adapter

1. Create `simulation/adapters/your_transport.py`
2. Implement the `FakeSource` abstract base class from `simulation/pattern/fake_source.py`
3. Handle missing dependencies with a clear ImportError message
4. Add usage documentation at the top of the file (see existing adapters)
5. Add to `simulation/README.md` transport adapter section

## Adding audit prompt variants

The current prompts are opinionated toward one model family per lens.
If you find a prompt that works better for a specific family or domain,
open a PR with the variant in `audit/prompts/variants/`.

Name format: `{lens}_{family}_{domain}.md`
Example: `forensic_gemini_fintech.md`

Include a header noting what's different and why.

## Code style

- Shell scripts: bash, `set -e`, quote all variables
- Python: type hints, docstrings, no dependencies in pattern/ files
- Markdown: ATX headers, fenced code blocks, no trailing whitespace
- YAML: 2-space indent, comments explaining non-obvious fields

## What doesn't belong here

- Project-specific audit results (keep in your project)
- Project-specific LESSONS_LEARNED entries (use the template)
- Project-specific hook checks that can't be generalized
- Runtime dependencies beyond Python stdlib in pattern/ files
