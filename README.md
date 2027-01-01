# Splity

**Splity is a web app for sharing expenses with friends and groups.** You record who paid, Splity works out who owes
whom, and a built-in AI assistant can read receipts, answer questions about your spending and add expenses from a chat
message.

> In the app's screens the product is called **SpendSavvy**. Splity and SpendSavvy are the same application.

**New here?** Sections 1 to 3 explain the product in plain language. Sections 4 to 9 are for developers.

| For everyone | For developers |
|---|---|
| [1. What problem it solves](#1-what-problem-it-solves) | [4. System design](#4-system-design) |
| [2. What you can do](#2-what-you-can-do) | [5. How the main features work](#5-how-the-main-features-work) |
| [3. Business terms and rules](#3-business-terms-and-rules) | [6. Database](#6-database) |
| [10. Technical words explained](#10-technical-words-explained) | [7. Security](#7-security) |
| | [8. Run it on your computer](#8-run-it-on-your-computer) |
| | [9. Project guide](#9-project-guide) |

---

## 1. What problem it solves

When people share costs (a trip, a flat, a dinner), someone pays first and the others owe them. After a few bills it
becomes hard to remember who owes what.

**Example.** Four friends go to dinner and Asha pays the ₹1,000 bill.

1. Asha adds the expense and splits it equally. Each person's share is ₹250.
2. Splity now shows that Rahul, Priya and Sam each owe Asha ₹250.
3. Rahul pays Asha back ₹250 in cash or by bank transfer, and the repayment is recorded in Splity.
4. Rahul's balance with Asha is now ₹0. Priya and Sam still owe ₹250 each.

**Splity does not move real money.** It keeps the record. People pay each other outside the app.

## 2. What you can do

| Feature | What it does | Where |
|---|---|---|
| Dashboard | Shows what you owe, what you are owed, and recent activity | Dashboard |
| Expenses | Add a personal expense or split one equally, and see your history | Expenses |
| Friends | Find people and add them as friends | Friends & Debts |
| Groups | Share expenses and chat with a fixed set of people, such as flatmates | Groups |
| Analytics | Shows your spending by category and by month | Analytics |
| Notifications | Tells you when someone adds you to an expense or group, or records a repayment | Notifications |
| Receipt reading *(AI)* | Reads a photo of a bill and splits it item by item | OCR Receipts |
| Assistant *(AI)* | Answers questions and prepares changes from typed or spoken messages | AI Assistant |
| Auto-categorize *(AI)* | Suggests a category for an expense | Add Expense |

Things you can type to the assistant:

- "Who owes me money?"
- "How much did I spend on coffee last month?"
- "Split 600 dinner with Rahul and Priya"
- "I paid Rahul back 250"

**Without an AI key, everything except the AI features still works.**

## 3. Business terms and rules

### Terms

| Term | Meaning |
|---|---|
| **Expense** | A bill that one person paid, such as a ₹1,000 dinner |
| **Payer** | The person who paid the whole bill |
| **Share** | The part of a bill that belongs to one person |
| **Split** | How a bill is divided into shares |
| **Personal expense** | An expense with no one else on it |
| **Balance** | The total one person owes another, after all shares and repayments |
| **Settlement** | A repayment that reduces a balance |
| **Group** | A set of people who share expenses |
| **Receipt** | A photo of a bill, and the items read from it |

### Ways to split a bill

| Split | Example for a ₹1,000 bill | Available in |
|---|---|---|
| Equal | 4 people pay ₹250 each | Add Expense form, assistant |
| Percentage | 60% and 40%: ₹600 and ₹400 | Assistant |
| Custom | You choose each amount: ₹700 and ₹300 | Assistant |
| By item | Each person pays for what they ordered | OCR Receipts, assistant |

### Rules the app always follows

1. **Shares always add up to the exact total.** If ₹100 is split three ways, the shares are ₹33.34, ₹33.33 and ₹33.33.
2. **Your spending is your share, not the whole bill.** If you pay ₹1,000 for four people, your spending is ₹250.
3. **A settlement is not spending.** Paying a friend back never appears in your spending totals.
4. **You cannot settle more than is owed.**
5. **You can only split with your friends**, or with group members when it is a group expense.
6. **The AI cannot change your data by itself.** It prepares a change, and nothing is saved until you press
   **Confirm**.

### How a balance is calculated

From your point of view, your balance with a friend is:

```text
  their share of bills you paid
- your share of bills they paid
+ repayments you made to them
- repayments they made to you
```

A **positive** balance means they owe you. A **negative** balance means you owe them.

---

## 4. System design

Splity has three main parts: a website, a backend that holds all the rules, and a database. The backend calls outside
AI models when an AI feature is used.

```mermaid
flowchart TB
    user(["User"])
    web["<b>Website</b><br/>React + Vite, port 3000"]
    mcpclient["<b>Other AI apps</b> (optional)<br/>e.g. Claude Desktop"]

    subgraph backend["Backend: Python + FastAPI"]
        api["<b>API routes</b>, port 5000<br/>check login and input"]
        mcp["<b>MCP server</b>"]
        ai["<b>AI layer</b><br/>chat agent, tools, receipts, search"]
        services["<b>Services</b><br/>business rules for money, groups, friends"]
    end

    db[("<b>PostgreSQL</b><br/>+ pgvector, port 5432")]
    files[["<b>Receipt images</b><br/>uploads folder"]]
    llm["<b>AI models</b><br/>Google Gemini through LiteLLM"]

    user --> web
    web -->|"/api requests"| api
    mcpclient --> mcp
    api --> services
    api --> ai
    mcp --> ai
    ai --> services
    ai --> llm
    ai --> db
    services --> db
    services --> files
```

### What each part does

| Part | Responsibility | Code |
|---|---|---|
| Website | Shows the screens and sends requests to the backend | [`frontend/src`](frontend/src) |
| API routes | Receive requests, check the login and validate input | [`api/app/api`](api/app/api) |
| Services | Apply the business rules from section 3 | [`api/app/services`](api/app/services) |
| AI layer | Runs the assistant, receipt reading, voice and search | [`api/app/ai`](api/app/ai) |
| MCP server | Lets other AI apps use the same tools as the assistant | [`api/app/mcp_server.py`](api/app/mcp_server.py) |
| Database | Stores all data except receipt images | [`api/app/db/models.py`](api/app/db/models.py) |

### Technology

| Area | Used | Why |
|---|---|---|
| Website | React 19, Vite 6, Tailwind CSS, Recharts | Fast interactive pages and charts |
| Backend | Python 3.12+, FastAPI, Pydantic | Validates input and creates API docs automatically |
| Database | PostgreSQL 16, SQLAlchemy, Alembic | Reliable storage for money records, with versioned changes |
| AI search | pgvector | Keeps AI search inside the same database |
| AI models | LiteLLM, Google Gemini | The model can be changed in settings |
| AI assistant | LangGraph | Controls the assistant step by step |
| Login | JWT, bcrypt | Signed login tokens and safely stored passwords |

### Main design decisions

- **One place for business rules.** The website and the assistant use the same services, so they follow the same rules
  and show the same balances.
- **Balances are calculated, not stored.** They come from expenses and settlements each time, so they cannot drift away
  from the real records.
- **Exact money arithmetic.** Splits are calculated in whole paise, which avoids rounding errors.
- **AI proposes, people approve.** Every change from the AI waits for the user.

## 5. How the main features work

### Adding a shared expense

```mermaid
sequenceDiagram
    actor U as User
    participant W as Website
    participant A as Backend
    participant D as Database
    U->>W: Enter ₹1,000 dinner for 4 people
    W->>A: POST /api/expenses/create
    A->>A: Check login, amount and people
    A->>A: Calculate exact shares (₹250 each)
    A->>D: Save expense, shares and notifications together
    D-->>A: Saved
    A-->>W: Expense and shares
    W-->>U: Show it in the expense list
```

Everything is saved in one step. If any part fails, nothing is saved.

### Asking the AI assistant

```mermaid
sequenceDiagram
    actor U as User
    participant A as Backend (AI agent)
    participant M as AI model
    participant D as Database
    U->>A: "Split 600 dinner with Rahul"
    A->>M: Message and list of allowed tools
    M-->>A: Use the create_expense tool
    A->>D: Store a proposal (not an expense yet)
    A-->>U: Show a card with Confirm and Cancel
    U->>A: Press Confirm
    A->>D: Save the real expense
    A-->>U: Done
```

- The AI can use only a fixed list of **tools**, such as "get balances" or "create expense".
- **Questions** are answered directly. **Changes** become a proposal that expires after 10 minutes and can run only once.
- If a name is unclear (two friends called Ram), the assistant is told so and asks instead of guessing.
- If the first AI model fails, the app tries backup models. If all fail, the chat explains why and changes nothing.

The assistant finds answers in three ways:

| Question | Method |
|---|---|
| "Who owes me money?" | Calls the same balance calculation as the website |
| "How much did I spend on food in May?" | **Text-to-SQL:** the AI writes a read-only database query, which is checked before it runs |
| "What did I order at that restaurant?" | **RAG:** searches your receipts, expense notes and group chats by meaning and by keyword |

### Reading a receipt

```mermaid
flowchart LR
    a["Upload a photo"] --> b["AI reads items,<br/>tax and total"]
    b --> c{"Do the numbers<br/>add up?"}
    c -->|Yes| d["Parsed"]
    c -->|No| e["Needs review"]
    d --> f["Describe who<br/>had what"]
    e --> f
    f --> g["Check each<br/>person's share"]
    g --> h["Create the expense"]
```

Tax, tip and discount are divided in proportion to what each person ordered. If the photo cannot be read, it is saved
and marked as failed.

## 6. Database

The main tables and how they connect:

```mermaid
erDiagram
    users ||--o{ expenses : pays
    expenses ||--|{ expense_splits : "is divided into"
    users ||--o{ expense_splits : owes
    users ||--o{ settlements : "pays or receives"
    users ||--o{ friendships : has
    users ||--o{ group_members : joins
    groups ||--|{ group_members : has
    groups |o--o{ expenses : contains
    groups ||--o{ group_messages : contains
    users ||--o{ receipts : uploads
    receipts ||--o{ receipt_items : lists
    receipts |o--o| expenses : becomes
    users ||--o{ notifications : receives

    users {
        string id PK
        string name
        string email
        string password_hash
    }
    expenses {
        string id PK
        string paid_by FK
        string group_id FK
        decimal amount
        string category
        string split_type
    }
    expense_splits {
        string expense_id FK
        string user_id FK
        decimal amount
    }
    settlements {
        string id PK
        string payer_id FK
        string payee_id FK
        decimal amount
    }
    receipts {
        string id PK
        string user_id FK
        string status
        decimal total
        string expense_id FK
    }
```

| Tables | What they store |
|---|---|
| `users`, `friendships` | Accounts and who is friends with whom |
| `groups`, `group_members`, `group_messages` | Groups, their members and their chat |
| `expenses`, `expense_splits` | Bills, and each person's share |
| `settlements` | Repayments |
| `receipts`, `receipt_items` | Scanned bills and their items |
| `notifications` | Alerts for each user |
| `ai_conversations`, `ai_messages` | Chats with the assistant |
| `ai_pending_actions` | AI proposals and whether they were confirmed |
| `documents`, `sql_examples` | Data that supports AI search and AI-written queries |
| `ai_traces` | A log of AI requests: time, cost and errors |

## 7. Security

| Risk | Protection |
|---|---|
| Stolen passwords | Passwords are stored only as bcrypt hashes. New ones need 8+ characters with upper case, lower case and a number |
| Password guessing | 10 sign-in attempts per 15 minutes from one address |
| Seeing other people's data | The user is identified only by the signed login token, which lasts 7 days. Non-members cannot open a group |
| AI changing data | Every change needs the user's confirmation |
| AI reading too much | AI-written queries are read-only, limited to approved views, and filtered to the current user |
| Hidden instructions in receipts or messages (*prompt injection*) | That text is treated as data, suspicious text is flagged, and the confirmation card shows a warning |
| Unsafe uploads | Receipts must be real JPEG, PNG or WebP images up to 8 MB, and only their owner can open them |

**Data sent outside the app:** AI features send the text, receipt image or voice recording to the AI provider. If Langfuse
keys are set, AI requests are also sent to Langfuse for monitoring.

---

## 8. Run it on your computer

### You need

- [Docker](https://www.docker.com/products/docker-desktop/), to run the database
- [uv](https://docs.astral.sh/uv/), to run the Python backend
- [Node.js](https://nodejs.org/), only to run the React website
- Optional: a Gemini API key from [Google AI Studio](https://aistudio.google.com), for the AI features

### First-time setup

Run these from the main project folder:

```bash
docker compose up -d db          # start the database

cd api
cp .env.example .env             # then edit .env, see Settings below
uv sync                          # install backend packages
uv run alembic upgrade head      # create the database tables
uv run python -m scripts.seed_demo   # optional: add sample data

cd ../frontend
npm install                      # install website packages
```

### Start the app

Use two terminals, both starting from the main project folder:

```bash
# Terminal 1: backend
docker compose up -d db
cd api
uv run uvicorn app.main:app --reload --port 5000
```

```bash
# Terminal 2: website
cd frontend
npm run dev
```

| Open | Address |
|---|---|
| The app | http://localhost:3000 |
| Interactive API documentation | http://localhost:5000/docs |

If you added the sample data, sign in with `demo@splity.app` and `Demo@12345`. Use it only on your own computer.

### Settings

These go in `api/.env`. This file holds secrets and must never be added to git.

| Setting | Needed? | Meaning |
|---|---|---|
| `DATABASE_URL` | Yes | Database address. The example value works with Docker |
| `JWT_SECRET` | Yes | Random text of at least 32 characters, used to sign logins |
| `GEMINI_API_KEY` | For AI | Google Gemini key |
| `LLM_MODEL` | No | Main AI model. Default: `gemini/gemini-3.8-flash` |
| `CORS_ORIGINS` | No | Website addresses allowed to call the backend |
| `ADMIN_EMAILS` | No | Who can open the AI Ops page, for example `["you@example.com"]` |
| `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` | No | Turn on AI monitoring in Langfuse |

**Restart the backend after changing `.env`.**

### Common problems

| You see | What to do |
|---|---|
| "HTTP error 500" on every action | The backend is probably not running. Check terminal 1 |
| Database connection error | Open Docker, then run `docker compose up -d db` |
| "AI models are very busy" | The AI provider is overloaded. Try again in a few minutes |
| "AI request limit ... used up" | The key's quota is finished. Wait for the reset or use a paid plan |
| "AI API key was not accepted" | Check `GEMINI_API_KEY`, then restart the backend |

## 9. Project guide

```text
Splity/
├── api/                    Backend (Python)
│   ├── app/
│   │   ├── api/            API routes and input checks
│   │   ├── services/       Business rules: splits, balances, groups
│   │   ├── ai/             Assistant, receipts, voice, search
│   │   ├── core/           Settings, login security, rate limits
│   │   ├── db/             Database tables and connection
│   │   └── mcp_server.py   Access for other AI apps
│   ├── alembic/            Database change history
│   ├── evals/              AI quality tests
│   ├── scripts/            Sample data
│   └── tests/              Automated tests
├── frontend/               Website (React)
│   └── src/
│       ├── pages/          One file per screen
│       ├── components/     Reusable screen parts
│       └── services/       Calls to the backend
├── docs/report-source/     Source of the project report
└── docker-compose.yml      Database setup
```

### API overview

Every address starts with `/api`. All need a login except sign-up, sign-in and the health check. The full list is at
http://localhost:5000/docs.

| Area | Address | Used for |
|---|---|---|
| Login | `/auth` | Sign up and sign in |
| People | `/users`, `/friends` | Profile, search, friends and reminders |
| Groups | `/groups` | Groups, their expenses and messages |
| Expenses | `/expenses` | Create, list, balances and settlements |
| Receipts | `/receipts` | Upload, read and split receipts |
| Reports | `/dashboard`, `/analytics` | Totals and charts |
| Notifications | `/notifications` | List and mark as read |
| AI | `/ai` | Chat, confirm or cancel, voice and AI Ops |
| Health | `/health` | Check that the backend is running |

### Tests

```bash
cd api
uv run pytest tests/unit         # quick tests, no database needed
```

Without a test database, `uv run pytest` skips the database tests. See [api/README.md](api/README.md) to run them all.
**The test database is erased on every run, so never point the tests at your real one.**

### Known limits

- There is one account type. The app has no password reset.
- Expenses cannot be edited or deleted, and members cannot be added to a group after it is created.
- Repayments are recorded through the assistant or the API. There is no "settle up" button yet.
- The side menu is hidden on phones and small windows.
- Rate limits are kept in memory, so they work correctly only with a single backend process.

### More documents

- [api/README.md](api/README.md): backend details, all tests, and connecting Claude Desktop
- [api/evals/README.md](api/evals/README.md): how AI quality is measured

## 10. Technical words explained

| Word | Plain meaning |
|---|---|
| **Frontend** | The part you see and click: the website |
| **Backend** | The program behind the website that applies the rules and saves data |
| **API** | The set of addresses the website uses to talk to the backend |
| **Database** | Where the app's information is stored permanently |
| **Migration** | A recorded change to the database structure, applied with Alembic |
| **JWT (login token)** | A signed pass the website shows with each request to prove who you are |
| **Hash** | A one-way scrambled form of a password. The original cannot be read back |
| **Rate limit** | A maximum number of requests in a period of time |
| **Docker** | A tool that runs software, here the database, without installing it by hand |
| **AI model (LLM)** | The AI that understands and writes text, such as Gemini |
| **AI agent** | An AI model that can use a fixed list of tools to complete a task |
| **OCR** | Reading text from a photo |
| **Text-to-SQL** | Turning a question into a database query |
| **RAG** | Finding relevant records first, then letting the AI answer from them |
| **MCP** | A standard way for AI apps to use another app's tools |
