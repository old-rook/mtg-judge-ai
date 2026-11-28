# MTG-Judge-AI

An unofficial Magic: The Gathering rules research assistant. The planned application will identify cards, retrieve Scryfall card data and rulings, search a versioned Comprehensive Rules knowledge base, and produce evidence-grounded answers with validated citations.

The project is being implemented in phases. The current codebase contains the initial FastAPI backend foundation; the chat UI, card services, rules ingestion/retrieval, model integration, and agent are not implemented yet.

## Current status

Completed stories:

- **P0-01:** Product scope and assumptions reviewed.
- **P0-02:** Layered architecture and single Investigation Agent baseline documented.
- **P0-03:** Repository conventions documented.
- **P0-04:** FastAPI backend skeleton, typed settings, versioned router, and health endpoint implemented.

See the [story backlog](docs/STORIES.md) for phase status and acceptance criteria.

## Repository layout

```text
mtg-judge-ai/
  backend/
    app/
      api/v1/       # Versioned HTTP routes
      core/         # Application settings and error handling
      main.py       # FastAPI app factory and ASGI app
    tests/
      unit/
      integration/
    pyproject.toml
    .env.example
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

The current settings are:

| Variable | Default | Purpose |
|---|---|---|
| `APP_ENV` | `development` | Application environment label |
| `LOG_LEVEL` | `INFO` | Application log level |
| `API_V1_PREFIX` | `/api/v1` | Prefix for versioned API routes |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated allowed browser origins |

Settings are validated at startup. Keep real secrets out of the repository; no provider credentials are needed for the current skeleton.

## Run checks

Run from `backend/` with the virtual environment active:

```powershell
python -m pytest
python -m ruff check app tests
python -m ruff format --check app tests
```

Tests use local fixtures and do not require live Scryfall, model, embedding, or database services.

## GitHub CI

The [backend CI workflow](.github/workflows/backend-ci.yml) runs on pushes, pull requests, and manual dispatch. It installs the backend on Python 3.13, then checks lint, formatting, and tests. No secrets are needed. To require the checks before merging, configure a branch protection rule or ruleset in GitHub.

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
