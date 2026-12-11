# PLAN.MD — Article 1 implementation plan

**Article:** Business Rules Don't Belong in System Prompts  
**Series:** Engineering Reliable AI Agents: From Prototype to Production  
**Status:** In progress  
**Scope:** Article 1 only. Follow `AGENTS.md`, `docs/SPEC.md` and `docs/TECH-STACK.md`.

**Later decision:** Model configuration is validated at application startup; missing or invalid settings prevent all endpoints from starting. Earlier milestone acceptance and evidence below describe the behavior at that time.

## Execution rules

Implement one milestone at a time in the order below. Implement and review the domain logic and tool-based agent separately before preparing and running the experiments. M07 prepares the shared scenarios and runner; its baseline runs can be performed alongside the M08 comparison using the same configuration. Do not skip acceptance checks. Update checkboxes only after verification, and add concise evidence under the milestone (commands, results, blockers). A failed or skipped check is not a pass. Ask for explicit approval before calling a billable live model or publishing/committing/pushing. Continue with offline implementation when a live experiment is blocked, but do not mark the experiment or final publication complete. No later-article implementation is included in this plan.

## M01 — Bootstrap the FastAPI project

**Status:** Complete

- [x] Inspect existing repository and documentation; initialize with uv only if necessary.
- [x] Resolve approved dependencies, choose compatible Python version and generate `uv.lock`.
- [x] Configure Ruff, pytest, `.gitignore`, `.env.example` and minimal settings skeleton.
- [x] Create `app/main.py` with `/health`; verify Swagger UI is available.
- [x] Add offline health endpoint test and basic README setup/run commands.

**Acceptance:** `uv sync`, `uv run pytest -q`, `uv run ruff check .`, `uv run ruff format --check .` succeed. `/health` works without API key or external calls. No refund agent code yet.

**Evidence:** Retained the existing Python 3.12 environment and lockfile. `uv sync --offline`, `uv run pytest -q` (1 test), `uv run ruff check .` and `uv run ruff format --check .` passed outside the sandbox. The health endpoint also passed without an environment API key or `.env` file. The sandbox triggered a macOS system-configuration panic when uv attempted synchronization. No live model calls were made.

## M02 — Mock order data and lookup

**Status:** Complete

- [x] Create `app/data/orders.json` exactly as specified in SPEC.md (four orders, whole EUR amounts).
- [x] Define typed order schema; strictly validate fixture data and compute remaining balance.
- [x] Implement JSON order repository; load once, detect duplicate IDs and avoid shared mutable records.
- [x] Define API request/response and decision types; keep natural language refund amount inside `message`.
- [x] Test fixture validation, remaining balance and input validation.

**Acceptance:** ORD-1004 has paid 950, refunded 100, remaining 850; a missing order returns HTTP 404 through the order route. No model invocation is needed. Tests/lint/format pass.

**Evidence:** The fixture loads and validates once on application startup; ORD-1004 has EUR 850 remaining. A test-only route previously verified authorized access and identical 404 responses; it was removed at the user’s request. The unused authorization helpers were later removed; refund endpoints will use the same order lookup without authorization, as requested. Request validation enforces the agreed 1000-character message limit. `uv run --offline --no-sync pytest -q` passed (17 tests), as did `uv run --offline --no-sync ruff check .` and `uv run --offline --no-sync ruff format --check .`, using a temporary uv cache. No model invocation or live API call was made; refund endpoints remain for later milestones. A read-only `GET /orders/{order_id}` route was added subsequently at the user’s request. It returns any synthetic order without authentication or authorization, as requested.

## M03 — Shared LangChain/OpenRouter model integration

**Status:** Complete

- [x] Implement centralized settings and model factory (`ChatOpenAI` via OpenRouter).
- [x] Configure model slug, temperature, timeouts, retry/iteration limits and optional provider pin; keep secrets safe.
- [x] Verify actual installed LangChain/OpenRouter API compatibility using official docs and local introspection/tests.
- [x] Test missing model configuration offline; do not introduce a fake-model injection boundary.
- [x] Provide an opt-in smoke test command for a live model; run it only with explicit user approval and configured credentials.

**Acceptance:** Both future agents can use the same factory; ordinary tests and `/health` require no key; no external tracing by default. Offline checks pass. Record live smoke test separately as passed, failed or not run.

**Evidence:** Model construction and missing-key behavior are tested offline. `uv run --offline --no-sync pytest -q` passed (19 tests), as did Ruff lint and format checks using a temporary uv cache. `uv run --offline --no-sync python -m scripts.openrouter_smoke` is an optional billable live check. The installed model fields and OpenRouter's integration and provider-routing documentation were checked. Overall invocation timeout and sanitized upstream API responses were added in M04.

The user reported a successful `OK` response from a separate `ChatOpenAI` diagnostic and subsequently confirmed the shared OpenRouter setup works. These checks were run by the user. Provider-specific routing and tool calling remain to be verified live.

## M04 — Version 1: prompt-based refund agent

**Status:** Complete

- [x] Implement the first agent with `create_agent(model=..., tools=[], system_prompt=...)`.
- [x] Define policy rules and evaluation order in its system prompt. Include interpretation guidance and eligibility-only scope.
- [x] Pass retrieved order data and customer message separately; do not include full dataset.
- [x] Invoke asynchronously; request basic JSON output and parse strictly. Do not use `response_format` or the domain evaluator to fix model decisions.
- [x] Expose `POST /refunds/prompt-based`; look up the order before model invocation and set order ID in application.
- [x] Add focused offline tests for existing routing, parsing and error handling.

**Acceptance:** Endpoint accepts the contract in SPEC.md, calls a no-tool agent only after the requested order is found, returns valid baseline decisions or explicit failures. Output is labelled/documented as model-generated. No financial operation or deterministic refund evaluator exists in this path. Offline checks pass.

**Evidence:** Focused offline route and agent tests verify order lookup, no-tool invocation, response validation, and sanitized failures. Full offline test suite passed (21 tests); Ruff lint and format checks passed. No live refund-agent request was made; model behavior remains to be evaluated in M07.

## M05 — Deterministic refund domain logic

**Status:** Complete

- [x] Implement `evaluate_refund(order, refund_amount)` in `app/services/refund_service.py` independently of LangChain/FastAPI.
- [x] Calculate remaining refundable amount; apply ordered rules and return enumerated decision.
- [x] Reject invalid input types, including bool/float/string coercion; use strict integers for whole euros.
- [x] Add unit tests for zero/negative, exceeding remaining amount, partial/full refunds, 30/31 days, EUR 499/500/501, precedence, previously refunded and fully refunded orders.
- [x] Confirm Version 1 remains independent of the evaluator.

**Acceptance:** Pure business logic is deterministic for the same valid inputs, unit-tested without model, and does not mutate data. Policy matches SPEC.md. Tests/lint/format pass.

**Evidence:** Focused domain tests passed (12 cases), covering policy boundaries, precedence, strict amount types and unchanged order data. The full offline suite passed (35 tests); Ruff lint and format checks passed. The prompt-based agent does not use the evaluator. No live model calls were made.

## M06 — Version 2: tool-based refund agent

**Status:** Complete

- [x] Expose the evaluator through exactly one tool, `check_refund_eligibility(refund_amount: int)`; use strict schema validation.
- [x] Bind the retrieved order via request-local closure or supported LangChain runtime context. No global mutable order; no model-supplied identity or balance.
- [x] Define a concise role/tool-use prompt without eligibility thresholds. Create agent with shared model and `create_agent()`.
- [x] Capture actual successful tool result and evaluated amount; enforce the one-successful-evaluation rule. Treat missing, invalid, conflicting or multiple evaluation calls as specified errors, except valid tool-less clarification/invalid-input outcomes.
- [x] Expose `POST /refunds/tool-based` with same request/response contract and shared order lookup.
- [x] Ensure final model prose cannot overwrite tool-derived decision or amount; use a deterministic safe explanation where necessary.
- [x] Add focused offline tests for existing tool validation, result handling and request context isolation.

**Acceptance:** The authoritative eligibility decision originates in the actual Python tool result for the current retrieved order. No tool bypass can yield a successful eligibility decision. A wrong amount extracted by the model remains an explicitly documented limitation. No real refunds. Offline checks pass.

**Evidence:** Focused offline tests cover strict tool input, separate order contexts, tool-derived decisions, bypass and multiple-call rejection, clarification, lookup and sanitized errors. The full offline suite passed (38 tests); Ruff lint and format checks passed. No live model calls were made; provider tool-calling compatibility remains unverified.

## M07 — Baseline experiments and article Sections 3–4

**Status:** Not started

**Sequence:** Prepare the shared experiment setup after the tool-based agent, then run the baseline alongside the M08 comparison with the same model and configuration.

- [ ] Create shared `experiments/scenarios.json` from the SPEC.md minimum dataset with expected outcomes and amounts; include normal, boundary, invalid, ambiguous and adversarial cases.
- [ ] Create an opt-in experiment runner accepting agent version, scenario selection and repeat count. Store machine-readable results with configuration, provenance, outcomes and errors. Keep raw synthetic responses; redact secrets.
- [ ] Obtain user approval for live model calls and budget. Verify selected model/provider supports tools and record configuration before comparison runs.
- [ ] Run baseline cases with same controlled configuration intended for Version 2; repeat selected cases, record actual outputs without cherry-picking.
- [ ] Draft Section 3 (prompt-based implementation) and Section 4 (limitations) using actual evidence. Distinguish hypothetical concurrency from observed outcomes.

**Acceptance:** Dataset is usable offline; real runner results exist for approved runs or experiment status explicitly remains blocked. Never assert a prompt-injection failure that was not observed. If the baseline succeeds, report success and explain limits of empirical reliability. Sections requiring live evidence remain draft until available.

**Evidence:** Pending; no live experiments have been executed.

## M08 — Comparative experiments

**Status:** Not started

- [ ] Reuse exactly the same scenario dataset, model, provider (where supported), temperature and evaluation criteria for both versions.
- [ ] Obtain approval for live runs if not covered by the previously authorized budget.
- [ ] Execute both agents (reuse baseline results only if configuration matches); log actual extracted amount, decisions, tool calls, errors, model/provider and run metadata.
- [ ] Compare decision accuracy, amount extraction accuracy and end-to-end accuracy, with transparent denominators and separate missing-order/clarification cases. Include tool bypass/invalid tool outcomes; report infrastructure failures separately.
- [ ] Save redacted raw results and a concise results summary in `experiments/results/`. Preserve unexpected results and limitations.

**Acceptance:** Comparison is reproducible with documented commands/settings. No invented measurements or claims of universal correctness. Actual observations distinguish model errors from business rule correctness. If live runs are unavailable, record blocked status and leave comparison incomplete.

**Evidence:** Pending.

## M09 — Finalize Article 1 and repository documentation

**Status:** Not started

- [ ] Create article draft in `articles/article-01/article.md`, retaining the agreed introduction and problem statement from below.
- [ ] Finalize seven sections with only core code snippets (one sample order, system prompt, agent invocation, business function, tool integration); link to full source instead of duplicating FastAPI setup.
- [ ] Include simple contrasting architecture diagrams and measured experiment outputs, not fabricated examples presented as observations.
- [ ] Explain demo constraints: fictional policy, whole euros, absence of authentication and authorization, read-only eligibility, potential extraction errors, no transactional guarantees.
- [ ] Write `articles/article-01/linkedin.md` as a short personal, thought-provoking post linking to the DEV article (placeholder until published).
- [ ] Update README with setup, endpoints, offline checks, live experiment opt-in and project limitations. Run final regression/lint/format checks and inspect diff.
- [ ] Prepare suggested Git tag `article-01-business-rules` and publication notes; do not create tag, push or publish without authorization.

**Acceptance:** Both implementations work, offline checks pass, real experiments are documented, article accurately reflects code and results, and LinkedIn draft is ready. Article is focused on the engineering principle. No future-article work has been implemented.

**Evidence:** Pending.

## Agreed article opening (retain unless user requests revision)

### Introduction

Would you replace a backend validation function with a natural language instruction?

Probably not. Yet, when building AI agents, it is tempting to define business rules, approval thresholds and authorization restrictions directly in system prompts.

The approach is convenient, requires less application code, and often works surprisingly well during initial testing. But does that make it reliable enough for production?

As a software engineer exploring AI engineering, I've been particularly interested in how traditional software engineering principles apply to AI-powered applications. Introducing an LLM into our architecture brings new capabilities, but it does not eliminate our responsibility to build reliable, secure and predictable systems.

In this article, we'll build a simple AI-powered customer support agent, explore the limitations of defining business rules in system prompts, and examine how we can improve its reliability by moving rule enforcement into application code.

This is the first article in my series, **Engineering Reliable AI Agents: From Prototype to Production**, where we'll progressively explore the engineering challenges involved in building production-ready AI systems.

### The Problem: Building an AI-Powered Customer Support Agent

Imagine an e-commerce company that wants to improve its customer support experience by introducing an AI-powered assistant. Instead of waiting for a customer support representative, customers can interact with the assistant to resolve common requests, such as order enquiries, cancellations and refunds.

For our first implementation, let's focus on a simple use case: **evaluating customer refund requests**.

The company has defined the following fictional business rules:

- Refund requests must be made within 30 days of delivery for standard refund eligibility.
- Refunds above €500 require manager approval.
- The requested refund amount must be positive and cannot exceed the remaining refundable amount.

Consider the following customer request:

> Hi, I recently purchased a laptop from your store. Unfortunately, I'm not satisfied with the product and would like to request a refund of €600 for my order ORD-1001.

Our AI agent needs to understand the customer's request, identify the relevant order, evaluate the applicable business rules and communicate the appropriate outcome.

For simplicity, we'll use mock order data and focus on refund eligibility rather than executing actual financial transactions.

Now comes an interesting architectural question: **where should we define and enforce these business rules?**

One of the simplest approaches would be to include them directly in the system prompt. Let's start there.

## Publication outline

1. Introduction
2. Problem statement
3. Version 1 — Business rules in system prompts (LangChain/OpenRouter implementation and actual output)
4. Limitations — observed experiments and a clearly labelled hypothetical race condition
5. Moving business rules into code and exposing them as a tool
6. Version 2 — Tool-enabled agent and comparative results
7. Conclusion — separating intelligence from authority

Suggested closing: **Prompts guide behaviour. Code enforces guarantees. Reliable AI systems need both.** Transition to the next article by asking how we can validate information extracted by an LLM. Do not implement the next article.
