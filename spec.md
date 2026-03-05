# Ledger — Product Specification

> AI Ops Intelligence for agencies and services businesses.
> Version 1.0 · February 2026

---

## Table of Contents

1. [The Problem](#1-the-problem)
2. [Target User](#2-target-user)
3. [Product Vision](#3-product-vision)
4. [Core Features](#4-core-features)
5. [System Architecture](#5-system-architecture)
6. [Tech Stack](#6-tech-stack)
7. [Data Models](#7-data-models)
8. [Integration Strategy](#8-integration-strategy)
9. [API Design](#9-api-design)
10. [Security & Compliance](#10-security--compliance)
11. [Deployment](#11-deployment)
12. [Build Phases](#12-build-phases)

---

## 1. The Problem

Agency and services business owners operate in chaos held together by memory.

**Information is scattered.** A single client's context lives across Slack threads, email chains, Google Docs, project boards, CRM notes, calendar invites, and invoices. No human can keep all of it in their head.

**Things fall through the cracks.** A commitment made in a Thursday Slack thread gets buried by Monday. A proposal sent 12 days ago has no follow-up. A client's tone shifted three weeks ago and nobody noticed until they churned.

**Reporting is manual and retrospective.** The founder spends Sunday nights piecing together what happened last week from 6 different tools. By the time they have clarity, it's too late to act.

**Revenue leaks silently.** Scope creep goes untracked. Billable hours slip through. Renewals sneak up. Nobody knows the real margin on a client until the accountant runs the numbers quarterly.

**Knowledge walks out the door.** When an account manager leaves, years of client context — preferences, sensitivities, history — disappear with them.

**The cost:** Churned clients that could have been saved. Revenue left on the table. Founders trapped in operations instead of growth. Teams that are busy but not effective.

---

## 2. Target User

### Primary: Agency Founders & Ops Leads (5–50 person teams)

- Digital/creative agencies, dev shops, consulting firms, managed service providers
- Managing 5–30 active client accounts simultaneously
- Team distributed across Slack, email, and 3–8 SaaS tools
- Revenue: $500K–$10M ARR
- Pain: spending 10+ hours/week on operational overhead instead of billable/strategic work

### Secondary: Client Success Managers

- Responsible for 5–15 accounts each
- Need quick context before client calls
- Need to track commitments across multiple channels
- Pain: manually assembling client status from scattered sources

### Anti-persona (NOT for)

- Solo freelancers (not enough operational complexity)
- Enterprise 500+ person orgs (need enterprise sales, compliance, SSO — different product)
- Product companies (different workflow patterns — they need product analytics, not ops intelligence)

---

## 3. Product Vision

Ledger is an always-on operational intelligence layer that sits across your tools, understands your business context, and surfaces what matters — before you have to ask.

**Core principle:** Ledger doesn't replace your tools. It reads across all of them and gives you a unified brain for your business.

### What Ledger is NOT

- Not a project management tool (use Asana/Linear/ClickUp)
- Not a CRM (use HubSpot/Pipedrive)
- Not a communication tool (use Slack/Email)
- Not a dashboard/BI tool (not charts and graphs — it's narrative intelligence)

### What Ledger IS

- A cross-tool intelligence layer
- A commitment tracker that catches what humans miss
- A proactive alerting system for operational risks
- An institutional memory that never forgets
- A meeting prep and context delivery engine

---

## 4. Core Features

### 4.1 Natural Language Query Engine — "Ask Ledger"

Ask plain-English questions about your business and get structured, sourced answers.

**What makes this valuable (beyond basic search):**

- **Cross-tool synthesis.** "What's going on with Acme Corp?" pulls from Slack, email, tasks, invoices, calendar — and synthesizes into a coherent narrative, not a list of links.
- **Temporal awareness.** "What changed with BluePeak this month?" understands time and compares against previous periods.
- **Suggested actions.** Every response ends with concrete next steps, not just information.
- **Source attribution.** Every claim links back to the specific message, email, or document it came from. Verifiable, not hallucinated.
- **Follow-up threading.** "Go deeper on the renewal risk" continues the context without re-explaining.

**Example queries:**
- "Which clients haven't heard from us in over a week?"
- "What did we promise Meridian in the last 3 meetings?"
- "Are we on track to hit revenue target this quarter?"
- "What's the sentiment trend for our top 5 clients?"
- "Who on the team is overloaded right now?"
- "What proposals are aging without response?"

---

### 4.2 Commitment Tracker

Automatically detects promises, deadlines, and action items from conversations and tracks them to resolution.

**How it works:**
1. Ingests messages from Slack, email, meeting notes
2. NLP identifies commitments: "I'll send the wireframes by Friday", "We'll have the API docs ready next week", "Let me check with engineering and get back to you"
3. Creates tracked commitments with: owner, deadline (explicit or inferred), client, status
4. Alerts when commitments are approaching deadline, overdue, or unresolved
5. Surfaces in weekly digest and on-demand queries

**What makes this different from task management:**
- **Zero manual entry.** Commitments are detected from natural conversation, not manually created tickets.
- **Catches informal promises.** The things people say in Slack that never make it to Asana.
- **Cross-references with delivery.** If you said "I'll send the proposal" and there's no sent email with an attachment to that client within the timeframe — Ledger flags it.

**Commitment states:** `detected` → `tracked` → `fulfilled` / `overdue` / `at-risk` / `dismissed`

---

### 4.3 Weekly Ops Digest

An automated, AI-generated operational briefing delivered every Monday morning.

**Sections:**

1. **Executive Summary** — 3-sentence narrative of the week. What went well, what needs attention, what's coming up.
2. **Client Health Dashboard** — Every active client scored and ranked. Trend arrows. One-line context.
3. **Commitments Report** — What was fulfilled, what's overdue, what's at risk this week.
4. **Revenue Pipeline** — Proposals sent, aging, won, lost. Renewals approaching. Revenue at risk.
5. **Team Pulse** — Workload distribution. Who's overloaded. Who has capacity. Response time trends.
6. **This Week's Priorities** — AI-generated recommended focus areas based on urgency and impact.

**Delivery:** Email, Slack DM, or in-app. Configurable schedule (weekly/biweekly). Can request an ad-hoc digest for any time range.

---

### 4.4 Client Health Scoring

Continuous, multi-signal health scoring for every client account.

**Signals (weighted and configurable):**

| Signal | Source | What it measures |
|---|---|---|
| Communication frequency | Slack, Email | Are they going quiet? |
| Response latency | Email, Slack | Are they taking longer to respond? |
| Sentiment analysis | All text channels | Tone shift detection (frustration, disengagement) |
| Deliverable adherence | PM tools, commitments | Are we keeping our promises? |
| Scope change frequency | Docs, email, Slack | Are they constantly changing requirements? (friction signal) |
| Meeting attendance | Calendar | Are they cancelling/no-showing? |
| Support ticket volume | Email, Slack | Are issues increasing? |
| Invoice/payment status | Accounting integration | Are they paying on time? |
| NPS/survey scores | Typeform, survey tools | Direct satisfaction signal |
| Renewal proximity | CRM, contracts | How close to renewal + engagement level |

**Score:** 0–10, updated daily. Status buckets: `thriving` (8–10), `healthy` (6–7.9), `watch` (4–5.9), `at-risk` (0–3.9).

**Alerts:**
- Score drops >1.5 points in a week → immediate alert
- Score enters `at-risk` → alert with root cause analysis and recommended actions
- Score trend declining for 3 consecutive weeks → escalation alert

---

### 4.5 Meeting Prep & Context Briefs

Before any client meeting, Ledger generates a context brief automatically.

**Triggered by:** Calendar event with a known client contact → brief generated 30 min before.

**Brief contains:**
- Last meeting summary and open items from it
- All commitments made since last meeting (fulfilled and outstanding)
- Recent communications summary (tone, topics, concerns raised)
- Current client health score with trend
- Open proposals/invoices/deliverables
- Suggested talking points
- Landmines to avoid (unresolved complaints, overdue items)

**Delivered:** Slack DM, email, or in-app notification with deep link.

---

### 4.6 Revenue Intelligence

Track revenue health without manual data entry.

**Capabilities:**
- **Proposal tracking:** Detect sent proposals from email/Drive, track aging, auto-remind to follow up.
- **Scope creep detection:** Compare original SOW/proposal against actual work discussed in communications. Flag when delivered scope exceeds contracted scope.
- **Renewal radar:** Surface contracts approaching renewal with health context. "Vertex Labs renews in 22 days — health score 4.2, no renewal discussion initiated."
- **Revenue forecasting:** Based on pipeline (proposals), renewals, and churn risk — project next quarter revenue with confidence intervals.
- **Utilization tracking:** Cross-reference time tracking (Harvest, Toggl) with team capacity to calculate effective utilization and margin per client.

---

### 4.7 Proactive Alerts & Nudges

Ledger doesn't wait for you to ask. It pushes critical signals to you.

**Alert types:**

| Alert | Trigger | Channel |
|---|---|---|
| Churn risk | Health score enters at-risk | Slack DM + Email |
| Overdue commitment | Detected commitment past deadline | Slack DM |
| Stale proposal | Proposal >7 days without response, no follow-up sent | Slack DM |
| Client gone quiet | No inbound communication >5 business days | In-app |
| Team overload | Team member >110% utilization for >1 week | Slack DM to manager |
| Renewal approaching | Contract renewal within 30 days | Email + In-app |
| Sentiment shift | Negative sentiment spike detected | Slack DM |
| Missed follow-up | "I'll get back to you" with no follow-up in 48h | Slack DM |

**User controls:** Per-alert-type: enable/disable, threshold tuning, channel preference, snooze.

---

### 4.8 Institutional Memory & Knowledge Base

Ledger becomes the long-term memory of your business.

**Capabilities:**
- **Client timeline:** Chronological record of every meaningful interaction, decision, and milestone per client. Searchable.
- **Decision log:** Automatically detects and logs decisions from meetings and conversations. "On Jan 15, the team decided to move from React to Vue for Acme's dashboard — discussed in #acme-dev."
- **Tribal knowledge capture:** When team members answer questions in Slack ("how do we handle X for this client?"), Ledger captures and indexes those answers.
- **Onboarding acceleration:** New team member joins a client account → Ledger generates a comprehensive briefing: client history, preferences, key contacts, past issues, current status.
- **Handoff reports:** Team member leaving → auto-generated handoff document per client with full context.

---

### 4.9 Team Workload Intelligence

Understand how your team's capacity maps to demand.

**Signals:**
- Messages sent/received per person (communication load)
- Tasks assigned vs completed (delivery velocity)
- Meetings per day (calendar load)
- Cross-reference with time tracking data if available
- Response time trends (leading indicator of burnout)

**Outputs:**
- Workload heatmap: who's overloaded, who has capacity
- Bottleneck detection: "3 clients are waiting on responses from Sarah — average wait time 3.2 days"
- Rebalancing suggestions: "Move Acme's weekly check-in to James — Sarah is at 120% utilization"

---

## 5. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
│   Next.js Web App  ·  Slack Bot  ·  Email Delivery  ·  API     │
└───────────────────────────────┬─────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API GATEWAY (FastAPI)                      │
│   REST endpoints  ·  WebSocket (query streaming)  ·  Auth      │
└───────────────────────────────┬─────────────────────────────────┘
                                │
                ┌───────────────┼───────────────┐
                ▼               ▼               ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────────┐
│   QUERY ENGINE   │ │  DIGEST ENGINE   │ │   ALERT ENGINE       │
│   (LangGraph)    │ │  (LangGraph)     │ │   (Scheduled +       │
│                  │ │                  │ │    Event-driven)      │
│ Plan → Retrieve  │ │ Aggregate →      │ │                      │
│ → Synthesize →   │ │ Analyze →        │ │ Monitors signals →   │
│ Actions          │ │ Narrate →        │ │ Evaluates rules →    │
│                  │ │ Prioritize       │ │ Dispatches alerts    │
└────────┬─────────┘ └────────┬─────────┘ └──────────┬───────────┘
         │                    │                       │
         └────────────────────┼───────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    INTELLIGENCE LAYER                           │
│                                                                 │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────────┐ │
│  │ RAG Engine  │  │  Commitment  │  │  Client Health         │ │
│  │ (LangChain) │  │  Detector    │  │  Scorer                │ │
│  │             │  │  (NLP)       │  │  (Multi-signal)        │ │
│  └──────┬──────┘  └──────┬───────┘  └───────────┬────────────┘ │
│         │                │                       │              │
│         ▼                ▼                       ▼              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              VECTOR STORE (Qdrant)                       │   │
│  │  Embeddings of all ingested content — chunked, tagged,  │   │
│  │  metadata-enriched (client, channel, timestamp, type)   │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              RELATIONAL DB (PostgreSQL)                  │   │
│  │  Clients, commitments, health scores, digests, users,   │   │
│  │  integrations, alert configs, audit log                 │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌─────────────────────────────────────────────────────────────────┐
│                    INGESTION PIPELINE                           │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                 MCP SERVER LAYER                           │ │
│  │                                                           │ │
│  │  ┌─────────┐ ┌──────┐ ┌───────┐ ┌───────┐ ┌───────────┐ │ │
│  │  │  Slack   │ │Gmail │ │Google │ │ Asana │ │  HubSpot  │ │ │
│  │  │  MCP    │ │ MCP  │ │Drive  │ │  MCP  │ │   MCP     │ │ │
│  │  │  Server │ │Server│ │MCP    │ │Server │ │  Server   │ │ │
│  │  └────┬────┘ └──┬───┘ └──┬────┘ └──┬────┘ └─────┬─────┘ │ │
│  │       │         │        │         │             │        │ │
│  │       ▼         ▼        ▼         ▼             ▼        │ │
│  │  ┌─────────────────────────────────────────────────────┐  │ │
│  │  │         UNIFIED INGESTION WORKER                    │  │ │
│  │  │  Normalize → Chunk → Embed → Tag → Store           │  │ │
│  │  │  (Redis Queue + Celery workers)                     │  │ │
│  │  └─────────────────────────────────────────────────────┘  │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Architecture Decisions

**Why LangGraph (not plain LangChain)?**
The query engine isn't a simple retrieve-and-respond. It needs to:
1. **Plan** which tools/sources to query based on the question
2. **Execute** multiple retrievals in parallel (Slack data + email data + task data)
3. **Evaluate** if it has enough information or needs to retrieve more
4. **Synthesize** across sources with conflict resolution
5. **Generate** actionable recommendations

This is a multi-step agent workflow with branching logic — exactly what LangGraph's stateful graph execution is built for.

**Why MCP (Model Context Protocol) for integrations?**
- Standardized interface: each integration exposes the same tool contract
- Hot-swappable: add new integrations without changing the core engine
- Community ecosystem: leverage open-source MCP servers where available
- Separation of concerns: integration auth/sync logic isolated from intelligence logic

**Why Qdrant (not Pinecone/Weaviate)?**
- Self-hostable (important for data-sensitive agencies)
- Excellent filtering by metadata (client_id, source, date range)
- Payload storage alongside vectors (reduces DB round-trips)
- Generous open-source tier

**Why PostgreSQL?**
- Battle-tested for relational data (clients, users, commitments)
- JSONB for flexible schema where needed (integration configs, alert rules)
- pg_cron for scheduled jobs (digest generation, health score recalculation)
- Strong ecosystem (SQLAlchemy, Alembic migrations)

---

## 6. Tech Stack

### Backend

| Component | Technology | Rationale |
|---|---|---|
| API Framework | **FastAPI** (Python) | Async-native, auto OpenAPI docs, WebSocket support, type safety with Pydantic |
| Agent Orchestration | **LangGraph** | Stateful multi-step agent workflows with branching, cycles, and human-in-the-loop |
| RAG / LLM Tooling | **LangChain** | Document loaders, text splitters, retriever abstractions, prompt management |
| LLM Provider | **Anthropic Claude** (primary), OpenAI (fallback) | Claude for synthesis quality; fallback for availability |
| Embeddings | **OpenAI `text-embedding-3-small`** | Best cost/quality ratio for semantic search |
| Vector Store | **Qdrant** | Self-hostable, metadata filtering, payload storage |
| Relational DB | **PostgreSQL 16** | JSONB, pg_cron, reliability |
| Cache | **Redis** | Query caching, rate limiting, pub/sub for real-time alerts |
| Task Queue | **Celery** + Redis broker | Async ingestion, digest generation, scheduled jobs |
| Integration Layer | **MCP Servers** (Python) | Standardized tool interface per integration |

### Frontend (existing — Next.js marketing site extends into app)

| Component | Technology |
|---|---|
| Framework | Next.js 16 + TypeScript |
| Styling | Tailwind CSS v4 |
| Motion | Framer Motion |
| State | React Context + SWR for data fetching |
| Real-time | WebSocket client for streaming query responses |

### Infrastructure

| Component | Technology |
|---|---|
| Containerization | Docker + Docker Compose (dev), Kubernetes (prod) |
| Cloud | AWS (ECS/Fargate or EKS) |
| CI/CD | GitHub Actions |
| Monitoring | Sentry (errors), Prometheus + Grafana (metrics) |
| Logging | Structured JSON → CloudWatch / Loki |
| Secrets | AWS Secrets Manager |

---

## 7. Data Models

### 7.1 Core Entities

```python
# Organization — the agency/business using Ledger
class Organization:
    id: UUID
    name: str
    slug: str
    plan: "free" | "pro" | "enterprise"
    settings: JSONB  # alert preferences, digest schedule, health score weights
    created_at: datetime

# User — team member within an organization
class User:
    id: UUID
    org_id: FK → Organization
    email: str
    name: str
    role: "owner" | "admin" | "member"
    avatar_url: str | None
    notification_preferences: JSONB
    created_at: datetime

# Client — a client account the agency serves
class Client:
    id: UUID
    org_id: FK → Organization
    name: str
    primary_contact_name: str
    primary_contact_email: str
    status: "active" | "onboarding" | "paused" | "churned"
    contract_start: date
    contract_end: date | None
    contract_value: Decimal  # monthly or total
    billing_type: "monthly" | "project" | "retainer"
    tags: str[]  # e.g., ["web-dev", "high-priority", "enterprise"]
    metadata: JSONB  # flexible fields per org
    created_at: datetime
```

### 7.2 Intelligence Entities

```python
# Commitment — a detected promise/action item
class Commitment:
    id: UUID
    org_id: FK → Organization
    client_id: FK → Client | None
    owner_id: FK → User  # who made the commitment
    description: str  # "Send revised wireframes to BluePeak"
    source_type: "slack" | "email" | "meeting_notes" | "document"
    source_ref: str  # message ID, email ID, etc.
    source_text: str  # original text where commitment was detected
    source_url: str | None  # deep link to original message
    detected_at: datetime
    deadline: datetime | None  # explicit or inferred
    deadline_confidence: float  # 0-1, how confident we are in the deadline
    status: "detected" | "tracked" | "fulfilled" | "overdue" | "at-risk" | "dismissed"
    fulfilled_at: datetime | None
    fulfillment_evidence: str | None  # what action fulfilled it
    created_at: datetime

# HealthScore — daily snapshot per client
class HealthScore:
    id: UUID
    client_id: FK → Client
    org_id: FK → Organization
    date: date
    overall_score: float  # 0-10
    signals: JSONB
    # {
    #   "communication_frequency": {"score": 7.2, "trend": "declining", "detail": "..."},
    #   "response_latency": {"score": 8.1, "trend": "stable", "detail": "..."},
    #   "sentiment": {"score": 5.4, "trend": "declining", "detail": "..."},
    #   "deliverable_adherence": {"score": 6.0, "trend": "stable", "detail": "..."},
    #   ...
    # }
    status: "thriving" | "healthy" | "watch" | "at-risk"
    change_from_previous: float  # delta from yesterday
    alert_triggered: bool
    created_at: datetime

# Digest — generated operational briefing
class Digest:
    id: UUID
    org_id: FK → Organization
    period_start: date
    period_end: date
    type: "weekly" | "biweekly" | "adhoc"
    content: JSONB
    # {
    #   "executive_summary": "...",
    #   "client_health": [...],
    #   "commitments_report": {...},
    #   "revenue_pipeline": {...},
    #   "team_pulse": {...},
    #   "priorities": [...]
    # }
    delivered_via: str[]  # ["email", "slack"]
    delivered_at: datetime | None
    created_at: datetime

# Query — user question + response (for context and analytics)
class Query:
    id: UUID
    org_id: FK → Organization
    user_id: FK → User
    question: str
    response: JSONB  # { summary, details, sources, actions }
    sources_used: str[]  # which integrations were queried
    parent_query_id: FK → Query | None  # for follow-up threading
    feedback: "helpful" | "not_helpful" | None
    latency_ms: int
    created_at: datetime

# Alert — triggered notification
class Alert:
    id: UUID
    org_id: FK → Organization
    type: str  # "churn_risk", "overdue_commitment", "stale_proposal", etc.
    severity: "info" | "warning" | "critical"
    title: str
    body: str
    client_id: FK → Client | None
    user_id: FK → User | None  # who it's about (not who it's sent to)
    target_user_ids: UUID[]  # who to notify
    status: "pending" | "sent" | "read" | "dismissed" | "acted_on"
    action_taken: str | None
    created_at: datetime
```

### 7.3 Integration Entities

```python
# Integration — connected tool instance
class Integration:
    id: UUID
    org_id: FK → Organization
    provider: str  # "slack", "gmail", "google_drive", "asana", "hubspot"
    status: "connected" | "syncing" | "error" | "disconnected"
    credentials: encrypted JSONB  # OAuth tokens, API keys (encrypted at rest)
    config: JSONB  # which channels to monitor, which labels to sync, etc.
    last_sync_at: datetime | None
    sync_cursor: str | None  # pagination cursor for incremental sync
    error_message: str | None
    connected_by: FK → User
    created_at: datetime

# IngestedDocument — normalized record of any ingested content
class IngestedDocument:
    id: UUID
    org_id: FK → Organization
    integration_id: FK → Integration
    source_type: str  # "slack_message", "email", "document", "task", "crm_note"
    source_id: str  # external ID from the source system
    client_id: FK → Client | None  # auto-tagged or manually associated
    author: str  # who created this content
    content: str  # normalized text content
    metadata: JSONB  # channel, thread_id, labels, etc.
    embedding_id: str  # reference to vector in Qdrant
    ingested_at: datetime
    source_timestamp: datetime  # when the original content was created
```

### 7.4 Vector Store Schema (Qdrant)

```
Collection: "documents"

Point:
  id: UUID (matches IngestedDocument.embedding_id)
  vector: float[1536]  # text-embedding-3-small dimensions
  payload:
    org_id: str
    client_id: str | null
    source_type: str
    integration: str
    author: str
    timestamp: int  # unix epoch for range filtering
    content_preview: str  # first 200 chars for display
    source_url: str | null
    tags: str[]
```

---

## 8. Integration Strategy

### 8.1 MCP Server Architecture

Each integration is an isolated MCP server that exposes standardized tools:

```
mcp-server-slack/
├── server.py          # MCP server definition
├── tools/
│   ├── read_messages.py    # Fetch messages from channels/DMs
│   ├── search.py           # Search Slack history
│   ├── list_channels.py    # List channels (for config UI)
│   └── send_message.py     # Post alerts/digests to Slack
├── auth.py            # OAuth2 flow handler
├── sync.py            # Incremental sync logic
└── schema.py          # Pydantic models for Slack data
```

**Standardized tool interface every MCP server must implement:**

```python
# Required tools
fetch_recent(since: datetime, client_id: str | None) → list[Message]
search(query: str, filters: dict) → list[Message]
get_context(entity_id: str) → EntityContext

# Optional tools (source-specific)
send_notification(channel: str, message: str) → bool
list_entities() → list[Entity]  # channels, boards, contacts, etc.
```

### 8.2 Integration Details

#### Slack
- **Auth:** OAuth2 (Bot + User tokens)
- **Sync:** Socket Mode for real-time events + REST API for historical backfill
- **Scopes:** `channels:history`, `channels:read`, `chat:write`, `users:read`, `search:read`
- **Data captured:** Messages, threads, reactions, file shares, channel metadata
- **Client mapping:** Auto-map channels to clients via naming convention (#client-name) or manual config

#### Gmail
- **Auth:** Google OAuth2
- **Sync:** Gmail API watch (push notifications via Pub/Sub) + incremental history sync
- **Scopes:** `gmail.readonly`, `gmail.send` (for digest delivery)
- **Data captured:** Email subject, body (text extraction), participants, timestamps, labels, attachments metadata
- **Client mapping:** Match sender/recipient domains to client contact emails

#### Google Drive
- **Auth:** Google OAuth2
- **Sync:** Drive API changes endpoint (incremental)
- **Scopes:** `drive.readonly`
- **Data captured:** Document titles, content (via export), comments, sharing metadata, version history
- **Client mapping:** Folder structure or document naming conventions

#### Google Calendar
- **Auth:** Google OAuth2
- **Sync:** Calendar API watch + events list
- **Scopes:** `calendar.readonly`
- **Data captured:** Event titles, attendees, duration, recurrence, cancellations, meeting notes links
- **Client mapping:** Match attendee emails to client contacts

#### Asana (or Linear, ClickUp, Jira)
- **Auth:** OAuth2 or API token
- **Sync:** Webhooks for real-time + API polling for backfill
- **Data captured:** Tasks, assignees, due dates, status changes, comments, project structure
- **Client mapping:** Project → Client association (configurable)

#### HubSpot CRM
- **Auth:** OAuth2
- **Sync:** Webhooks + API polling
- **Data captured:** Deals, contacts, companies, activities, notes, pipeline stages
- **Client mapping:** Company → Client (direct)

#### Future Integrations (Phase 3+)
- Notion, Confluence (knowledge bases)
- Harvest, Toggl (time tracking → utilization)
- QuickBooks, Xero (invoicing → revenue intelligence)
- Zoom, Google Meet (meeting transcripts)
- Typeform, SurveyMonkey (NPS/satisfaction surveys)
- GitHub, GitLab (development activity)

### 8.3 Sync Architecture

```
Event Flow:

1. Real-time path (low latency):
   Webhook/Socket → Redis pub/sub → Ingestion Worker → Qdrant + Postgres

2. Batch sync path (completeness):
   Celery Beat (every 15 min) → MCP Server fetch_recent() → Ingestion Worker → Qdrant + Postgres

3. Historical backfill (onboarding):
   User connects integration → Background job → Paginated fetch (rate-limited) → Ingestion Worker
   Typical backfill: 90 days of history, processed in background over 1-4 hours
```

**Ingestion Worker pipeline:**
1. **Receive** raw data from MCP server
2. **Normalize** into standard `IngestedDocument` format
3. **Deduplicate** against `source_id` (idempotent ingestion)
4. **Tag** with `client_id` (auto-detection via rules + ML)
5. **Chunk** long documents (512 token chunks with 50 token overlap)
6. **Embed** via embedding model
7. **Store** vector in Qdrant + metadata in Postgres
8. **Trigger** commitment detection (async)
9. **Update** health score signals (async)

---

## 9. API Design

### 9.1 REST Endpoints

```
Authentication:
POST   /api/auth/login                    # Email + password or OAuth
POST   /api/auth/register                 # New org + admin user
POST   /api/auth/refresh                  # Refresh JWT
DELETE /api/auth/logout                   # Invalidate session

Organization:
GET    /api/org                           # Current org details
PATCH  /api/org                           # Update org settings
GET    /api/org/members                   # List team members
POST   /api/org/members/invite            # Invite team member

Clients:
GET    /api/clients                       # List clients (filterable, paginated)
POST   /api/clients                       # Create client
GET    /api/clients/:id                   # Client detail + current health
PATCH  /api/clients/:id                   # Update client
GET    /api/clients/:id/timeline          # Chronological event timeline
GET    /api/clients/:id/health            # Health score history (time series)
GET    /api/clients/:id/commitments       # Commitments for this client

Queries:
POST   /api/query                         # Submit a question (returns query_id)
GET    /api/query/:id                     # Get query result
POST   /api/query/:id/feedback            # Submit feedback (helpful / not helpful)
GET    /api/query/history                 # Past queries (paginated)

Commitments:
GET    /api/commitments                   # List (filterable by status, client, owner)
PATCH  /api/commitments/:id               # Update status (dismiss, mark fulfilled)
GET    /api/commitments/overdue           # Overdue commitments

Digests:
GET    /api/digests                       # Past digests (paginated)
GET    /api/digests/:id                   # Specific digest
POST   /api/digests/generate              # Trigger ad-hoc digest for date range

Alerts:
GET    /api/alerts                        # Active alerts (filterable)
PATCH  /api/alerts/:id                    # Dismiss, snooze, mark acted on
GET    /api/alerts/config                 # Alert preferences
PUT    /api/alerts/config                 # Update alert preferences

Integrations:
GET    /api/integrations                  # List connected integrations
POST   /api/integrations/:provider/connect   # Initiate OAuth flow
DELETE /api/integrations/:id              # Disconnect
GET    /api/integrations/:id/status       # Sync status + errors
POST   /api/integrations/:id/sync         # Force re-sync

Dashboard:
GET    /api/dashboard/overview            # Metrics, health summary, priorities
GET    /api/dashboard/team-workload       # Team utilization data
GET    /api/dashboard/revenue             # Pipeline, renewals, forecasts
```

### 9.2 WebSocket

```
WS /api/ws/query

# Client sends:
{ "type": "query", "question": "Which clients are at risk?" }

# Server streams:
{ "type": "status", "step": "planning", "detail": "Identifying relevant data sources..." }
{ "type": "status", "step": "retrieving", "detail": "Searching Slack, Gmail, HubSpot..." }
{ "type": "status", "step": "analyzing", "detail": "Analyzing 47 data points across 3 sources..." }
{ "type": "partial", "content": "3 clients show signs of churn risk..." }  # streamed tokens
{ "type": "complete", "data": { "summary": "...", "details": [...], "sources": [...], "actions": [...] } }

# Also used for real-time alerts:
{ "type": "alert", "data": { "type": "churn_risk", "client": "BluePeak", ... } }
```

### 9.3 Authentication

- **JWT-based** with short-lived access tokens (15 min) + long-lived refresh tokens (30 days)
- **OAuth2** for Google login (most agencies use Google Workspace)
- **API keys** for programmatic access (Slack bot, webhooks)
- **Per-org isolation:** Every query is scoped to `org_id` at the database level. No cross-org data access possible.

---

## 10. Security & Compliance

### Data Protection

- **Encryption at rest:** AES-256 for all stored data. Integration credentials encrypted with per-org keys.
- **Encryption in transit:** TLS 1.3 for all API communication.
- **Data isolation:** Strict org_id scoping on every query. Row-level security in PostgreSQL.
- **Qdrant namespacing:** Separate collections or strict metadata filtering per org.
- **Credential storage:** OAuth tokens stored encrypted. Never logged. Rotated automatically on refresh.
- **PII handling:** Content is processed for intelligence but original messages are stored as references (source_ref), not full copies where possible. Configurable data retention.

### Access Control

- **Role-based:** Owner (full control), Admin (manage integrations, users), Member (query, view).
- **Integration permissions:** Only Admins+ can connect/disconnect integrations.
- **Audit log:** Every query, alert action, and settings change is logged with user, timestamp, and details.

### Data Retention

- **Configurable per org:** Default 12 months. Enterprise can extend or reduce.
- **Right to delete:** Full data purge per client or per integration on request.
- **Vector cleanup:** Automatic TTL-based cleanup of old embeddings in Qdrant.

### Compliance Targets (Phase 3)

- SOC 2 Type II
- GDPR (EU agencies)
- Data Processing Agreement (DPA) for enterprise customers

---

## 11. Deployment

### Development

```yaml
# docker-compose.yml — full local stack
services:
  api:
    build: ./backend
    ports: ["8000:8000"]
    depends_on: [db, redis, qdrant]

  worker:
    build: ./backend
    command: celery -A core.celery worker
    depends_on: [db, redis, qdrant]

  scheduler:
    build: ./backend
    command: celery -A core.celery beat
    depends_on: [redis]

  db:
    image: postgres:16
    volumes: [pgdata:/var/lib/postgresql/data]

  redis:
    image: redis:7-alpine

  qdrant:
    image: qdrant/qdrant:latest
    volumes: [qdrant_data:/qdrant/storage]

  web:
    build: ./frontend
    ports: ["3000:3000"]
```

### Production

- **API + Workers:** AWS ECS Fargate (auto-scaling, no server management)
- **PostgreSQL:** AWS RDS (Multi-AZ for reliability)
- **Redis:** AWS ElastiCache
- **Qdrant:** Self-hosted on EC2 with EBS (or Qdrant Cloud for managed)
- **Frontend:** Vercel (existing deployment continues)
- **Domain:** app.ideacode.in (product) / ideacode.in (marketing — existing)

### Scaling Strategy

- **Horizontal:** API and worker instances scale independently based on load
- **Queue-based:** Ingestion spikes absorbed by Redis queue, workers process at sustainable rate
- **Read replicas:** PostgreSQL read replicas for dashboard/query endpoints
- **Embedding batching:** Batch embedding requests to reduce API costs (up to 100 texts per call)

---

## 12. Build Phases

### Phase 1 — Foundation (Weeks 1–4)
> Goal: Core query engine works with one integration

- [ ] Project scaffolding: FastAPI backend, PostgreSQL, Redis, Qdrant (Docker Compose)
- [ ] Auth system: JWT + Google OAuth login
- [ ] Org and User models + CRUD API
- [ ] Client model + CRUD API
- [ ] Slack MCP server: OAuth connect, channel list, message sync (real-time + backfill)
- [ ] Ingestion pipeline: normalize → chunk → embed → store
- [ ] Basic RAG query engine: question → retrieve from Qdrant → synthesize with Claude → respond
- [ ] Web app: Login, dashboard shell, client list, basic query interface
- [ ] **Milestone:** User can connect Slack, ask "What's happening with [client]?" and get an answer

### Phase 2 — Intelligence (Weeks 5–8)
> Goal: Commitment tracking, health scoring, and second integration

- [ ] Gmail MCP server: OAuth connect, email sync, push notifications
- [ ] LangGraph agent: Multi-source query planning (Slack + Email together)
- [ ] Commitment detection: NLP pipeline to extract promises from messages
- [ ] Commitment tracking UI: list, status updates, dismiss/fulfill
- [ ] Client health scoring: initial signals (communication frequency, response latency, sentiment)
- [ ] Health score dashboard: per-client scores, trend visualization
- [ ] WebSocket streaming for query responses
- [ ] **Milestone:** User sees commitments auto-detected, health scores per client, queries pull from Slack + Email

### Phase 3 — Proactive Intelligence (Weeks 9–12)
> Goal: Digests, alerts, meeting prep, more integrations

- [ ] Google Calendar MCP server
- [ ] Google Drive MCP server
- [ ] Weekly digest generation (LangGraph workflow)
- [ ] Digest delivery: email + Slack DM
- [ ] Alert system: configurable rules, multi-channel delivery
- [ ] Meeting prep briefs: auto-generate from calendar events
- [ ] Additional health signals: deliverable adherence, meeting attendance, sentiment trends
- [ ] Client timeline view (chronological event feed)
- [ ] **Milestone:** User receives weekly digest automatically, gets alerts for at-risk clients, meeting prep briefs before calls

### Phase 4 — Revenue & Scale (Weeks 13–16)
> Goal: Revenue intelligence, team workload, PM integration

- [ ] Asana/Linear MCP server (PM tool integration)
- [ ] HubSpot MCP server (CRM integration)
- [ ] Revenue intelligence: proposal tracking, scope creep detection, renewal radar
- [ ] Team workload intelligence: utilization heatmap, bottleneck detection
- [ ] Institutional memory: decision log, onboarding briefs, handoff reports
- [ ] Performance optimization: query caching, embedding batching, background refresh
- [ ] **Milestone:** Full operational intelligence platform live with 6 integrations

### Phase 5 — Polish & Launch (Weeks 17–20)
> Goal: Production hardening, onboarding, billing

- [ ] Onboarding wizard: guided integration setup, client mapping, preference config
- [ ] Billing: Stripe integration, plan management (Free/Pro/Enterprise)
- [ ] Admin panel: user management, integration monitoring, usage analytics
- [ ] Security audit + penetration testing
- [ ] Documentation: API docs, user guides, integration setup guides
- [ ] Performance benchmarking: query latency < 5s p95, ingestion < 30s lag
- [ ] **Milestone:** Production launch with first paying customers

---

## Appendix: Key Metrics & Success Criteria

| Metric | Target | How Measured |
|---|---|---|
| Query response latency | < 5s (p95) | API instrumentation |
| Ingestion lag | < 30s from source event | Timestamp comparison |
| Commitment detection accuracy | > 85% precision, > 70% recall | Manual review sample |
| Health score correlation with churn | > 0.7 correlation | Retrospective analysis |
| Weekly active users | > 60% of org members | Login + query analytics |
| Digest open rate | > 70% | Email tracking |
| Query helpfulness | > 80% "helpful" rating | In-app feedback |
| Time saved per user per week | > 3 hours self-reported | User surveys |

---

*This spec is a living document. Update as architectural decisions are validated or revised during implementation.*
