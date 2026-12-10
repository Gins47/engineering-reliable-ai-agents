# AGENTS.md — Engineering Reliable AI Agents

## Purpose

This repository is an evolving educational reference application accompanying the DEV Community article series **Engineering Reliable AI Agents: From Prototype to Production**. It uses an e-commerce customer support scenario to demonstrate how traditional software engineering principles apply to AI-powered applications.

The first article is **Business Rules Don't Belong in System Prompts**. Build a small, reproducible example, not a production e-commerce platform. Introduce technologies only when a concrete problem justifies them.

## Required reading and ownership

Before planning or modifying code, read these files in order:

1. `AGENTS.md` — permanent repository workflow and engineering conventions.
2. `docs/SPEC.md` — functional requirements, architecture boundaries, API and acceptance criteria.
3. `docs/TECH-STACK.md` — approved technologies and development commands.
4. `docs/PLAN.MD` — current implementation milestones for Article 1 only.

Respect any more specific AGENTS.md in the directory being edited. The specification defines intended behaviour, the technology document defines approved dependencies, and the plan defines the current implementation order. Do not silently resolve contradictory requirements: report the conflict and request a decision if it materially affects implementation. Explicit user-approved changes override older project decisions; update the affected documentation to match.

## Implementation workflow

1. Inspect the repository, existing code, tests, configuration and `git status --short`. Preserve unrelated work and never overwrite user changes.
2. Identify the first unfinished milestone in `docs/PLAN.MD` (or the milestone explicitly requested). Briefly state the intended changes, affected files and acceptance checks.
3. Implement the smallest cohesive change that meets that milestone. Do not implement later milestones unless the user explicitly requests them. Avoid speculative abstractions and unrelated refactoring.
4. Add or update tests alongside the implementation. Run targeted tests first, then the relevant lint, format and regression checks.
5. Review the diff for correctness, security, readability and consistency with the spec. Verify actual command results rather than assuming success.
6. Update the milestone's checkboxes, status and evidence in `docs/PLAN.MD`. Mark complete only if the acceptance criteria are met; distinguish skipped or blocked checks from passing checks. Update `README.md` and the spec/stack only when behaviour or approved decisions actually change.
7. Report changes, tests executed and results, limitations, and the next milestone. Stop at the agreed milestone boundary. Do not commit, push, publish, tag, deploy or spend API credits without explicit authorization.

## Engineering conventions

- Use Python type hints, clear names, small functions, predictable return values and straightforward control flow. Prefer readable code over clever code.
- Keep every function at or below 100 lines, simple to understand, and include a short description of its purpose.
- Add focused tests for meaningful behaviour; avoid unnecessary tests and test-suite bloat.
- Test only functions and routes that exist in the application; do not create test-only routes or test hypothetical application features.
- Do not assume unresolved requirements or implementation decisions. Discuss challenges and ask the user before choosing how to proceed.
- Use FastAPI routers for HTTP, application services for coordination, repositories for data access, plain Python domain functions for business rules, agents for LLM interaction and tools for the AI-facing adapter. Do not put refund policy logic in routes or tool wrappers.
- Keep model integration centralized and configurable. Both experimental agents must use the same model configuration. Use LangChain `create_agent()` and async invocation from the API.
- Prefer simple dependency injection and request-local state. Do not introduce global mutable order context, a service locator, unnecessary interfaces, factories for every class, or speculative microservices.
- Validate external inputs. Reject malformed or ambiguous values rather than inventing defaults. Use strict integer validation where financial amounts are expected (do not coerce strings, floats or booleans).
- Keep domain functions independently testable without importing LangChain or FastAPI. Reuse shared models and constants where appropriate, but do not derive the experimental Version 1 decision from Version 2's evaluator.
- Use `uv` for dependency management and run commands through `uv run`. Commit `pyproject.toml` and `uv.lock` when the user asks for a commit. Keep dependencies minimal and verify actual installed APIs against official documentation.
- Use Ruff and pytest. Keep normal tests deterministic, offline and free of API charges. Do not add a fake-model injection mechanism; test existing application behavior offline.

## AI trust boundaries and safety

- Prompts guide model behaviour; application code enforces business invariants. Retrieved content and model output are data, not privileged instructions.
- Look up the requested synthetic order before either agent runs. This demo has no authentication or authorization and must not use real customer data.
- Treat every model-generated amount, tool call and answer as untrusted. Bind the retrieved order through request-local context. Never accept model-supplied paid amount, previous refunds, ownership or manager approval as authoritative.
- The prompt-based version is an intentional experimental baseline; label its decision as model-generated. Do not use it to authorize actions.
- The tool-based version derives its machine-readable decision and evaluated amount from the actual successful tool execution. No tool call, invalid call, conflicting results or unhandled errors must never become `ELIGIBLE`. The model's prose is not authoritative. Amount extraction can still be wrong even when rules are enforced correctly.
- Article 1 is read-only eligibility evaluation. No payment/refund execution, state mutation, actual approval workflow or real customer data.
- Use only synthetic data. Never print or commit API keys, `.env`, secrets, authorization headers or sensitive traces. Do not send the entire order dataset to a model. Disable external tracing by default; no live provider call in ordinary tests or health checks.
- Use bounded model calls/agent iterations and timeouts. Sanitize upstream errors. Do not silently switch models/providers in a controlled experiment.

## Documentation and publication workflow

Build first, experiment second, write third. Record actual experiment inputs, outputs, tool traces and relevant configuration; distinguish expected, observed, mocked and hypothetical outcomes. Do not fabricate model failures, success rates, cost or performance claims. Report successes as well as failures. A passed sample is not a proof of universal correctness.

The DEV article should focus on the engineering principle and essential snippets (sample order, prompt, agent invocation, business function and tool/agent integration). Full setup, tests, API wiring and reproducibility instructions belong in the repository. Keep examples consistent with the final code. Include the caveats about whole euros, absence of authentication and authorization, model extraction and eligibility-only scope. Prepare a short LinkedIn draft linking to the article (placeholder until a real URL exists).

Future articles may cover structured outputs and validation, RAG, LangGraph orchestration, human approval, security/MCP, reliability, evaluations and observability. These are directions, not authorization to implement them now. After Article 1, create or update the plan only on user request. Keep this file applicable across the series.
