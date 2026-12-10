# TECH-STACK.md — Technology decisions

## Approved stack for Article 1

| Area | Technology | Rationale |
|---|---|---|
| Runtime | Python 3.12 (proposed baseline) | Modern typing, stable runtime and broad package support |
| Dependencies | uv, pyproject.toml, uv.lock | Reproducible environments |
| HTTP | FastAPI, Uvicorn | Async endpoints and built-in Swagger UI |
| API/data validation | Pydantic v2, pydantic-settings | Strict request, fixture and tool argument validation; environment-based configuration |
| Agent framework | LangChain, `langchain.agents.create_agent` | Common interface for both approaches; automatic tool loop |
| Model integration | `langchain-openrouter`, `ChatOpenRouter` | Configurable OpenRouter models and routing |
| Domain logic | Plain Python | Independently testable, no agent framework dependency |
| Persistence | Read-only JSON, Python standard library | Minimal reproducible fixtures |
| Tests | pytest, pytest-asyncio, httpx | Offline unit and API integration tests |
| Style | Ruff | Lint and format |
| Version control | Git/GitHub | Source, experiment evidence and article snapshots |
| Publication | DEV Community, LinkedIn | Article and short companion post |

Use a compatible LangChain 1.x release and the dedicated OpenRouter integration; verify the exact package/API versions at setup, then lock resolved dependencies. The OpenRouter integration is documented as beta, so do not assume future versions are backward compatible. Do not invent exact version pins. Avoid direct OpenAI SDK/Agents SDK or alternative model adapters unless a documented compatibility blocker requires user approval. Transitive dependencies are fine; declare direct imports as direct dependencies as appropriate.

## Local setup (for the bootstrap milestone)

For a new repository only, run from its root; do not reinitialize existing project files or discard the provided docs.

```bash
uv init --python 3.12
uv add fastapi 'uvicorn[standard]' pydantic pydantic-settings langchain langchain-openrouter
uv add --dev pytest pytest-asyncio httpx ruff
uv sync
```

Remove any unnecessary generated example entry point only if it was created by this initialization and is not user work. Configure Ruff and pytest in `pyproject.toml`. Use a consistent line length (proposed: 100). Commit the lockfile when authorized. CI is not required for Article 1; keep checks locally reproducible.

```bash
uv run uvicorn app.main:app --reload
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

Local endpoints: `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/docs`. Bind locally for the demo. Avoid exposing the simulated identity endpoint publicly.

## Configuration

Provide a `.env.example` with placeholders. Keep real `.env` files, virtual environments, caches and raw private logs out of Git. Do not require a live API key to import the app, run offline tests, or respond to `/health`. Resolve model configuration lazily or inject a fake model for tests. Fail clearly when a live model is requested but not configured.

```dotenv
OPENROUTER_API_KEY=
LLM_MODEL=openai/gpt-6-luna
LLM_TEMPERATURE=0
LLM_PROVIDER=
LLM_TIMEOUT_SECONDS=30
LLM_MAX_RETRIES=0
AGENT_RECURSION_LIMIT=12
```

The model is an initial configurable candidate, not a guarantee of availability. Verify that the chosen model/provider supports tool calling and temperature before real runs. A provider may be left unspecified for exploratory use; for controlled comparisons select one supported provider, disable provider fallback and avoid model fallback. If routing cannot be controlled, record that limitation. Timeouts/recursion limits above are initial implementation defaults, not measured requirements; enforce a bounded overall invocation as well as a per-call timeout. Use the same values for both agents.

Use `SecretStr` or equivalent secret-safe handling. Centralize configuration in `app/core/config.py` and model construction in `app/core/llm.py`. Temperature belongs to the chat model, not `create_agent()`. Example integration shape (verify against locked package):

```python
from langchain_openrouter import ChatOpenRouter
from langchain.agents import create_agent

model = ChatOpenRouter(model=settings.llm_model, temperature=settings.llm_temperature)
agent = create_agent(model=model, tools=[], system_prompt=SYSTEM_PROMPT)
```

The actual model factory must pass the configured secret safely, configure supported timeout/retry/routing parameters and avoid accidental network calls during construction/tests. Use `openrouter_provider` for provider routing with `allow_fallbacks=False` and `require_parameters=True` during controlled comparisons; use a verified provider identifier when pinning. Never send unsupported parameters merely to preserve a sample. Use `await agent.ainvoke(...)` in async request handlers. Use request-local context or closures for tool dependencies. The `@tool` decorator alone does not ensure model arguments are correct.

## Proposed module layout

```text
engineering-reliable-ai-agents/
├── AGENTS.md
├── docs/
│   ├── SPEC.md
│   ├── PLAN.MD
│   └── TECH-STACK.md
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── dependencies.py
│   │   └── routes/refunds.py
│   ├── agents/
│   │   ├── prompt_based_agent.py
│   │   └── tool_based_agent.py
│   ├── tools/refund_tools.py
│   ├── services/refund_service.py
│   ├── repositories/order_repository.py
│   ├── schemas/
│   │   ├── order.py
│   │   └── refund.py
│   ├── core/
│   │   ├── config.py
│   │   └── llm.py
│   └── data/orders.json
├── tests/
├── experiments/
│   ├── scenarios.json
│   └── results/
├── articles/article-01/
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

Add Python package `__init__.py` files where needed. Create directories and modules only when the current milestone uses them. Small changes to layout are acceptable if responsibilities remain clear; document material changes. Keep live experiment scripts outside normal pytest discovery. Keep article drafts under `articles/`, project documentation under `docs/`.

## Deferred technologies — not approved for current implementation

Potential later additions: LangChain structured outputs, LangChain retrieval, PostgreSQL/pgvector, hybrid search/re-ranking, explicit LangGraph `StateGraph`, durable checkpoints, human approval, MCP, transactional persistence/idempotency, Langfuse and evaluation tooling. No Docker, Redis, frontend, CI/CD infrastructure or cloud deployment for Article 1. Do not install these packages or scaffold features in anticipation of later articles.

## Official reference material

- LangChain agents: https://docs.langchain.com/oss/python/langchain/agents
- LangChain tools and runtime context: https://docs.langchain.com/oss/python/langchain/tools
- OpenRouter LangChain integration: https://openrouter.ai/blog/tutorials/langchain-chatopenrouter-setup/
- OpenRouter provider selection: https://openrouter.ai/docs/guides/routing/provider-selection
- OpenRouter model catalog: https://openrouter.ai/models
- FastAPI: https://fastapi.tiangolo.com/
- uv: https://docs.astral.sh/uv/
- Pydantic: https://docs.pydantic.dev/
- pytest: https://docs.pytest.org/
- Ruff: https://docs.astral.sh/ruff/

Prefer these official sources over older tutorials. Validate against the installed versions before changing the implementation.
