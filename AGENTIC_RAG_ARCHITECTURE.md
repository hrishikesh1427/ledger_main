# Agentic RAG + Gmail Integration — Architecture & Setup Guide

## Overview

Ledger uses an **Agentic RAG** (Retrieval-Augmented Generation) architecture where the LLM is not a passive responder — it's an **autonomous agent** that decides what to search for, which sources to query, and when it has enough context to answer.

This replaces the old linear pipeline (`parse → retrieve → synthesize`) with a tool-calling agent loop powered by **LangGraph**.

---

## Architecture

### High-Level Flow

```
User Question
    │
    ▼
┌─────────────────────────────────────────────────┐
│              LangGraph Agent Loop                │
│                                                  │
│   ┌─────────┐     ┌──────────┐                  │
│   │  Agent   │────▶│  Tools   │                  │
│   │  (LLM)  │◀────│  Node    │                  │
│   └────┬─────┘     └──────────┘                  │
│        │                                         │
│        │ (no more tool calls)                    │
│        ▼                                         │
│   Final Answer                                   │
└─────────────────────────────────────────────────┘
    │
    ▼
Saved to PostgreSQL (queries table)
```

### How It Works

1. **User submits a question** via `POST /api/query`
2. The `RAGQueryEngine` builds a **per-query LangGraph** with the user's `org_id` baked into the tools
3. The LLM receives the question + a system prompt describing available tools
4. The LLM **decides** which tool to call (e.g., `search_slack("budget Q1")`)
5. The tool executes → returns formatted results → appended to conversation
6. The LLM **reads the results** and either:
   - Calls another tool (e.g., `search_gmail("budget approval")`) if it needs more context
   - Produces a **final text answer** if it has enough information
7. The loop continues until the LLM stops calling tools (max 10 iterations as safety)
8. The final answer + sources are saved to the `queries` table

### Why Agentic RAG?

The old approach (single vector search → LLM synthesis) fails when:
- The answer spans **multiple sources** (Slack + Gmail)
- The user's question doesn't directly match the wording in stored documents
- The LLM needs to **follow up** on partial results
- Some searches return noise and the LLM needs to **refine its query**

With agentic RAG, the LLM reasons about what it found and adapts — just like a human researcher would.

---

## Available Agent Tools

| Tool | Description | When the Agent Uses It |
|------|-------------|----------------------|
| `search_slack(query)` | Searches Qdrant filtered to `source_type="slack"` | Team discussions, internal decisions, channel conversations |
| `search_gmail(query)` | Searches Qdrant filtered to `source_type="gmail"` | Email correspondence, approvals, external communications |
| `search_all(query)` | Searches Qdrant with no source filter | When unsure which source has the answer |
| `get_full_document(document_id)` | Fetches complete document from PostgreSQL | When a search snippet is too short |

Each tool has the `org_id` and `client_id` baked in via closures, so the agent can only access data belonging to the current organization.

---

## Data Flow: Ingestion Pipeline

```
Slack API / Gmail API
       │
       ▼
  OAuth + Sync  ──────────────────────────────────┐
       │                                           │
       ▼                                           ▼
  Normalize (source-specific)              Background Worker
       │                                    (Celery + Redis)
       ▼                                    Runs every 15 min
  Dedup (by content_hash in Postgres)
       │
       ▼
  Chunk (RecursiveTextSplitter, 512 tokens)
       │
       ▼
  Embed (all-MiniLM-L6-v2, 384-dim vectors)
       │
       ├──▶ PostgreSQL (ingested_documents) — full content, metadata
       │
       └──▶ Qdrant (vector DB) — chunks + embeddings + metadata
```

### Storage Split

| Store | What's Saved | Purpose |
|-------|-------------|---------|
| **PostgreSQL** (`ingested_documents`) | Full message content, metadata, content_hash | Source of truth, dedup, full document retrieval |
| **Qdrant** | Chunk embeddings (384-dim) + payload (text, source_type, channel, author, document_id) | Semantic search at query time |

---

## Gmail Integration

### OAuth Flow

1. Frontend calls `GET /api/integrations/gmail/auth` → gets Google OAuth URL
2. User authorizes Gmail read access
3. Google redirects to `GET /api/integrations/gmail/callback` with auth code
4. Backend exchanges code for `access_token` + `refresh_token`
5. Tokens encrypted (Fernet) and stored in `integrations` table
6. Integration status set to `"active"`

### Gmail Scopes

- `gmail.readonly` — read emails (no send/modify)
- `userinfo.email` — identify the connected account

### Sync

- **Automatic**: Celery Beat runs every 15 minutes, syncs configured labels
- **Manual**: `POST /api/integrations/{id}/sync` triggers immediate sync
- **Backfill**: Worker task to fetch all historical emails from a label

### Configuration

```json
{
  "labels": [
    { "id": "INBOX", "name": "Inbox", "client_id": "uuid-of-client" },
    { "id": "Label_123", "name": "Important", "client_id": null }
  ]
}
```

Labels map Gmail labels → Ledger clients, similar to how Slack channels are mapped.

---

## File Structure

```
app/
├── rag/                              # Agentic RAG system
│   ├── engine.py                     # RAGQueryEngine — orchestrates query lifecycle
│   ├── graph.py                      # LangGraph agent with tool-calling loop
│   ├── tools.py                      # search_slack, search_gmail, search_all, get_full_document
│   ├── retriever.py                  # QdrantRetriever with source_type filtering
│   ├── llm.py                        # HuggingFace LLM + ChatModel with tool binding
│   ├── embeddings.py                 # Query embedding helper
│   └── prompts.py                    # System + agent prompts
│
├── integrations/
│   ├── base.py                       # BaseMCPServer abstract class
│   ├── slack/                        # Slack integration
│   │   ├── oauth.py
│   │   ├── sync.py
│   │   ├── normalizer.py
│   │   ├── mcp_server.py
│   │   └── schemas.py
│   └── gmail/                        # Gmail integration (NEW)
│       ├── oauth.py                  # Google OAuth with Gmail scopes
│       ├── sync.py                   # GmailSync (fetch + normalize + ingest)
│       ├── normalizer.py             # normalize_gmail_message
│       ├── mcp_server.py             # Gmail API wrapper (sync → async via to_thread)
│       └── schemas.py               # GmailConfigUpdate, GmailLabelConfig
│
├── ingestion/
│   ├── pipeline.py                   # normalize → dedup → chunk → embed → store
│   ├── normalizer.py                 # Dispatcher (slack/gmail → normalizer fn)
│   ├── vector_store.py               # Qdrant ops (now with source_type filter)
│   ├── chunker.py
│   └── embedder.py
│
└── worker/tasks/
    └── sync.py                       # Dispatches by provider (slack/gmail)
```

---

## Setup & Running

### Prerequisites

- Python 3.12+
- PostgreSQL (Supabase or local)
- Redis (for Celery task queue)
- Qdrant (Docker local or Qdrant Cloud)

### 1. Install Dependencies

```bash
pip install -e ".[dev]"
```

This now includes:
- `google-api-python-client` — Gmail API
- `google-auth` — Google OAuth credentials
- `google-auth-oauthlib` — OAuth flow helpers
- `google-auth-httplib2` — HTTP transport
- `psycopg2-binary` — Sync PostgreSQL driver (for tool calls)

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in:

```bash
cp .env.example .env
```

**Required for Gmail:**

```env
# Reuses existing Google OAuth credentials
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# Gmail-specific redirect
GMAIL_REDIRECT_URI=http://localhost:8000/api/integrations/gmail/callback
```

**Google Cloud Console Setup:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Use your existing OAuth 2.0 Client (same one used for Google Login)
3. **Enable the Gmail API**: APIs & Services → Library → Search "Gmail API" → Enable
4. **Add Gmail scopes** to OAuth consent screen:
   - `https://www.googleapis.com/auth/gmail.readonly`
5. **Add redirect URI**: `http://localhost:8000/api/integrations/gmail/callback`
   - For production: your domain URL

### 3. Start Infrastructure

```bash
# PostgreSQL (skip if using Supabase)
docker run -d --name ledger-postgres \
  -e POSTGRES_USER=ledger -e POSTGRES_PASSWORD=ledger_dev -e POSTGRES_DB=ledger \
  -p 5432:5432 postgres:16

# Redis
docker run -d --name ledger-redis -p 6379:6379 redis:7-alpine

# Qdrant (skip if using Qdrant Cloud)
docker run -d --name ledger-qdrant -p 6333:6333 qdrant/qdrant
```

### 4. Run Database Migrations

```bash
alembic upgrade head
```

### 5. Start the Application

```bash
# Terminal 1 — API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 — Celery worker (processes sync tasks)
celery -A app.worker.celery_app worker --loglevel=info -Q sync,ingestion

# Terminal 3 — Celery beat (schedules periodic syncs)
celery -A app.worker.celery_app beat --loglevel=info
```

### 6. Connect Gmail

```bash
# 1. Get the auth URL
curl -H "Authorization: Bearer YOUR_JWT" \
  http://localhost:8000/api/integrations/gmail/auth

# 2. Open the returned URL in browser, authorize
# 3. Google redirects to callback, integration is created

# 4. Configure labels to sync
curl -X PUT \
  -H "Authorization: Bearer YOUR_JWT" \
  -H "Content-Type: application/json" \
  -d '{"labels": [{"id": "INBOX", "name": "Inbox"}]}' \
  http://localhost:8000/api/integrations/{integration_id}/config/gmail

# 5. Trigger initial sync
curl -X POST \
  -H "Authorization: Bearer YOUR_JWT" \
  http://localhost:8000/api/integrations/{integration_id}/sync
```

### 7. Query with Agentic RAG

```bash
curl -X POST \
  -H "Authorization: Bearer YOUR_JWT" \
  -H "Content-Type: application/json" \
  -d '{"question": "What was the budget approved for Q1 campaign?"}' \
  http://localhost:8000/api/query
```

The agent will autonomously:
1. Search Slack for budget discussions
2. Search Gmail for approval emails
3. Combine context from both sources
4. Return a synthesized answer with source citations

---

## API Endpoints (New/Modified)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/integrations/gmail/auth` | Get Gmail OAuth URL |
| `GET` | `/api/integrations/gmail/callback` | Gmail OAuth callback |
| `PUT` | `/api/integrations/{id}/config/gmail` | Configure Gmail labels |
| `PUT` | `/api/integrations/{id}/config/slack` | Configure Slack channels |
| `POST` | `/api/integrations/{id}/sync` | Trigger sync (works for both) |
| `POST` | `/api/query` | Submit question (now uses agentic RAG) |

---

## Key Design Decisions

### Why LangGraph over raw LangChain agents?
LangGraph provides explicit control over the agent loop — we can set recursion limits, add checkpoints, and inspect the full message history. It's also more testable than implicit agent loops.

### Why sync DB session for tools?
LangGraph tool functions run synchronously. Rather than fighting async-in-sync issues, we added a `SyncSessionFactory` using `psycopg2` for the `get_full_document` tool. The async session is still used for everything else.

### Why same Qdrant collection for all sources?
All sources share the same embedding model (MiniLM-L6-v2, 384-dim), so vectors are in the same semantic space. Filtering by `source_type` in the payload lets us do source-specific searches without maintaining separate collections.

### Why per-query graph compilation?
The tools need `org_id` baked in for multi-tenancy. Graph compilation in LangGraph is lightweight, so building per-query has negligible overhead.

### Why Google API tokens need refresh handling?
Google access tokens expire after 1 hour (unlike Slack bot tokens which are long-lived). The `GmailMCPServer` uses Google's `Credentials` object which auto-refreshes, and `GmailSync` persists the refreshed token back to the database after each sync.
