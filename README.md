# Engineering Reliable AI Agents

An educational reference application for the series *Engineering Reliable AI Agents:
From Prototype to Production*. The first example will compare two ways to evaluate
synthetic refund requests. See [the specification](docs/SPEC.md) for the scope.

## Local setup

Install Python 3.12 and [uv](https://docs.astral.sh/uv/), then run:

```bash
uv sync
uv run uvicorn app.main:app --reload
```

Visit `http://127.0.0.1:8000/health` for liveness and
`http://127.0.0.1:8000/docs` for the API documentation. The health endpoint does not
require an API key or contact a model provider.

Run the offline checks with:

```bash
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

For later model integration, copy `.env.example` to `.env` and configure the local
OpenRouter key. Never commit `.env`. To inspect the configured key's OpenRouter
usage, run `uv run python scripts/openrouter_usage.py`.
