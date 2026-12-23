FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /usr/local/bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
COPY src/ ./src/
RUN uv sync --locked --group dev --no-cache
COPY tests/ ./tests/

CMD ["uv", "run", "--no-sync", "pytest", "-q"]
