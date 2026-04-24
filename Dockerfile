FROM python:3.13-slim AS builder

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable


FROM python:3.13-slim

WORKDIR /app

RUN groupadd --gid 1000 bot && \
    useradd --uid 1000 --gid bot --shell /bin/bash bot

COPY --from=builder --chown=bot:bot /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH"
ENV HF_HOME="/app/.cache/huggingface"

RUN mkdir -p /app/.cache/huggingface && chown -R bot:bot /app/.cache

USER bot

CMD ["python", "-m", "singleton"]
