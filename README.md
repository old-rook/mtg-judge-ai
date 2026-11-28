# MTG-Judge-AI

An unofficial Magic: The Gathering rules research assistant. The planned application will identify cards, retrieve Scryfall card data and rulings, search a versioned Comprehensive Rules knowledge base, and produce evidence-grounded answers with validated citations.

The project is being implemented in phases. The current codebase contains the initial FastAPI backend and an empty frontend shell; chat functionality, card services, rules ingestion/retrieval, model integration, and the agent are not implemented yet.

## Current status

Completed stories:

- **P0-01:** Product scope and assumptions reviewed.
- **P0-02:** Layered architecture and single Investigation Agent baseline documented.
- **P0-03:** Repository conventions documented.
- **P0-04:** FastAPI backend skeleton, typed settings, versioned router, and health endpoint implemented.
- **P0-05:** Responsive Next.js Rules Assistant shell implemented.
- **P0-06:** Environment contract, safe example, and configuration validation implemented.
- **P0-07:** Health endpoint tests and backend/frontend test foundations verified.
- **P0-08:** Approved Comprehensive Rules source policy and refresh adapter documented and implemented.

The supplied P0-09 evaluation questions are imported as candidates. Their expected
answers and rule references still need manual verification before the core evaluation
can be scored.

See the [story backlog](docs/STORIES.md) for phase status and acceptance criteria.

## Repository layout

```text
mtg-judge-ai/
  backend/
    app/
      api/v1/       # Versioned HTTP routes
      core/         # Application settings and error handling
      evaluation/   # Evaluation dataset schema and scoring
      rules/        # Rules source policy and update support
      main.py       # FastAPI app factory and ASGI app
    tests/
      unit/
      integration/
      fixtures/     # Rules evaluation candidate dataset
    pyproject.toml
    .env.example
  frontend/
    app/            # Next.js application shell
    package.json
  docs/
    PRD.md
    SPEC.md
    STORIES.md
    REPOSITORY_CONVENTIONS.md
  .gitignore
```

Generated files, virtual environments, local `.env` files, and dependency/build output are excluded by the root `.gitignore`. The safe `backend/.env.example` is intended to be committed.

## Requirements

- Python 3.13 or newer
- Node.js 24 or newer and npm
- PowerShell on Windows (commands below use PowerShell syntax)

## Set up the backend locally

From the repository root:

```powershell
Set-Location .\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

If PowerShell does not allow environment activation, invoke the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

The backend reads `backend/.env` when started from `backend/`; process environment
variables take precedence. Names are case-insensitive; unrecognized names are
ignored. Restart the backend after changing settings because settings are cached.
The frontend currently has no application environment variables and does not
connect to the backend.

All current settings have defaults, so a missing `.env` or omitted variable is
valid. Explicit invalid values fail when the application is imported, before it
starts serving requests:

| Variable | Default | Contract |
|---|---|---|
| `APP_ENV` | `development` | Non-empty label containing letters, digits, `_`, or `-`; starts with a letter or digit. |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL` (case-insensitive). |
| `API_V1_PREFIX` | `/api/v1` | Non-root absolute path of URL-safe segments, without a trailing slash or `.` / `..` segments. |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated list or JSON array of HTTP(S) origins, with no credentials, paths, trailing slashes, queries, or fragments. An empty value or `[]` allows no origins. Wildcards are not supported. |

For example, `CORS_ORIGINS=http://localhost:3000,https://app.example.com`
allows both origins. Browser origin matching includes the scheme and port. Use
only trusted origins: the backend enables credentialed CORS.

No secrets are required by the current skeleton. Provider credentials and
database URLs listed in the specification are **planned**, not yet loaded or
validated; their stories must introduce and validate them when the integrations
exist. Keep real credentials in an ignored local `.env` or deployment secret
manager, never in `.env.example`, frontend code, `NEXT_PUBLIC_` variables, logs,
or commits. `.env.example` contains only non-secret defaults. If a credential is
exposed, revoke or rotate it; deleting a file does not erase Git history.
Validation messages suppress input values, but logs and diagnostic objects should
still be treated as potentially sensitive.

## Run backend checks

Run from `backend/` with the virtual environment active:

```powershell
python -m pytest
python -m ruff check app tests
python -m ruff format --check app tests
```

Tests use local fixtures and do not require live Scryfall, model, embedding, or database services.

## Set up and run the frontend

Install Node.js 24 or newer and npm. From the repository root, install the locked dependencies and start the development server:

```powershell
Set-Location .\frontend
npm ci
npm run dev
```

Open `http://localhost:3000`. The frontend runs independently of the backend for now. Press `Ctrl+C` in the terminal to stop the server.

## Test the frontend

From `frontend/`, run:

```powershell
npm test
npm run lint
npm run build
```

`npm test` runs the Vitest/React Testing Library component tests and the existing
lint-configuration tests once; `npm run test:lint` runs just the latter. The
component tests cover the synchronous Rules Assistant shell, not a full browser
or async server components. The build also checks TypeScript. To smoke-test the production build, stop the development server first, then run:

```powershell
npm start
```

Visit `http://localhost:3000` and check that the Rules Assistant shell renders. Resize the browser to check the mobile and desktop layouts. The question input and send button should be disabled: chat is not implemented yet. Press `Ctrl+C` to stop the server.

The lint configuration uses ESLint 10-compatible Next.js, TypeScript, React, and accessibility plugins rather than `eslint-config-next`, whose React, import, and accessibility plugins do not yet declare ESLint 10 support. The replacement React rules are not identical to the original rules. Its accessibility plugin's `minimatch` dependency is overridden to a patched version.

## GitHub CI

The [backend CI workflow](.github/workflows/backend-ci.yml) runs on pushes, pull requests, and manual dispatch. It installs the backend on Python 3.13, then checks lint, formatting, and tests. No secrets are needed. To require the checks before merging, configure a branch protection rule or ruleset in GitHub.

The [Dependabot configuration](.github/dependabot.yml) checks the backend's Python dependencies, frontend npm dependencies, and GitHub Actions weekly and opens pull requests for available updates. To receive vulnerability alerts and security update pull requests, enable the dependency graph, Dependabot alerts, and Dependabot security updates in the repository's GitHub security settings. These features are separate from the weekly version-update schedule. The backend has no lock file, so vulnerability coverage for transitive dependencies may be incomplete.

The workflow does not deploy the application; Railway deployment will be configured separately.

## Run the API locally

Run from `backend/`:

```powershell
python -m uvicorn app.main:app --reload
```

The API listens at `http://127.0.0.1:8000` by default.

Health check:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/health" -Method Get
```

The endpoint is a basic application liveness check; it does not check external
services or database readiness. Its path follows `API_V1_PREFIX`.

Expected response:

```json
{
  "status": "healthy",
  "service": "mtg-judge-ai",
  "version": "0.1.0"
}
```

Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

## Product and architecture decisions

The approved direction is documented in the [PRD](docs/PRD.md) and [technical specification](docs/SPEC.md). Key decisions include:

- One bounded Investigation Agent; deterministic RAG remains independently usable.
- GPT-4o-mini for generation and tool calling; `text-embedding-3-large` for embeddings.
- Vercel frontend, Railway backend, and Supabase PostgreSQL/pgvector, initially within free tiers.
- At most five recent conversations stored in browser storage; no account-backed history in the initial release.
- Server-retained chat and trace data purged after seven days.
- Rules refresh from the official Wizards publication, with validation before activating a newer local version.

These are planned integrations; they are not all implemented in the current backend.

## Documentation

- [Product requirements](docs/PRD.md)
- [Technical specification](docs/SPEC.md)
- [Implementation stories](docs/STORIES.md)
- [Repository conventions](docs/REPOSITORY_CONVENTIONS.md)
- [Rules source and refresh decision](docs/RULES_SOURCE.md)
