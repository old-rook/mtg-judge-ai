# MTG-Judge-AI — Technical Specification (SPEC)

**Status:** Approved
**Version:** 1.1
**Date:** 2026-11-28
**Companion document:** `PRD.md`  
**Architecture decision:** ADR-001 — Single Investigation Agent with Specialized Tools

---

## 1. Purpose

This specification translates the product requirements into a technical design and an implementation plan. It defines the system boundaries, data flow, service responsibilities, persistence model, API contracts, retrieval pipeline, agent execution model, quality strategy, and phase-by-phase implementation stories.

The design uses one bounded Investigation Agent over deterministic application services. It preserves a deterministic RAG path that can answer questions without agent orchestration.

## 2. Architecture principles

1. **RAG is the grounding foundation.** The model should retrieve current source material rather than rely on memorized rules.
2. **One Investigation Agent only.** Do not introduce autonomous Card, Rules, or Reasoning sub-agents for the initial architecture.
3. **Tools are deterministic application functions.** Each tool has a narrow responsibility, typed input/output, validation, bounded execution, and independent tests.
4. **Keep evidence domains separate.** Card identity/details, card rulings, and Comprehensive Rules are distinct source domains.
5. **Final answer generation is not a tool.** It is the final orchestrator/model step after evidence evaluation.
6. **Validate provenance and citations.** The model cannot create trusted source references.
7. **Bound all execution.** Steps, tool calls, retries, timeouts, context size, and outputs are configurable.
8. **Measure before optimizing.** Hybrid retrieval, reranking, and agent orchestration must be evaluated against a repeatable baseline.
9. **Provider boundaries are replaceable.** Keep model, embedding, and external API implementations behind interfaces.
10. **Approval gates matter.** Material architecture, dependency, data deletion, and cost decisions require user approval.

## 3. System context and high-level architecture

```mermaid
flowchart TB
    U[User] --> FE[Next.js / React UI]
    FE --> API[FastAPI API]
    API --> APP[Application / Conversation Service]
    APP --> ORCH[Question Orchestrator]
    ORCH -->|Deterministic path| RAG[RAG Pipeline]
    ORCH -->|Agentic path| AGENT[Single Investigation Agent]
    AGENT --> TOOLS[Allowlisted Tool Registry]
    TOOLS --> CARD[Card Identity / Details Service]
    TOOLS --> RULINGS[Card Rulings Service]
    TOOLS --> RULES[Rules Retrieval Service]
    TOOLS --> VERSION[Rules Version Service]
    RAG --> RULES
    CARD --> SCRY[Scryfall API]
    RULINGS --> SCRY
    RULES --> DB[(PostgreSQL + pgvector)]
    VERSION --> DB
    ORCH --> EVAL[Evidence Sufficiency + Citation Validation]
    AGENT --> EVAL
    EVAL --> GEN[Final Answer Generation]
    GEN --> API
    API --> FE
```

### 3.1 Logical layers

| Layer | Responsibilities |
|---|---|
| Presentation | Chat UI, message rendering, source citations, rules-version display, loading/error states |
| API | Request validation, response schemas, authentication/rate-limit integration if later required, API versioning |
| Application | Conversation handling, use-case orchestration, deterministic/agentic mode selection |
| AI/orchestration | Provider adapters, prompt assembly, tool-call loop, evidence evaluation, final answer generation |
| Domain services | Card identification, card details, card rulings, rules ingestion/retrieval, citation validation |
| Data | PostgreSQL entities, pgvector embeddings, caches, evaluation records, traces |
| External providers | Scryfall, LLM provider, embedding provider, approved rules source |

### 3.2 Deterministic and agentic execution modes

**Deterministic RAG mode:**

1. Validate question.
2. Identify card candidates using the card identification service.
3. Resolve ambiguity or return a clarification requirement.
4. Retrieve relevant card data/rulings as applicable.
5. Search the active rules index.
6. Build evidence context.
7. Generate answer.
8. Validate citations and return.

**Agentic mode:**

1. Initialize investigation state.
2. Ask the Investigation Agent to analyze the question and choose an allowed tool.
3. Validate and execute tool calls through the tool registry.
4. Add structured results to the evidence ledger.
5. Evaluate evidence sufficiency, relevance, and consistency.
6. Continue with a targeted tool call if needed and within limits.
7. Generate the final answer after the agent stops.
8. Validate citations and return answer plus permitted trace metadata.

The agentic path must reuse the same underlying services as deterministic RAG.

## 4. Proposed backend organization

The structure below is a logical proposal, not a requirement to create every directory immediately. Keep modules small and introduce them when their phase begins.

```text
backend/
  app/
    main.py
    core/
      config.py
      logging.py
      errors.py
    api/
      v1/
        chat.py
        health.py
        rules.py
    schemas/
      chat.py
      evidence.py
      cards.py
      rules.py
      agent.py
    domain/
      cards/
        identification.py
        details.py
        rulings.py
      rules/
        ingestion.py
        parser.py
        chunking.py
        retrieval.py
        versioning.py
      answers/
        generation.py
        citations.py
    application/
      chat_service.py
      question_orchestrator.py
      evidence_evaluator.py
    ai/
      providers/
      prompts/
      agent/
        investigation_agent.py
        tool_registry.py
        execution_limits.py
        trace.py
    infrastructure/
      database/
      repositories/
      scryfall/
      embeddings/
      cache/
    evaluation/
      dataset.py
      runner.py
      metrics.py
  tests/
    unit/
    integration/
    evaluation/
```

Frontend logical areas:

```text
frontend/
  app/
  components/
    chat/
    answer/
    evidence/
  lib/
    api/
    types/
```

Do not force this exact structure if the existing repository already has a sound convention. Prefer incremental changes over broad restructuring.

## 5. Core data model

The following entities are proposed. Exact columns, indexes, and migrations should be implemented with the relevant stories.

### 5.1 Rules documents and versions

**`rules_documents`**

- `id`
- `source_name`
- `source_uri` or source reference
- `rules_version`
- `published_at` (nullable if source does not provide it)
- `retrieved_at`
- `content_hash`
- `ingestion_status`
- `is_active_verified`
- `created_at`

Only one version should be treated as active and verified for a given rules corpus at a time. Activation should occur only after ingestion and validation succeed.

### 5.2 Rules chunks

**`rules_chunks`**

- `id`
- `document_id`
- `rule_number` (nullable for structural text without a numbered rule)
- `parent_rule_number`
- `heading`
- `subsection_path`
- `content`
- `token_count`
- `chunk_index`
- `embedding`
- `embedding_model`
- `metadata` (structured JSON for provenance and parser metadata)
- `created_at`

Preserve rule numbering and hierarchy. Avoid arbitrary chunk boundaries that separate a subrule from necessary parent context.

### 5.3 Card cache

**`cards_cache`**

- `id`
- `scryfall_id` (unique external identity)
- `oracle_id` (nullable)
- `name`
- `normalized_name`
- `oracle_text`
- `type_line`
- `mana_cost` (nullable)
- `colors` (structured)
- `raw_payload` (optional; avoid exposing wholesale to prompts)
- `fetched_at`
- `expires_at`

Cache only fields needed by the application. Respect Scryfall usage guidance and use a configurable TTL.

### 5.4 Card rulings cache

**`card_rulings_cache`**

- `id`
- `scryfall_id`
- `ruling_source_id` (if supplied)
- `published_at` (nullable)
- `comment`
- `fetched_at`
- `expires_at`

Keep rulings separate from card text and Comprehensive Rules chunks.

### 5.5 Evaluation cases and results

**`evaluation_cases`**

- `id`
- `question`
- `expected_answer` or expected outcome
- `relevant_source_refs`
- `category`
- `difficulty`
- `requires_clarification`
- `notes`
- `verified_by` / verification metadata
- `dataset_version`

**`evaluation_runs` / `evaluation_results`**

- run configuration and model/retrieval versions;
- case identifier;
- retrieved evidence IDs and ranks;
- generated answer and validated citations;
- metric scores and reviewer notes;
- latency and token/cost measurements.

Do not treat model-generated answers as ground truth.

### 5.6 Investigation traces and retention

**`agent_traces` / `agent_trace_events`**

- trace/request identifier;
- question/conversation identifier (as appropriate);
- event type and sequence;
- selected tool and validated arguments (redacted where needed);
- result evidence IDs and status;
- duration and retry count;
- evidence sufficiency outcome;
- stop reason;
- model/configuration metadata.

Do not store API secrets or unnecessary full prompts. Purge server-retained chat and trace records after seven days. Browser conversation history contains no more than five recent conversations and is controlled by the browser client.

## 6. API design

API paths and schemas are initial contracts; finalize exact naming during implementation and keep them versioned.

### 6.1 `POST /api/v1/chat`

Request:

```json
{
  "question": "What happens if Blood Moon is on the field with Urza's Saga?",
  "conversation_id": null,
  "mode": "rag"
}
```

Fields:

- `question`: required, trimmed, length-bounded string.
- `conversation_id`: optional identifier for follow-up context.
- `mode`: `rag` or `agent`; default should be deterministic `rag` until agentic release is enabled.

Response:

```json
{
  "conversation_id": "opaque-id",
  "answer": {
    "direct_answer": "Answer text",
    "explanation": "Explanation text",
    "limitations": []
  },
  "citations": [
    {
      "evidence_id": "evidence-id",
      "source_type": "comprehensive_rules",
      "label": "Rule 305.7",
      "source_version": "verified-version",
      "excerpt": "Retrieved supporting excerpt"
    }
  ],
  "rules_version": {
    "version": "verified-version",
    "status": "verified"
  },
  "investigation": {
    "mode": "rag",
    "trace_id": null,
    "status": "completed"
  }
}
```

The example values are illustrative only. Actual answer and citation values must come from retrieved evidence and validated output.

### 6.2 `GET /api/v1/health`

Return application and dependency status. Distinguish healthy, degraded, and unavailable dependencies. A missing optional database must not be reported as healthy if the active feature requires it.

### 6.3 `GET /api/v1/rules/version`

Return:

- active verified rules version, if any;
- source and retrieval metadata;
- ingestion status;
- freshness/status information;
- explicit unavailable state if no verified version exists.

### 6.4 Error contract

Use consistent structured errors, for example:

```json
{
  "error": {
    "code": "CARD_MATCH_AMBIGUOUS",
    "message": "More than one card may match the name.",
    "details": {
      "candidate_count": 2
    },
    "request_id": "opaque-id"
  }
}
```

Do not leak provider credentials, stack traces, internal prompts, or raw untrusted provider payloads.

## 7. Card identification and Scryfall services

### 7.1 Service boundaries

- `CardIdentificationService`: extract candidate mentions, normalize names, query/resolve Scryfall identity, and represent ambiguity.
- `CardDetailsService`: fetch normalized card details.
- `CardRulingsService`: fetch normalized card-specific rulings.
- `ScryfallClient`: transport, timeout, retry policy, response validation, and provider-specific behavior.

These are separate application services. They may share a Scryfall client and cache infrastructure.

### 7.2 Identification behavior

1. Extract candidate names from the question; do not pass every token to fuzzy lookup.
2. Apply conservative validation before external fuzzy matching.
3. Prefer exact/known-name matching where possible.
4. If multiple plausible matches remain, return candidates for clarification.
5. Distinguish `not_found`, `ambiguous`, `resolved`, and `provider_error`.
6. Preserve the chosen Scryfall identity in subsequent evidence records.

Regression fixtures must include ordinary words such as “can” and “will” to prevent false-positive card lookups.

## 8. Comprehensive Rules ingestion and RAG

### 8.1 Source ingestion

The source adapter must:

- load the official Wizards Comprehensive Rules source;
- check the official publication for a newer rules version before local ingestion;
- download a newer version only after the version differs from the locally active verified version;
- record source identity, rules version, retrieval timestamp, and checksum;
- validate that the source is parseable and contains expected structural markers;
- avoid activating a new version until ingestion and validation complete;
- preserve the previous active verified version if a refresh fails.

The exact official source URL and update request cadence are implementation parameters. The implementation must use an explicit, reviewed source reference and must not scrape or ingest an unapproved mirror.

### 8.2 Rule-aware parsing and chunking

Preserve:

- numbered rules and subrules;
- headings and section hierarchy;
- parent-child rule relationships;
- source version and source document identity.

Initial experimental settings:

- chunk target: approximately 300–500 tokens;
- overlap: approximately 50–75 tokens;
- vector Top-K: approximately 5–8;
- similarity: cosine.

These are tunable starting hypotheses, not fixed requirements. A chunk may include parent context when required to interpret a subrule.

### 8.3 Embedding and storage

- Use a provider adapter for `text-embedding-3-large`.
- Store the embedding model identifier and dimensions with the indexed data/configuration.
- Use PostgreSQL with pgvector for vector storage.
- Ensure the query embedding model matches the indexed vector space.
- Make ingestion idempotent by source version/checksum and deterministic chunk identity.
- Record partial failures and allow safe retry.

### 8.4 Retrieval

Initial vector retrieval:

1. Embed the question or retrieval query.
2. Search the active verified rules version.
3. Rank by cosine similarity.
4. Return a bounded Top-K with scores, rule identifiers, chunk IDs, and version metadata.

Hybrid retrieval (Phase 3) adds exact/lexical search for rule numbers, card names, and key terms. Fusion must deduplicate results and preserve source provenance. Reranking is an experiment, not a default dependency.

### 8.5 Context construction

Context builder responsibilities:

- combine only relevant evidence from explicitly typed source domains;
- retain evidence IDs, source type, rule/card identifiers, and version;
- enforce token and item limits;
- avoid passing unfiltered Scryfall payloads;
- distinguish retrieved facts from user-provided game-state assumptions;
- preserve evidence excerpts exactly enough for citation verification.

### 8.6 Answer generation and citation validation

Prompt/output requirements:

- direct answer first, explanation second;
- cite evidence IDs rather than inventing rule numbers;
- distinguish a supported conclusion from inference or missing context;
- state rules version when verified;
- disclose insufficient or conflicting evidence.

The model response should be parsed into a structured schema. A deterministic validator must confirm that each citation ID exists in the current evidence ledger and that the cited excerpt/source metadata matches. Invalid citations must not be displayed as valid citations.

## 9. Investigation Agent design

### 9.1 Agent boundary

There is one autonomous Investigation Agent. It receives the question, compact conversation context, available tool descriptions, and the current evidence ledger. It may select one or more allowlisted tools using model tool/function calling.

The agent does not own Scryfall logic, database access, parsing, or retrieval implementation. It calls application tools that delegate to deterministic services.

### 9.2 Specialized tools

| Tool | Input (conceptual) | Output (conceptual) |
|---|---|---|
| `identify_cards` | Question and/or candidate mentions | Resolved identities, ambiguous candidates, not-found/provider-error state |
| `get_card_details` | Verified Scryfall card ID(s) | Normalized card text and metadata with evidence IDs |
| `get_card_rulings` | Verified Scryfall card ID(s) | Normalized card-specific rulings with evidence IDs |
| `search_rules` | Query, optional exact rule references, active version | Ranked rules chunks with IDs, scores, and version |
| `get_rules_version` | Optional freshness request | Active verified version and ingestion/freshness status |

Tool contracts must use typed schemas, bounded string/list sizes, explicit errors, and compact results. Tools must not accept arbitrary SQL, arbitrary URLs, filesystem paths, or unrestricted code.

### 9.3 Internal orchestration services

These are not autonomous agents and are not callable tools:

- investigation state manager;
- evidence ledger;
- evidence sufficiency/relevance/consistency evaluator;
- execution-limit manager;
- duplicate-call detector;
- trace recorder;
- citation validator;
- final answer generator/assembler.

### 9.4 Workflow

```mermaid
flowchart TD
    Q[Validated question] --> INIT[Initialize investigation state]
    INIT --> PLAN[Agent analyzes and selects an allowed tool]
    PLAN --> VALIDATE[Validate tool name and arguments]
    VALIDATE --> EXEC[Execute deterministic application tool]
    EXEC --> LEDGER[Add result to evidence ledger]
    LEDGER --> CHECK[Evaluate evidence sufficiency and consistency]
    CHECK -->|Insufficient and within limits| PLAN
    CHECK -->|Sufficient or safe stop| FINAL[Final answer generation]
    FINAL --> CITE[Deterministic citation validation]
    CITE --> RESP[Return answer and trace metadata]
```

### 9.5 Starting execution limits

Initial values proposed for configuration and evaluation:

| Limit | Starting value |
|---|---:|
| Maximum agent steps | 8 |
| Maximum tool calls | 10 |
| Maximum retries per failed tool | 2 |
| Tool timeout | Configurable per tool |
| Context/evidence budget | Configurable |
| Maximum tool result size | Configurable |

These values must be enforced in code, not merely described in prompts. Tests must prove that exhaustion terminates execution. Retry only transient failures; do not retry validation failures or ambiguous user input as if they were transient.

### 9.6 Safe stopping

Stop and return a transparent incomplete/uncertain result when:

- a required card identity remains ambiguous;
- the relevant rules version is unavailable or unverified;
- evidence is missing, conflicting, or insufficient after bounded retrieval;
- a tool/provider repeatedly fails;
- a step, tool-call, timeout, or context budget is exhausted.

The system must never fill missing evidence with invented rules or rulings.

### 9.7 Trace events

Capture, at minimum:

- trace start/end and request correlation ID;
- selected tool and validated argument summary;
- tool start/end, status, duration, and retry count;
- returned evidence IDs and source types;
- evidence sufficiency decision;
- limit/stop reason;
- final answer/citation validation status;
- model and configuration version identifiers.

Apply redaction and retention rules before production. Do not expose hidden chain-of-thought; user-facing traces should show actions and evidence provenance, not private model reasoning.

## 10. Evaluation design

### 10.1 Dataset

Target an initial 50–100 manually verified questions, including:

- multi-card interactions;
- layers and continuous effects;
- triggered abilities;
- replacement and prevention effects;
- state-based actions;
- timing and priority;
- exact Comprehensive Rules references;
- ambiguous/similar card names;
- cases requiring clarification;
- cases where evidence is insufficient.

Each case should include a trusted expected outcome, relevant source references, category, difficulty, and verification provenance.

### 10.2 Comparison groups

1. GPT-4o-mini without RAG.
2. GPT-4o-mini with vector RAG.
3. GPT-4o-mini with hybrid RAG.
4. GPT-4o-mini with hybrid RAG plus the single Investigation Agent.

Use the same dataset, scoring rubric, and comparable model configuration where possible. Record configuration differences.

### 10.3 Metrics

| Dimension | Candidate metrics |
|---|---|
| Retrieval | Precision@K, Recall@5, MRR, evidence relevance |
| Answer | Correctness, completeness, groundedness |
| Citation | Citation accuracy and support relationship |
| Agent | Tool-selection accuracy, evidence-sufficiency decisions, unnecessary calls, limit compliance |
| Operations | Latency, token usage, estimated cost per question |

Human review remains necessary for semantic correctness and groundedness. Automated metrics should not be represented as definitive judge rulings.

Evaluation gates:

- foundational rules (keywords, mechanics, card-specific rules, and general game rules): 100% correctness;
- complex rules (three-or-more-card interactions, priority, stack, layers, and similarly complex cases): at least 95% correctness;
- citation accuracy: 100% for accepted displayed citations;
- unsupported/invented citations: zero.

Classify each case into one accuracy group before scoring; a complex interaction takes
precedence over a foundational mechanic when both apply. Apply these gates only to
manually verified expected outcomes, not unverified generated candidates.

## 11. Testing strategy

### Unit tests

- card mention extraction and normalization;
- ambiguous and false-positive card identification;
- Scryfall response normalization and error mapping;
- rules parsing, hierarchy preservation, and chunking;
- embedding adapter contract;
- retrieval ranking and hybrid fusion;
- context size limits;
- citation validation;
- tool input/output validation;
- agent limits, retries, duplicate calls, and safe stopping.

### Integration tests

- FastAPI chat request/response;
- database migrations and pgvector query;
- rules ingestion against approved fixtures;
- mocked Scryfall calls;
- mocked model and embedding provider calls;
- deterministic RAG end-to-end path;
- agent tool registry and bounded execution path.

### Evaluation/regression tests

- curated question set with expected evidence;
- vector vs hybrid retrieval comparison;
- answer and citation scoring;
- agent vs deterministic RAG comparison;
- critical safety/limit cases.

External provider tests should be isolated from ordinary unit tests. Use recorded fixtures or mocks for repeatability; do not make the test suite depend on live Scryfall/model availability.

## 12. Security, reliability, and operational requirements

- Load secrets from environment/secret management only.
- Validate all API requests and tool arguments.
- Restrict tools to an explicit allowlist.
- Apply timeouts and bounded retries to external calls.
- Avoid logging API keys, raw authorization headers, or unnecessary prompt data.
- Keep provider payloads and retrieved evidence bounded.
- Return structured errors with request IDs.
- Distinguish dependency degraded/unavailable states in health checks.
- Record source freshness and ingestion status.
- Use idempotent ingestion and safe activation of verified rules versions.
- Define production retention, backup, restore, and trace privacy policies.
- Add rate limits before exposing expensive endpoints publicly.

## 13. Configuration contract

The [README](../README.md#set-up-the-backend-locally) is the authoritative
contract for the currently implemented settings. All current settings have
defaults; no provider or database credentials are required by the skeleton.
The following is a **planned** set of names and values for future integrations,
not a description of settings already loaded or validated. Align and validate
each setting when its corresponding feature is implemented.

```dotenv
# Application
APP_ENV=development
LOG_LEVEL=INFO

# API / frontend
API_V1_PREFIX=/api/v1
CORS_ORIGINS=

# LLM provider
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=
LLM_BASE_URL=

# Embeddings
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-large
EMBEDDING_API_KEY=
EMBEDDING_BASE_URL=

# Database
DATABASE_URL=

# Scryfall
SCRYFALL_BASE_URL=https://api.scryfall.com
SCRYFALL_TIMEOUT_SECONDS=10
SCRYFALL_CACHE_TTL_SECONDS=3600

# Retrieval
RULES_TOP_K=6
RULES_CHUNK_TARGET_TOKENS=400
RULES_CHUNK_OVERLAP_TOKENS=60

# Agent
AGENT_MAX_STEPS=8
AGENT_MAX_TOOL_CALLS=10
AGENT_MAX_RETRIES=2
AGENT_TOOL_TIMEOUT_SECONDS=15
```

Do not commit real values. Optional settings and provider-specific settings should be validated according to the selected deployment.

## 14. Phase-by-phase implementation plan and stories

The PRD owns product intent and story-level outcomes. This section maps each story to technical deliverables, implementation notes, and tests. Keep story scope small; do not implement an entire phase as one coding task.

### Phase 0 — Foundation and validation

| Story | Technical deliverables | Key tests / completion evidence |
|---|---|---|
| P0-01 Scope and assumptions | Confirmed requirements, assumptions, non-goals, and open-decision log. | PRD review checklist and unresolved decision list. |
| P0-02 Architecture baseline | Architecture overview, ADR-001 link/reference, service-boundary notes. | Review confirms one agent and independent deterministic RAG path. |
| P0-03 Repository conventions | Repo layout conventions, formatter/linter/test commands, contribution notes. | Run checks from a clean checkout/environment. |
| P0-04 Backend skeleton | FastAPI app factory, settings module, versioned router, startup/shutdown boundaries. | App import/startup and API smoke test. |
| P0-05 Frontend skeleton | Next.js app shell, Tailwind setup, responsive empty chat page. | Build and local start succeed. |
| P0-06 Environment and secrets | Typed settings, `.env.example`, secret-handling notes. | Missing/invalid config tests; secret scan/review. |
| P0-07 Health and test foundation | Health route, backend/frontend test scaffolding, CI-ready commands. | Health route tests and baseline test commands pass. |
| P0-08 Source and update validation | Approved-source decision record, source metadata contract, refresh assumptions. | Provenance and usage constraints reviewed before ingestion. |
| P0-09 Evaluation seed set | Evaluation case schema and initial verified fixtures. | Schema validation; source references manually checked. |

**Suggested order:** P0-01 → P0-02/P0-08/P0-09; P0-03 → P0-04/P0-05 → P0-06/P0-07.

### Phase 1 — Core GenAI application

| Story | Technical deliverables | Key tests / completion evidence |
|---|---|---|
| P1-01 Chat request contract | Pydantic request/response schemas, error envelope, conversation ID policy. | Schema boundary and invalid-input tests. |
| P1-02 Chat UI | Chat components, API client, loading/error states, accessible composer. | Component tests and manual keyboard/responsive check. |
| P1-03 LLM provider boundary | Provider protocol, GPT-4o-mini adapter, normalized provider errors. | Mocked adapter contract tests. |
| P1-04 Basic answer service | Prompt template, generation service, structured response parser. | Success, malformed output, timeout, and provider failure tests. |
| P1-05 Card mention extraction | Candidate extraction module and normalization rules. | Fixture suite includes ordinary words, punctuation, multiple names, partial names. |
| P1-06 Scryfall card identity | Scryfall client lookup, candidate resolution result types. | Mock exact, ambiguous, no-match, timeout, and rate/error cases. |
| P1-07 Card details service | Card DTO, normalized field mapping, cache integration boundary. | Fixture mapping and cache behavior tests. |
| P1-08 Card rulings service | Ruling DTO and independent retrieval/cache path. | Empty-vs-error behavior and normalization tests. |
| P1-09 Context-aware response | Evidence object format and prompt/context assembler for card sources. | Verify only resolved, provenance-bearing evidence enters context. |
| P1-10 Browser conversation continuity | Browser-only storage for at most five recent conversations and bounded follow-up context. | Context truncation, isolation, stale evidence, and browser quota/cleanup tests. |

**Suggested order:** P1-01/P1-03/P1-05 in parallel after Phase 0; P1-06 → P1-07/P1-08; P1-04 → P1-09; P1-02 integrates the API; P1-10 follows once the core request flow is stable.

### Phase 2 — RAG foundation

| Story | Technical deliverables | Key tests / completion evidence |
|---|---|---|
| P2-01 Rules source adapter | Approved-source loader and source/version/checksum metadata. | Valid and invalid source fixtures. |
| P2-02 Rules document model | ORM/domain models and migrations for documents, versions, chunks. | Migration and constraint tests. |
| P2-03 Rule-aware parser | Parser retaining numbered rules, headings, and hierarchy. | Structural fixture tests. |
| P2-04 Chunking strategy | Configurable rule-aware chunker and token-counting abstraction. | Boundary, overlap, and hierarchy-preservation tests. |
| P2-05 Embedding adapter | Embedding protocol and `text-embedding-3-large` provider adapter. | Dimension, model metadata, failure, and batching tests. |
| P2-06 PostgreSQL/pgvector | Database connection, pgvector schema/index, repository implementation. | Integration insert/search and migration tests. |
| P2-07 Rules ingestion pipeline | Idempotent parse/chunk/embed/persist job and ingestion status. | Re-run, partial failure, rollback/activation tests. |
| P2-08 Vector retrieval | Query embedding and cosine similarity retrieval repository/service. | Ranking, Top-K, version filter, and empty-result tests. |
| P2-09 Context builder | Evidence normalization, ranking, token budget, source separation. | Budget and provenance tests. |
| P2-10 Grounded answer generation | Rules-aware prompt and structured answer schema. | Unsupported-evidence and uncertainty fixtures. |
| P2-11 Citation validation | Evidence ledger lookup and deterministic citation checks. | Invalid ID, wrong source type/version, and valid citation tests. |
| P2-12 Active rules version | Version/status service and API endpoint. | No-version, active-version, failed-refresh, and stale-state tests. |

**Suggested order:** P2-01 → P2-02/P2-03 → P2-04 → P2-05/P2-06 → P2-07 → P2-08 → P2-09/P2-10 → P2-11/P2-12. Keep ingestion activation atomic: a failed new import must not replace the active verified version.

### Phase 3 — Retrieval quality and evaluation

| Story | Technical deliverables | Key tests / completion evidence |
|---|---|---|
| P3-01 Evaluation dataset expansion | Curated 50–100 case dataset with verified evidence labels. | Dataset schema and reviewer verification. |
| P3-02 Evaluation runner | Repeatable retrieval/answer runner with run manifests. | Repeated run and result serialization tests. |
| P3-03 Retrieval metrics | Precision@K, Recall@5, MRR, relevance reporting. | Metric unit tests with known rankings. |
| P3-04 Answer/citation metrics | Scoring rubric, human review workflow, citation support checks. | Rubric examples and scorer tests. |
| P3-05 Hybrid lexical retrieval | Exact/lexical index and query path. | Exact rule-number, card-name, and term tests. |
| P3-06 Hybrid result fusion | Fusion, deduplication, normalized ranking, provenance. | Deterministic ranking and source preservation tests. |
| P3-07 Retrieval tuning | Experiment configs and comparison reports. | Reproducible before/after report. |
| P3-08 Reranking experiment | Optional reranker adapter/prototype only if justified. | Written keep/drop decision based on quality and cost. |
| P3-09 Regression gate | Selected evaluation subset wired into CI/release checks. | Known regressions fail the gate; thresholds are documented. |
| P3-10 Baseline comparison | GPT-only, vector-RAG, hybrid-RAG experiment report. | Same dataset and rubric; configs/results attached. |

**Suggested order:** P3-01 → P3-02 → P3-03/P3-04; P3-05 → P3-06; P3-07 uses both metric and hybrid work; P3-08 only if indicated; P3-09/P3-10 close the phase.

### Phase 4 — Agentic investigation

| Story | Technical deliverables | Key tests / completion evidence |
|---|---|---|
| P4-01 Tool contracts | Typed schemas, result envelopes, error taxonomy, registry metadata. | Schema validation and contract tests. |
| P4-02 `identify_cards` | Tool wrapper around card identification service. | Ambiguous and false-positive fixtures. |
| P4-03 `get_card_details` | Tool wrapper around card details service. | Provenance and bounded payload tests. |
| P4-04 `get_card_rulings` | Tool wrapper around rulings service. | Separate evidence type and empty/error tests. |
| P4-05 `search_rules` | Tool wrapper around hybrid rules retrieval. | Version and evidence ID assertions. |
| P4-06 `get_rules_version` | Tool wrapper around version service. | Active/unavailable/stale status tests. |
| P4-07 Investigation state | Typed state object, evidence ledger, event sequence. | State transition and serialization tests. |
| P4-08 Agent planning/tool selection | Single agent loop with allowlisted function calling. | Mock-model tests for valid/invalid tool choices. |
| P4-09 Evidence sufficiency evaluator | Internal evidence assessment and targeted-retrieval decision. | Sufficient, insufficient, conflicting, and clarification cases. |
| P4-10 Execution controls | Central step/call/retry/timeout budget manager. | Hard-stop tests for every limit. |
| P4-11 Duplicate/failure handling | Idempotency keys or normalized call fingerprints; retry classification. | Duplicate suppression and transient/non-transient error tests. |
| P4-12 Final answer assembly | Final generation after agent completion plus citation validation. | Assert no answer-generation tool is registered; citations validated. |
| P4-13 Trace capture | Structured trace persistence and safe user-facing trace projection. | Trace completeness, redaction, and retention tests. |
| P4-14 Agent test suite | Scenario tests across tools, loops, ambiguity, and safe stop. | Deterministic suite; 100% critical limit compliance. |
| P4-15 Agent-vs-RAG evaluation | Same-set comparison, operational metrics, analysis report. | Measured result and explicit go/no-go on agent value. |

**Suggested order:** P4-01 → P4-02–P4-06 → P4-07 → P4-08 → P4-09/P4-10/P4-11 → P4-12/P4-13 → P4-14 → P4-15.

### Phase 5 — Production hardening and deployment

| Story | Technical deliverables | Key tests / completion evidence |
|---|---|---|
| P5-01 Deployment architecture | Vercel frontend, Railway backend, and Supabase PostgreSQL/pgvector topology within free tiers. | Free-tier configuration, limits, and smoke-test evidence; paid upgrades require approval. |
| P5-02 Production configuration | Production environment, CORS, secrets, API routing, dependency health. | Deployment config validation and smoke test. |
| P5-03 Database operations | Migration, backup, restore, and recovery runbooks. | Safe restore rehearsal. |
| P5-04 CI quality gates | Lint, tests, build, selected evaluation gates. | CI pipeline passes from clean commit. |
| P5-05 Structured logging | Correlation IDs, structured events, safe error logging. | Log assertions and secret-redaction tests. |
| P5-06 Monitoring/alerts | Health, latency, provider errors, ingestion freshness, database metrics. | Simulated degraded-state and alert checks. |
| P5-07 Rate limiting | API limits and expensive-operation controls. | Limit and legitimate recovery tests. |
| P5-08 Cost/latency monitoring | Token, model/tool call, retrieval timing, cost estimates. | Measurements available for representative requests. |
| P5-09 UX/accessibility | Responsive and accessible chat/evidence presentation. | Checklist and manual keyboard/screen-size review. |
| P5-10 End-to-end production tests | Deployed workflow and dependency degradation checks. | Staging smoke test report. |
| P5-11 Documentation | Developer setup, architecture, config, ingestion, evaluation, deployment, user limitations. | Documentation walkthrough by a fresh reader. |
| P5-12 Capstone report/demo | Research question, method, results, limitations, demo script. | Report supported by reproducible run artifacts. |

**Suggested order:** P5-01 → P5-02/P5-03/P5-04; P5-05 → P5-06/P5-08; P5-07/P5-09; P5-10; P5-11/P5-12. Some operational work can be developed earlier, but production activation requires the appropriate controls.

## 15. Cross-phase acceptance gates

| Gate | Required evidence before proceeding |
|---|---|
| G0 — Foundation ready | App skeletons run; settings and tests work; source and evaluation assumptions are documented. |
| G1 — Core assistant ready | Chat works end-to-end; card identification and Scryfall evidence are safely handled. |
| G2 — RAG ready | Versioned rules ingestion/retrieval works; citations are validated; deterministic RAG is usable. |
| G3 — Retrieval baseline ready | Curated evaluation set and hybrid-RAG baseline results exist. |
| G4 — Agent ready | Single agent uses bounded typed tools; evidence and citation checks remain mandatory; agent is compared with baseline. |
| G5 — Production ready | Deployment, security, observability, recovery, regression, and documentation checks pass. |

A phase may have parallel workstreams, but its exit gate should not be waived silently. Record accepted exceptions and their risks.

## 16. Implementation workflow for coding-agent tasks

For each story:

1. Read this SPEC section and the matching PRD story only.
2. Inspect the existing repository before proposing file changes.
3. Confirm dependencies and current behavior.
4. Propose the smallest implementation plan and likely files to change.
5. Ask for approval before installs, deletes, major architecture changes, or cost-impacting decisions.
6. Implement only the approved story scope.
7. Add/update focused tests and run relevant checks.
8. Report changed files, tests, acceptance criteria status, known limitations, and follow-up story dependencies.
9. Do not silently expand scope or start dependent stories without approval.

### Story completion report template

```markdown
## Story: P#-##

**Status:** PASS / FAIL / BLOCKED

### Changes
- ...

### Acceptance criteria
- [ ] ...

### Tests
- Command:
- Result:

### Risks / limitations
- ...

### Follow-up
- ...
```

## 17. Approved and remaining technical decisions

Approved:

1. The official Wizards Comprehensive Rules publication is the source; refresh must compare versions and activate only validated new ingestions.
2. GPT-4o-mini is used for generation/tool calling and `text-embedding-3-large` is used for embeddings.
3. Vercel hosts the frontend, Railway hosts the backend, and Supabase hosts PostgreSQL/pgvector.
4. Initial deployment remains within free tiers; paid changes require approval.
5. Conversation history is browser-only, limited to five conversations.
6. Server-retained chat and trace records are purged after seven days.

Remaining technical implementation choices:

1. Final database migration/ORM approach based on the repository baseline.
2. Exact official source URL and refresh cadence.
3. Exact lexical retrieval implementation and fusion method, selected by Phase 3 evaluation.
4. Whether reranking provides enough measured benefit to justify cost/complexity.
5. Production authentication and abuse-control requirements.

## 18. Definition of Done

A technical story is done when:

- its acceptance criteria are verified;
- focused unit/integration tests pass;
- relevant regression/evaluation checks pass;
- types, validation, error paths, and configuration are handled;
- documentation is updated where behavior or setup changes;
- no secrets are committed;
- implementation reuses existing services rather than duplicating domain logic;
- changes remain within the approved story scope;
- required user approval has been obtained for material decisions.

---

## Appendix A — Evidence object concept

A normalized evidence object should carry provenance independently of the model:

```json
{
  "evidence_id": "opaque-id",
  "source_type": "comprehensive_rules",
  "source_id": "rules-chunk-id",
  "source_version": "verified-version",
  "label": "Rule 305.7",
  "content": "Retrieved source text",
  "retrieved_at": "ISO-8601 timestamp",
  "metadata": {}
}
```

`source_type` should be a controlled enum, for example:

- `card_details`
- `card_ruling`
- `comprehensive_rules`

Evidence IDs are application-generated references to retrieved records. The model may select from these IDs but may not invent them.

## Appendix B — Initial error categories

- `VALIDATION_ERROR`
- `CARD_NOT_FOUND`
- `CARD_MATCH_AMBIGUOUS`
- `SCRYFALL_UNAVAILABLE`
- `RULES_SOURCE_UNAVAILABLE`
- `RULES_VERSION_UNVERIFIED`
- `RETRIEVAL_NO_RESULTS`
- `EVIDENCE_INSUFFICIENT`
- `MODEL_PROVIDER_UNAVAILABLE`
- `MODEL_OUTPUT_INVALID`
- `CITATION_VALIDATION_FAILED`
- `AGENT_STEP_LIMIT_REACHED`
- `AGENT_TOOL_CALL_LIMIT_REACHED`
- `AGENT_TIMEOUT`
- `INTERNAL_ERROR`
