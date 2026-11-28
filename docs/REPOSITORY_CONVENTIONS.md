# Repository Conventions

## Layout

The repository uses separate backend and frontend projects:

```text
mtg-judge-ai/
  backend/
    app/
    tests/
  frontend/
    app/
    components/
    lib/
  docs/
  evaluation/
```

The `docs/` directory contains product, architecture, and delivery documents. Evaluation data and runners may remain in `backend/evaluation/` or in a dedicated `evaluation/` directory after P3-01.

## Backend

- Use Python and FastAPI.
- Follow PEP 8 and keep modules focused on one responsibility.
- Add public behavior to the smallest relevant module instead of adding broad utility modules.
- Use Pydantic models for API and domain boundaries.
- Use provider protocols/interfaces for LLM, embedding, and external API implementations.
- Keep domain logic independent of FastAPI and provider SDK implementations.
- Use pytest for unit and integration tests.
- Place tests under `backend/tests/unit/`, `backend/tests/integration/`, and `backend/tests/evaluation/`.

## Frontend

- Use Next.js, React, and Tailwind CSS.
- Co-locate component tests with components or place tests in a clearly named test directory.
- Keep API clients and types in `frontend/lib/api/` and `frontend/lib/types/`.
- Use accessible semantic HTML and keyboard-operable controls.
- Keep server/provider secrets outside frontend code.

## Naming

- Use stable `P#-##` story IDs in plans and completion records.
- Use snake_case for Python modules, functions, variables, and database columns.
- Use camelCase for JavaScript/TypeScript variables and functions.
- Use PascalCase for React components and Pydantic models.
- Use kebab-case for Markdown file names.

## Configuration

- Load configuration from environment variables.
- Never commit real secrets or `.env` files.
- Add safe variable names and placeholders to `.env.example`.
- Validate required settings at startup and fail clearly for invalid configuration.

## Testing

Tests must be deterministic by default:

- Mock Scryfall, model, embedding, and database dependencies where appropriate.
- Use recorded fixtures instead of live providers in ordinary unit tests.
- Test success, validation, provider failure, ambiguity, and bounded-execution paths.
- Add focused tests for behavior introduced by a story.

Before P0-04 and P0-05 add project-specific commands, a clean checkout must be able to install dependencies and run the documented test/build commands.

## Formatting and quality

- Backend: format with Ruff, lint with Ruff, and test with pytest.
- Frontend: run `npm test` for component and lint-configuration tests, lint with the Next.js/ESLint configuration, and verify production builds.
- Run focused tests before full suites.
- Do not add unrelated fixes or architecture changes in a story.

## Documentation

- PRD owns product intent.
- SPEC owns technical design and implementation constraints.
- STORIES owns phase/story scope and completion evidence.
- Update directly related documentation with behavior or setup changes.

## Story workflow

For each story:

1. Read the PRD, SPEC, and matching story.
2. Inspect existing repository behavior.
3. Implement only the approved scope.
4. Add focused tests.
5. Run relevant checks.
6. Record changes, tests, risks, and follow-up dependencies.

Major architecture changes, dependency additions/removals, data deletion, source changes, or material recurring cost require explicit approval.
