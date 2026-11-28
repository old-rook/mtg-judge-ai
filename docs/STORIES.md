# MTG-Judge-AI — Implementation Story Backlog

**Status:** Approved
**Sources:** [PRD](./PRD.md), [SPEC](./SPEC.md)
**Version:** 1.1

This backlog converts the PRD and SPEC into stable, individually verifiable implementation stories. Story IDs are reference identifiers; a story may be split further only when its acceptance criteria remain traceable.

## Story format

- **Goal:** The user-visible or technical outcome.
- **Dependencies:** Stories that must be complete or stable before implementation.
- **Acceptance criteria:** Observable completion evidence.
- **Out of scope:** Boundaries needed to prevent scope expansion.

## Cross-phase gates

| Gate | Required evidence |
|---|---|
| G0 — Foundation ready | App skeletons run; settings and tests work; source and evaluation assumptions are documented. |
| G1 — Core assistant ready | Chat works end-to-end; card identification and Scryfall evidence are safely handled. |
| G2 — RAG ready | Versioned rules ingestion/retrieval works; citations are validated; deterministic RAG is usable. |
| G3 — Retrieval baseline ready | Curated evaluation set and hybrid-RAG baseline results exist. |
| G4 — Agent ready | One bounded agent uses typed tools; evidence and citation checks remain mandatory. |
| G5 — Production ready | Deployment, security, observability, recovery, regression, and documentation checks pass. |

---

# Phase 0 — Foundation and validation

**Phase outcome:** A reproducible development baseline, confirmed constraints, and a testable project skeleton.

## P0-01 — Confirm scope and assumptions

- **Status:** PASS
- **Module:** Scope and assumptions
- **Goal:** Finalize MVP boundaries, user journeys, assumptions, and non-goals.
- **Dependencies:** None
- **Acceptance criteria:** Review the PRD; record unresolved technical assumptions and decision owners; ensure out-of-scope features do not enter the MVP.
- **Completion evidence:** The approved PRD 1.1 defines the primary journey, MVP scope, non-goals, success thresholds, and approved architecture/provider/hosting decisions. Remaining technical choices are identified in PRD Section 16 and SPEC Section 17 for project-team review as implementation reaches their phase.
- **Out of scope:** Implementing product features.

## P0-02 — Record architecture baseline

- **Status:** PASS
- **Module:** Architecture
- **Goal:** Record the layered architecture and single-agent decision and identify service boundaries.
- **Dependencies:** P0-01
- **Acceptance criteria:** Architecture documentation agrees with ADR-001; one Investigation Agent is defined; deterministic RAG is independent of agent orchestration.
- **Completion evidence:** The approved SPEC defines the presentation, API, application, orchestration, domain, data, and external-provider boundaries; records deterministic RAG and agentic modes; limits agent autonomy to one Investigation Agent; and requires all evidence, tool calls, citations, and final answers to remain behind validated application services.
- **Out of scope:** New autonomous specialist agents.

## P0-03 — Establish repository conventions

- **Status:** PASS
- **Module:** Repository
- **Goal:** Establish layout, naming, formatting, linting, testing, and contribution conventions.
- **Dependencies:** P0-01
- **Acceptance criteria:** A clean checkout exposes clear app, test, config, and documentation locations; documented checks run locally.
- **Completion evidence:** [Repository Conventions](./REPOSITORY_CONVENTIONS.md) documents project layout, backend/frontend conventions, naming, configuration, tests, quality commands, documentation ownership, and story workflow.

## P0-04 — Create backend skeleton

- **Status:** PASS
- **Module:** Backend
- **Goal:** Create a FastAPI application factory, typed configuration loading, and versioned API router skeleton.
- **Dependencies:** P0-03
- **Acceptance criteria:** The app starts locally; configuration is typed and validated; API startup/smoke checks pass.
- **Completion evidence:** Added `backend/app/main.py` with the application factory, lifespan, CORS, validation error handling, and versioned router registration. Added typed settings and an application health route. Verified 4 pytest checks, Ruff checks, and a live `GET /api/v1/health` response.
- **Out of scope:** Domain implementation beyond the skeleton.

## P0-05 — Create frontend skeleton

- **Status:** PASS
- **Module:** Frontend
- **Goal:** Create the Next.js/React shell and base responsive layout.
- **Dependencies:** P0-03
- **Acceptance criteria:** The frontend starts locally and renders the empty Rules Assistant shell.
- **Completion evidence:** Added a Next.js/React and Tailwind shell with a disabled question composer. Verified a clean `npm ci`, ESLint, production build and local production startup; checked the rendered layout at 320, 375, 768 and 1440 pixel viewport widths.
- **Follow-up:** Chat behavior belongs to P1-02.

## P0-06 — Define environment and secrets

- **Status:** PASS
- **Module:** Configuration
- **Goal:** Define the environment variable contract and safe `.env.example`.
- **Dependencies:** P0-04, P0-05
- **Acceptance criteria:** Required settings are documented; missing/invalid settings fail clearly; no real secrets are committed.
- **Completion evidence:** Documented the current defaulted settings and planned integration secrets; added validation and startup failure tests, verified the example file and dotenv precedence, and checked ignored environment files and common secret patterns. The backend tests and Ruff checks pass.
- **Out of scope:** Production secret provisioning.

## P0-07 — Add health and test foundation

- **Status:** PASS
- **Module:** Quality
- **Goal:** Add a health endpoint and baseline backend/frontend test commands.
- **Dependencies:** P0-04, P0-05
- **Acceptance criteria:** The health route has an automated test; backend/frontend test commands run in a clean environment.
- **Completion evidence:** Health integration tests exercise startup and the default and configured API prefixes. Added a non-watch frontend test command covering the shell and existing lint configuration. Verified backend installation, tests and Ruff checks in a fresh virtual environment, and frontend `npm ci`, tests, lint and build in an isolated copy.
- **Follow-up:** Dependency-aware readiness belongs to P5-02.

## P0-08 — Validate rules source and updates

- **Module:** Rules source
- **Goal:** Configure official Wizards Comprehensive Rules discovery and version refresh, while documenting Scryfall usage constraints.
- **Dependencies:** P0-01
- **Acceptance criteria:** The implementation checks the official publication for a newer version, compares it with the local active version, downloads only a newer publication, records provenance/checksum, and rejects unapproved mirrors.
- **Completion evidence:** Added an official-source policy and a testable rules source adapter that discovers only the approved Wizards rules page, accepts only approved `media.wizards.com` text publications, rejects mirrors, compares publication dates, downloads only changed publications, validates structural markers, and records UTC retrieval and SHA-256 provenance. Documented Scryfall usage constraints and activation safeguards in `docs/RULES_SOURCE.md`.
- **Out of scope:** Scraping unapproved mirrors or activating an unvalidated download.

## P0-09 — Create evaluation seed set

- **Module:** Evaluation
- **Goal:** Validate the supplied 100-question candidate set and define accuracy gates for core evaluation.
- **Dependencies:** P0-01, P0-08
- **Acceptance criteria:** Cases include question, expected outcome, source references, category, difficulty, and verification provenance; the schema validates fixtures. Foundational accuracy is 100%; complex-case accuracy is at least 95%.
- **Completion evidence:** Imported the supplied 100 candidate questions and added a typed schema plus scoring gates. The file marks all 100 records as `pending`, with no expected answers or rule references, so the evaluator refuses to score them until they are categorized and manually verified. The verified seed set remains incomplete.

**Phase exit:** local frontend/backend run; configuration and tests work; source approach and evaluation format are documented; architecture is consistent with ADR-001.

---

# Phase 1 — Core GenAI application

**Phase outcome:** A usable chat assistant with model integration and verified card context, before full RAG grounding.

## P1-01 — Define chat request contract

- **Module:** API
- **Goal:** Define validated chat request/response schemas and conversation identifiers.
- **Dependencies:** P0-04, P0-06
- **Acceptance criteria:** Valid requests are accepted; malformed and oversized requests return the structured error envelope; boundary tests pass.

## P1-02 — Build chat UI

- **Module:** Frontend chat
- **Goal:** Build message list, input composer, submit/loading states, and error display.
- **Dependencies:** P0-05, P1-01
- **Acceptance criteria:** A user can submit a question and see user/assistant messages; keyboard submission and responsive layout work.

## P1-03 — Add LLM provider boundary

- **Module:** AI provider
- **Goal:** Implement a provider interface and GPT-4o-mini adapter using configuration.
- **Dependencies:** P0-06
- **Acceptance criteria:** The provider is replaceable behind an interface; credentials are not logged; mocked provider contract tests pass.

## P1-04 — Implement basic answer service

- **Module:** Answer generation
- **Goal:** Generate structured answer content for a validated question with explicit limitations.
- **Dependencies:** P1-01, P1-03
- **Acceptance criteria:** Success and malformed-output cases are handled; provider failures return controlled errors; unsupported citation claims are not generated.

## P1-05 — Add card mention extraction

- **Module:** Card identification
- **Goal:** Extract candidate card names without treating ordinary words as card names.
- **Dependencies:** P1-01
- **Acceptance criteria:** Fixtures cover known names, multiple cards, punctuation, “can”, “will”, ambiguous names, and partial names; false positives are measurable.

## P1-06 — Resolve Scryfall card identity

- **Module:** Card identification
- **Goal:** Resolve candidates against Scryfall and represent exact, ambiguous, not-found, and provider-error outcomes.
- **Dependencies:** P1-05
- **Acceptance criteria:** Exact matches resolve; ambiguous results are not silently selected; no-match and provider failures are distinguishable.

## P1-07 — Add card details service

- **Module:** Card details
- **Goal:** Fetch and normalize card text and relevant metadata.
- **Dependencies:** P1-06
- **Acceptance criteria:** Output includes source identity and retrieval time; raw external payload is not passed wholesale to prompts; fixture mapping and cache boundaries are tested.

## P1-08 — Add card rulings service

- **Module:** Card rulings
- **Goal:** Fetch and normalize card-specific rulings independently from card details.
- **Dependencies:** P1-06
- **Acceptance criteria:** Rulings use a separate evidence type; empty results differ from provider errors; normalization tests pass.

## P1-09 — Build context-aware card response

- **Module:** Answer context
- **Goal:** Supply verified card evidence to answer generation and display source attribution.
- **Dependencies:** P1-04, P1-07, P1-08
- **Acceptance criteria:** Context contains only resolved, provenance-bearing evidence; fabricated rulings/citations are impossible; evidence-to-prompt mapping is tested.

## P1-10 — Add conversation continuity

- **Module:** Conversation
- **Goal:** Store up to five recent conversations in browser storage and supply bounded follow-up context.
- **Dependencies:** P1-02, P1-09
- **Acceptance criteria:** Follow-up requests preserve relevant context within configured limits; stale evidence is not presented as newly retrieved; context isolation, browser cleanup, and five-conversation limit tests pass; no server-side conversation history is added.
- **Out of scope:** Login/account history.

**Phase exit:** end-to-end chat works; card names are resolved safely; card details and rulings are separate; failures and ambiguity are handled.

---

# Phase 2 — RAG foundation

**Phase outcome:** Answers can be grounded in a versioned local Comprehensive Rules knowledge base.

## P2-01 — Build rules source adapter

- **Module:** Rules ingestion
- **Goal:** Check the official Wizards source for updates and extract source, version, retrieval, and checksum metadata.
- **Dependencies:** P0-04, P0-08
- **Acceptance criteria:** Newer official fixtures trigger download/ingestion; unchanged fixtures do not duplicate ingestion; invalid or unapproved sources are rejected; provenance and checksum are recorded.

## P2-02 — Create rules document models

- **Module:** Database
- **Goal:** Define document, version, and chunk metadata persistence models.
- **Dependencies:** P0-04, P2-01
- **Acceptance criteria:** Schema preserves identifiers, hierarchy, version, and provenance; migration and constraint tests pass.

## P2-03 — Implement rule-aware parser

- **Module:** Rules parser
- **Goal:** Parse rules into structural sections without losing identifiers or hierarchy.
- **Dependencies:** P2-01
- **Acceptance criteria:** Fixtures verify headings, numbered rules, subrules, and parent-child relationships.

## P2-04 — Implement rule-aware chunking

- **Module:** Chunking
- **Goal:** Create bounded 300–500 token chunks with 50–75 token overlap as tunable hypotheses.
- **Dependencies:** P2-03
- **Acceptance criteria:** Chunk boundaries preserve necessary rule context; sizes and overlap are configurable; boundary fixtures pass.

## P2-05 — Add embedding adapter

- **Module:** Embeddings
- **Goal:** Generate embeddings through a replaceable provider boundary using `text-embedding-3-large`.
- **Dependencies:** P0-06, P2-04
- **Acceptance criteria:** Embeddings have expected dimensions and model metadata; provider failures and batching behavior are tested.

## P2-06 — Configure PostgreSQL and pgvector

- **Module:** Database
- **Goal:** Configure schema, migrations, vector storage, and repositories.
- **Dependencies:** P2-02, P2-05
- **Acceptance criteria:** Migrations create required structures; integration tests insert and search vectors; active-version queries are bounded.

## P2-07 — Implement rules ingestion pipeline

- **Module:** Ingestion
- **Goal:** Orchestrate parse, chunk, embed, persist, validate, and atomic activation.
- **Dependencies:** P2-01 through P2-06
- **Acceptance criteria:** Re-ingestion is idempotent; partial failures are visible; failed activation preserves the previous verified version; successful refresh compares and activates the newer official rules version.

## P2-08 — Implement vector retrieval

- **Module:** Retrieval
- **Goal:** Retrieve ranked rules chunks using cosine similarity and configurable Top-K.
- **Dependencies:** P2-06, P2-07
- **Acceptance criteria:** Results include score, provenance, chunk ID, rule identifier, and active version; relevant and empty-result tests pass.

## P2-09 — Build rules context builder

- **Module:** Prompt context
- **Goal:** Assemble bounded, typed rules and card evidence for generation.
- **Dependencies:** P1-09, P2-08
- **Acceptance criteria:** Context stays within budget, separates source domains, preserves evidence IDs/version, and excludes irrelevant raw payloads.

## P2-10 — Implement grounded answer generation

- **Module:** Answer generation
- **Goal:** Generate structured answers constrained to retrieved evidence and explicitly qualified uncertainty.
- **Dependencies:** P1-04, P2-09
- **Acceptance criteria:** Output is parsed into direct answer, explanation, limitations, and citations; unsupported evidence is not stated as fact.

## P2-11 — Add citation validation

- **Module:** Citation validation
- **Goal:** Validate rules and Scryfall citations against the current evidence ledger.
- **Dependencies:** P2-10
- **Acceptance criteria:** Missing IDs, wrong source types, mismatched excerpts, and mismatched versions are rejected or removed; valid citations pass.

## P2-12 — Expose active rules version

- **Module:** Rules version
- **Goal:** Expose the latest verified local rules version and ingestion state.
- **Dependencies:** P2-01, P2-07
- **Acceptance criteria:** The API returns active version/source/freshness metadata or an explicit unavailable state; stale and failed-refresh states are tested.

**Phase exit:** rules can be ingested, versioned, embedded, retrieved, and cited; answers are evidence-constrained; deterministic RAG works without an agent.

---

# Phase 3 — Retrieval quality and evaluation

**Phase outcome:** Retrieval and answer quality are measurable, repeatable, and improved with evidence.

## P3-01 — Expand evaluation dataset

- **Module:** Evaluation
- **Goal:** Expand the seed set toward 50–100 verified cases across rule categories and difficulties.
- **Dependencies:** P0-09, P2-12
- **Acceptance criteria:** Every case has a verified expected outcome and source references; ambiguous and insufficient-evidence cases are included.

## P3-02 — Build evaluation runner

- **Module:** Evaluation
- **Goal:** Repeatedly execute retrieval and answer test cases with traceable configuration.
- **Dependencies:** P3-01, P2-10
- **Acceptance criteria:** Repeated runs produce serialized run/case results; failures map to case IDs and configuration.

## P3-03 — Implement retrieval metrics

- **Module:** Evaluation
- **Goal:** Calculate Precision@K, Recall@5, MRR, and evidence relevance.
- **Dependencies:** P3-02
- **Acceptance criteria:** Known-ranking unit fixtures validate calculations; reports include dataset and configuration versions.

## P3-04 — Implement answer and citation metrics

- **Module:** Evaluation
- **Goal:** Evaluate correctness, completeness, groundedness, and citation accuracy.
- **Dependencies:** P3-02, P2-11
- **Acceptance criteria:** The rubric is documented; human review remains available; reports distinguish automated and human scores and classify simple versus complex rules cases. Gates require 100% simple correctness, at least 95% complex correctness, 100% accepted-citation accuracy, and zero unsupported citations.

## P3-05 — Add hybrid lexical retrieval

- **Module:** Retrieval
- **Goal:** Add exact/lexical retrieval for rule numbers, card names, and exact terms.
- **Dependencies:** P2-08
- **Acceptance criteria:** Exact references remain findable when semantic similarity is weak; exact and semantic query fixtures pass.

## P3-06 — Implement hybrid result fusion

- **Module:** Retrieval
- **Goal:** Combine lexical and vector results with deduplication and provenance-preserving ranking.
- **Dependencies:** P3-05
- **Acceptance criteria:** Deterministic fusion and source preservation tests pass; vector-only and hybrid results can be compared.

## P3-07 — Tune retrieval

- **Module:** Retrieval tuning
- **Goal:** Tune chunking, overlap, Top-K, and fusion settings against the evaluation set.
- **Dependencies:** P3-03, P3-06
- **Acceptance criteria:** Configuration changes are justified by measured comparisons and recorded in a reproducible report.

## P3-08 — Experiment with reranking

- **Module:** Retrieval experiment
- **Goal:** Evaluate reranking only if hybrid retrieval leaves a measurable quality gap.
- **Dependencies:** P3-07
- **Acceptance criteria:** The decision records measured quality and cost; reranking remains out of scope unless it passes the keep criterion.

## P3-09 — Add retrieval regression gate

- **Module:** CI/evaluation
- **Goal:** Run selected evaluation cases when retrieval, prompt, model, or source processing changes.
- **Dependencies:** P3-02 through P3-07
- **Acceptance criteria:** CI generates a regression report; documented thresholds block or require approval for critical regressions.

## P3-10 — Complete baseline comparison

- **Module:** Evaluation
- **Goal:** Compare GPT-only, vector-RAG, and hybrid-RAG approaches.
- **Dependencies:** P3-03, P3-04, P3-06
- **Acceptance criteria:** All approaches use the same cases and rubric; configuration, quality, simple/complex correctness, limitations, latency, and cost are documented.

**Phase exit:** a reproducible evaluation suite exists; vector and hybrid retrieval are compared; the chosen retrieval configuration has evidence; a baseline is recorded before agentic work.

---

# Phase 4 — Agentic investigation

**Phase outcome:** One bounded Investigation Agent dynamically gathers sufficient evidence while preserving deterministic services and validation.

## P4-01 — Define tool contracts

- **Module:** Agent tools
- **Goal:** Define typed schemas and error contracts for the five specialized tools.
- **Dependencies:** P1-06 through P1-08, P2-08, P2-12
- **Acceptance criteria:** Tools are narrow, validated, documented, and independently tested; outputs contain provenance IDs.

## P4-02 — Add `identify_cards` tool

- **Module:** Agent tool
- **Goal:** Expose card extraction and identity resolution to the agent.
- **Dependencies:** P4-01, P1-06
- **Acceptance criteria:** The agent receives exact, ambiguous, not-found, and provider-error outcomes; ordinary-word tests pass.

## P4-03 — Add `get_card_details` tool

- **Module:** Agent tool
- **Goal:** Expose normalized Scryfall card details.
- **Dependencies:** P4-01, P1-07
- **Acceptance criteria:** The tool returns bounded normalized fields and source metadata; provenance tests pass.

## P4-04 — Add `get_card_rulings` tool

- **Module:** Agent tool
- **Goal:** Expose card-specific rulings.
- **Dependencies:** P4-01, P1-08
- **Acceptance criteria:** The tool returns separate ruling evidence and explicit empty/error states.

## P4-05 — Add `search_rules` tool

- **Module:** Agent tool
- **Goal:** Expose versioned hybrid rules retrieval.
- **Dependencies:** P4-01, P3-06
- **Acceptance criteria:** The tool returns ranked evidence with version and chunk identifiers.

## P4-06 — Add `get_rules_version` tool

- **Module:** Agent tool
- **Goal:** Expose active verified rules version and freshness state.
- **Dependencies:** P4-01, P2-12
- **Acceptance criteria:** Active, unavailable, and stale states are reported accurately.

## P4-07 — Create investigation state

- **Module:** Agent orchestration
- **Goal:** Define typed state, evidence ledger, event sequence, and stop state.
- **Dependencies:** P4-01
- **Acceptance criteria:** State records question, tools, evidence IDs, errors, and limits without secrets; transition/serialization tests pass.

## P4-08 — Implement agent planning and tool selection

- **Module:** Agent orchestration
- **Goal:** Implement one model-driven loop that selects allowlisted tools based on evidence.
- **Dependencies:** P4-02 through P4-07
- **Acceptance criteria:** Tool selection is dynamic, allowlisted, and argument-validated; mocked invalid choices are rejected.

## P4-09 — Add evidence sufficiency evaluator

- **Module:** Agent orchestration
- **Goal:** Evaluate evidence relevance, sufficiency, and consistency before final answer generation.
- **Dependencies:** P4-07, P4-08
- **Acceptance criteria:** Insufficient evidence triggers targeted retrieval or safe stop; conflicting and clarification cases are tested.

## P4-10 — Enforce execution controls

- **Module:** Agent limits
- **Goal:** Enforce configurable step, call, retry, timeout, context, and result budgets.
- **Dependencies:** P4-08
- **Acceptance criteria:** Starting limits are 8 steps, 10 tool calls, 2 retries, and configurable tool timeout; each exhaustion path terminates safely.

## P4-11 — Handle duplicate calls and failures

- **Module:** Agent reliability
- **Goal:** Prevent redundant calls and classify retryable versus non-retryable failures.
- **Dependencies:** P4-08, P4-10
- **Acceptance criteria:** Duplicate calls are suppressed or justified; validation failures are not retried; transient/provider failures remain bounded.

## P4-12 — Assemble final answer

- **Module:** Agent orchestration
- **Goal:** Generate the final answer only after evidence evaluation and validate citations.
- **Dependencies:** P4-09, P2-11
- **Acceptance criteria:** No answer-generation tool is registered; final answer follows the required structure; every citation passes validation.

## P4-13 — Capture investigation traces

- **Module:** Tracing
- **Goal:** Persist structured planning, tool, evidence, sufficiency, and stop events.
- **Dependencies:** P4-07 through P4-12
- **Acceptance criteria:** Traces are complete and queryable; secrets, hidden chain-of-thought, full unnecessary prompts, and personal data are excluded; server-retained traces are automatically purged after seven days.

## P4-14 — Create agent test suite

- **Module:** Agent testing
- **Goal:** Test tool selection, execution, ambiguity, insufficient evidence, retries, limits, and safe stopping.
- **Dependencies:** P4-02 through P4-13
- **Acceptance criteria:** Deterministic mocked tests cover normal/adversarial paths; critical limit compliance is 100%.

## P4-15 — Compare agent and RAG

- **Module:** Evaluation
- **Goal:** Compare agentic hybrid-RAG against the deterministic hybrid-RAG baseline.
- **Dependencies:** P3-10, P4-14
- **Acceptance criteria:** The same cases/rubric are used; quality, tool use, latency, cost, and limit compliance are reported with an explicit go/no-go result.

**Phase exit:** one bounded Investigation Agent operates through specialized tools; evidence checks and citation validation remain mandatory; comparative evaluation demonstrates whether agentic orchestration adds value.

---

# Phase 5 — Production hardening and deployment

**Phase outcome:** The application is deployable, observable, secure, usable, and ready for portfolio/capstone demonstration.

## P5-01 — Decide deployment architecture

- **Module:** Deployment
- **Goal:** Configure Vercel, Railway, and Supabase hosting within their free tiers.
- **Dependencies:** P0-02, P2-06
- **Acceptance criteria:** Topology records Vercel frontend, Railway backend, and Supabase PostgreSQL/pgvector; free-tier limits, runtime, networking, and operations are documented; paid upgrades require approval.

## P5-02 — Configure production environment

- **Module:** Deployment/configuration
- **Goal:** Configure production secrets, CORS, API routing, database access, and health checks.
- **Dependencies:** P5-01, P0-06
- **Acceptance criteria:** Config validation passes; no secrets are in repository; health accurately reports dependency state.

## P5-03 — Configure database operations

- **Module:** Operations
- **Goal:** Implement migration, backup, restore, and recovery procedures.
- **Dependencies:** P5-01, P2-06
- **Acceptance criteria:** Migration and restore runbooks are documented and rehearsed in a safe environment.

## P5-04 — Add CI quality gates

- **Module:** CI
- **Goal:** Run lint, type/static checks, unit tests, integration tests, builds, and selected evaluation tests.
- **Dependencies:** P0-07, P3-09
- **Acceptance criteria:** Pull request checks are repeatable and visible; required failures block deployment.

## P5-05 — Add structured logging

- **Module:** Observability
- **Goal:** Add structured logs with correlation/request IDs.
- **Dependencies:** P4-13, P5-02
- **Acceptance criteria:** Request paths and errors are traceable without secrets or full sensitive prompts in default logs.

## P5-06 — Add monitoring and alerts

- **Module:** Observability
- **Goal:** Monitor health, provider errors, ingestion freshness, latency, and database availability.
- **Dependencies:** P5-02, P5-05
- **Acceptance criteria:** Operational states are visible; alert thresholds and response actions are documented and tested with simulated degraded states.

## P5-07 — Add rate limiting

- **Module:** Security/reliability
- **Goal:** Limit API and expensive model/tool operations.
- **Dependencies:** P5-02
- **Acceptance criteria:** Limits are enforced and tested; legitimate recovery behavior is defined.

## P5-08 — Add cost and latency monitoring

- **Module:** Operations
- **Goal:** Track token use, model/tool calls, retrieval timing, and cost estimates.
- **Dependencies:** P4-13, P5-05
- **Acceptance criteria:** Representative requests expose operational measurements; optimization decisions use observed bottlenecks.

## P5-09 — Refine UX and accessibility

- **Module:** Frontend
- **Goal:** Improve responsive layout, keyboard behavior, loading/error states, and source inspection.
- **Dependencies:** P1-02, P2-11
- **Acceptance criteria:** Core flows pass the documented usability/accessibility checklist and manual keyboard/responsive review.

## P5-10 — Run end-to-end production tests

- **Module:** Deployment validation
- **Goal:** Test deployed chat, retrieval, citations, rules version, and degraded dependency behavior.
- **Dependencies:** P5-02 through P5-09
- **Acceptance criteria:** Staging/production-safe smoke tests pass; failure modes and recovery behavior are documented.

## P5-11 — Complete documentation

- **Module:** Documentation
- **Goal:** Document setup, architecture, environment, ingestion, evaluation, deployment, privacy, and limitations.
- **Dependencies:** P5-01 through P5-10
- **Acceptance criteria:** A new developer can run and test the app; users understand limitations and evidence display.

## P5-12 — Create capstone report and demo

- **Module:** Capstone
- **Goal:** Prepare research method, comparisons, limitations, demo scenarios, and reflection.
- **Dependencies:** P3-10, P4-15, P5-10
- **Acceptance criteria:** Report distinguishes measured results from targets; demo shows RAG and agentic workflows and evidence provenance.

**Phase exit:** production deployment is repeatable; critical dependencies are monitored; security and cost controls exist; docs and capstone evidence are complete.

---

# Phase completion order

1. Complete P0-01, P0-02, P0-03, P0-08, and P0-09 as the foundation decisions require.
2. Build P1-01/P1-03/P1-05, then P1-06 → P1-07/P1-08, P1-04 → P1-09, and P1-02/P1-10.
3. Build P2-01 → P2-02/P2-03 → P2-04 → P2-05/P2-06 → P2-07 → P2-08 → P2-09/P2-10 → P2-11/P2-12.
4. Build P3-01 → P3-02 → P3-03/P3-04 → P3-05 → P3-06 → P3-07 → P3-08 only if justified → P3-09/P3-10.
5. Build P4-01 → P4-02 through P4-06 → P4-07 → P4-08 → P4-09/P4-10/P4-11 → P4-12/P4-13 → P4-14 → P4-15.
6. Build P5-01 → P5-02/P5-03/P5-04 → P5-05/P5-06/P5-08 → P5-07/P5-09 → P5-10 → P5-11/P5-12.

# Story completion record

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
