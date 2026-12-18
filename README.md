# cv-ranking

Evidence-based CV ranking platform: upload a job description (JD) and a batch of CVs, and get candidates scored against a weighted rubric with must-have checks, evidence, risks and suggested interview questions. Every analysis is saved per user, with a dashboard and a library of JDs and CVs.

## Repository layout

| Folder | What it is | Stack |
| --- | --- | --- |
| [`cv-ranking-fe/`](cv-ranking-fe) | Web app (dashboard, new ranking, analysis history, JD/CV library) | Next.js 15, React 19, TypeScript, Tailwind CSS |
| [`cv-ranking-be/`](cv-ranking-be) | REST API, file parsing, scoring engines, persistence | FastAPI, SQLAlchemy, SQLite or PostgreSQL, LangChain + OpenAI (optional) |

Two ranking engines are available:

- **heuristic**: runs locally with no API key, based on keyword, skill and experience matching.
- **openai**: uses an OpenAI model through LangChain structured output. Needs `OPENAI_API_KEY`.

Supported upload formats: `.txt`, `.md`, `.pdf`, `.docx`.

## Requirements

- Python 3.10+
- Node.js 20+ and npm

## Getting started

### 1. Backend (`cv-ranking-be`)

```bash
cd cv-ranking-be
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then set SECRET_KEY (required) and anything else you need
python -c "import secrets; print(secrets.token_urlsafe(48))"   # prints a value for SECRET_KEY
uvicorn app.main:app --reload --port 8008
```

The API runs at http://localhost:8008, with interactive docs at http://localhost:8008/docs.

Without any `DB_*` or `DATABASE_URL` settings the backend creates a local SQLite file, `cv_ranking_platform.db`, in the folder it runs from. Tables are created on startup.

### 2. Frontend (`cv-ranking-fe`)

```bash
cd cv-ranking-fe
npm ci
cp .env.local.example .env.local
npm run dev
```

Open http://localhost:3000, register an account and start a new analysis.

## Configuration

### Backend: `cv-ranking-be/.env`

| Variable | Default | Purpose |
| --- | --- | --- |
| `FRONTEND_ORIGIN` | `http://localhost:3000` | Allowed CORS origin(s), comma separated. Ports 3000 to 3002 on localhost are always allowed for development. |
| `SECRET_KEY` | none, required | Key that signs access tokens. At least 32 random characters; the API refuses to start without it. |
| `OPENAI_API_KEY` | empty | Enables the `openai` engine. |
| `OPENAI_MODEL` | `gpt-5-mini` | Default model for the `openai` engine. |
| `OPENAI_BATCH_SIZE` | `5` | CVs scored per model call by the `openai` engine. |
| `MAX_UPLOAD_MB` | `10` | Largest accepted JD or CV file. |
| `MAX_CV_FILES` | `50` | Most CVs accepted in one ranking. |
| `MAX_PDF_PAGES` | `50` | Most pages read from one PDF. |
| `DATABASE_URL` | empty | Full SQLAlchemy URL. Takes priority over the `DB_*` settings. |
| `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS`, `DATABASE`, `DB_SSLMODE` | `DB_PORT=5432`, `DB_SSLMODE=require` | PostgreSQL settings, used when host, user and database are all set. |

### Frontend: `cv-ranking-fe/.env.local`

| Variable | Default | Purpose |
| --- | --- | --- |
| `NEXT_PUBLIC_API_BASE` | `http://localhost:8008` | Base URL of the backend API. |

## API overview

All routes except health, register and login need an `Authorization: Bearer <token>` header.

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/health` | Service status, OpenAI and database info |
| POST | `/api/auth/register` | Create an account and get a token |
| POST | `/api/auth/login` | Sign in and get a token |
| GET | `/api/auth/me` | Current user |
| POST | `/api/rank` | Multipart form: `jd`, one or more `cvs`, `engine`, optional `model` and `analysis_title` |
| GET | `/api/analyses` | Saved analyses |
| GET | `/api/analyses/{id}` | One analysis with full results |
| GET | `/api/library/jds` | Saved job descriptions |
| GET | `/api/library/cvs` | Saved CVs |
| GET | `/api/dashboard` | Aggregate statistics |

## Development

Backend tests:

```bash
cd cv-ranking-be
pip install -r requirements-dev.txt
python -m pytest
```

Frontend checks:

```bash
cd cv-ranking-fe
npm run typecheck
npm run build
```

GitHub Actions runs both on every push to `main` and on every pull request (see [`.github/workflows/ci.yml`](.github/workflows/ci.yml)).
