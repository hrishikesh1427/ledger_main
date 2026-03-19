# Ledger Backend — Complete Codebase Guide
> Written for someone who knows Python but is new to web backends.

---

## Table of Contents
1. [The Big Picture](#1-the-big-picture)
2. [Folder Structure](#2-folder-structure)
3. [Concept: What is FastAPI?](#3-concept-what-is-fastapi)
4. [Entry Point — main.py](#4-entry-point--mainpy)
5. [Concept: What is a Database ORM?](#5-concept-what-is-a-database-orm)
6. [Database Setup — db/](#6-database-setup--db)
7. [Models — The Tables](#7-models--the-tables)
8. [Concept: What are Schemas / Pydantic?](#8-concept-what-are-schemas--pydantic)
9. [Concept: What is async/await?](#9-concept-what-is-asyncawait)
10. [Auth System](#10-auth-system)
11. [Dependencies — The Middleware Layer](#11-dependencies--the-middleware-layer)
12. [API Routes](#12-api-routes)
13. [Services — The Business Logic](#13-services--the-business-logic)
14. [RAG System (AI Queries)](#14-rag-system-ai-queries)
15. [Ingestion Pipeline](#15-ingestion-pipeline)
16. [Integrations (Slack)](#16-integrations-slack)
17. [Background Jobs (Celery)](#17-background-jobs-celery)
18. [Config & .env](#18-config--env)
19. [How a Request Flows End-to-End](#19-how-a-request-flows-end-to-end)

---

## 1. The Big Picture

Think of this backend as a **smart filing cabinet for an agency**.

```
Your Slack  ──►  Ledger ingests messages  ──►  Stores as vectors in Qdrant
                                                         │
User asks a question  ──►  AI searches vectors  ──►  LLM answers  ──►  Response
```

It has 3 main jobs:
1. **CRUD** — Create/Read/Update/Delete clients, organisations, queries (normal database stuff)
2. **Ingestion** — Pull messages from Slack, convert to vectors, store in a vector database
3. **RAG** — When you ask a question, search those vectors, feed them to an LLM, return the answer

---

## 2. Folder Structure

```
app/
├── main.py              ← App entry point (the "front door")
├── config.py            ← All settings/env variables
├── dependencies.py      ← Reusable "who is this user?" logic
│
├── api/                 ← HTTP route handlers (what URL does what)
│   ├── router.py        ← Connects all routes together
│   ├── auth.py          ← /api/auth/...
│   ├── clients.py       ← /api/clients/...
│   ├── organizations.py ← /api/org/...
│   ├── queries.py       ← /api/query/...
│   └── integrations.py  ← /api/integrations/...
│
├── services/            ← Business logic (the "brain")
│   ├── auth_service.py
│   ├── client_service.py
│   ├── org_service.py
│   ├── query_service.py
│   └── integration_service.py
│
├── models/              ← Database table definitions
│   ├── user.py
│   ├── organization.py
│   ├── client.py
│   ├── commitment.py
│   ├── health_score.py
│   ├── query.py
│   ├── integration.py
│   ├── ingested_document.py
│   ├── alert.py
│   └── digest.py
│
├── schemas/             ← Request/response shapes (validation)
│   ├── auth.py
│   ├── client.py
│   ├── organization.py
│   ├── query.py
│   ├── integration.py
│   └── common.py
│
├── auth/                ← Authentication utilities
│   ├── jwt.py           ← Create/decode tokens
│   ├── passwords.py     ← Hash/verify passwords
│   ├── permissions.py   ← Role checks
│   └── google_oauth.py  ← Google login flow
│
├── db/                  ← Database connection
│   ├── base.py          ← Base model class + shared mixins
│   └── session.py       ← DB connection pool
│
├── rag/                 ← AI query engine
│   ├── engine.py        ← Orchestrates the full query flow
│   ├── graph.py         ← LangGraph pipeline (parse → retrieve → answer)
│   ├── retriever.py     ← Searches Qdrant for relevant docs
│   ├── embeddings.py    ← Converts text to vectors for search
│   ├── llm.py           ← Connects to the language model
│   └── prompts.py       ← Prompt templates for the LLM
│
├── ingestion/           ← Data processing pipeline
│   ├── pipeline.py      ← Main orchestrator
│   ├── chunker.py       ← Splits long text into pieces
│   ├── embedder.py      ← Turns text into vectors
│   ├── normalizer.py    ← Cleans/standardizes messages
│   └── vector_store.py  ← Saves vectors to Qdrant
│
├── integrations/        ← Third-party connectors
│   └── slack/
│       ├── oauth.py     ← Slack login flow
│       ├── sync.py      ← Fetch messages from Slack
│       ├── normalizer.py← Slack-specific message cleaning
│       ├── schemas.py   ← Slack data shapes
│       └── mcp_server.py← MCP tool server for Slack
│
└── worker/              ← Background jobs
    ├── celery_app.py    ← Celery configuration
    └── tasks/
        ├── ingestion.py ← "Process this document" tasks
        └── sync.py      ← "Sync Slack" tasks
```

---

## 3. Concept: What is FastAPI?

You know how a Python function takes inputs and returns outputs?

```python
def add(a, b):
    return a + b
```

**FastAPI** does the same thing but over the internet. A browser or app sends an HTTP request, FastAPI calls a Python function, and returns the result as JSON.

```python
# Normal Python
def get_user(user_id):
    return {"name": "Alice", "id": user_id}

# FastAPI version — same idea, but accessible via URL
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"name": "Alice", "id": user_id}
```

When someone visits `http://localhost:8000/users/42`, FastAPI runs that function and sends back `{"name": "Alice", "id": 42}`.

**Key terms:**
- `@app.get(...)` — decorator that says "this function handles GET requests to this URL"
- `@app.post(...)` — handles POST requests (sending data to create something)
- `@app.patch(...)` — partial update
- `@app.delete(...)` — delete something
- `response_model=` — tells FastAPI what shape the response should be

---

## 4. Entry Point — main.py

```python
# app/main.py

app = FastAPI(title="Ledger", lifespan=lifespan)

# CORS: allow the frontend (localhost:3000) to talk to this backend
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], ...)

# Attach all routes under /api
app.include_router(api_router, prefix="/api")

@app.get("/health")
async def health():
    return {"status": "ok"}
```

**What is CORS?**
Browsers block JavaScript on one domain from calling APIs on a different domain by default.
CORS (Cross-Origin Resource Sharing) is the server saying "hey, I allow requests from localhost:3000" — so the frontend can talk to the backend.

**What is `lifespan`?**
It's a function that runs code on startup and shutdown. Here it closes the database connection cleanly when the server stops.

**What is `include_router`?**
Instead of putting all routes in one file (which would be huge), FastAPI lets you split routes into multiple files and join them here.

---

## 5. Concept: What is a Database ORM?

Normally talking to a database means writing raw SQL:
```sql
SELECT * FROM users WHERE email = 'alice@example.com';
```

An **ORM** (Object Relational Mapper) lets you use Python classes and objects instead:
```python
user = await db.execute(select(User).where(User.email == "alice@example.com"))
```

The ORM translates your Python into SQL automatically.

**SQLAlchemy** is the ORM used here. It's the most popular Python ORM.

**Why async?**
When the backend is waiting for the database (which takes ~100ms), a normal (synchronous) server just sits idle. An `async` server can handle other requests while waiting. This makes it much faster under load.

---

## 6. Database Setup — db/

### db/base.py — The Template Every Table Uses

```python
class Base(DeclarativeBase):
    # All models inherit from this
    pass

class TimestampMixin:
    # Automatically adds created_at and updated_at to any model
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())

class OrgScopedMixin(TimestampMixin):
    # Automatically adds org_id (foreign key to organizations table)
    # Every table that belongs to an org uses this
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"))
```

Think of `TimestampMixin` and `OrgScopedMixin` as **reusable templates**. Instead of writing `created_at` and `org_id` in every single model, you inherit from these mixins and get them for free.

### db/session.py — The Connection Pool

```python
engine = create_async_engine(settings.database_url, pool_size=20, max_overflow=10)
SessionFactory = async_sessionmaker(engine, class_=AsyncSession)

async def get_async_session():
    async with SessionFactory() as session:
        yield session
```

**What is a connection pool?**
Opening a database connection is expensive (takes ~50ms). A pool keeps 20 connections open and ready. When a request needs the DB, it borrows one. When done, it returns it.

**What is `yield`?**
`yield` turns a function into a generator. Here it means: "open the session, give it to whoever asked (`yield`), then clean up after they're done." FastAPI uses this for dependency injection (more on that soon).

---

## 7. Models — The Tables

Each file in `models/` defines one database table as a Python class.

### Example: models/user.py

```python
class User(Base, TimestampMixin):
    __tablename__ = "users"        # The actual table name in PostgreSQL

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str | None] = mapped_column(nullable=True)
    full_name: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(default="member")  # "owner", "admin", "member"
    is_active: Mapped[bool] = mapped_column(default=True)
    google_id: Mapped[str | None]   # Only set if they signed in with Google

    # Relationship — Python shortcut to access related org object
    organization: Mapped["Organization"] = relationship(back_populates="users")
```

**Breaking it down:**
- `__tablename__` = what the table is called in the actual database
- `Mapped[uuid.UUID]` = type annotation — this column stores a UUID
- `primary_key=True` = this is the unique identifier for each row
- `ForeignKey("organizations.id")` = this column references another table (like a join key)
- `unique=True` = no two users can have the same email
- `nullable=True` = this column can be empty/None
- `relationship(...)` = not a DB column — just a Python shortcut to load the related object

**Why UUID instead of int IDs?**
UUIDs (like `89f560d1-133e-4d31-b438-3401b028d3d1`) are globally unique. They're harder to guess (security) and work well in multi-tenant systems.

### All 10 Tables at a Glance

| Model | Table | What it stores |
|---|---|---|
| `Organization` | organizations | A company/agency account |
| `User` | users | A person who logs in |
| `Client` | clients | A company the agency serves |
| `Commitment` | commitments | A promise made to a client |
| `HealthScore` | health_scores | A score for how well a client relationship is going |
| `Integration` | integrations | A connected tool (e.g. Slack) |
| `Query` | queries | A question asked by a user + the AI answer |
| `IngestedDocument` | ingested_documents | A Slack message that was imported |
| `Alert` | alerts | A notification/warning |
| `Digest` | digests | A periodic summary |

---

## 8. Concept: What are Schemas / Pydantic?

**Models** define what's in the database. **Schemas** define what comes in/out of the API.

They're different because:
- The DB `User` model has `password_hash` — you never want to send that to the frontend
- The API `UserResponse` schema only includes safe fields: `id`, `email`, `full_name`, `role`

**Pydantic** is the library that validates and serializes this data.

```python
# schemas/auth.py

class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str
    org_name: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
```

If someone sends `{"email": 123}` instead of a string, Pydantic automatically rejects it with an error. You never write validation code yourself.

**How it connects to routes:**
```python
@router.post("/register", response_model=TokenResponse)
async def register(data: RegisterRequest, ...):
    # FastAPI automatically:
    # 1. Parses the request body as RegisterRequest
    # 2. Validates all fields
    # 3. Calls this function
    # 4. Formats the return value as TokenResponse
    return await auth_service.register(db, data)
```

---

## 9. Concept: What is async/await?

Imagine a restaurant. A **synchronous** waiter takes one order, goes to the kitchen, stands there waiting for the food, brings it back, then takes the next order. Very slow.

An **async** waiter takes an order, gives it to the kitchen, then immediately goes to take another table's order. When the kitchen is ready, they pick it up.

```python
# Synchronous (blocking) — waits for DB
def get_user(user_id):
    user = db.query(User).filter(...)  # blocks here until DB responds
    return user

# Async (non-blocking) — frees up the server while waiting
async def get_user(user_id):
    user = await db.get(User, user_id)  # "await" = I'm waiting, go do something else
    return user
```

**Rule of thumb:** Any time you do something slow (database, network call, file I/O), use `await`. Any function that uses `await` must itself be `async`.

---

## 10. Auth System

### How Login Works (Step by Step)

```
User sends: { email: "alice@...", password: "abc123" }
      │
      ▼
auth_service.login()
      │
      ├─ 1. Look up user in DB by email
      ├─ 2. verify_password("abc123", stored_hash)  ← bcrypt comparison
      ├─ 3. If match: create_token_pair(user.id, org.id)
      │
      ▼
Returns: { access_token: "eyJ...", refresh_token: "eyJ..." }
```

### auth/passwords.py — How Passwords Are Stored

```python
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    # "mypassword" → "$2b$12$DEAAOjmESGQXeFFg..."

def verify_password(plain, hashed) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())
```

**Why not store plain passwords?**
If your database is ever leaked, attackers get every user's password. Bcrypt is a one-way hash — you can verify a password matches, but you can't reverse it to find the original.

**What is a salt?**
`gensalt()` generates a random string mixed into the hash. So even if two users have the same password, their hashes are different. This defeats "rainbow table" attacks.

### auth/jwt.py — What is a JWT Token?

A **JWT** (JSON Web Token) is a signed string that proves who you are without hitting the database every request.

```python
def create_access_token(user_id, org_id) -> str:
    payload = {
        "sub": str(user_id),   # "subject" = who this token is for
        "org_id": str(org_id),
        "type": "access",
        "exp": datetime.now() + timedelta(minutes=30),  # expires in 30 min
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")
```

The token looks like: `eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ.SflKxw`

It has 3 parts separated by dots:
1. **Header** — algorithm used
2. **Payload** — the actual data (user_id, org_id, expiry)
3. **Signature** — proves it wasn't tampered with

**Access token** — lasts 30 minutes (used for every API call)
**Refresh token** — lasts 7 days (used only to get a new access token)

---

## 11. Dependencies — The Middleware Layer

`dependencies.py` is one of the most important files. It answers: **"who is making this request?"**

```python
# dependencies.py

security = HTTPBearer()   # Expects "Authorization: Bearer <token>" header

async def get_current_user(credentials, db):
    payload = decode_token(credentials.credentials)   # decode the JWT
    if payload is None:
        raise HTTPException(401, "Invalid token")

    user = await db.get(User, uuid.UUID(payload["sub"]))  # look up user
    return user

# Convenient type aliases
CurrentUser = Annotated["User", Depends(get_current_user)]
CurrentOrgId = Annotated[uuid.UUID, Depends(get_current_org_id)]
DBSession = Annotated[AsyncSession, Depends(get_async_session)]
```

**What is `Depends()`?**
It's FastAPI's dependency injection. Instead of writing the same auth check in every route, you declare it once and inject it:

```python
# WITHOUT dependency injection (repeated in every route):
@router.get("/clients")
async def list_clients(token: str = Header(...)):
    user = get_user_from_token(token)   # duplicate code everywhere
    db = get_db()
    ...

# WITH dependency injection (clean):
@router.get("/clients")
async def list_clients(db: DBSession, org_id: CurrentOrgId):
    # FastAPI automatically:
    # 1. Opens a DB session
    # 2. Extracts + validates the JWT
    # 3. Looks up the user
    # 4. Passes org_id to this function
    return await client_service.list_clients(db, org_id)
```

`Annotated[Type, Depends(fn)]` means: "this parameter has type `Type` and its value comes from calling `fn()`".

---

## 12. API Routes

### api/router.py — The Hub

```python
# Connects all individual routers into one
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(clients_router, prefix="/clients", tags=["clients"])
# etc.
```

### api/clients.py — A Typical Route File

```python
router = APIRouter()

@router.get("", response_model=PaginatedResponse[ClientResponse])
async def list_clients(
    db: DBSession,           # ← injected: database session
    org_id: CurrentOrgId,    # ← injected: from JWT token
    page: int = Query(1),    # ← from URL: /clients?page=2
    search: str | None = None,
):
    return await client_service.list_clients(db, org_id, page, ...)
```

**Pattern:** Routes are thin. They just:
1. Declare what inputs they take
2. Call a service function
3. Return the result

All logic lives in `services/`. This separation makes the code easier to test and change.

### HTTP Methods Cheat Sheet

| Method | What it means | Example |
|---|---|---|
| `GET` | Fetch data | Get list of clients |
| `POST` | Create something | Create a new client |
| `PATCH` | Partially update | Change just the client's status |
| `DELETE` | Remove something | Delete a client |

### Status Codes

| Code | Meaning |
|---|---|
| `200` | OK |
| `201` | Created (for POST) |
| `204` | No Content (for DELETE — nothing to return) |
| `401` | Unauthorized (bad/missing token) |
| `403` | Forbidden (token valid, but no permission) |
| `404` | Not Found |
| `409` | Conflict (e.g. email already exists) |

---

## 13. Services — The Business Logic

Services contain the actual logic. Example: `services/auth_service.py`

```python
async def register(db: AsyncSession, data: RegisterRequest) -> dict:
    # Step 1: Check if email already taken
    existing = await db.execute(select(User).where(User.email == data.email))
    if existing.scalar_one_or_none():
        raise HTTPException(409, "Email already registered")

    # Step 2: Create the organization first
    org = Organization(name=data.org_name, slug=slugify(data.org_name) + "-" + uuid.uuid4().hex[:6])
    db.add(org)
    await db.flush()    # ← write to DB but don't commit yet (so we get the org.id)

    # Step 3: Create the user, linked to the org
    user = User(
        org_id=org.id,
        email=data.email,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role="owner",   # first user of an org is always the owner
    )
    db.add(user)
    await db.commit()   # ← now save everything permanently

    # Step 4: Return JWT tokens
    return create_token_pair(user.id, org.id)
```

**`db.flush()` vs `db.commit()`:**
- `flush()` — writes to DB temporarily (so you can read back generated IDs), but can still be rolled back
- `commit()` — saves permanently. After this, it's in the database forever (unless you explicitly delete it)

**`select(User).where(User.email == data.email)`** — this is SQLAlchemy's way of writing:
```sql
SELECT * FROM users WHERE email = 'alice@example.com'
```

---

## 14. RAG System (AI Queries)

RAG = **Retrieval Augmented Generation**. It's how you make an AI answer questions about *your* data.

### The Problem RAG Solves

LLMs (like GPT, Mistral) know general knowledge from their training. But they don't know:
- Your Slack messages
- Your client commitments
- What happened in your team last week

RAG solves this by:
1. **Retrieve** relevant documents from *your* data
2. **Augment** the LLM's prompt with that context
3. **Generate** an answer based on your actual data

### rag/graph.py — The Pipeline (3 Steps)

```python
#  Question ──► parse_node ──► retrieve_node ──► synthesize_node ──► Answer

def parse_node(state):
    # Step 1: Clean up the question (currently just passes it through)
    return {"parsed_query": state["question"]}

def retrieve_node(state):
    # Step 2: Search Qdrant for relevant Slack messages
    retriever = QdrantRetriever(org_id=state["org_id"])
    results = retriever.retrieve(state["parsed_query"])
    # Returns the top-N most relevant chunks of text
    return {"context": results, "sources": ...}

def synthesize_node(state):
    # Step 3: Feed the context to the LLM and ask it to answer
    context_text = "\n\n".join(chunks_from_slack)
    prompt = f"Here is context:\n{context_text}\n\nQuestion: {state['question']}"
    answer = llm.invoke(prompt)
    return {"answer": answer}
```

**What is LangGraph?**
LangGraph lets you build AI pipelines as a graph of nodes. Each node is a Python function. The graph defines the order they run. It's used here to make the RAG pipeline easy to modify (e.g. add a "re-rank" step between retrieve and synthesize).

### How Vectors Work

You can't search text directly for meaning. The trick is converting text to **vectors** (lists of numbers).

```
"Acme Corp meeting tomorrow"  →  [0.23, -0.51, 0.87, 0.12, ...]  (384 numbers)
"Call scheduled with Acme"    →  [0.21, -0.49, 0.85, 0.14, ...]  (similar!)
"Python programming tutorial" →  [0.91,  0.33, -0.22, 0.67, ...]  (very different)
```

Sentences with similar **meanings** end up with similar vectors (close in 384-dimensional space). This is what `sentence-transformers` does — it's a neural network trained to encode meaning into numbers.

**Qdrant** is a database designed to store and search these vectors. When you ask a question, it's converted to a vector and Qdrant finds the most similar stored vectors (= most relevant documents).

---

## 15. Ingestion Pipeline

Before you can query, data must be ingested. `ingestion/pipeline.py` does this in 5 steps:

```
Slack messages
      │
      ▼
1. normalize_message()    ← Clean up Slack-specific format, extract author/channel/timestamp
      │
      ▼
2. Deduplication          ← Hash each message. Already in DB? Skip it.
      │
      ▼
3. chunk_text()           ← Split long messages into pieces (LLMs have token limits)
      │
      ▼
4. embed_texts()          ← Convert each chunk to a vector (uses sentence-transformers)
      │
      ▼
5. upsert_vectors()       ← Save to Qdrant (vector DB) + save record to PostgreSQL
```

**Why chunk?**
LLMs can only process a limited amount of text at once (their "context window"). A long Slack conversation might be 10,000 words. You split it into chunks of ~500 words, embed each chunk separately, and only retrieve the relevant chunks.

**What is a content hash?**
```python
import hashlib
hash = hashlib.sha256(content.encode()).hexdigest()
# "Hello world" → "a948904f2f0f479b8f936..."
```
It's a fingerprint of the text. If the hash is already in your DB, the exact same text was already ingested — no need to process it again.

---

## 16. Integrations (Slack)

### integrations/slack/oauth.py — How Slack Login Works

OAuth is a standard way for users to give your app permission to access their account on another service.

```
1. User clicks "Connect Slack"
2. Frontend calls GET /api/integrations/slack/auth
3. Backend generates a Slack OAuth URL and returns it
4. Browser redirects user to Slack's website
5. User clicks "Allow" on Slack
6. Slack redirects back to: /api/integrations/slack/callback?code=XXXX
7. Backend exchanges the code for an access token
8. Token saved in DB — now we can call Slack's API
```

### integrations/slack/sync.py — Pulling Messages

Once connected, the sync job:
1. Calls Slack API: `conversations.list` → get all channels
2. For each channel: `conversations.history` → get all messages
3. Passes messages to the ingestion pipeline

---

## 17. Background Jobs (Celery)

Some tasks are too slow to run during an HTTP request. Syncing thousands of Slack messages might take 30 seconds — the user shouldn't have to wait.

**Celery** is a job queue. Instead of running the task immediately, you put it in a queue. A separate worker process picks it up and runs it in the background.

```
HTTP Request ──► "start sync" ──► puts task in Redis queue ──► returns 200 immediately
                                          │
                                          ▼
                              Celery worker (separate process)
                                          │
                                  runs the actual sync
```

```python
# worker/celery_app.py
celery_app = Celery(broker=settings.redis_url)

# Automatically sync all integrations every 15 minutes
beat_schedule = {
    "sync-all-active-integrations": {
        "task": "app.worker.tasks.sync.sync_all_active",
        "schedule": crontab(minute="*/15"),   # cron expression
    }
}
```

**Redis** is used as the "message queue" — it stores the list of pending tasks. It's a fast in-memory database, perfect for this.

**Crontab** — you've probably seen cron jobs. `*/15` in the minute field means "every 15 minutes".

---

## 18. Config & .env

```python
# app/config.py

class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://..."
    jwt_secret_key: str = "change-me"
    slack_client_id: str = ""
    # ... etc

    model_config = {"env_file": ".env"}   # reads from .env file

settings = Settings()   # single global instance
```

`pydantic-settings` automatically reads from environment variables and `.env` files. You never hardcode secrets in code. Instead:

```
# .env file (never commit to git!)
JWT_SECRET_KEY=aBcDeFgHiJkLmNoPqRsTuVwXyZ123456
DATABASE_URL=postgresql+asyncpg://...
```

```python
# In code, just use:
settings.jwt_secret_key   # automatically reads from .env
```

---

## 19. How a Request Flows End-to-End

Let's trace exactly what happens when the frontend calls `POST /api/auth/login`:

```
Frontend sends:
POST /api/auth/login
Body: { "email": "alice@acme.com", "password": "abc123" }

──────────────────────────────────────────────────────
FASTAPI SERVER
──────────────────────────────────────────────────────

1. main.py receives the request
   └─ Routes it to api_router (/api prefix)

2. api/router.py routes to auth router (/auth prefix)

3. api/auth.py matches POST /login
   └─ FastAPI sees: data: LoginRequest
   └─ Pydantic validates the request body
   └─ FastAPI sees: db: AsyncSession = Depends(get_async_session)
   └─ Opens a DB connection from the pool

4. Calls auth_service.login(db, data)

5. auth_service.login():
   a. SELECT * FROM users WHERE email = 'alice@acme.com'
   b. verify_password("abc123", user.password_hash)  → True
   c. create_token_pair(user.id, user.org_id)
      → access_token = jwt.encode({sub: user.id, exp: now+30min}, SECRET)
      → refresh_token = jwt.encode({sub: user.id, exp: now+7days}, SECRET)
   d. Returns { access_token, refresh_token, token_type: "bearer" }

6. FastAPI formats the response as TokenResponse (Pydantic)
7. Sends back HTTP 200 with JSON body

──────────────────────────────────────────────────────
FRONTEND
──────────────────────────────────────────────────────

8. Stores access_token in localStorage
9. Every future request includes: Authorization: Bearer eyJhbG...

──────────────────────────────────────────────────────
NEXT REQUEST: GET /api/clients
──────────────────────────────────────────────────────

1. api/clients.py receives request
2. FastAPI sees: org_id: CurrentOrgId
3. Calls get_current_user():
   a. Extracts token from Authorization header
   b. jwt.decode(token, SECRET) → { sub: user_id, org_id: ... }
   c. db.get(User, user_id) → User object
4. Calls get_current_org_id() → returns user.org_id
5. Calls client_service.list_clients(db, org_id, ...)
6. Returns list of clients (filtered to this org only)
```

---

## Summary: The Key Patterns

| Pattern | What it does | Files |
|---|---|---|
| **Models** | Define DB tables as Python classes | `models/*.py` |
| **Schemas** | Validate API inputs/outputs | `schemas/*.py` |
| **Routes** | Map URLs to Python functions | `api/*.py` |
| **Services** | Business logic (no HTTP stuff) | `services/*.py` |
| **Dependencies** | Reusable: get DB, get user, check auth | `dependencies.py` |
| **JWT** | Stateless authentication tokens | `auth/jwt.py` |
| **RAG Pipeline** | parse → retrieve → synthesize | `rag/graph.py` |
| **Ingestion** | normalize → dedup → chunk → embed → store | `ingestion/pipeline.py` |
| **Celery** | Background jobs + scheduled tasks | `worker/` |
| **Config** | Settings from .env file | `config.py` |

The architecture follows a clean **layered** approach:
```
HTTP Request
    │
    ▼
API Layer (routes)        ← just routing + input validation
    │
    ▼
Service Layer             ← business logic
    │
    ▼
Database Layer (models)   ← data storage
```

Each layer only talks to the layer directly below it. This makes it easy to test, change, and understand each part independently.
