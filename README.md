# Singleton

AI agent sandbox for learning and experimentation. Currently interfaces via Discord, with plans for RAG (ChromaDB) and local LLMs (Ollama).

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager
- Discord bot token

## Setup

1. Clone the repository
2. Copy environment template:
   ```bash
   cp .env.example .env
   ```
3. Add your Discord bot token to `.env`
4. Install dependencies:
   ```bash
   uv sync
   ```

## Development

Install dev dependencies:
```bash
uv sync --all-extras
```

Run the agent:
```bash
uv run python -m singleton
```

### Testing

```bash
uv run pytest
```

With coverage:
```bash
uv run pytest --cov=singleton --cov-report=html
```

### Linting

```bash
uv run ruff check src tests
uv run ruff format src tests
```

### Type checking

```bash
uv run mypy src
```

## Docker

Build:
```bash
docker build -t singleton .
```

Run:
```bash
docker run --env-file .env singleton
```

## Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DISCORD_TOKEN` | Yes | - | Discord bot token |
| `COMMAND_PREFIX` | No | `!` | Agent command prefix |
| `LOG_LEVEL` | No | `INFO` | Logging level |

## Project Structure

```
singleton/
├── src/singleton/      # Application source code
│   ├── __init__.py     # Package initialization
│   ├── __main__.py     # Entry point
│   ├── agent.py        # Agent setup and handlers
│   └── config.py       # Configuration management
├── tests/              # Test suite
├── Dockerfile          # Container definition
└── pyproject.toml      # Project configuration
```
