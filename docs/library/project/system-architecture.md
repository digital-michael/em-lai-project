# System Architecture

AI Agents Platform — Engineering Manager Assessment Quarter (2026-Q2)

---

## Overview

This document describes the target system architecture for the AI Agents platform as scoped for this quarter. The platform integrates with an existing infrastructure management product and delivers two primary user-facing capabilities: an AI chatbot and a multi-step agent workflow engine. Observability and an AI backlog automation tool are delivered alongside these to make the platform operable and self-sustaining.

The architecture is designed to support MVP delivery within the quarter. Full production hardening, multi-cloud parity, and advanced orchestration depth are explicitly out of scope for this quarter.

---

## Delivery Context

| Aspect | Value |
|---|---|
| Team | 5 engineers |
| Quarter | 2026-04-26 — 2026-07-18 |
| Sprints | 6 × 2 weeks |
| Primary milestones | M1 May 9 · M2 Jun 6 · M3 Jul 4 · M4 Jul 18 |
| Platform runtime | Kubernetes v1.35 |
| Primary language | Python 3.14.4 |
| API framework | FastAPI |
| Workflow engine | Temporal |

---

## System Context

The platform sits between end users (operators and internal consumers) and the underlying infrastructure management product. LLM providers and vector stores are external dependencies.

```mermaid
C4Context
    title System Context — AI Agents Platform

    Person(operator, "Operator / Internal User", "Uses chatbot and workflow surfaces")
    Person(em, "Engineering Manager / Dev Team", "Manages backlog using AI automation tool")

    System(platform, "AI Agents Platform", "Chatbot, multi-step workflow engine, observability, AI backlog automation")

    System_Ext(infra, "Infrastructure Management Product", "Existing APIs for cloud resources, provisioning, and configuration")
    System_Ext(llm, "LLM Provider", "OpenAI / Anthropic / Ollama or equivalent — text generation and reasoning")
    System_Ext(vector, "Vector Store", "Embedding storage and semantic search for RAG retrieval")
    System_Ext(github, "GitHub", "Issue tracker, Projects v2 roadmap, sub-issue hierarchy")

    Rel(operator, platform, "Uses chatbot and workflow surfaces")
    Rel(em, platform, "Manages and reviews AI-generated backlog items")
    Rel(platform, infra, "Calls infrastructure APIs for actions and data")
    Rel(platform, llm, "Sends prompts, receives completions and reasoning")
    Rel(platform, vector, "Queries and stores embeddings for RAG context")
    Rel(platform, github, "Creates and updates issues, milestones, and project items")
```

---

## Platform Layer Decomposition

The platform is decomposed into six layers. Each layer has a clear owner boundary and explicit interface contracts with adjacent layers.

```mermaid
block-beta
    columns 1
    A["Application Layer\nChat Service · Workflow Executor · Backlog Agent"]
    B["Edge Layer\nAPI Gateway · Auth · Rate Limiting · Streaming"]
    C["Inference Layer\nLLM Routing · Prompt Templates · RAG Pipeline · Embedding Service"]
    D["Knowledge Layer\nVector Store · Knowledge Graph · Context Manager"]
    E["Storage Layer\nState Store · Audit Log · Conversation History · Issue Sync"]
    F["Observability Layer\nLog Collection · Metrics · Dashboards · Alerting"]
```

---

## Component Architecture

### Application Layer

Three distinct services deliver the platform's product capabilities. Each is independently deployable as a Kubernetes workload.

```mermaid
graph TD
    subgraph Application["Application Layer"]
        CS["Chat Service\n(FastAPI + async streaming)"]
        WE["Workflow Executor\n(Temporal worker)"]
        BA["Backlog Agent\n(FastAPI + GitHub client)"]
    end

    subgraph Edge["Edge Layer"]
        GW["API Gateway\n(auth, rate limit, routing)"]
    end

    subgraph Infra["Infrastructure Management Product"]
        IAPI["Infrastructure APIs"]
    end

    GW --> CS
    GW --> WE
    GW --> BA
    CS --> IAPI
    WE --> IAPI
    BA -->|"creates/updates"| GH["GitHub Issues & Projects"]
```

### Inference Layer

All LLM calls and RAG retrieval are routed through the Inference Layer. This isolates prompt logic, model selection, and embedding pipelines from the application services.

```mermaid
graph LR
    subgraph Inference["Inference Layer"]
        direction TB
        LR["LLM Router\n(model selection by task)"]
        PT["Prompt Templates\n(versioned per use case)"]
        RAG["RAG Pipeline\n(retrieval + augmentation)"]
        EMB["Embedding Service\n(chunk + embed + store)"]
    end

    CS["Chat Service"] --> LR
    BA["Backlog Agent"] --> LR
    LR --> LLM_EXT["LLM Provider\n(external)"]
    LR --> PT
    RAG --> EMB
    EMB --> VS["Vector Store\n(external)"]
    CS --> RAG
```

### Workflow Engine

Multi-step agent workflows use Temporal for durable execution with state persistence and human-in-the-loop approval gates.

```mermaid
sequenceDiagram
    autonumber
    actor Operator
    participant API as API Gateway
    participant WE as Workflow Executor
    participant TS as Temporal Server
    participant IAPI as Infrastructure API
    participant LLM as LLM Provider

    Operator->>API: Trigger workflow
    API->>WE: Dispatch workflow request
    WE->>TS: Start workflow run (durable)
    TS->>WE: Execute activity: plan steps (LLM)
    WE->>LLM: Reasoning call
    LLM-->>WE: Step plan
    TS->>WE: Execute activity: call infrastructure
    WE->>IAPI: Infrastructure action
    IAPI-->>WE: Result
    TS->>WE: Human approval gate
    WE-->>Operator: Approval required (async notification)
    Operator->>API: Approve
    API->>TS: Signal: approved
    TS->>WE: Continue: finalize
    WE-->>Operator: Workflow complete
```

### AI Backlog Automation

The backlog agent is a FastAPI service that turns high-level input (goals, planning documents) into GitHub issues, suggests dependencies, and flags quality issues. All output requires human approval before persistence.

```mermaid
flowchart TD
    Input["Planning document\nor goal statement"]
    Parse["Parse & decompose\n(LLM structured output)"]
    Enrich["Enrich with context\n(RAG: existing issues, milestones)"]
    Propose["Propose: issues, sizes,\ndependencies, milestone placement"]
    Review{"Human review\n& approval"}
    Publish["Publish to GitHub\n(issues, labels, milestone)"]
    Log["Write reasoning log\n(audit trail)"]
    Reject["Discard or revise"]

    Input --> Parse --> Enrich --> Propose --> Review
    Review -->|Approved| Publish
    Review -->|Rejected| Reject
    Publish --> Log
```

---

## Observability Architecture

All services emit structured logs and metrics. A central collection layer aggregates and exposes dashboard and alert surfaces.

```mermaid
graph LR
    subgraph Services["Platform Services"]
        CS["Chat Service"]
        WE["Workflow Executor"]
        BA["Backlog Agent"]
    end

    subgraph Observability["Observability Layer"]
        LC["Log Collector\n(structured JSON)"]
        MS["Metrics Scraper\n(Prometheus-compatible)"]
        DB["Dashboards\n(delivery KPIs + platform health)"]
        AL["Alerting\n(error rate, latency, workflow failure)"]
    end

    CS -->|"structured logs"| LC
    WE -->|"structured logs"| LC
    BA -->|"structured logs"| LC
    CS -->|"metrics"| MS
    WE -->|"metrics"| MS
    BA -->|"metrics"| MS
    LC --> DB
    MS --> DB
    MS --> AL
```

---

## Kubernetes Deployment Model

Each platform service is a separate Kubernetes Deployment. Temporal runs as a cluster-internal service. The API Gateway handles external ingress.

```mermaid
graph TD
    subgraph K8s["Kubernetes Cluster (v1.35)"]
        subgraph Ingress["Ingress"]
            GW["API Gateway\nIngress + Service"]
        end

        subgraph Workloads["Application Workloads"]
            CS["chat-service\nDeployment"]
            WE["workflow-executor\nDeployment\n(Temporal Worker)"]
            BA["backlog-agent\nDeployment"]
        end

        subgraph Platform["Platform Services"]
            TS["Temporal Server\nStatefulSet"]
            VS["Vector Store\nStatefulSet"]
        end

        subgraph Observe["Observability"]
            LC["Log Collector\nDaemonSet"]
            MS["Metrics Scraper\nDeployment"]
        end
    end

    GW --> CS
    GW --> WE
    GW --> BA
    WE <-->|"durable state"| TS
    CS --> VS
    BA --> VS
    LC -.->|"node logs"| CS
    LC -.->|"node logs"| WE
    LC -.->|"node logs"| BA
    MS -.->|"scrape"| CS
    MS -.->|"scrape"| WE
    MS -.->|"scrape"| BA
```

---

## Data Flow — Chat Request

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant GW as API Gateway
    participant CS as Chat Service
    participant LR as LLM Router
    participant RAG as RAG Pipeline
    participant VS as Vector Store
    participant LLM as LLM Provider

    User->>GW: POST /chat (message, session_id)
    GW->>CS: Authenticated request
    CS->>RAG: Retrieve context for message
    RAG->>VS: Semantic search (embedding)
    VS-->>RAG: Relevant chunks
    RAG-->>CS: Augmented context
    CS->>LR: Route to model (task type)
    LR->>LLM: Prompt [system + context + message]
    LLM-->>LR: Streaming token response
    LR-->>CS: Forward stream
    CS-->>GW: SSE stream
    GW-->>User: Streaming response
```

---

## Epic-to-Architecture Mapping

Each delivery epic maps to a specific architectural concern.

| Epic | Focus | Primary Components |
|---|---|---|
| E1 — Product Discovery & Charter | Discovery, not build | — |
| E2 — Technical Prototyping | Architecture validation | All layers (prototype) |
| E3 — Chatbot MVP | Chat product | Chat Service, Edge, Inference, Knowledge |
| E4 — Multi-Step Workflow MVP | Agent orchestration | Workflow Executor, Temporal, Inference |
| E5 — Observability | Operate & measure | Observability Layer (all services) |
| E6 — AI Backlog Automation | Dev tooling | Backlog Agent, GitHub, Inference |
| E7 — Quality & Release Readiness | Cross-cutting | All components |
| E8 — Program Tracking | Delivery governance | GitHub Projects, KPI dashboards |

---

## Architecture Decisions

| Decision | Record |
|---|---|
| D-001 | GitHub Projects v2 as the single tracking surface — native integration, roadmap view, sub-issue support |
| D-002 | Epics as parent issues with `[E1]`–`[E8]` prefix and `type:epic` label — no native Epic type in GitHub |
| D-003 | Credentials in `.env` loaded via `scripts/_env.py` — no hardcoded values in source |
| D-004 | Epic Planned Start = first sprint of substantive build work, not first scoping story |
| D-005 | PMI process groups mapped to Agile sprint delivery — milestone gates at M1–M4 |

Full rationale in [docs/decisions.md](../decisions.md).

---

## Key Constraints And Risks

| Constraint / Risk | Mitigation |
|---|---|
| MVP scope may expand before Sprint 2 commitment | M1 gate (E1+E2 close) is a hard lock before E3/E4 full build |
| Workflow integration complexity is unknown | E2-S2 prototype validates state assumptions before full build |
| LLM provider selection not finalised | LLM Router layer isolates provider from application code |
| Observability delayed → defects harder to diagnose | E5-S1 defines observability contract in Sprint 1; collection stands up Sprint 2 |
| Backlog agent becomes overbuilt | Scoped to GitHub-native issues only; human approval gates all output |
| View layout config not available via GitHub API | UI-only: document exact steps; cannot automate |

---

## Out Of Scope This Quarter

- Full multi-agent orchestration platform depth
- Advanced workflow builder UI
- Cross-cloud feature parity
- Deep enterprise compliance hardening beyond MVP guardrails
- Broad automation coverage beyond the AI backlog planning workflow
