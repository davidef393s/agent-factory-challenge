Read the requirements from `wave3/AGENT_PROMPT.md`. If it references spec files in `wave3/specs/`, read those too. If it references `wave3/contracts/schemas.py`, read that too.

Then implement ALL the requirements following the patterns documented in `CLAUDE.md`:
1. Plan what needs to change
2. Edit/create files under `app/` only
3. Run `uv run ruff check app/ --extend-select S` and fix any violations
4. Run `uv run pytest smoke_test.py -v` to verify no regression
5. Run a quick integration test to validate your changes work
6. `git add` the changed files, commit with `git commit -m "feat(wave3): <description>"`, then `git push`

IMPORTANT: Do NOT modify any files in `.claude/`, `CLAUDE.md`, `examples/`, or `wave*/`. Only modify files under `app/` and `pyproject.toml` if dependencies are needed.
