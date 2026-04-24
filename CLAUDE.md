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
8. **Docs stay current** — Update CLAUDE.md when adding/changing: setup steps, environment variables, dependencies, or architecture

## Getting Started

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env with your DISCORD_TOKEN and other settings
```

### 2. Start dependencies

The agent requires PostgreSQL, ChromaDB, and Ollama. Start them via Docker Compose:

```bash
docker compose up -d postgres chromadb ollama
```

**VS Code**: Run task "Start Dependencies" (Ctrl+Shift+P → Tasks: Run Task)

### 3. Pull Ollama model (first time only)

```bash
docker compose exec ollama ollama pull llama3.2
```

### 4. Apply database migrations (first time only)

```bash
docker compose exec -T postgres psql -U singleton -d singleton < migrations/001_create_messages.sql
```

### 5. Run the agent

```bash
uv run python -m singleton
```

**VS Code**: Press F5 to launch "Run Agent" (automatically starts dependencies first)

### Alternative: Full Docker deployment

To run everything in containers including the agent:

```bash
docker compose up -d
```

**VS Code**: Run task "Start All (Docker)"

To stop all services: `docker compose down` or VS Code task "Stop All"

## Commands

```bash
uv run python -m singleton                              # Start agent
uv run ruff check src tests && uv run mypy src          # Lint + type check
uv run ruff format src tests                            # Format code
uv run pytest                                           # Run tests
```

## Architecture

- **Entry**: `python -m singleton` runs `__main__.py`
- **Config**: `Settings` class via pydantic-settings, auto-loads `.env`
- **LLM**: Protocol-based abstraction in `llm/`; factory selects provider via `LLM_PROVIDER`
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
| `POSTGRES_PASSWORD` | Yes | - |
| `COMMAND_PREFIX` | No | `!` |
| `LOG_LEVEL` | No | `INFO` |
| `LLM_PROVIDER` | No | `ollama` |
| `OLLAMA_HOST` | No | `http://localhost:11434` |
| `OLLAMA_MODEL` | No | `llama3.2` |
| `AWS_REGION` | No | `us-east-1` |
| `BEDROCK_MODEL` | No | `anthropic.claude-3-5-sonnet-20241022-v2:0` |
| `POSTGRES_URL` | No | `postgresql://singleton:${POSTGRES_PASSWORD}@localhost/singleton` |
| `CHROMA_HOST` | No | `http://localhost:8000` |
| `MEMORY_ENABLED` | No | `true` |
| `MEMORY_CONTEXT_LIMIT` | No | `10` |
| `EMBEDDING_MODEL` | No | `all-MiniLM-L6-v2` |

## Adding New Features (TDD Workflow)

1. **Write failing test** for the new feature in `tests/`
2. Run `uv run pytest` to confirm test fails
3. **Implement minimum code** to make test pass
4. Run `uv run pytest` to confirm test passes
5. **Refactor** if needed, keeping tests green
6. Run `uv run ruff check src tests && uv run mypy src` before committing