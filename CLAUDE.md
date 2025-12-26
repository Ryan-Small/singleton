# Singleton

AI agent sandbox for learning and experimentation.

## Constitution

These principles guide all development decisions:

1. **Tests first** — Write failing tests before implementation
2. **Simple over clever** — Prefer readable code over abstractions; avoid premature optimization
3. **Type everything** — All functions have type hints; strict mypy compliance
4. **Config via environment** — No hardcoded values; all config through env vars
5. **Observable by default** — Log all significant events with structured JSON
6. **Fail fast, fail loud** — Validate early; raise specific exceptions with context
7. **Small, focused changes** — One concern per commit; minimal diffs

## Commands

```bash
uv run python -m singleton                              # Start agent
uv run ruff check src tests && uv run mypy src          # Lint + type check
uv run ruff format src tests                            # Format code
uv run pytest                                           # Run tests
```

## Key Files

| File | Purpose |
|------|---------|
| `src/singleton/__main__.py` | Entry point, logging setup |
| `src/singleton/agent.py` | Agent creation and event handlers |
| `src/singleton/config.py` | Settings class with env var loading |
| `tests/conftest.py` | Shared pytest fixtures |

## Architecture

- **Entry**: `python -m singleton` runs `__main__.py`
- **Config**: `Settings` class via pydantic-settings, auto-loads `.env`
- **Logging**: structlog JSON to stdout, level via `LOG_LEVEL` env var
- **Shutdown**: SIGTERM/SIGINT handlers for graceful exit

## Code Conventions

### Python
- Type hints required on all function signatures
- Use `structlog.get_logger()` for logging, not `print()`
- Config access via dependency injection, not global imports
- Async functions for Discord event handlers

### Naming
- Files: `snake_case.py`
- Classes: `PascalCase`
- Functions/variables: `snake_case`
- Constants: `UPPER_SNAKE_CASE`

### Testing (TDD)
- **Write tests first**, then implement to make them pass
- Test files: `test_<module>.py`
- Test classes: `Test<ClassName>`
- Use `monkeypatch` to isolate env vars in config tests
- Fixtures in `conftest.py` for reusable test setup

## Git

- Commits: `type(scope): description`
- Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`
- Branch from main, squash merge PRs

## Environment Variables

| Variable | Required | Default |
|----------|----------|---------|
| `DISCORD_TOKEN` | Yes | - |
| `COMMAND_PREFIX` | No | `!` |
| `LOG_LEVEL` | No | `INFO` |

## Adding New Features (TDD Workflow)

1. **Write failing test** for the new feature in `tests/`
2. Run `uv run pytest` to confirm test fails
3. **Implement minimum code** to make test pass
4. Run `uv run pytest` to confirm test passes
5. **Refactor** if needed, keeping tests green
6. Run `uv run ruff check src tests && uv run mypy src` before committing