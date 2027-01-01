# Splity (SpendSavvy)

AI-powered expense splitting: friends, groups, balances, settlements, receipt OCR, spending analytics and a chat
assistant. React frontend, Python/FastAPI backend, PostgreSQL.

## Structure

```text
Splity/
├── api/                  # FastAPI backend (port 5000)
│   ├── app/
│   │   ├── api/routes/   # REST endpoints (/api/*)
│   │   ├── services/     # Business rules: expenses, ledger, groups, receipts, analytics
│   │   ├── ai/           # Chat agent, tools, text-to-SQL, RAG, OCR, voice
│   │   ├── db/           # SQLAlchemy models and session
│   │   └── mcp_server.py # MCP server (Claude Desktop, Cursor...)
│   ├── alembic/          # Database migrations
│   ├── evals/            # AI evaluation suites
│   └── tests/
├── frontend/             # React + Vite app (port 3000)
└── docker-compose.yml    # PostgreSQL 16 + pgvector
```

## Run locally

You need Docker, [uv](https://docs.astral.sh/uv/) and Node.js (only to run the React frontend).

**1. Database and backend**

```bash
docker compose up -d db
cd api
cp .env.example .env          # set JWT_SECRET and GEMINI_API_KEY
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 5000
```

**2. Frontend** (in a second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. API docs are at http://localhost:5000/docs.

Optional demo data: `uv run python -m scripts.seed_demo` (from `api/`).

## Accounts

There is one account type: user. The admin-only AI Ops page is limited to the emails in the `ADMIN_EMAILS` setting.

## More

- Backend, tests, AI design and MCP setup: [api/README.md](api/README.md)
- AI evaluation: [api/evals/README.md](api/evals/README.md)
