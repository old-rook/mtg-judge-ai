# MTG-Judge-AI — Product Requirements Document (PRD)

**Status:** Approved
**Version:** 1.1
**Date:** 2026-11-28
**Product:** MTG-Judge-AI  
**Document owner:** Project team

---

## 1. Executive summary

MTG-Judge-AI is an unofficial web application that helps Magic: The Gathering (MTG) players understand card interactions and game rules. A user asks a question in a chat interface; the application identifies the relevant cards, retrieves card data and rulings from Scryfall, retrieves applicable sections from a locally indexed and versioned copy of the Magic: The Gathering Comprehensive Rules, and produces a direct, evidence-grounded explanation with traceable citations.

The product is intended to serve two outcomes:

1. **AIM Certificate in Generative AI and Agentic AI capstone:** demonstrate practical LLM use, retrieval-augmented generation (RAG), tool calling, bounded agentic orchestration, evaluation, and responsible AI design.
2. **Production- and portfolio-quality application:** deliver a maintainable, testable, deployable rules assistant with measurable quality.

The architecture uses one bounded **Investigation Agent** that can call specialized deterministic tools. The agent is not a collection of autonomous sub-agents. The deterministic RAG path remains usable independently of agent orchestration.

## 2. Problem statement

MTG rules questions often require players to combine card text, card-specific rulings, and multiple sections of the Comprehensive Rules. Generic chatbots can produce plausible but incorrect answers, misidentify cards, cite nonexistent rules, or fail to account for the rules version in force.

Players need a convenient way to investigate interactions and understand not only the outcome, but why that outcome follows from authoritative source material.

## 3. Product vision

Provide a reliable, transparent rules research assistant that gives users a clear answer first, explains the interaction, and exposes the source evidence and rules version used. The application should behave like a careful rules investigator—not an official judge, and not a generic chatbot.

## 4. Goals and success outcomes

### 4.1 Product goals

- Answer MTG rules questions with a direct answer followed by a concise explanation.
- Identify exact card names accurately, including ambiguous and similarly named cards.
- Retrieve card text and card metadata from Scryfall.
- Retrieve card-specific rulings separately from card data.
- Retrieve relevant Comprehensive Rules sections from a versioned local knowledge base.
- Cite only evidence actually retrieved and validated by the application.
- Display the verified rules version used for an answer.
- Acknowledge missing, conflicting, or insufficient evidence instead of guessing.
- Support bounded multi-step investigations for questions involving several cards or rules.
- Keep the standard RAG workflow usable without the Investigation Agent.
- Make behavior reproducible, testable, and measurable.

### 4.2 Capstone goals

- Demonstrate prompt design and LLM-based generation.
- Demonstrate ingestion, chunking, embeddings, vector retrieval, and hybrid retrieval.
- Demonstrate tool/function calling and controlled agentic investigation.
- Compare progressively more capable approaches using a manually verified evaluation set.
- Measure answer correctness, groundedness, retrieval quality, citation correctness, agent behavior, latency, and cost.

### 4.3 Proposed success targets

These are initial targets for evaluation—not achieved results or externally mandated course requirements. Revisit them after the baseline dataset is annotated.

| Measure | Initial target |
|---|---:|
| Simple card-name, card-ruling, and keyword correctness | 100% |
| Complex rules correctness (priority, stack, >3-card interactions, layers) | ≥ 95% |
| Rules retrieval Recall@5 | ≥ 90% |
| Citation accuracy | 100% for displayed citations |
| Answer groundedness | ≥ 95% |
| Compliance with critical agent limits | 100% |
| Unsupported/invented citations in accepted responses | 0 |

## 5. Intended users

- **Casual players:** want to understand how cards and game rules interact.
- **Competitive players:** need fast and reliable rules research.
- **Judges and rules-focused players:** want to locate relevant source material and understand how it supports a conclusion.

## 6. Primary user journey

1. The user opens the Rules Assistant and enters a natural-language rules question.
2. The backend validates the request and creates or continues a conversation.
3. The application identifies candidate card names. Ambiguous identities are resolved explicitly rather than silently selecting a weak match.
4. The investigation path retrieves only the sources needed:
   - card identity and card details from Scryfall;
   - card-specific rulings from Scryfall;
   - applicable Comprehensive Rules passages from the local, versioned rules index.
5. The system evaluates whether the evidence is relevant and sufficient.
6. If evidence is insufficient, the deterministic RAG workflow or Investigation Agent performs a bounded targeted retrieval step. If ambiguity materially affects the answer, the system asks the user for clarification.
7. The answer is returned with a direct conclusion, explanation, citations, rules-version information, and any material limitations.
8. The user can inspect supporting source details and, in a future enhancement, an investigation trace.

## 7. Answer experience requirements

A typical answer should use this order:

1. **Direct answer:** state the likely rules outcome clearly.
2. **Explanation:** explain how the relevant cards and rules interact.
3. **Sources:** cite the exact Comprehensive Rules sections and relevant Scryfall card/ruling evidence.
4. **Rules version:** state the verified version used when available.
5. **Limitations:** disclose incomplete, conflicting, stale, or insufficient evidence. Ask for missing game-state details only when they could change the result.

An answer must not present the application as an official judge ruling. Citations must resolve to evidence returned by the application, not citations invented by the language model.

## 8. Functional requirements

Priority definitions: **P0** = required for the core release; **P1** = required for the planned capstone/agentic release; **P2** = useful enhancement, not a release blocker.

### 8.1 User interface and conversations

| ID | Requirement | Priority |
|---|---|---|
| FR-UI-01 | Provide a responsive chat interface for submitting MTG rules questions. | P0 |
| FR-UI-02 | Display the direct answer before the detailed explanation. | P0 |
| FR-UI-03 | Display source citations and rules-version metadata with the answer. | P0 |
| FR-UI-04 | Clearly communicate loading, validation, provider, and retrieval errors. | P0 |
| FR-UI-05 | Support up to five recent conversations in browser storage for follow-up questions without confusing old and current evidence. | P1 |
| FR-UI-06 | Provide an optional expandable investigation/evidence trace. | P2 |

### 8.2 Card identification and Scryfall

| ID | Requirement | Priority |
|---|---|---|
| FR-CARD-01 | Identify card names mentioned in a user question and validate them against Scryfall. | P0 |
| FR-CARD-02 | Distinguish candidate cards with similar names and request clarification when identity is ambiguous. | P0 |
| FR-CARD-03 | Avoid false-positive lookups caused by ordinary words such as “can” or “will”. | P0 |
| FR-CARD-04 | Retrieve verified card text and relevant metadata. | P0 |
| FR-CARD-05 | Retrieve card-specific rulings as a separate source domain. | P0 |
| FR-CARD-06 | Cache eligible Scryfall responses with bounded TTL and safe invalidation. | P1 |

### 8.3 Comprehensive Rules knowledge base and RAG

| ID | Requirement | Priority |
|---|---|---|
| FR-RAG-01 | Ingest an approved Comprehensive Rules source and retain source/version metadata. | P0 |
| FR-RAG-02 | Chunk rules by their semantic structure, preserving rule numbers, headings, subsection hierarchy, and parent-child relationships. | P0 |
| FR-RAG-03 | Generate embeddings and store chunks for semantic retrieval. | P0 |
| FR-RAG-04 | Retrieve relevant rules passages and construct a bounded evidence context. | P0 |
| FR-RAG-05 | Generate answers constrained to the retrieved evidence. | P0 |
| FR-RAG-06 | Validate every displayed rules citation against retrieved chunks. | P0 |
| FR-RAG-07 | Track ingestion status and the active verified rules version. | P0 |
| FR-RAG-08 | Support hybrid retrieval combining semantic and exact/lexical matching. | P1 |
| FR-RAG-09 | Tune retrieval and evaluate optional reranking only when measured results justify it. | P1 |

### 8.4 Investigation Agent

| ID | Requirement | Priority |
|---|---|---|
| FR-AG-01 | Provide one Investigation Agent that can select among specialized tools. | P1 |
| FR-AG-02 | Expose typed tools for card identification, card details, card rulings, rules search, and rules version. | P1 |
| FR-AG-03 | Support bounded analyze/plan/execute/evaluate/iterate/respond orchestration. | P1 |
| FR-AG-04 | Evaluate evidence sufficiency internally before final answer generation. | P1 |
| FR-AG-05 | Enforce configurable limits for steps, tool calls, retries, and timeouts. | P1 |
| FR-AG-06 | Prevent duplicate or wasteful tool calls where appropriate. | P1 |
| FR-AG-07 | Record structured investigation traces for debugging and evaluation. | P1 |
| FR-AG-08 | Stop safely and disclose uncertainty when evidence remains insufficient. | P1 |
| FR-AG-09 | Compare agentic results against the deterministic hybrid-RAG baseline. | P1 |

The agent must not call a recursive `generate_answer` tool. Final answer generation is an orchestrator step after evidence evaluation.

### 8.5 Evaluation and quality

| ID | Requirement | Priority |
|---|---|---|
| FR-EVAL-01 | Maintain a curated set of manually verified rules questions. | P0 |
| FR-EVAL-02 | Store expected outcomes, supporting sources, difficulty, and category labels. | P0 |
| FR-EVAL-03 | Measure retrieval relevance/Recall@K, answer correctness, groundedness, and citation accuracy. | P1 |
| FR-EVAL-04 | Measure agent tool-selection quality, evidence sufficiency, limit compliance, and unnecessary calls. | P1 |
| FR-EVAL-05 | Run regression evaluations when prompts, retrieval, tools, or models change. | P1 |
| FR-EVAL-06 | Record latency, token use, and estimated cost for experiments. | P1 |

## 9. Non-functional requirements

| ID | Area | Requirement |
|---|---|---|
| NFR-SEC-01 | Security | Keep API keys and secrets in environment configuration; never commit them. |
| NFR-SEC-02 | Security | Validate and bound user input and tool arguments. |
| NFR-REL-01 | Reliability | External API failures must produce controlled errors and must not fabricate data. |
| NFR-REL-02 | Reliability | Agent execution must have hard configurable limits and safe termination. |
| NFR-DATA-01 | Data integrity | Preserve source identity, retrieval provenance, and rules-version metadata. |
| NFR-DATA-02 | Data integrity | Do not mix card data, card rulings, and Comprehensive Rules into an undifferentiated source. |
| NFR-TEST-01 | Testability | Services and tools must be independently testable with deterministic fixtures/mocks. |
| NFR-OBS-01 | Observability | Capture actionable errors and structured traces without logging secrets. |
| NFR-PERF-01 | Performance | Keep retrieval context and tool outputs bounded; measure latency before optimizing. |
| NFR-UX-01 | Usability | Make uncertainty and source limitations understandable to non-expert users. |
| NFR-ACCESS-01 | Accessibility | Provide keyboard-operable controls, readable contrast, and responsive layouts. |

## 10. Scope and non-goals

### In scope

- Rules Q&A chat experience.
- Card identification, card data, and card rulings through Scryfall.
- Versioned Comprehensive Rules ingestion and retrieval.
- RAG-grounded answer generation with validated citations.
- Hybrid retrieval and evaluation.
- One bounded Investigation Agent with specialized tools.
- Deployment, operational safeguards, documentation, and capstone evaluation.

### Out of scope for the initial release

- Deck building, deck analysis, or deck optimization.
- Image recognition or card scanning.
- An official judge ruling or replacement for human judges.
- Multiple autonomous specialist agents.
- Fine-tuning a model as the primary source of rules knowledge.
- Unbounded autonomous browsing or unrestricted tool execution.

## 11. Technical direction and constraints

| Layer | Planned technology | Responsibility |
|---|---|---|
| Frontend | React / Next.js with Tailwind CSS | Chat experience and evidence presentation |
| Backend | Python with FastAPI | API, services, retrieval, orchestration |
| Generation | GPT-4o-mini (primary choice for now. To add other models later.) | Answer generation and agent tool calling |
| Embeddings | `text-embedding-3-large` | Semantic indexing and retrieval |
| Database | Supabase PostgreSQL with pgvector | Application data and vector search |
| Card source | Scryfall API | Card identity, details, and rulings |
| Frontend hosting | Vercel free tier | Web application deployment |
| Backend hosting | Railway free tier | FastAPI API deployment |

Provider and hosting choices are approved implementation directions. Avoid hard-coupling provider-specific code into domain services.

## 12. Delivery roadmap and implementation stories

Each phase is a release increment. Stories are intentionally small and independently verifiable. Story IDs are stable references for planning and implementation. Dependencies refer to story IDs; teams may reorder work only when the dependency and acceptance criteria remain satisfied.

### Phase 0 — Foundation and validation

**Outcome:** A reproducible development baseline, confirmed constraints, and a testable project skeleton.

| Story | Module | Goal / scope | Dependencies | Acceptance criteria / verification |
|---|---|---|---|---|
| P0-01 | Scope and assumptions | Finalize MVP boundaries, user journeys, assumptions, and non-goals. | — | PRD reviewed; unresolved assumptions and decision owners listed; no out-of-scope feature silently enters MVP. |
| P0-02 | Architecture baseline | Record the layered architecture and single-agent decision; identify service boundaries. | P0-01 | Architecture diagram/section agrees with ADR-001; deterministic RAG is independent of agent orchestration. |
| P0-03 | Repository conventions | Establish repository layout, naming, formatting, linting, and contribution conventions. | P0-01 | A new contributor can identify app, test, config, and documentation locations; checks run locally. |
| P0-04 | Backend skeleton | Create FastAPI application factory, configuration loading, and versioned API router skeleton. | P0-03 | App starts locally; configuration is typed and validated; smoke test passes. |
| P0-05 | Frontend skeleton | Create Next.js/React application shell and base responsive layout. | P0-03 | Frontend starts locally and renders the empty Rules Assistant shell. |
| P0-06 | Environment and secrets | Define environment variable contract and safe `.env.example`. | P0-04, P0-05 | Required settings are documented; missing/invalid settings fail clearly; no real secrets are committed. |
| P0-07 | Health and test foundation | Add backend health endpoint and baseline backend/frontend test commands. | P0-04, P0-05 | Health endpoint has an automated test; test commands run in a clean environment. |
| P0-08 | Source and update validation | Confirm permitted/appropriate Comprehensive Rules source, version metadata, refresh process, and Scryfall usage constraints. | P0-01 | Source provenance and update assumptions are documented; ingestion is blocked from using an unapproved source. |
| P0-09 | Evaluation seed set | Validate the supplied 100-question candidate set, define its schema, and set core evaluation gates. | P0-01, P0-08 | Manually verified cases include expected outcomes, source references, category, difficulty, and provenance; foundational accuracy is 100% and complex-case accuracy is at least 95%. |

**Phase exit:** local frontend/backend run; configuration and tests work; source approach and evaluation format are documented; architecture is consistent with ADR-001.

### Phase 1 — Core GenAI application

**Outcome:** A usable chat assistant with model integration and verified card context, before full RAG grounding.

| Story | Module | Goal / scope | Dependencies | Acceptance criteria / verification |
|---|---|---|---|---|
| P1-01 | Chat request contract | Define validated request/response schemas and conversation identifiers. | P0-04, P0-06 | Valid requests are accepted; malformed/oversized requests receive structured validation errors; schema tests pass. |
| P1-02 | Chat UI | Build message list, input composer, submit/loading states, and error display. | P0-05, P1-01 | User can submit a question and see user/assistant messages; keyboard submission and responsive layout work. |
| P1-03 | LLM provider boundary | Implement a provider interface and GPT-4o-mini adapter using configuration. | P0-06 | Provider is replaceable behind an interface; credentials are not logged; mocked provider tests pass. |
| P1-04 | Basic answer service | Generate a response for a validated question with explicit limitations and no unsupported citation claims. | P1-03, P1-01 | Service returns structured answer content; provider failures are handled; tests cover success and failure. |
| P1-05 | Card mention extraction | Extract candidate card names from a question without treating ordinary words as card names. | P1-01 | Tests cover known card names, multiple cards, punctuation, “can”, “will”, and ambiguous/partial names; false positives are measured. |
| P1-06 | Scryfall card identity | Resolve candidates against Scryfall and represent exact, ambiguous, and not-found outcomes. | P1-05 | Exact matches resolve; ambiguous results are not silently selected; API failures are distinguishable from no match. |
| P1-07 | Card details service | Fetch and normalize card text and relevant metadata. | P1-06 | Normalized output includes source identity and retrieval time; external payload is not passed wholesale to the LLM. |
| P1-08 | Card rulings service | Fetch and normalize card-specific rulings independently from card details. | P1-06 | Rulings are represented as a separate evidence type; empty results differ from provider errors. |
| P1-09 | Context-aware response | Supply verified card evidence to answer generation and display source attribution. | P1-04, P1-07, P1-08 | Answer context includes only resolved card evidence; no fabricated ruling/citation; tests verify evidence-to-prompt mapping. |
| P1-10 | Browser conversation history | Store up to five recent conversations only in browser storage. | P1-02, P1-09 | Follow-up requests preserve relevant context within configured limits; stale evidence is not presented as newly retrieved; server-side history is not stored; login/account history is out of scope. |

**Phase exit:** end-to-end chat works; card names are resolved safely; card details and rulings are separate; failures and ambiguity are handled; tests cover the core path.

### Phase 2 — RAG foundation

**Outcome:** Answers can be grounded in a versioned local Comprehensive Rules knowledge base.

| Story | Module | Goal / scope | Dependencies | Acceptance criteria / verification |
|---|---|---|---|---|
| P2-01 | Rules source adapter | Read the approved source and extract source/version metadata. | P0-08, P0-04 | Ingestion records source, version, retrieval date, and content checksum; invalid source is rejected. |
| P2-02 | Rules document model | Define document/version/chunk metadata and persistence models. | P0-04, P2-01 | Schema preserves rule identifiers, hierarchy, version, and provenance; migration tests pass. |
| P2-03 | Rule-aware parser | Parse rules into structural sections without losing identifiers or hierarchy. | P2-01 | Fixtures verify headings, numbered rules, subrules, and parent-child relationships. |
| P2-04 | Chunking strategy | Create bounded rule-aware chunks; begin with 300–500 tokens and 50–75 overlap as tunable hypotheses. | P2-03 | Chunk boundaries preserve rule references and context; size/overlap are configurable; quality fixtures pass. |
| P2-05 | Embedding adapter | Generate embeddings through a provider boundary using `text-embedding-3-large`. | P0-06, P2-04 | Embeddings have expected dimensions and are associated with model/version metadata; failures are retryable and tested. |
| P2-06 | PostgreSQL and pgvector | Configure database schema, migrations, and vector storage. | P2-02, P2-05 | Migrations create required structures; vector records can be inserted and queried in integration tests. |
| P2-07 | Rules ingestion pipeline | Orchestrate parse, chunk, embed, and persist with safe re-runs. | P2-01–P2-06 | Re-ingestion does not create uncontrolled duplicates; partial failure is visible; ingestion status is recorded. |
| P2-08 | Vector retrieval | Retrieve semantically relevant chunks using cosine similarity and configurable Top-K (initially 5–8). | P2-06, P2-07 | Query returns ranked chunks with scores and provenance; tests cover relevant and empty results. |
| P2-09 | Context builder | Assemble bounded rules/card evidence for the generation prompt. | P2-08, P1-09 | Context includes source/version identifiers and stays within configured limits; irrelevant payload is excluded. |
| P2-10 | Grounded answer generation | Require answers to distinguish supported conclusions from uncertainty and cite evidence IDs. | P2-09, P1-04 | Model output is parsed into structured answer/citations; unsupported claims are not upgraded to facts. |
| P2-11 | Citation validation | Validate each rules citation against retrieved chunks and each card/ruling citation against retrieved Scryfall evidence. | P2-10 | Invalid or fabricated citation references are rejected or removed; validation tests cover missing and mismatched IDs. |
| P2-12 | Active rules version | Expose the latest verified local rules version and include it in answer metadata. | P2-01, P2-07 | API returns active verified version and ingestion state; unavailable/stale state is explicit. |

**Phase exit:** rules can be ingested, versioned, embedded, retrieved, and cited; answers are evidence-constrained; deterministic RAG works without an agent.

### Phase 3 — Retrieval quality and evaluation

**Outcome:** Retrieval and answer quality are measurable, repeatable, and improved using evidence rather than guesswork.

| Story | Module | Goal / scope | Dependencies | Acceptance criteria / verification |
|---|---|---|---|---|
| P3-01 | Evaluation dataset expansion | Expand the seed set toward 50–100 manually verified cases across rule categories and difficulty. | P0-09, P2-12 | Every case has verified expected outcome and source references; ambiguous/insufficient-evidence cases are included. |
| P3-02 | Evaluation runner | Build repeatable execution of retrieval and answer test cases. | P3-01, P2-10 | Same configuration produces reproducible result records; failures are traceable to case IDs. |
| P3-03 | Retrieval metrics | Calculate Precision@K, Recall@5, MRR, and evidence relevance. | P3-02 | Metrics are computed from annotated relevant sources; report includes dataset/config versions. |
| P3-04 | Answer and citation metrics | Evaluate correctness, completeness, groundedness, and citation accuracy. | P3-02, P2-11 | Scoring rubric is documented; human review is retained for semantic judgments; reports distinguish automated and human scores. |
| P3-05 | Hybrid lexical retrieval | Add exact/lexical retrieval for rule numbers, card names, and exact terms. | P2-08 | Exact references can be found even when semantic similarity is weak; tests cover exact and semantic queries. |
| P3-06 | Hybrid result fusion | Combine lexical and vector results with deduplication and traceable ranking. | P3-05 | Results preserve provenance and ranking rationale; evaluation compares vector-only and hybrid retrieval. |
| P3-07 | Retrieval tuning | Tune chunking, Top-K, overlap, and fusion settings against the evaluation set. | P3-03, P3-06 | Changes are justified by measured comparisons; configuration and results are recorded. |
| P3-08 | Reranking experiment | Evaluate a reranker only if hybrid retrieval leaves a measurable quality gap. | P3-07 | Decision record documents measured benefit/cost; if no meaningful benefit, reranking remains out of scope. |
| P3-09 | Regression gate | Run selected evaluation cases when retrieval, prompt, model, or source processing changes. | P3-02–P3-07 | Regression report is generated; critical failures block release or require documented approval. |
| P3-10 | Baseline comparison | Record GPT-only, vector-RAG, and hybrid-RAG comparison results. | P3-03, P3-04, P3-06 | Comparison uses same cases and scoring rubric; limitations and configuration are documented. |

**Phase exit:** a reproducible evaluation suite exists; vector and hybrid retrieval are compared; the chosen retrieval configuration has evidence; a baseline is recorded before agentic work.

### Phase 4 — Agentic investigation

**Outcome:** One bounded Investigation Agent dynamically selects specialized tools and gathers sufficient evidence, while preserving deterministic services and validation.

| Story | Module | Goal / scope | Dependencies | Acceptance criteria / verification |
|---|---|---|---|---|
| P4-01 | Tool contracts | Define typed input/output schemas and error contracts for the five specialized tools. | P1-06–P1-08, P2-08, P2-12 | Contracts are narrow, validated, documented, and unit tested; outputs contain provenance IDs. |
| P4-02 | `identify_cards` tool | Expose card extraction and identity resolution to the agent. | P4-01, P1-06 | Agent receives exact/ambiguous/not-found structured results; ordinary-word false-positive tests pass. |
| P4-03 | `get_card_details` tool | Expose normalized Scryfall card details. | P4-01, P1-07 | Tool returns only relevant normalized fields and source metadata. |
| P4-04 | `get_card_rulings` tool | Expose card-specific rulings. | P4-01, P1-08 | Tool returns separate ruling evidence and explicit empty/error states. |
| P4-05 | `search_rules` tool | Expose versioned hybrid rules retrieval. | P4-01, P3-06 | Tool returns ranked rules evidence with version and chunk identifiers. |
| P4-06 | `get_rules_version` tool | Expose active verified rules version and freshness state. | P4-01, P2-12 | Tool reports version/status accurately, including unavailable or stale state. |
| P4-07 | Investigation state | Define typed investigation state, evidence ledger, and step history. | P4-01 | State records question, selected tools, evidence IDs, errors, and limits without storing secrets. |
| P4-08 | Agent planning and tool selection | Implement one model-driven agent loop that selects tools based on question and current evidence. | P4-02–P4-07 | Tool selection is dynamic but restricted to allowlisted tools and validated schemas. |
| P4-09 | Evidence sufficiency evaluator | Add internal sufficiency/relevance/consistency checks before final answer generation. | P4-07, P4-08 | Insufficient evidence triggers targeted retrieval or safe stop; evaluator is not exposed as a recursive tool. |
| P4-10 | Execution controls | Enforce configurable maximum steps (initial 8), tool calls (initial 10), retries (initial 2), and per-tool timeouts. | P4-08 | Limit tests prove termination; settings are configurable; limit exhaustion returns a safe incomplete result. |
| P4-11 | Duplicate-call and failure handling | Prevent redundant calls where appropriate; handle retryable and non-retryable errors. | P4-08, P4-10 | Duplicate calls are suppressed or justified; retry counts are bounded; provider failure does not become fabricated evidence. |
| P4-12 | Final answer assembly | Generate the final answer only after evidence evaluation, then validate citations. | P4-09, P2-11 | No `generate_answer` tool exists; final output follows the answer structure and all citations pass validation. |
| P4-13 | Trace capture | Persist structured trace events for planning, tool calls, evidence, evaluation, and stop reason. | P4-07–P4-12 | Trace is queryable for debugging/evaluation; secrets and unnecessary personal data are excluded. |
| P4-14 | Agent test suite | Test tool selection, tool execution, ambiguous cards, insufficient evidence, retries, and limits. | P4-02–P4-13 | Deterministic mocked tests cover normal and adversarial paths; critical limit compliance is 100% in tests. |
| P4-15 | Agent-vs-RAG evaluation | Compare agentic hybrid-RAG against the Phase 3 deterministic hybrid-RAG baseline. | P3-10, P4-14 | Same evaluation set and rubric are used; quality, tool use, latency, and cost are reported. |

**Phase exit:** one bounded Investigation Agent operates through specialized tools; evidence checks and citation validation remain mandatory; trace and comparative evaluation demonstrate whether agentic orchestration adds value.

### Phase 5 — Production hardening and deployment

**Outcome:** The application is deployable, observable, secure, usable, and ready for a portfolio/capstone demonstration.

| Story | Module | Goal / scope | Dependencies | Acceptance criteria / verification |
|---|---|---|---|---|
| P5-01 | Deployment architecture | Deploy the frontend to Vercel, backend to Railway, and PostgreSQL/pgvector to Supabase, all within free-tier constraints. | P0-02, P2-06 | Topology is documented; free-tier limits, runtime, networking, and operational constraints are recorded; paid upgrades require approval. |
| P5-02 | Production configuration | Configure production secrets, CORS, API base URLs, database access, and health checks. | P5-01, P0-06 | Production config is validated; no secrets in repository; health endpoint reports dependency status accurately. |
| P5-03 | Database operations | Configure production migrations, backups, and restore procedure. | P5-01, P2-06 | Migration and restore procedures are documented and tested in a safe environment. |
| P5-04 | CI quality gates | Run lint, type/static checks where applicable, unit tests, and selected integration/evaluation tests in CI. | P0-07, P3-09 | Pull request checks are repeatable; failures are visible; deployment does not proceed on required check failures. |
| P5-05 | Structured logging | Add structured application logs with correlation/request IDs. | P4-13, P5-02 | Errors and request paths can be traced without logging secrets or full sensitive prompts by default. |
| P5-06 | Monitoring and alerts | Monitor API health, provider errors, ingestion freshness, latency, and database availability. | P5-05, P5-02 | Key operational states are visible; alert thresholds and response actions are documented. |
| P5-07 | Rate limiting and abuse controls | Add request limits and appropriate protection for expensive model/tool operations. | P5-02 | Limits are enforced and tested; legitimate error responses are returned. |
| P5-08 | Cost and latency controls | Track token usage, model/tool calls, retrieval latency, and cost estimates. | P4-13, P5-05 | Measurements are available by request/experiment; optimization is based on observed bottlenecks. |
| P5-09 | UX and accessibility refinement | Refine responsive layout, keyboard behavior, loading/error states, and source inspection. | P1-02, P2-11 | Core flows pass a documented usability/accessibility checklist. |
| P5-10 | End-to-end production tests | Test deployed chat, retrieval, citations, rules version, and degraded dependency behavior. | P5-02–P5-09 | Smoke tests pass in staging/production-safe environment; failure modes are documented. |
| P5-11 | User and developer documentation | Document setup, architecture, environment, ingestion, evaluation, deployment, and limitations. | P5-01–P5-10 | A new developer can run the app; a user can understand limitations and evidence display. |
| P5-12 | Capstone report and demo | Prepare research method, comparison results, limitations, demo scenarios, and reflection. | P3-10, P4-15, P5-10 | Report distinguishes measured results from targets; demo shows RAG and agentic workflows transparently. |

**Phase exit:** production deployment is repeatable; critical dependencies are monitored; security and cost controls exist; docs and capstone evidence are complete.

## 13. Cross-phase dependency rules

- Phase 1 may begin once the Phase 0 app skeleton and configuration contracts are stable; unresolved source licensing/update questions must block ingestion, not basic UI work.
- Phase 2 must not proceed with unapproved rules content or undocumented provenance.
- Phase 3 must establish a measured hybrid-RAG baseline before Phase 4 is evaluated.
- Phase 4 must reuse the deterministic services and retrieval path; it must not duplicate their business logic.
- Phase 5 deployment can be prepared incrementally, but production release depends on the core security, reliability, and evaluation gates.
- A story may be split further during implementation, but acceptance criteria and traceability to its parent story must be retained.

## 14. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Incorrect card identification | Wrong investigation and answer | Validate with Scryfall; handle ambiguity; test ordinary-word false positives. |
| Stale or incorrect rules corpus | Incorrect ruling | Version every ingestion; expose active verified version; monitor freshness. |
| Hallucinated rules or citations | Loss of trust | Evidence-constrained generation and deterministic citation validation. |
| Retrieval misses exact rules | Incomplete answer | Hybrid retrieval and curated evaluation cases. |
| Agent loops or unnecessary calls | Cost, latency, instability | Hard limits, typed tools, duplicate-call handling, safe stopping. |
| External provider outage | Degraded experience | Timeouts, bounded retries, clear degraded-state messaging. |
| Scope expansion | Delayed core value | Enforce MVP non-goals and phase exit criteria. |
| Unvalidated architecture complexity | Maintenance burden | Add reranking/frameworks only when evaluation demonstrates value. |

## 15. Definition of Done

A story is complete when:

- Its acceptance criteria are met and demonstrated.
- Relevant automated tests pass; new behavior has appropriate tests.
- Failure and edge cases within the story scope are handled.
- No secrets or unapproved dependencies are introduced.
- Documentation/configuration are updated where needed.
- Changes are reviewed and do not break existing regression cases.
- Any major decision, provider change, installation, deletion, or cost-impacting action has received the required user approval.

## 16. Approved decisions

The following product decisions are approved and must be reflected in implementation:

1. **Comprehensive Rules source and updates:** the application will check the latest official Wizards publication. It will compare the official version with the locally active version. When a newer version is available, it will download, parse, validate, embed, and activate it; if refresh or validation fails, the previous active verified version remains in use.
2. **Hosting:** the frontend will use Vercel, the backend will use Railway, and persistent PostgreSQL/pgvector storage will use Supabase.
3. **Free-tier constraint:** Vercel, Railway, and Supabase will initially run on free tiers. Paid upgrades require explicit approval.
4. **AI providers:** GPT-4o-mini is approved for generation and tool calling, and `text-embedding-3-large` is approved for embeddings. Provider adapters must remain replaceable.
5. **Conversation history:** store up to five recent conversations in browser storage only. There is no server-side conversation history or account/login history in the initial release.
6. **Retention:** chat and trace records retained on the server are purged after seven days.
7. **Success thresholds:** answers involving card names, card-specific rules, and keywords must be 100% correct. Complex answers involving priority, the stack, more than three card interactions, or layers must be at least 95% correct.

Open implementation details such as the exact official source URL, final lexical/fusion implementation, reranking selection, and production authentication requirements require technical validation but must remain within these approved decisions.

**Approval principle:** obtain explicit user approval before installing/removing major dependencies, deleting data, changing major architecture, or introducing material recurring cost.
