# Singleton

AI agent sandbox for learning and experimentation.

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager
- Discord bot token
- [Ollama](https://ollama.ai/) running locally

## Setup

1. Clone the repository
2. Copy environment template:
   ```bash
   cp .env.example .env
   ```
3. Add your Discord bot token to `.env`
4. Install and start Ollama:
   ```bash
   # macOS
   brew install ollama
   ollama serve

   # Pull the default model
   ollama pull llama3.2
   ```
5. Install dependencies:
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
| `LLM_PROVIDER` | No | `ollama` | LLM backend (`ollama` or `bedrock`) |
| `OLLAMA_HOST` | No | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | No | `llama3.2` | Ollama model to use |
