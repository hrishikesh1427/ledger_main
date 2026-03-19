# How to Run Ledger (Beginner Guide)

This guide walks you through setting up Ledger step by step. No prior backend experience needed.

---

## What You Need Before Starting

- **Python 3.12+** — [Download here](https://www.python.org/downloads/)
- **Git** — [Download here](https://git-scm.com/downloads)
- **A code editor** — VS Code recommended

You do NOT need Docker for this guide. We'll use free cloud services instead.

---

## Step 1: Set Up Python Environment

Open your terminal and run:

```bash
cd E:\ledger_main

# Create a virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Activate it (Mac/Linux)
# source venv/bin/activate

# Install all dependencies
pip install -e ".[dev]"
```

> If you see errors about `torch` DLL, that's okay — the app will still work for auth, CRUD, etc. RAG features need a working PyTorch install.

---

## Step 2: Get Your API Keys

You need to create free accounts on a few platforms. Here's how to get each key:

---

### 2A: Supabase (Database) — REQUIRED

This replaces running PostgreSQL on your computer.

1. Go to [https://supabase.com](https://supabase.com) and click **Start your project** (sign up with GitHub)
2. Click **New Project**
3. Fill in:
   - **Name**: `ledger`
   - **Database Password**: pick something strong and **save it somewhere** — you'll need it
   - **Region**: pick the one closest to you
4. Click **Create new project** — wait ~2 minutes for it to spin up
5. Once ready, go to **Project Settings** (gear icon in left sidebar)
6. Click **Database** in the left menu
7. Scroll to **Connection string** section
8. Select **URI** tab
9. Copy the connection string — it looks like:
   ```
   postgresql://postgres.abcdefgh:[YOUR-PASSWORD]@aws-0-us-east-1.pooler.supabase.com:6543/postgres
   ```
10. Replace `[YOUR-PASSWORD]` with the password you set in step 3
11. **Important**: Change `postgresql://` to `postgresql+asyncpg://` (add `+asyncpg`)

Your final DATABASE_URL:
```
postgresql+asyncpg://postgres.abcdefgh:MyPassword123@aws-0-us-east-1.pooler.supabase.com:6543/postgres
```
> **Use the "Session Mode" (port 5432) connection string if the pooler one (port 6543) gives errors.** Change port 6543 to 5432 in the URL.

---

### 2B: HuggingFace (AI/LLM) — Needed for RAG features

1. Go to [https://huggingface.co](https://huggingface.co) and **Sign Up** (free)
2. Once logged in, go to [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
3. Click **Create new token**
4. Give it a name like `ledger`
5. Select **Read** access (that's enough)
6. Click **Create token**
7. Copy the token — it starts with `hf_`

```
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxxxxx
```

---

### 2C: Qdrant Cloud (Vector Database) — Needed for RAG features

1. Go to [https://cloud.qdrant.io](https://cloud.qdrant.io) and **Sign Up** (free tier available)
2. Click **Create Cluster**
3. Choose:
   - **Free tier**
   - **Region**: closest to you
   - **Name**: `ledger`
4. Click **Create**
5. Once created, you'll see a **URL** like:
   ```
   https://abc123-xyz.aws.cloud.qdrant.io
   ```
6. Go to **API Keys** and create one — copy the key

```
QDRANT_URL=https://abc123-xyz.aws.cloud.qdrant.io
QDRANT_API_KEY=your-qdrant-api-key-here
```

> **Alternative**: If you have Docker, you can skip Qdrant Cloud and run `docker run -p 6333:6333 qdrant/qdrant` locally. Leave `QDRANT_URL` empty in that case.

---

### 2D: Slack App (Integration) — Optional, for Slack features

1. Go to [https://api.slack.com/apps](https://api.slack.com/apps) and click **Create New App**
2. Choose **From scratch**
3. Enter:
   - **App Name**: `Ledger`
   - **Workspace**: pick your Slack workspace
4. Click **Create App**
5. In the left sidebar, click **OAuth & Permissions**
6. Scroll to **Scopes** > **Bot Token Scopes** and add:
   - `channels:history`
   - `channels:read`
   - `groups:history`
   - `groups:read`
   - `search:read`
   - `users:read`
   - `users:read.email`
7. Scroll to **Redirect URLs** and add:
   ```
   http://localhost:8000/api/integrations/slack/callback
   ```
8. Click **Save URLs**
9. Go to **Basic Information** in the sidebar
10. Under **App Credentials**, copy:

```
SLACK_CLIENT_ID=1234567890.1234567890
SLACK_CLIENT_SECRET=abc123def456...
SLACK_SIGNING_SECRET=xyz789...
```

---

### 2E: Google OAuth (Login) — Optional, for "Sign in with Google"

1. Go to [https://console.cloud.google.com](https://console.cloud.google.com)
2. Create a new project (or select existing), name it `Ledger`
3. In the search bar, search **APIs & Services** > click **Credentials**
4. Click **+ CREATE CREDENTIALS** > **OAuth client ID**
5. If prompted, configure the **OAuth consent screen** first:
   - User Type: **External**
   - App name: `Ledger`
   - User support email: your email
   - Developer email: your email
   - Click through the rest and **Save**
6. Now go back to **Credentials** > **+ CREATE CREDENTIALS** > **OAuth client ID**
7. Application type: **Web application**
8. Name: `Ledger`
9. Under **Authorized redirect URIs**, add:
   ```
   http://localhost:8000/api/auth/google/callback
   ```
10. Click **Create**
11. Copy the **Client ID** and **Client Secret**:

```
GOOGLE_CLIENT_ID=123456789-abcdef.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-xxxxxxxxxxxxxxxx
```

---

## Step 3: Create Your `.env` File

```bash
# Copy the example
cp .env.example .env
```

Now open `.env` in your editor and fill in the values you collected above.

**Auto-generate the secret keys** — run these commands and paste the output into `.env`:

```bash
# Generate JWT_SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate FIELD_ENCRYPTION_KEY
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Your `.env` should look something like this (with your real values):

```env
DATABASE_URL=postgresql+asyncpg://postgres.abcdefgh:MyPass@aws-0-us-east-1.pooler.supabase.com:6543/postgres
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=aBcDeFgHiJkLmNoPqRsTuVwXyZ123456
FIELD_ENCRYPTION_KEY=abc123def456ghi789jkl012mno345pqr678stu901vwx=
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxxxxx
QDRANT_URL=https://abc123.aws.cloud.qdrant.io
QDRANT_API_KEY=your-key-here
```

---

## Step 4: Run Database Migrations

This creates all the tables in your Supabase database:

```bash
# Generate the migration file
alembic revision --autogenerate -m "initial"

# Apply it to the database
alembic upgrade head
```

> If you see "Could not connect", double-check your `DATABASE_URL` in `.env`. Make sure you replaced the password and used `postgresql+asyncpg://`.

After this, go to your Supabase dashboard > **Table Editor** — you should see tables like `organizations`, `users`, `clients`, etc.

---

## Step 5: Start the API Server

```bash
uvicorn app.main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Started reloader process
```

Open your browser to:
- **http://localhost:8000/health** — should show `{"status": "ok"}`
- **http://localhost:8000/docs** — interactive API documentation (Swagger UI)

---

## Step 6: Test It

### Run the automated tests

```bash
pytest tests/ -v
```

### Try the API manually

**Register a user:**
```bash
curl -X POST http://localhost:8000/api/auth/register -H "Content-Type: application/json" -d "{\"email\": \"you@example.com\", \"password\": \"mypassword\", \"full_name\": \"Your Name\", \"org_name\": \"My Agency\"}"
```

You'll get back a token:
```json
{
  "access_token": "eyJhbG...",
  "refresh_token": "eyJhbG...",
  "token_type": "bearer"
}
```

**Create a client** (use the `access_token` from above):
```bash
curl -X POST http://localhost:8000/api/clients -H "Content-Type: application/json" -H "Authorization: Bearer eyJhbG..." -d "{\"name\": \"Acme Corp\", \"status\": \"active\"}"
```

Or just use the **Swagger UI** at http://localhost:8000/docs — click "Authorize", paste your token, and test any endpoint with the "Try it out" button.

---

## Step 7: Start Workers (Optional — for Slack sync)

Workers process background jobs like syncing Slack messages. You need Redis running for this.

**Option A — Local Redis (with Docker):**
```bash
docker run -d -p 6379:6379 redis:7-alpine
```

**Option B — Cloud Redis (Upstash, free tier):**
1. Go to [https://upstash.com](https://upstash.com), sign up
2. Create a Redis database
3. Copy the connection URL and put it in your `.env` as `REDIS_URL`

**Then start the worker** (in a new terminal):
```bash
# Activate venv first
venv\Scripts\activate

# Start worker
celery -A app.worker.celery_app worker --loglevel=info --pool=solo -Q ingestion,sync,default
```

> Use `--pool=solo` on Windows. On Mac/Linux you can omit it.

---

## What Works Without External Services

| Feature | Supabase | HuggingFace | Qdrant | Slack | Redis |
|---|---|---|---|---|---|
| Auth (register/login) | Required | - | - | - | - |
| Client CRUD | Required | - | - | - | - |
| Org management | Required | - | - | - | - |
| Slack sync | Required | - | - | Required | Required |
| RAG queries | Required | Required | Required | - | - |
| Background jobs | Required | - | - | - | Required |

**Start with just Supabase** — you can use auth, CRUD, and the full REST API. Add the other services as you need them.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError` | Make sure venv is activated: `venv\Scripts\activate` |
| `Could not connect to database` | Check `DATABASE_URL` in `.env`. Use port `5432` instead of `6543` if pooler fails |
| `torch DLL error` on Windows | Run `pip install torch --force-reinstall` or ignore — only affects RAG features |
| `connection refused` to Redis | Start Redis first, or set `REDIS_URL` to a cloud Redis |
| Tests fail | Make sure you ran `pip install -e ".[dev]"` with the `[dev]` part |
| Alembic errors | Make sure `DATABASE_URL` is correct and the database is reachable |

---

## Project Structure (for reference)

```
app/
├── api/            # API endpoints (auth, clients, org, query, integrations)
├── auth/           # JWT tokens, password hashing, OAuth
├── db/             # Database connection and base models
├── ingestion/      # Text chunking, embedding, vector storage
├── integrations/   # Slack connector (OAuth, sync, message processing)
├── models/         # Database table definitions (10 tables)
├── rag/            # AI query engine (retriever, LLM, LangGraph)
├── schemas/        # Request/response data shapes
├── services/       # Business logic
└── worker/         # Background task definitions (Celery)
tests/              # Automated tests
```
