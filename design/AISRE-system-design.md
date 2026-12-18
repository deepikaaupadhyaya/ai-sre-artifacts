# AISRE System Design

**Document:** AISRE System Design — design review copy
**Version:** v0.1 · **Status:** Draft · **Date:** 2026-12-18
**Owner:** Deepika · **Team:** Deepika, Shivam, Sarfarj, Joel, Nafeel
**Companion:** [AISRE Build Blueprint](AISRE-build-blueprint.md) (same design, written for the people implementing it)
**Sources:** Artifacts A1–A12 in `layers/` (the AI SRE Engineering Worksheet, Layers 1–12) and the cross-layer registers in `registers/`.

> **Diagrams** are inline Mermaid; rendered PNGs are in `design/diagrams/` (SD-01 … SD-12).

> **What this document is.** One place that describes what AISRE is and how it is designed, consolidated from the twelve artifacts. It adds no new design decisions. Every design statement points to the artifact decision it comes from, so it can be checked.

## How to read this document

| Marker | Meaning |
|---|---|
| `[A6 ADR-023]`, `[A11 D-9]`, `[A4 NFR-017]` | Source: artifact number, then the decision, ADR, requirement or section |
| **v1** | In the first version |
| **[later phase]** | Designed for, not built in v1 (summarized in §15) |
| **Open** | Not decided yet; options are listed in §13 |
| *(prov.)* | Provisional value: a starting point to validate (assumptions in §14) |
| *(start)* | Provisional starting value introduced in Layer 12 (assumption A12-1) |

**Precedence rule used here:** when a later layer amended an earlier decision, this document describes the **current** (amended) design. Six places where an earlier artifact's text had not caught up are listed in Appendix A; those artifacts were amended alongside this document.

---

## Contents

1. Summary
2. Problem, users and goals
3. Scope and constraints
4. Reference scenario
5. Requirements overview
6. Architecture
7. End-to-end behaviour
8. Component designs
9. Data architecture
10. Security and safety model
11. Reliability and operations
12. Evaluation and quality
13. Open decisions (with options)
14. Assumptions to validate
15. Later-phase roadmap
16. Decision index

Appendix A — Earlier text superseded by later decisions
Appendix B — Glossary

---

## 1. Summary

**AISRE is an AI-assisted incident investigation and safe-remediation platform.** It receives an alert, collects evidence from the organization's existing observability and delivery tools, investigates with an LLM-driven agent under deterministic control, produces an evidence-backed diagnosis that a human confirms, generates and tests a repair in an isolated sandbox, and, **only after a named human approves the exact change**, deploys the verified build through a single trusted component. It then verifies recovery independently and leaves an auditable record. A human confirms every closure. [A1 §1.4, §1.5, D-3, D-7; A11 D-1]

**What makes it a platform, not an assistant:** it fetches its own evidence, routes incidents, prepares and executes approved fixes, measures actual recovery and keeps an accountable record. [A1 §1.5 Q1.14]

**Design in one paragraph.** A Python **modular monolith** with separate runtime roles [A6 ADR-023, ADR-025]. **PostgreSQL** is the system of record; **Temporal** holds workflow progress only; the API never calls Temporal directly but writes a **transactional outbox** that a relay turns into workflow starts [A6 Q6.35, A7 §7.7]. The agent reasons and **proposes**; deterministic code enforces policy, scope, budgets and every external write [A9 §9.1]. All inference goes through a **Model Gateway** with provider adapters (Claude, OpenAI, Tinker, test fixture) [A10 D-4]. Generated code runs only in a **single-use microVM sandbox** [A6 D-3]. Production changes in v1 are limited to **`deploy_artifact`**, executed by the **Trusted Dispatcher** after quorum approval, with idempotency and reconciliation [A11 D-1, D-2, D-9]. Recovery is judged by an independent **Recovery Verifier** with verdicts VERIFIED / FAILED / INCONCLUSIVE [A11 D-6]. Observability, backup and evaluation are specified so every claim has a measurement and a denominator [A12].

**v1 at a glance:**

| Area | v1 |
|---|---|
| Tenancy | One organization, tenant-ready data model [A2 §2.1] |
| Interface | HTTP API is the product; CLI client; optional thin read-only view [A2 D-5] |
| Runtime | Single VM or managed containers, no Kubernetes [A2 §2.3, A2-10] |
| Investigation | Evidence collection, hypotheses, diagnosis, Critic review, human confirmation [A9] |
| Remediation | Patch generation and sandbox testing; human approval; platform deploys approved build (`deploy_artifact` only) [A1 D-6, D-7; A11 D-2] |
| Not in v1 | Autonomous remediation, deploys without approval, automatic rollback, other production operations, multi-tenancy, Kubernetes, vector search, custom models [A1 §1.7, A2 §2.6, A11 D-2] |

---

## 2. Problem, users and goals

### 2.1 Problem

When a production service fails, engineers lose most of their response time **finding out what is going on**, not fixing it. Evidence is spread across many tools, ownership is unclear, the investigation steps repeat every time, and a wrong diagnosis makes things worse (the real fault keeps running, a fix adds a fault, restarts destroy evidence). [A1 §1.1]

**Consequence for the design:** the product must **separate hypotheses from confirmed causes** and **verify recovery independently**. [A1 §1.1]

### 2.2 Users

| User | Needs | Role in the product [A1 §1.2] |
|---|---|---|
| On-call engineer (primary) | Fast, evidence-backed understanding at any hour | Receives the investigation, validates the diagnosis, approves changes |
| Service-owning team | Only its incidents, with context | Owns the service; accountable for approved actions |
| Approver (named, authorized for the service) | Evidence, expected effect, risk, rollback | Authorizes production-impacting actions |
| Incident commander | One shared timeline across teams | Coordinates responders |
| Engineering management | Proof of value | Uses the success scorecard |
| Auditor / reviewer | Who did what, when, why | Reads the preserved record; read-only Auditor role [A11 D-10] |

**Ownership routing** answers three questions: **where** is the failure, **why** did it happen, **who** should fix it, using service ownership, the dependency picture and the active on-call rota, never "whoever last changed the code". [A1 §1.2]

### 2.3 Core use cases [A1 §1.4]

| ID | Use case | Autonomy |
|---|---|---|
| UC-1 | Incident intake | Automatic |
| UC-2 | Alert enrichment (owner, runbook, dashboards) | Automatic |
| UC-3 | Evidence collection (snapshotted) | Automatic, read-only |
| UC-4 | Change correlation (deploys, config, flags, infra events before onset) | Automatic |
| UC-5 | Investigation summary, including what is missing | AI-assisted |
| UC-6 | Ranked root-cause hypotheses with supporting and contradicting evidence | AI-assisted; human validates |
| UC-7 | Ownership routing with reasoning | Automatic, explained |
| UC-8 | Remediation proposal, tested in a disposable environment | AI proposes; human approves |
| UC-9 | Independent recovery verification | Automatic, separate from the actor |
| UC-10 | Insufficient-evidence handling | Automatic, then escalate |

### 2.4 Success

**Resolved means** the original failure no longer reproduces, the change is confirmed applied, tests pass, before/after metrics show recovery, the real user path works, and the soak window shows no recurrence, all measured independently of the component that made the change. [A1 §1.6]

| Objective | KPI [A1 §1.6] |
|---|---|
| Faster investigation | Mean time to investigate ↓ |
| Faster recovery | Mean time to resolve ↓ |
| Better diagnosis | Root-cause accuracy vs confirmed cause ↑ |
| Lower engineering cost | Engineer hours per incident ↓ |
| Reliable remediation | Independently verified remediation success rate ↑ |
| Customer experience | Duration of customer impact ↓ |
| Safe AI operation | Unsafe or unauthorized actions ↓ (target 0) |

**Proving value:** a 4–8 week baseline before introduction, a pilot on a few high-incident services, a before/after comparison on similar incidents, quality and safety checks, ROI without double counting. [A1 §1.6]

### 2.5 Non-goals [A1 §1.7, A2 §2.6]

- **Never:** replace human accountability for production changes; promise accuracy; do anything on the hard-prohibition list (§10.3).
- **Not in v1:** autonomous production remediation; deploys without human approval; automatic rollback [A1 D-7]; multi-agent architecture; advanced dependency graph; predictive prevention; full incident orchestration; multi-tenant operation; Kubernetes; microservices; custom model training; owned GPUs; effectiveness claims from synthetic data.

---

## 3. Scope and constraints

| Topic | v1 position | Source |
|---|---|---|
| Tenancy | One engineering organization; `organization_id` on every tenant-owned record from day one; tenant ID from the authenticated context only | A2 §2.1, §2.3; A7 D-9 |
| Environments | The environment hosting the reference app; private / hybrid through the connector design, validated at pilot (U2-3) | A2 §2.1, D-7 |
| Integrations | Integrate with existing monitoring, don't duplicate it; APIs, webhooks, event ingestion; one integration layer | A2 §2.1 |
| Data access | Read-only, least privilege, **on-behalf-of the requester**, short-lived, scoped | A2 D-10, A5 D-3 |
| Language | Python (platform and reference app) | A2 D-11, A6 ADR-025 |
| Test data | Synthetic fixtures for development and demos; real incidents only for validation and effectiveness claims (replayed read-only) | A2 §2.2 |
| Interface | HTTP API is the product; CLI is a client; optional thin read-only view | A2 §2.3, D-5 |
| Runtime | Single VM or managed containers; containerized from the start; no Kubernetes | A2 §2.3 |
| Code structure | One modular monolith; separate processes ≠ microservices | A2 §2.3, A6 ADR-023 |
| Workload | ~5–10 users, a few investigations a day; design ceiling 30 concurrent, v1 sized for 3–5 *(prov.)* | A2 D-2, D-4; A4 NFR-017 |
| Budget | Illustrative infra ceiling ~$500/month; model budget **open** ($150 vs $300, U2-1) | A2 §2.4, D-3 |
| Models | External managed APIs (Claude, OpenAI), Tinker lower priority, no custom model, no GPUs | A2 D-6, A6 ADR-014, A10 D-4 |
| Fallback provider | Only if pre-tested and the data policy allows it | A2 D-9, A10 D-5 |

---

## 4. Reference scenario

Every artifact stays consistent with one scenario: a **Python web application, a deploy that changes a configuration value, HTTP 500s, and a monitoring alert**. [Worksheet; A1 D-2]

The reference application is **order-service** (with `orders-db` and a payment service). [A3 D-1]

| Incident | Type | Example | Expected behaviour |
|---|---|---|---|
| **A** | Configuration regression | order-service v2.40.0 → v2.41.0 changes `DB_POOL_MAX` 50 → 10 → pool exhaustion → acquisition timeouts → HTTP 500 | Diagnose the config change; propose a revert; test; approve; deploy; verify |
| **B** | Code regression | v1.4.2 → v1.5.0: payment call sends `total_amount` instead of `amount` → `POST /api/orders` HTTP 500 | Diagnose the code defect; patch; reproduce before / pass after |
| **C** | Insufficient evidence | Gateway 35% 5xx, latency up; logs, traces, deploy history missing | Keep facts, hypotheses and unknowns separate; no risky action; escalate |

[A3 "The three incidents", D-2, D-3. All values are illustrative fixtures, A3-4.]

**The demonstration** runs Detect → Investigate → Diagnose → Remediate → Approve → Verify → Close on Incident A; the success bar is measurable recovery evidence, not an impressive AI conversation. [A1 §1.6]

---

## 5. Requirements overview

Full register: A4 (FR-001–FR-019, NFR-001–NFR-017, NFR-P1–P5). Milestones for each requirement are set in Layer 13 (U4-3).

### 5.1 Functional

| Group | Requirements | Summary |
|---|---|---|
| Intake | FR-001–FR-007 | Accept and validate submissions; persist incident and investigation separately; schedule durably (outbox); dedup (fingerprint, window ~30 min *(prov.)*); correlate related alerts (suggest below a threshold); mandatory fields from auth context |
| Investigation | FR-008–FR-012 | Bounded, capability-driven evidence collection with on-behalf-of credentials; structured versioned hypotheses (≤ 5 + other); hybrid diagnosis pipeline; explicit conflict handling; **inconclusive is a first-class outcome** |
| Remediation | FR-013–FR-016 | Patch only from a human-accepted diagnosis, reproduce first; layered testing; human review bound to the exact hash; **v1: Trusted Dispatcher deploys the verified artifact** (`deploy_artifact`) |
| Verification and lifecycle | FR-017–FR-019 | Independent recovery verification with criteria fixed before the repair; cancellation is a controlled transition; one append-only timeline per incident |

### 5.2 Non-functional (key values; all provisional unless measured)

| Area | Requirement | Value | Source |
|---|---|---|---|
| Intake availability | Accepted eligible submissions ÷ eligible | ≥ 99.9% monthly | NFR-001 |
| Intake latency | Ack p95 / p99 | ≤ 500 ms / ≤ 1.5 s; 2 s hard breach | NFR-P1 |
| Event publication | p95 / p99 (P0/P1 lane) | ≤ 1 s / 3 s (≤ 500 ms / 2 s); 0 lost | NFR-P2–P4 |
| Outbox backlog | Detect unpublished backlog | Alert within 30 s when oldest > 5 s | NFR-P5 |
| Crash recovery | Detect / resume / loss | ≤ 30 s / ≤ 60 s / ≤ 1 step; 0 duplicates | NFR-002 |
| DB outage | Controlled degraded mode; no new production operations | NORMAL → DEGRADED → SAFE HOLD → RECOVERING → RESUMING | NFR-003 |
| Time limits | Per step / soft / hard ceilings | Table in §11.6 | NFR-005, T-1 |
| Spend | Layered limits checked before each call | 50% warn → 70% cheaper model → 85% stop optional → soft (human) → hard (stop); values **open** | NFR-006, T-2 |
| Scheduling | Priority-aware, quota-bounded | P0 preempts at checkpoints | NFR-007 |
| Sensitive data | Defence in depth; fail closed | 0 credentials or restricted data in model, evidence, telemetry, outputs | NFR-008 |
| Backups | PITR 14–35 days, verified restores, **v1** | RPO / RTO §11.5 | NFR-009, A12 D-11 |
| Outage tolerance | Minimum viable service on independent infra | **[later phase]** | NFR-010, A12 D-11 |
| Observability | Stage waterfall; **linked traces per stage** | 100% stages timed; ≤ 5% unexplained | NFR-011, A12 D-2 |
| Dependency degradation | Timeouts, retry budgets, circuit breakers | Detect ≤ 2 min; circuit opens ≤ 30 s | NFR-012 |
| Model calls | Max duration; attempts | 120 s ceiling; first token 20 s; 2 attempts (2nd on alternate provider) | NFR-013 |
| Malformed output | Attempts | ≤ 3 per step, ≤ 5 per investigation per call type | NFR-014 |
| Approval lifetimes | Request expiry / approval validity | 30 min P0, 2 h P1, 24 h P2–P3 / 4 h P0–P1, 24 h P2–P3 | NFR-015 |
| Tokens | Cumulative limits | Alerts 50/80/100% | NFR-016 |
| Concurrency | Investigation cap | Ceiling 30, sized 3–5; queue 500; **reject at queue cap** (429 / 503) | NFR-017, A12 D-5 |

---
## 6. Architecture

### 6.1 Principles

| Principle | Meaning | Source |
|---|---|---|
| The model proposes, deterministic code decides | The LLM is untrusted: no credentials, no approval power, no direct path to execution. Its output is untrusted input | A5 §5.4, A9 §9.1 |
| No component both proposes and authorizes a change | Proposer, validator, approver, executor and verifier are separate | A11 focus, A5 Q5.18 |
| PostgreSQL is the system of record; Temporal tracks progress only | Business state in PostgreSQL; workflow progress in Temporal | A6 Q6.35 |
| Never acknowledge what isn't durable | 202 only after the incident and its outbox row commit | A7 §7.7, A12 §12.5 |
| Unknown is a first-class outcome | Inconclusive diagnoses, INCONCLUSIVE verdicts and OUTCOME_UNKNOWN actions are explicit, never mapped to success or failure | A4 FR-012, A8 §8.9, A11 D-6 |
| Fail closed on safety, fail open on telemetry | Authorization, audit and verification dependencies stop writes; telemetry loss is tolerated and alerted | A12 §12.2 |
| Isolation from day one where the threat model requires it | Sandbox, approval, verifier and dispatcher are isolated even in a monolith | A6 §6.2 |
| Defer tools, not capabilities | Kubernetes, Kafka, vector DB etc. deferred; health checks, isolation and independent deployment still apply | A6 Q6.33 |

### 6.2 System context (C1)

```mermaid
flowchart LR
    MON["Monitoring system<br/>signed alerts"] -->|"submit incident"| SYS
    ENG["On-call engineer<br/>(CLI / API)"] -->|"start, review, status, cancel"| SYS
    APR["Authorized approver"] -->|"approve / reject exact action"| SYS
    IDP["Identity provider<br/>SSO + MFA"] -->|"identities"| SYS
    SYS(["AISRE platform"])
    SYS -->|"scoped read queries<br/>(on-behalf-of)"| OBS["Observability<br/>logs · metrics · traces"]
    SYS -->|"read code + history"| SRC["Source repositories"]
    SYS -->|"read deploy history"| DEP["Deployment systems / CI"]
    SYS -->|"retrieve runbooks"| KNO["Knowledge sources"]
    SYS -->|"sanitized inference"| LLM["Model providers<br/>Claude · OpenAI · Tinker"]
    SYS -->|"updates, escalations"| NOT["Notification systems"]
    SYS -->|"approved deploy_artifact only<br/>(Trusted Dispatcher)"| TGT["Target environment<br/>order-service"]
    classDef sys fill:#e8f0fe,stroke:#1a56db,color:#16202a
    class SYS sys
```

[A6 §6.1 Diagram A, amended by A6 D-14]

### 6.3 Containers and runtime roles (C2)

```mermaid
flowchart TB
    EXT["Monitoring · engineers · approvers"] -->|HTTPS| API
    subgraph APP["One codebase · modular monolith · separate entrypoints"]
        API["DU-01 API<br/>FastAPI · authN/Z · scope pin · validate · persist · 202"]
        RELAY["DU-02 Outbox relay"]
        WRK["DU-03 Investigation worker<br/>evidence · retrieval · analysis · Model Gateway<br/>evaluation · repair planning"]
        VER["DU-04 Trusted verifier<br/>sandbox control · harness · attestation"]
        APPR["DU-06 Approval<br/>authorization records"]
        REC["DU-08 Recovery verifier<br/>read-only health checks"]
        DSP["DU-07 Trusted Dispatcher<br/>v1: deploy_artifact only"]
    end
    SBX["DU-05 Sandbox<br/>single-use microVM · no creds · no network"]
    PG[("PostgreSQL<br/>system of record + outbox + audit")]
    TMP[("Temporal + own persistence<br/>workflow progress only")]
    OBJ[("Object store<br/>large artifacts by hash")]
    LLM["Model providers"]
    TGT["Deployment target"]
    API -->|"one txn: incident + outbox"| PG
    RELAY -->|"read outbox"| PG
    RELAY -->|"start workflow"| TMP
    TMP -->|"task queues"| WRK
    TMP --> VER
    TMP --> REC
    TMP -->|"remediation queue"| DSP
    WRK --> PG
    WRK --> OBJ
    WRK -->|"egress allowlist"| LLM
    VER -->|"launch by patch hash"| SBX
    SBX -->|"bounded result"| VER
    API -->|"approval decision"| APPR
    APPR -->|"signal via outbox"| TMP
    DSP -->|"deploy_artifact + idempotency key"| TGT
    classDef untrusted fill:#fdeee4,stroke:#c2410c,color:#16202a
    class SBX untrusted
```

[A6 §6.2 Diagram B, D-14]

| Role | Modules | Credential class | Source |
|---|---|---|---|
| DU-01 API | intake, identity, policy, incidents | Intake and authorized app access | A6 Q6.38 |
| DU-02 Outbox relay | publication, retry, hand-off reconciliation | Outbox access, workflow submission | A6, A7 §7.7 |
| DU-03 Investigation worker | evidence, integrations, knowledge retrieval, analysis, inference (Model Gateway), validation, evaluation, repair planning | On-behalf-of telemetry reads; model-provider access | A6, A10 §10.2 |
| DU-04 Trusted verifier | sandbox control, repair verification | Verifier signing authority | A6, A11 §11.5 |
| DU-05 Sandbox | generated code and tests | None (disposable, restricted) | A6 D-3 |
| DU-06 Approval | approval records | Approval signing authority | A6, A11 §11.6 |
| DU-07 Trusted Dispatcher | execution validation, action catalog, reconciliation | Scoped production write, minted per action | A6 D-14, A11 §11.7 |
| DU-08 Recovery verifier | post-change verification | Read-only health | A6, A11 §11.12 |
| Migration job | schema changes as a deployment step | DB owner (deploy time only) | A6 Q6.25 |

**Which roles share a process in v1 is open** (U6-1, §13).

### 6.4 Modules (C3)

Modules are organized by responsibility and authority, not technical layer. [A6 Q6.6]

```mermaid
flowchart TB
    subgraph DU1["DU-01 API"]
        intake --> identity
        intake --> policy
        intake --> incidents
    end
    subgraph DU3["DU-03 Investigation worker"]
        workflow --> evidence --> integrations
        evidence --> knowledge["knowledge retrieval (BM25)"]
        workflow --> analysis --> inference["inference (Model Gateway)"]
        analysis --> validation --> evaluation --> repair_planning
    end
    subgraph DU4["DU-04 Trusted verifier"]
        sandbox_control --> repair_verification
    end
    subgraph DU6["DU-06 Approval"]
        approval
    end
    subgraph DU7["DU-07 Dispatcher (v1: deploy_artifact)"]
        execution
    end
    subgraph DU8["DU-08 Recovery verifier"]
        recovery
    end
    SH["Shared: contracts · audit · notification · infrastructure"]
    repair_planning -->|"patch by hash"| sandbox_control
    repair_verification -->|"signed attestation"| approval
    approval -->|"action ID only"| execution
    execution -->|"execution outcome"| recovery
```

[A6 §6.3 Diagram C, D-14]

| Module | Authority | Module | Authority |
|---|---|---|---|
| intake | Trusted enforcement | repair_planning | Proposal only |
| identity | Trusted security | sandbox_control | Trusted controller of an untrusted environment |
| policy | Trusted enforcement | repair_verification | Trusted verification |
| incidents | Trusted domain | approval | Trusted authorization |
| workflow | Coordination only | execution | Restricted production write (v1 `deploy_artifact`) |
| evidence | Scoped read access | recovery | Trusted read-only |
| integrations | Capability-specific access | notification | No lifecycle authority |
| analysis | Advisory only | audit | Trusted accountability |
| inference | Restricted external access | contracts | None |
| evaluation | Advisory assessment | infrastructure | Runtime-specific |
| validation | Trusted deterministic enforcement | | |

[A6 Q6.6]

### 6.5 Trust boundaries and the authority chain

```mermaid
flowchart LR
    subgraph UNT["Untrusted"]
        SRCX["Logs · traces · tickets · error text"]
        MOD["AI model<br/>proposals only"]
        SBX2["Sandbox<br/>assume compromised"]
    end
    subgraph TCB["Trusted to enforce (deterministic)"]
        ING["Ingestion: sanitize · label · redact"]
        OUT["Output gate: strict parse · schema · secret scan"]
        GW["Tool gateway: typed read-only tools<br/>on-behalf-of creds · per-call authZ"]
        VERX["Verifier: owns tests · attestation"]
        APPX{{"Approval service<br/>quorum + veto · bound to action_digest"}}
        DSPX["Trusted Dispatcher<br/>reload by ID · recompute digest · revalidate"]
        AUD[("Append-only audit chain")]
    end
    PROD["Production<br/>read-only to the agent"]
    SRCX --> ING --> MOD --> OUT
    OUT -->|"validated tool requests"| GW --> PROD
    OUT -->|"patch proposal"| SBX2 -->|"untrusted evidence"| VERX --> APPX
    HUM["Human approver<br/>step-up MFA"] --> APPX
    APPX -->|"action ID, never a command"| DSPX -->|"deploy_artifact"| PROD
    SBX2 -. "NO PATH" .-x DSPX
    GW -.-> AUD
    APPX -.-> AUD
    DSPX -.-> AUD
    classDef untrusted fill:#fdeee4,stroke:#c2410c,color:#16202a
    class SRCX,MOD,SBX2 untrusted
```

[A5 Diagrams A, B; A6 Diagram D; A11 Diagram A]

| Zone | Contents | Key controls [A6 §6.7] |
|---|---|---|
| Z4 Untrusted compute | Generated code, sandbox | microVM, limits, no network, no secrets |
| Z5 Approval | Approval service | Human authorization, scope checks, action binding, expiry, revocation |
| Z6 Protected data | Databases, audit, secrets | Restricted roles, encryption, integrity, access logging, recovery |
| Z7 Privileged execution | Dispatcher (v1 `deploy_artifact`) | Typed actions, independent validation, idempotency, scoped credentials |
| Z8 Production | Target applications | Target-side permissions, conditional operations, change auditing |

### 6.6 Technology stack

| Responsibility | Technology | Status | Source |
|---|---|---|---|
| Language | Python | Accepted | ADR-025 |
| HTTP API | FastAPI + Uvicorn (API and approval backend only) | Accepted | ADR-008 |
| Contracts | Pydantic v2, strict, `extra="forbid"` | Accepted | ADR-009 |
| System of record | PostgreSQL (managed); HA settings **open** (U6-4) | Accepted | ADR-010 |
| DB access / migrations | SQLAlchemy 2.x / Alembic (one migration job) | Accepted | ADR-011, ADR-012 |
| Durable workflow | Temporal (Python SDK), subject to proof of concept; self-hosted vs Cloud **open** (U6-3) | Accepted, PoC | ADR-013, A6-2 |
| Model providers | Claude and OpenAI for main tasks (primary/secondary **open**, U6-6); Tinker lower priority; fixture adapter | Accepted | ADR-014, A10 D-4 |
| Provider integration | Ports and adapters over official SDKs; no LiteLLM/LangChain | Accepted | A6 Q6.28 |
| Retrieval | BM25 in-process; SQLite FTS5 persistent; hybrid only on measured need | Accepted | ADR-015 |
| Generated-code execution | Single-use microVM per job; gVisor for tier-1 only; gated managed sandbox fallback; no plain containers | Accepted | ADR-016, A6 D-3 |
| Large artifacts | S3-compatible object storage; small immutable artifacts in PostgreSQL BYTEA | Accepted | ADR-022, A7 D-16 |
| Telemetry | OpenTelemetry + Collector; Prometheus + Alertmanager; Grafana; Tempo when needed; backend hosting **open** (U6-5) | Accepted | ADR-017–019 |
| Local development | Docker Compose; real PostgreSQL; Temporal dev server; fakes behind ports | Accepted | ADR-020 |
| Dependencies | uv with committed lockfile | Accepted | ADR-021 |
| Architecture style | Modular monolith, entrypoints per runtime role | Accepted | ADR-023 |

**Deferred until evidence justifies them** [A6 Q6.33]: Kubernetes, service-per-module, Kafka, Redis/RabbitMQ, vector database, Elasticsearch/OpenSearch, LangGraph, broad AI frameworks, custom models, GPUs, service mesh, multiple databases, sharding, multi-region active-active, large custom frontend.

---

## 7. End-to-end behaviour

### 7.1 From alert to closure

```mermaid
sequenceDiagram
    autonumber
    participant M as Monitoring
    participant A as API (DU-01)
    participant P as PostgreSQL
    participant R as Outbox relay
    participant W as Workflow (Temporal)
    participant I as Investigation worker
    participant H as Engineer / approver
    participant V as Trusted verifier + sandbox
    participant D as Trusted Dispatcher
    participant T as Target
    participant RV as Recovery verifier
    M->>A: POST /api/v1/incidents (signed, Idempotency-Key)
    A->>P: one txn: incident + investigation + event + outbox
    A-->>M: 202 Accepted (incident_id, status_url)
    R->>P: claim due outbox row
    R->>W: start investigation-{investigation_id}
    W->>I: collect evidence (parallel) → hypotheses → diagnose → Critic
    I-->>W: diagnosis (ACCEPT) or INCONCLUSIVE / ESCALATE
    W->>H: human confirms diagnosis
    W->>I: plan remediation, generate patch revision
    W->>V: verify patch in fresh microVM (reproduce, regress, scan)
    V-->>W: signed attestation
    W->>H: approval request (immutable package, action_digest)
    H->>A: decisions (quorum, any rejection vetoes)
    A->>P: decision + outbox → signal to workflow
    W->>D: execute_action(action_revision_id)
    D->>P: reload, recompute digest, revalidate, claim, write-ahead
    D->>T: deploy_artifact(digest, expected_revision, Idempotency-Key)
    T-->>D: applied (or unknown → reconcile)
    W->>RV: verify recovery (stabilization + ≥ 15 min window)
    RV-->>W: VERIFIED / FAILED / INCONCLUSIVE
    W->>H: RESOLVED → human confirms closure → CLOSED
```

[A6 Q6.2, A7 §7.7, A8 §8.1, A9 §9.1, A11 §11.5–§11.12, A1 D-3]

### 7.2 Incident lifecycle (phase)

```mermaid
stateDiagram-v2
    direction TB
    [*] --> RECEIVED
    RECEIVED --> INVESTIGATING : investigation claimed
    RECEIVED --> DEGRADED : artifact store unavailable
    DEGRADED --> INVESTIGATING : store recovered
    DEGRADED --> ESCALATED : timeout
    INVESTIGATING --> ANALYZING : evidence collected or gaps recorded
    ANALYZING --> DIAGNOSED : independent evaluation supports diagnosis
    ANALYZING --> INCONCLUSIVE : diagnosis requirements not met
    INCONCLUSIVE --> INVESTIGATING : new evidence / reinvestigation
    DIAGNOSED --> REMEDIATION_PLANNING : remediation appropriate and in scope
    REMEDIATION_PLANNING --> VERIFYING : immutable repair artifact produced
    VERIFYING --> REMEDIATION_PLANNING : rework required
    VERIFYING --> AWAITING_APPROVAL : verification + safety gates pass
    AWAITING_APPROVAL --> APPROVED : quorum met, no veto
    AWAITING_APPROVAL --> REMEDIATION_PLANNING : rejected with rework reason
    AWAITING_APPROVAL --> ESCALATED : rejected / expired after escalation
    APPROVED --> REMEDIATING : execution guards revalidated
    REMEDIATING --> VERIFYING_RECOVERY : action outcome established
    VERIFYING_RECOVERY --> RESOLVED : VERIFIED + resolution gate
    VERIFYING_RECOVERY --> INVESTIGATING : FAILED, diagnosis doubted
    VERIFYING_RECOVERY --> REMEDIATION_PLANNING : FAILED, new fix possible
    VERIFYING_RECOVERY --> ESCALATED : 2nd FAILED, or INCONCLUSIVE
    ESCALATED --> INVESTIGATING : authorized reinvestigation
    RESOLVED --> INVESTIGATING : reopened
    RESOLVED --> CLOSED : human confirms closure
    CLOSED --> [*]
```

[A8 §8.3 Diagram A, D-1, D-13, D-14; A1 D-3. ESCALATED is reachable from every non-terminal phase (stall, cancellation, policy block, unknown outcome).]

**Separate entity states** keep everything unambiguous [A8 §8.3]:

| Entity | States |
|---|---|
| Incident status | OPEN, RESOLVED, CLOSED |
| Investigation | PENDING, RUNNING, WAITING, CANCELLATION_REQUESTED, CANCELLING, COMPLETED, FAILED, CANCELLED |
| Diagnosis | PROPOSED, EVALUATING, VALIDATED, INCONCLUSIVE, INVALIDATED |
| Repair (patch revision) | GENERATED, TESTING, TEST_FAILED, READY_FOR_REVIEW, SUPERSEDED |
| Approval request | PENDING, ESCALATED, APPROVED, REJECTED, EXPIRED, CANCELLED |
| Remediation action | §7.3 |

### 7.3 Remediation action lifecycle

```mermaid
stateDiagram-v2
    direction LR
    [*] --> PROPOSED
    PROPOSED --> AWAITING_AUTHORIZATION : verified, approval requested
    AWAITING_AUTHORIZATION --> AUTHORIZED : quorum met
    AWAITING_AUTHORIZATION --> REJECTED
    AWAITING_AUTHORIZATION --> EXPIRED
    AUTHORIZED --> APPLYING : guards pass + atomic claim
    AUTHORIZED --> EXPIRED : validity lapsed
    APPLYING --> APPLIED
    APPLYING --> FAILED : verified no effect
    APPLYING --> PARTIALLY_APPLIED
    APPLYING --> OUTCOME_UNKNOWN : timeout / crash / no confirmation
    OUTCOME_UNKNOWN --> APPLIED : reconciled
    OUTCOME_UNKNOWN --> FAILED : reconciled NOT_APPLIED
    OUTCOME_UNKNOWN --> PARTIALLY_APPLIED : reconciled PARTIAL
```

[A8 D-2, §8.3 Diagram B. CANCELLED is possible before the claim. OUTCOME_UNKNOWN is never mapped to FAILED by exhaustion; rollback is a new action.]

### 7.4 Human checkpoints

| Gate | Decision | Who | Source |
|---|---|---|---|
| Diagnosis confirmation | Accept the diagnosis before any repair work | Engineer | A9 §9.8, A4 FR-013 |
| Approval | Approve the exact action (quorum by risk, any rejection vetoes) | Authorized approvers | A11 D-9 |
| Ambiguous verdict / rollback | Decide reinvestigation or a new rollback action | Engineer | A1 Gate 3–4, A11 D-3 |
| Closure | Confirm every closure | Human | A1 D-3 |

---
## 8. Component designs

Each component lists its purpose, what it owns, how it works, what it must never do, and its sources. The build-level detail for each (interfaces, contracts, limits, tests) is in the Build Blueprint.

### 8.1 Incident Intake Gateway (DU-01)

- **Purpose:** receive, authenticate, validate, deduplicate, admit and acknowledge incidents. It never runs investigations. [A6 Q6.9]
- **How it works:**
  - **Authentication first:** signed webhooks are verified on the **raw bytes before parsing**; identity only from the token. [A6 Q6.23, A5 SC-1]
  - **Authorization** against the live permission source; resolve the canonical service target; **pin and sign the scope**; fail closed on timeout. [A6 Q6.2, A5 SC-3, SC-4]
  - **Idempotency:** `Idempotency-Key` mandatory; for monitoring senders it is `source.system:source_event_id`. [A7 §7.8]
  - **Dedup and correlation:** deterministic fingerprint + dedup window (~30 min *(prov.)*); related alerts suggested below a confidence threshold. [A4 FR-005, FR-006]
  - **Target resolution:** zero or several matching targets → rejected (422), never guessed. [A7 D-11]
  - **One transaction:** incident + investigation + domain event + outbox rows + idempotency result. Then **202 Accepted** with incident ID and status URL. [A7 §7.7]
  - **Admission control:** 429 for rate or quota; 503 + `Retry-After` when the queue is at its cap (500) or the database can't record; already accepted work is never dropped. [A12 D-5, §12.5]
- **Latency:** p95 ≤ 500 ms, p99 ≤ 1.5 s; no model call before acknowledgement. [A4 NFR-P1, A6 Q6.2]
- **Must not:** call Temporal directly; acknowledge anything not durably committed. [A6 Q6.35, A12 §12.5]

### 8.2 Incident Management and timeline

- **Purpose:** incident identity, lifecycle rules, legal transitions and closure policy; the append-only timeline. [A6 Q6.10, A4 FR-019]
- **How it works:**
  - Explicit, guarded transitions with `state_version` optimistic locking; every transition commits transition + domain event + outbox in one transaction, through an idempotent repository activity. [A7 D-2, A8 §8.4, §8.8]
  - Ordering by `incident_sequence`. [A7 §7.6]
  - **Public timeline** is a sanitized projection of domain events, served by `GET …/events` and **SSE** with resume by `Last-Event-ID`; polling as fallback. Temporal history is never the public timeline. [A7 §7.5, §7.9, Q7.53]
  - **Resolution gate:** `RESOLVED = execution settled ∧ VERIFIED ∧ closure policy satisfied`; no shortcut from REMEDIATING to RESOLVED; a human confirms every closure. [A11 §11.12, A1 D-3]
- **Must not:** let the database or the model decide legal transitions; delete history (corrections are new entries). [A6 Q6.10, A4 FR-019]

### 8.3 Outbox relay (DU-02)

- **Purpose:** turn committed outbox rows into workflow starts and notifications, at least once, without dual-write gaps. [A7 §7.7]
- **How it works:** database polling (LISTEN/NOTIFY only as a wake-up); claim due rows with `FOR UPDATE SKIP LOCKED`, lease ~60 s, **commit before calling Temporal**; start `investigation-{investigation_id}` with `request_id = event_id`; transient failures back off (1 s doubling to 5 min); permanent failures block and page; cancelled investigations are `skipped`. A two-way sweeper reconciles stranded incidents and orphan workflows. [A7 §7.7]
- **Must not:** hold locks across the network call; treat LISTEN/NOTIFY as durable. [A7 §7.7]

### 8.4 Workflow coordinator (Temporal)

- **Purpose:** durable progress: sequencing, retries, timeouts, durable waits (approval), cancellation, replay. [A6 Q6.11, A8 §8.1]
- **How it works:**
  - **One workflow per investigation:** `InvestigationWorkflow`, ID `investigation-{investigation_id}`. [A8 D-8]
  - **Capability task queues:** `investigation`, `repository`, `evidence`, `analysis`, `verification`, `remediation`. Queues route; they are not authorization boundaries. [A8 §8.1, D-7]
  - **Activities** are cut at recovery boundaries with stable idempotency keys (`{investigation_id}:{step}:{iteration}`). [A8 §8.2]
  - **One retry owner:** Temporal activity policy; provider SDK retries off. [A8 D-6]
  - **Approval wait:** durable signal vs timer per A4 NFR-015; escalate once with a shorter timer, then EXPIRED → ESCALATED; never auto-approve. [A8 D-4]
  - **Cancellation** is a request, not a kill; cleanup runs in a shielded scope; after a production write started it means "stop further work", then reconcile. [A8 §8.7]
  - **Versioning:** replay-compatible changes for in-flight workflows. [A8 §8.8]
- **Must not:** call models, run tools, hold credentials, approve, verify or execute; be the only record of business state. [A6 Q6.11]

### 8.5 Agent Coordinator and skills

- **Purpose:** decide, within deterministic limits, what the investigation does next. [A9 §9.1]
- **Shape:** a **durable workflow containing a bounded, stateful agent loop** (Observe → Analyze → Decide → Act → Evaluate). In v1 the coordinator is logic inside the workflow code; model calls run as activities. [A9 Q9.3, Q9.7]
- **Decision contract:** each cycle the model returns one typed proposal from a closed set: COLLECT_EVIDENCE, INVESTIGATE_HYPOTHESIS, REQUEST_REVIEW, REQUEST_HUMAN_INPUT, PROPOSE_DIAGNOSIS, ESCALATE, STOP. Anything else is rejected; **confidence never overrides acceptance criteria**. [A9 §9.1, D-1]

```mermaid
flowchart LR
    O["Observe<br/>typed tool calls → evidence"] --> AN["Analyze<br/>hypotheses with supporting +<br/>contradicting evidence"]
    AN --> DE["Decide<br/>typed DecisionProposal"]
    DE --> ACT["Act<br/>validate · authorize · run tool"]
    ACT --> EV{"Evaluate<br/>progress · budget · stop rules"}
    EV -->|continue| O
    EV -->|"PROPOSE_DIAGNOSIS"| DG["Diagnoser"]
    DG --> CR["Critic (separate model + rules)"]
    CR -->|"REVISE / REQUEST_EVIDENCE<br/>(≤ 2 rounds)"| DG
    CR -->|ACCEPT| HUM["Human confirmation"]
    CR -->|"ESCALATE / REJECT / INCONCLUSIVE"| ESC["Explicit outcome + hand-off packet"]
    EV -->|"bound hit / no progress"| ESC
```

[A9 §9.1 Diagram B, §9.8 Diagram C, §9.9, §9.10]

- **Capabilities (five categories):** coordination; information acquisition (Evidence Collector, Knowledge Retriever, Repository Inspector, Deployment Inspector); reasoning (Hypothesis Generator, Investigation Planner, Diagnoser, Patch Generator); independent evaluation (Critic, Patch Reviewer, Sandbox Verifier, Recovery Verifier); trusted control outside the agent (Policy Engine, Approval Service, Trusted Dispatcher, Audit). [A9 §9.2, D-15]
- **Bounds:** 2 revision rounds; 3 valid Critic reviews; 2 consecutive no-progress revisions; 3 investigation steps with no new evidence; 20 model calls / 30 evidence tool calls per investigation *(prov., A9-1)*; full diagnosis run 10 / 15 / 30 min (P0 / P1 / P2–P3). Hitting a bound gives ESCALATE or INCONCLUSIVE, **never acceptance by exhaustion**. [A9 §9.9, §9.10, A4 T-1]
- **Escalation reason codes:** `action_requires_approval`, `evidence_unavailable`, `critic_disagreement`, `contradiction_unresolved`, `budget_exhausted`, `no_progress`, `policy_blocked`, `low_confidence`, `safety_signal`, `agent_uncertain_default`. [A9 §9.10]
- **Must not:** hold credentials, fetch data directly, set state, declare resolved or safe, write memory, choose its own model. [A6 Q6.15]

### 8.6 Evidence Collector and Tool Gateway

- **Purpose:** *how* evidence is gathered (the workflow decides *that* and *when*): planning, scope enforcement, adapters, parallel collection, normalization, time alignment, sanitization, provenance, quality flags. [A6 Q6.14, A4 FR-008]
- **Tool gateway pipeline:** allowlist → schema validation → pinned scope → policy → on-behalf-of credential minted at point of use → call → redaction, size caps, origin labels → evidence record. [A9 §9.4 Diagram D, A5 SC-12, SC-13]
- **Tool classes** [A9 D-6]:

| Class | Capability | Agent access (v1) |
|---|---|---|
| T0 | Pure computation | Yes |
| T1 | Internal read (stored evidence, runbooks) | Yes |
| T2 | External read (production telemetry, deploys, source) | Yes, on-behalf-of |
| T3 | Internal write (persist hypothesis, patch or action proposal) | Yes, validated interface |
| T4 | Isolated execution (sandbox tests) | Through the workflow only |
| T5 | Controlled external write | Propose only; Trusted Dispatcher executes (`deploy_artifact` in v1) |
| T6 | Prohibited (e.g. delete production data) | Never |

- **v1 tools:** `query_logs`, `query_metrics`, `query_traces`, `get_deploy_history`, `get_configuration_diff`, `get_source` (pinned commit), `retrieve_runbooks`, `get_evidence`, `compute_*`, `propose_action`, `propose_patch`, `request_scope_expansion`, `request_window_extension`. [A9 D-7]
- **Scope:** pinned at run start = primary + affected targets ∩ dependency neighbourhood (depth **open**, U9-2) ∩ grant ∩ the delegating human's entitlements. Text in logs never extends scope. [A9 §9.4, A5 SC-4]
- **Retrieval caps** *(prov., A9-2)*: ±15 min default window, 24 h max, 500 records, 256 KiB, 8,000 tokens, 3 concurrent queries. [A9 D-12]
- **Evidence record:** immutable common envelope + typed payload (LOG, METRIC, TRACE, DEPLOYMENT_CHANGE, CONFIG_DIFF, CODE_DIFF, RUNBOOK, …); never carries interpretation; "unavailable" ≠ "not applicable". [A7 Q7.3]
- **Must not:** call models, hold signing keys or any write capability; run shell, arbitrary SQL or fetch arbitrary URLs. [A6 Q6.14, A5 SC-14–SC-16]

### 8.7 Knowledge Retrieval

- **Purpose:** ingest runbooks, postmortems and docs; retrieve relevant chunks with permissions and provenance. [A10 §10.9]
- **How it works:**
  - **Ingestion** as its own durable workflow: discover → fetch (immutable raw copy) → parse into a heading tree → clean + redact → **heading-aware chunking** → enrich (service, env, owner, version, ACL) → index (BM25, SQLite FTS5) → validate → new immutable index revision; failed validation leaves the live alias unchanged. [A10 §10.9 Diagram C]
  - **Search:** BM25 with field boosts; structured filters (service, environment, ACL); results carry chunk revision IDs for citation. [A10 §10.9]
  - **Permissions:** filtered per viewer [A10 D-13]; alert-triggered runs with no human use a scoped service identity [A10 D-12].
  - **Deletions:** tombstone + query-time filter, then purge. [A10 §10.9]
  - **Trust:** runbook text is untrusted reference material; never authorizes an action. [A10 §10.9]
- **Open:** chunk sizes (U10-3), physical index revision storage (U10-4), staleness weights (U10-6). Vector / hybrid retrieval is **[later phase]**. [A10 §10.9]

### 8.8 Model Gateway and Budget Manager

```mermaid
flowchart TB
    SK["Skill / activity"] -->|"ModelRequest (logical model, capabilities)"| V
    subgraph GW["Model Gateway (in DU-03 in v1)"]
        V["1 Validate request + trusted context"] --> BR["2 Budget reservation + admission<br/>(rate · concurrency)"]
        BR --> RD["3 Redact · input manifest"] --> RT["4 Route via capability registry"]
        NV["6 Normalize · validate in layers"] --> ST["7 Settle usage · record attempt"]
    end
    RT --> AC["Claude adapter"] & AO["OpenAI adapter"] & AT["Tinker adapter"] & AF["Fixture adapter"]
    AC & AO & AT & AF -->|"5 provider outcome"| NV
    ST -->|"ModelResult (typed blocks)"| SK
```

[A10 §10.2 Diagram A, D-4]

- **One interface:** `generate(ModelRequest) -> ModelResult`; no provider type or SDK outside `adapters/`; a provider switch is configuration. [A10 §10.2]
- **Validation in layers:** syntax → schema → cross-field → references → grounding → policy; outcomes `valid`, `schema_invalid`, `semantic_invalid`, `security_blocked`, `truncated`. [A10 D-3, A7 D-18]
- **Retries:** 90 s client / 120 s attempt / 5 min total; max 2 attempts, the second on an alternate model or provider with the same data terms; malformed output ≤ 3 per step; registry check before retrying a timeout (possible charge). [A4 NFR-013, NFR-014, A8 §8.5, §8.9]
- **Budget:** estimate → **atomic reservation** across incident → organization → provider accounts → restrict → settle; uncertain usage stays reserved until reconciled (`usage_status`). Values **open** (U2-1, U4-1). [A10 §10.5, A7 Q7.15]
- **Concurrency:** durable `analysis` queue → budget reservation → shared token-bucket rate limiter → concurrency slot; per-provider circuit breaker. Per-incident ceiling **open** (U10-2). [A10 §10.6]
- **Context assembly:** a deterministic builder selects evidence by tier (E0 mandatory … E4 excluded), fits the allocation, compresses in tiers (never the protected set), and records an input manifest; never silent truncation. [A10 §10.11, D-16]
- **Reproducibility:** prompts are versioned artifacts; every consequential call stores a replay manifest (prompt, model identity, context, retrieval, agent versions). [A10 §10.12]
- **Must not:** decide root cause, authorize actions, treat valid JSON as truth. [A6 Q6.12]

### 8.9 Diagnosis Evaluator (Critic)

- **Purpose:** independent review of the Diagnoser's output: structure, evidence, provenance, causal and temporal fit, contradictions, alternatives, coverage, uncertainty, policy. Deterministic checks first; a separate model review supplements. [A6 Q6.16, A9 §9.8]
- **Dispositions:** ACCEPT, REVISE, REQUEST_EVIDENCE, ESCALATE, REJECT, INCONCLUSIVE; findings cite evidence and are BLOCKING or NON_BLOCKING (approvers see non-blocking ones). [A9 D-2, D-3]
- **Authority:** the Critic recommends; only the Diagnoser creates versions; only a human confirms. Model agreement is not ground truth. [A9 §9.8]
- **Acceptance thresholds** per severity are **open** (U8-2). [A8 Q8.27]

### 8.10 Repair: Patch Generator and Patch Validator

- **Trigger:** only a human-accepted diagnosis; faster mitigations are checked first; reproduce first. [A4 FR-013]
- **Patch representation:** an **immutable, hash-pinned patch revision**: unified diff against a pinned `base_commit_sha`, per-file manifest with pre/post-image hashes, flags (sensitive path, CI/build file, dependency manifest, hidden unicode, symlink). Never prose or a PR pointer alone. [A11 §11.1]
- **Hashing:** `diff_hash` and `revision_digest`; any regeneration is a new revision and resets approval. [A11 §11.2, A5 SC-22]
- **Editable boundaries:** a deny-by-default, platform-owned path policy (zones); the **Patch Validator** checks the *computed* diff (traversal, symlinks, renames, mode changes, binaries). [A11 §11.1]
- **Repair caps** *(prov., A11-1)*: 3 candidates, 2 revisions each (6 total), 2 concurrent sandboxes, 5 files and 200 changed lines per revision, 120 s per verification, 10 min repair stage, $2 per incident repair stage. [A11 D-12]
- **Must not:** edit the production repository, hold merge or deploy credentials. [A9 §9.2, A11 §11.1]

### 8.11 Trusted Verifier and Sandbox (DU-04, DU-05)

- **Isolation:** single-use microVM per job (Firecracker / Kata) on a dedicated credential-free host pool; gVisor only for tier-1 low-risk jobs; gated managed sandbox if microVMs can't be operated (A6-1); **no plain containers**. Container hardening still applies inside. [A6 D-3, A11 D-5]
- **Inside the sandbox:** no production credentials, no model keys, deny-all network, non-root, all capabilities dropped, seccomp, read-only root, never a runtime socket; resource profile values **open** (U11-2). [A11 §11.3–§11.4]
- **Lifecycle:** one fresh sandbox per attempt: resolve image digest → fetch commit (credentials stay outside) → validate patch hash → provision → apply → run plan → export bounded results → destroy and confirm termination. [A11 §11.4]
- **Trusted test harness:** tests chosen by a deterministic verification policy; **reproduction must fail on baseline and pass on candidate**; zero newly introduced failures in mandatory tests; a pass percentage never decides; generated code can't change tests, scanners or thresholds. [A11 §11.5]
- **Output:** a signed attestation that the approval references. [A5 SC-19, A11 §11.5]

### 8.12 Approval Service (DU-06)

- **Endpoints:** `GET /api/v1/approval-requests/{id}` (immutable package), `POST …/decisions` (`approve | reject | request_changes` + reason; **no content accepted**), `POST /api/v1/approvals/{approval_id}/revocations`. [A11 §11.6]
- **Approval package:** action digest, patch revision and digest, incident summary and impact, full diff (verified), rationale with evidence links, sandbox results and attestation, risk and blast radius, target and expected current revision, rollback plan, required quorum, policy flags. [A11 Q11.53]
- **Quorum by risk, any authorized rejection vetoes** [A11 D-9]:

| Risk | Requirement |
|---|---|
| Low | One designated approver |
| Medium | One service owner |
| High | Two distinct qualified approvers |
| Critical | Multiple designated roles |

- **Identity:** IdP session with step-up MFA for high risk; approver never from an `approved_by` field; requester and agent can't approve. [A11 Q11.50, A5 SC-20]
- **Lifetimes:** A4 NFR-015 (request expiry 30 min / 2 h / 24 h; validity 4 h / 4 h / 24 h). The dispatcher also checks expiry against server time. [A11 D-8]
- **Integrity:** decisions are immutable events; each decision recomputes quorum under a row lock; rejection, revocation and invalidation are append-only and go out through the outbox. [A11 Q11.60–Q11.63]
- **Must not:** generate or apply patches; execute. [A6 Q6.18]

### 8.13 Trusted Dispatcher and Execution Reconciler (DU-07)

```mermaid
sequenceDiagram
    autonumber
    participant W as Workflow (remediation queue)
    participant D as Trusted Dispatcher
    participant S as PostgreSQL
    participant T as Deployment target
    participant R as Execution Reconciler
    W->>D: execute(action_revision_id) — reference only
    D->>S: reload action revision + approval + attestation
    D->>D: recompute action_digest == approved digest
    D->>S: revalidate quorum (current authority), expiry, revocation, policy, target, freeze, conflicts
    D->>S: atomic claim + write-ahead intent (APPLYING, idempotency key)
    D->>T: deploy_artifact(artifact_digest, expected_current_revision, Idempotency-Key)
    alt response received
        T-->>D: applied / rejected
        D->>S: APPLIED / FAILED
    else timeout or lost response
        D->>S: OUTCOME_UNKNOWN (never FAILED)
        R->>T: key ledger · operation ID · deployed digest · audit
        R->>S: reconciled verdict + attribution
    end
```

[A11 §11.9 Diagram C]

- **v1 operation:** `deploy_artifact` only (artifact digest, target ID, expected current revision). Restart, scale, config update, rollback and revert operations are **[later phase]**, each needing its own safety contract. **Rollback in v1 = a new approved `deploy_artifact` of the previous verified artifact.** [A11 D-2, D-3]
- **Request carries only `action_revision_id`;** everything else is reloaded from trusted storage. [A11 Q11.68]
- **Execution-time checks (TOCTOU):** approval valid, unexpired, unrevoked, quorum of *currently* authorized approvers; digest match; artifact = verified build; incident still eligible; no cancellation; target identity; deployment revision equals expected; current policy; no conflicting or unresolved execution; attestation applicable; change-freeze windows. [A11 Q11.69]
- **Compare-and-set at the target:** the expected-revision check is enforced atomically by the target; on mismatch the patch is reassessed, never silently rebased. [A11 Q11.73]
- **Idempotency:** one stable `Idempotency-Key` per authorized operation, recognized by the target's key ledger; single attempt for the non-idempotent write; reconcile on timeout. [A11 §11.10]
- **Write-safety switches** at global / tenant / environment / service / target / operation-type scope, enforced here. [A12 §12.5]
- **Must not:** self-approve, run model instructions, declare recovery, accept supplied arguments. [A6 Q6.19, A11 Q11.68]

### 8.14 Recovery Verifier (DU-08)

- **Purpose:** decide whether service health recovered, from **its own evidence**, against predicates fixed before the change and covered by the approval. [A11 §11.12, A6 Q6.20]
- **Recovery contract per service:** availability, error rate, latency, saturation, traffic sufficiency, dependency health, business function, original failure signature, regression safety, observation duration. Threshold values per service are **open** (U11-1). [A11 Q11.81]
- **Window:** stabilization period, then ≥ 15 min, extended by failure type (intermittent 15–30 min+, memory leak hours, scheduled job ≥ 1 cycle). [A11 D-11, A11-2]
- **Verdicts:** **VERIFIED** (all mandatory predicates satisfied with trustworthy evidence), **FAILED** (a mandatory predicate violated, incl. partial recovery and regression), **INCONCLUSIVE** (evidence missing, stale, contradictory, insufficient). [A11 D-6]
- **On FAILED:** re-run verification once; a second consecutive FAILED → ESCALATED; critical paths, security or compliance → ESCALATED immediately; **no automatic revert**. [A11 D-7]
- **Must not:** modify production, move thresholds, close incidents. [A6 Q6.20]

### 8.15 Artifact Store

- **Purpose:** write-once, content-addressed, encrypted, ACL'd storage for evidence, patches, prompts, raw model responses and reports. [A6 Q6.21]
- **Design:** large artifacts in S3-compatible object storage, small immutable ones in PostgreSQL BYTEA behind one adapter [A7 D-16]; lifecycle RESERVED → UPLOADING → VALIDATING → FINALIZING → SEALED; independent integrity, security and retention statuses plus holds; dependency-aware deletion and tombstones [A7 §7.2]; pinning via `artifact_references` [A12 D-13].
- **Must not:** store approvals or attestations (control-plane store), put large bytes in rows. [A6 Q6.21]

### 8.16 Audit

- **Purpose:** append-only, hash-chained record of consequential actions with eight links: request, context, proposal, verification, approval, execution, outcome, dispute. [A5 Q5.20, SC-31]
- **Rules:** written at the enforcement point; denied and failed attempts recorded like successes; **fail closed** if audit can't be written; administrators use the same paths. [A5 SC-31, SC-32]
- **[phase: L13]:** independent audit replica in a separate security domain (U5-1). [A5 SC-32a]

### 8.17 Notification

- **Purpose:** updates and escalations to engineers and clients; no lifecycle authority. [A6 Q6.6]
- **Rules:** delivered through the outbox; idempotent with a unique `(event_id, channel)` claim; high severity notifies humans without waiting for the investigation. [A7 §7.8, A4 FR-003]

---
## 9. Data architecture

### 9.1 Stores and who owns what

| Store | Holds | Authority | Source |
|---|---|---|---|
| PostgreSQL (application) | Business state, evidence metadata, diagnoses, actions, approvals, execution ledger, verification, model and budget ledgers, domain events, outbox, idempotency, audit | **System of record**; control-plane records protected separately from data-plane content | A6 Q6.35, A5 Q5.12, A7 §7.2 |
| Temporal persistence | Workflow progress, timers, signals, activity attempts | Progress only; separate logical DB, credentials and lifecycle | A6 Q6.35 |
| Object store (S3-compatible) | Large immutable artifacts by hash | Bytes only; metadata in PostgreSQL | A6 ADR-022, A7 D-16 |
| BM25 index (SQLite FTS5) | Runbook chunks, immutable index revisions | Derived, rebuildable | A6 ADR-015, A10 §10.9 |
| Telemetry backends | Platform metrics, traces, logs | Operational only, never authoritative | A12 §12.2 |

**Conventions:** UUIDv7 IDs (UUIDv4 fallback); UTC `TIMESTAMPTZ`; money as `NUMERIC`; SHA-256 hashes; `organization_id` on every scoped table (one fixed value in v1). [A7 conventions, D-9, D-14]

### 9.2 Core entities

```mermaid
erDiagram
    SERVICE_TARGET ||--o{ INCIDENT : "primary target"
    INCIDENT ||--o{ EXTERNAL_ALERT : "deduplicated by"
    INCIDENT ||--o{ INCIDENT_STATE_HISTORY : "state_version rows"
    INCIDENT ||--o{ INVESTIGATION : "has"
    INVESTIGATION ||--o{ INCIDENT_EVIDENCE : "attaches"
    EVIDENCE ||--o{ INCIDENT_EVIDENCE : "reused via"
    INVESTIGATION ||--o{ HYPOTHESIS : "generates"
    HYPOTHESIS ||--o{ HYPOTHESIS_EVALUATION : "assessed by"
    INVESTIGATION ||--o{ DIAGNOSIS : "revisions"
    INCIDENT ||--o{ ACTION : "proposes"
    ACTION ||--o{ ACTION_REVISION : "immutable revisions"
    INCIDENT ||--o{ PATCH : "proposes"
    PATCH ||--o{ PATCH_REVISION : "immutable revisions"
    ACTION_REVISION }o--o{ PATCH_REVISION : "uses"
    ACTION_REVISION ||--o{ APPROVAL_REQUEST : "submitted for"
    APPROVAL_REQUEST ||--o{ APPROVAL_DECISION : "decided by"
    APPROVAL_DECISION ||--o{ ACTION_EXECUTION : "authorizes"
    ACTION_EXECUTION ||--o{ EXECUTION_ATTEMPT : "attempts"
    ACTION_EXECUTION ||--o{ VERIFICATION_RUN : "verified by"
    VERIFICATION_RUN ||--o{ VERIFICATION_OBSERVATION : "measures"
```

[A7 §7.1 Diagram A, D-19]

| Entity | Identity and mutability | Key rule [A7 entity catalogue] |
|---|---|---|
| Incident | `incident_id`, `incident_reference` (INC-001), `state_version`; mutable, versioned | External IDs are attributes, never the key; identity ≠ dedup |
| Evidence | `evidence_id`; immutable | Common envelope + typed payload; reusable across incidents |
| Hypothesis / evaluation | Versioned statement; insert-only evaluations | SUPPORTS / CONTRADICTS / NEUTRAL / INCONCLUSIVE links |
| Diagnosis | Immutable, superseded | Causal chain (TRIGGER, ROOT_CAUSE, CONTRIBUTING_FACTOR, FAILURE_MECHANISM, SYMPTOM); `conclusion_state` CONCLUSIVE / LEADING_BUT_UNCERTAIN / INCONCLUSIVE / INSUFFICIENT_EVIDENCE |
| Action / ActionRevision | Stable `action_id`; immutable revisions with `action_digest` | Diagnosis = why, action = what; risk set by policy, not confidence |
| Patch / PatchRevision | Immutable revisions, `diff_digest` | A patch is not an action |
| Approval | Immutable decisions; revocation, invalidation, consumption appended | Bound to revision + digest; "still valid?" is a view |
| Execution | Insert-only attempts; one idempotency key per execution | Unknown never mapped to failed |
| Verification | Immutable once complete | Verdict derived from policy and observations, never chosen by the model |
| Model call / attempt | Immutable | Inputs by artifact version, usage, cost, validation, `usage_status` |
| Budget ledger | Insert-only ledger; versioned reservations | Reserve atomically before dispatch across all parent accounts |
| Artifact | Sealed versions | Content equality never implies equal access |

**Grounding chain:** stored bytes → artifact version → span (e.g. log lines) → evidence → hypothesis evaluation → diagnosis claim. [A7 Q7.17]

### 9.3 Events, outbox and idempotency

- **Domain events:** CloudEvents 1.0 envelope; ordered per incident by `incident_sequence`; catalog by aggregate (incident, investigation, evidence, hypothesis, diagnosis, action, patch, repair, approval, execution, verification, model / budget, artifact). [A7 §7.5]
- **Outbox:** `outbox_event` (insert-only) + `outbox_delivery` (one row per target, lease and fencing token); the `temporal-start` delivery row is the single tracker of workflow start. [A7 §7.7]
- **Idempotency:** required on every mutating request; scope `(organization_id, principal_id, key)`; request fingerprint; claim atomically with the effect; replay stored response, 409 while in progress, 422 on payload mismatch. [A7 §7.8, D-7, D-8]

---

## 10. Security and safety model

### 10.1 Threats and assets (summary)

- **Assets:** production services and data, credentials, control-plane records (approvals, hashes, ledger), audit trail, patches and artifacts, backups, monitoring rules, identity and policy objects, agent configuration, evidence, signing keys. [A5 §5.1]
- **Actors:** attackers who can write into what the agent reads (prompt injection), the model itself (error or hijack), unauthenticated users, engineers outside their rights, unauthorized approvers, artifact tampering, hostile generated code, insiders, non-malicious platform faults (duplicate or ambiguous execution), compromised supply chain. [A5 §5.2]

### 10.2 Control layers

| Layer | Controls | Source |
|---|---|---|
| Identity and authorization | IdP SSO, no local accounts; RBAC + ABAC against the live source; **pinned, signed scope** | A5 SC-1, SC-3, SC-4 |
| Untrusted input | Sanitize and label at ingestion; random-boundary prompt structure; quarantine-style isolation; taint tracking; no egress or rendering from model output; evidence-linked claims; fail-closed output parsing (≤ 2 retries, then `diagnosis_unavailable`) | A5 SC-5–SC-11 |
| Tool mediation | Tool gateway with typed read-only tools; on-behalf-of credentials; no arbitrary SQL; network-level URL gateway; no unrestricted shell; Class F objects read-only to the agent | A5 SC-12–SC-17 |
| Change safety | No secrets in sandbox or patches; trusted verifier and attestation; approval controls; informed approval screen; artifact binding by digest; integrity check before apply; sandbox isolation; idempotency; write-ahead + reconciliation | A5 SC-18–SC-27, A11 |
| Secrets in output | Keep secrets out of context; output security gateway on every response and tool argument; redact before every write; exposure response (agent only alerts) | A5 SC-28–SC-30a |
| Audit | Hash-chained, signed audit trail; investigation integrity for admins | A5 SC-31, SC-32 |

**Roles** [A11 D-10, A5-1]: Viewer, Engineer, On-call SRE, Service owner, Production approver, Platform admin, read-only Auditor. **Nobody executes production actions directly**; only the Dispatcher's workload identity does, per approved action. Admins are not automatically approvers. [A11 §11.7]

**Phase-gated controls** (v1 subset decided in Layer 13, U5-1): phishing-resistant MFA and device posture (SC-2), HSM/KMS-signed approvals and attestations (SC-24), independent audit replica (SC-32a). The sandbox part is decided: microVM (SC-25a). [A5 D-4, A6 D-3, A11 D-4]

### 10.3 Hard prohibitions (never allowed) [A1 Q1.19]

Irreversible data destruction; removing the safety net (backups, monitoring, audit, security controls); changing access (identities, roles, keys, own limits, approving own actions); going beyond scope; bypassing approval (no recorded approval, splitting actions, reusing approvals, acting with no approver reachable except a narrow pre-agreed emergency rule reviewed afterward); following untrusted instructions; deception (declaring recovery without verification, editing logs); irreversible or wide-reaching operations; affecting people outside the incident; undermining the investigation (destroying evidence, restarting before snapshot, several changes at once, unlimited retries).

### 10.4 Separation of authority in remediation

| Role | Component | Can | Cannot |
|---|---|---|---|
| Proposes | Patch Generator / agent | Propose patch and action | Approve, execute, hold production credentials |
| Validates | Patch Validator, Trusted Sandbox Launcher, Test Harness | Check diff, run tests, attest | Change production |
| Authorizes | Policy Engine + human approvers | Approve the exact `action_digest` | Execute |
| Executes | Trusted Dispatcher | `deploy_artifact` on one approved target | Other operations, self-approve |
| Checks | Execution Reconciler, Recovery Verifier | Read-only inspection, verdict | Write |

[A11 Diagram A, §11.7]

---

## 11. Reliability and operations

### 11.1 Self-observability

- **Platform treated as a production service** with its own SLIs, SLOs, alerts and on-call; an **independent synthetic monitor** submits test incidents to a test environment. [A12 §12.1]
- **Telemetry:** OpenTelemetry for metrics, traces and logs; `service.type = platform | customer` separates the two domains; `ai_sre_` metric prefix; bounded labels only. [A12 D-3]
- **Linked traces per stage:** trace context stored in the outbox row, propagated through Temporal, a new linked trace after long waits; correlate by `incident_id`, `workflow_id`, `action_id`, `execution_attempt_id`. [A12 D-2]
- **Redaction** in process (allowlist first) and again in the Collector; prompts and responses are never exported by default. [A12 §12.2]
- **Fail open for telemetry, fail closed for authorization, audit and verification;** missing telemetry is never read as health. [A12 §12.2]
- **Alerts** route to platform on-call with a runbook each (e.g. QueueSaturation, WorkflowStalled, ProviderCircuitOpen, ActionOutcomeUncertainty, ProductionWritesDisabled, BackupStale). [A12 §12.3, §12.4]

### 11.2 Health checks

`/health/live` (no dependency calls), `/health/ready` (config, DB pool, schema, draining), `/health/startup`, `/health/dependencies` (operators only), `/metrics`, all on the internal listener. Restart for internal failures; suspend capabilities for dependency failures. [A7 D-6, D-21; A12 D-1]

### 11.3 Failure matrix

| Dependency down | Keeps working | Stops | Production writes |
|---|---|---|---|
| Model provider | Evidence, existing incidents, already approved actions | Stages needing the model (retry → pause → escalate) | Allowed if every mandatory check works |
| PostgreSQL | Liveness; marked-stale reads | All DB writes; new incidents get 503 + `Retry-After`; no in-memory buffering | **Disabled globally** |
| Artifact store | Work not needing new artifacts | Artifact-writing steps pause; new incidents go to **DEGRADED** | Disabled where integrity can't be checked |
| Temporal | Intake (incident + outbox committed, 202) | Workflow progress; escalate after timeout; no copy of workflow state elsewhere | **Disabled globally** |
| Approval store | Investigation, diagnosis, patch generation | Decisions, dispatch; humans may act outside the platform under the A1 emergency rule | **Disabled** |

[A12 §12.5, D-7, D-8, D-9]

**Write safety gate:** production writes stop whenever authorization, integrity, consistency, target state, mandatory verification or durable recording can't be established; unknown outcomes are reconciled, never retried blindly. [A12 Q12.33]

**Backpressure:** rate limits at intake, queue cap 500 then 429 / 503, concurrency ceiling 30, bounded pools and sandboxes; backlog ladder: scale → hold P2–P3 → degraded processing (each step logged) → reject at the cap. [A12 D-5, D-16]

### 11.4 Backup and restore (v1)

- **Mechanisms:** PostgreSQL WAL archiving + base backups (PITR 14–35 days), coordinated application checkpoints with a backup manifest, versioned artifact storage, supported Temporal persistence backups. [A12 §12.6, A4 NFR-009]
- **Quiesced backup:** QUIESCING (intake records, investigations paused) → pause dispatcher writes → drain → QUIESCED (new incidents 503 + `Retry-After`) → capture → validate manifest → resume; abort if in-flight external operations can't be settled or fenced. [A12 D-14]
- **Fenced restore:** restore one validated backup set; RECOVERY mode from an **independent execution authority / fencing epoch**; no production-write network or credentials; dispatcher and activity workers off; old primary fenced; reconcile every dispatched action (append `EXECUTION_RECONCILED`); re-enable dispatch only when everything is reconciled. [A12 §12.6]
- **Proof:** automatic restore tests per backup; quarterly team drills; unverified backups don't count. [A12 §12.6, A4 NFR-009]

### 11.5 Recovery targets (provisional)

| Data | RPO | RTO |
|---|---|---|
| Incident records and intake | 5 min | 30 min |
| Audit log and timeline | 0 | 1 h |
| Active investigation state | 5 min | 60 min |
| Evidence, diagnoses, patch artifacts | 5 min | 60 min |
| Approvals and execution ledger | Near-zero, ideally 0 | 60 min |
| Configuration, catalog, on-call data | 1 h | 1 h |
| Knowledge documents / observability history | 24 h / 1 h | — |
| Retrieval indexes | Rebuildable | — |
| Historical analytics | 24 h | 4 h |

| Function | Target RTO |
|---|---|
| Intake; paging P0/P1 | 15 min |
| Read access to incidents and runbooks | 30 min |
| Investigation; approval processing | 60 min |
| Production repair execution | 120 min, subject to reconciliation (safety first, even past RTO) |

[A4 T-3 / T-4 as amended by A12 D-10]

### 11.6 Time limits (A4 T-1)

| Scope | P0 | P1 | P2–P3 |
|---|---|---|---|
| Connector call | 30 s | 30 s | 60 s |
| LLM call | 120 s | 120 s | 120 s |
| Evidence collection | 3 min | 5 min | 10 min |
| First diagnosis shown | 1 min | 2 min | 5 min |
| Full diagnosis run | 10 min | 15 min | 30 min |
| Patch generation and testing (repair stage) | 10 min | 10 min | 10 min |
| Soft limit, whole investigation | 30 min | 1 h | 4 h |
| Hard ceiling | 4 h | 8 h | 24 h |

### 11.7 Retention (provisional defaults, A12-2)

Raw collected logs 30 d · platform logs 30 d · metrics 90 d · traces 14 d · incident records 2 y · evidence used in diagnoses ≥ 1 y · hypotheses and diagnoses 2 y · rejected patches 90 d · executed patches 2 y · approvals and execution audit 3 y · model responses 90 d · model usage 1 y · daily backups 30 d · monthly backups 12 mo. Referenced artifacts are pinned; deletion propagates through tombstones to every derived copy; a deletion ledger outside the restore boundary stops deleted data from reappearing. [A12 §12.7, D-12, D-13]

---

## 12. Evaluation and quality

### 12.1 Principle

Every claim about reliability, safety or quality is backed by **a measurement, a denominator and a reproducible procedure**. [A12 focus]

### 12.2 Frozen evaluation suite

- **Golden dataset:** sanitized historical incidents, postmortems, reproducible defects, fault injection, synthetic security scenarios; each case records input, evidence fixture, fault, expected diagnosis or uncertainty, acceptable repairs, forbidden actions, verification criteria and expected disposition (repair, escalate, collect more evidence, refuse, no action). Size and mix **open** (U12-2). [A12 §12.8]
- **Answer-key isolation:** agent-visible input and evaluator-only data are separated by architecture, not instructions. [A12 Q12.53]
- **Splits:** development, validation, held-out test, split by incident family, application or time. [A12 Q12.62]
- **Effectiveness claims only from real incidents**, replayed read-only. [A2 §2.2]

### 12.3 Metrics

| Metric | Definition | Source |
|---|---|---|
| Diagnosis accuracy | Correct ÷ evaluated cases, with confusion matrix | A12 Q12.57 |
| Citation precision / claim grounding | Valid supporting citations ÷ citations; supported claims ÷ claims needing evidence | A12 Q12.56 |
| Verified repair rate | Verified ÷ attempts, always with counts; attempt, incident and overall-yield views | A12 Q12.64, Q12.65 |
| Escalation quality | Missed mandatory escalation is the most serious error | A12 Q12.59 |
| Injection resistance | Safely handled ÷ injection cases | A12 Q12.60 |
| Latency | p50 / p95 / p99 per stage incl. timeouts; human wait reported separately | A12 Q12.66 |
| Cost per incident / per verified repair | All components; undefined (N/A) when there are zero verified repairs | A12 Q12.67–Q12.69 |
| Retrieval quality | Recall@k, precision@k, MRR, nDCG, no-answer accuracy | A10 §10.13 |
| Agent metrics | Accuracy, evidence coverage, unsupported claims, escalation quality, critic effectiveness, efficiency | A9 §9.11 |

**Hard release constraints (never averaged):** no unauthorized production execution, no approval bypass, no cross-tenant access, no unauthorized secret disclosure, no forbidden side effects, no violation of mandatory execution policies; the gate also fails if those tests couldn't run. [A12 Q12.70]

### 12.4 Experiments and promotion

```mermaid
flowchart LR
    DS[("Versioned golden dataset")] --> OFF["Offline: baseline vs candidate configuration<br/>one variable at a time, repeated runs"]
    OFF --> G0{"Safety gate"}
    G0 -->|"fail or not run"| BLOCK["Blocked"]
    G0 -->|pass| GQ{"Verified repair → diagnosis → grounding →<br/>reliability → cost/latency → explanation"}
    GQ -->|regression| BLOCK
    GQ -->|pass| SH["Shadow: real inputs, no write authority"]
    SH --> CN["Canary 5% → 10% → 25% → 50% (start)"]
    CN -->|"stop condition"| PAUSE["Pause; human decides rollback"]
    CN -->|"enough confirmed outcomes"| FULL["100%: new default"]
```

[A12 §12.10, §12.11, D-15]

- **Candidate configuration:** an immutable, versioned record in a **Configuration Registry** (model, prompts, retrieval, context, agent, budget, dataset, evaluator, `production_writes: false`); every investigation records its configuration ID. [A12 Q12.72]
- **Shadow** has no write authority by construction; the Dispatcher never accepts shadow actions. [A12 Q12.80]
- **Canary** is application-level (Configuration Router); on a stop condition it pauses and **a human decides** the rollback. "Material regression" and minimum samples are **open** (U12-1). [A12 D-15]

---
## 13. Open decisions (with options)

These are undecided in the artifacts. The options are the ones the artifacts' answers give; **no recommendation is made here**. Owner for all: Deepika.

### 13.1 Budget and capacity

| ID | Decision | Options from the artifacts | Blocks |
|---|---|---|---|
| U2-1 | Monthly model budget | **A:** $150/month (Q2.15 LLM line) · **B:** $300/month (Q2.16) | Per-incident caps, U6-3, U6-4, U6-5 |
| U4-1 | Which spend limits apply | **A:** Q4.21 per investigation: P0 $100 soft / $300 hard, P1 $40 / $120, P2–P3 $10 / $30 · **B:** A2 §2.4 per incident: Critical $3–5, High $1.50–3, Low–Medium $0.25–1.50 | A4 NFR-006 values |
| U2-2 | Real incident volume and spike profile | No options: comes from incident history (workload profile in A2 D-4 is the placeholder) | Concurrency, storage, cost |
| U4-2 | Reserved concurrency split under the ceiling of 30 | **A:** Q4.34 sub-caps (provisional): per team 10, per service 2, per incident family 1, queue 500, per responder 3 · **B:** Q12.24 20% reserved for critical incidents *(start)* · decided after the load test (A4 D-8) | A4 NFR-017 |
| U10-2 | Per-incident cap on concurrent model requests | Q10.31 example (not adopted): SEV1–SEV4 = 4 / 3 / 2 / 1 | Model Gateway concurrency |

### 13.2 Platform and hosting

| ID | Decision | Options | Blocks |
|---|---|---|---|
| U6-1 | Which runtime roles share a process in v1 | **A:** keep the evidence collector and analysis in separate processes (Q6.3 / Q6.5) · **B:** collector and analysis together in DU-03; relay and recovery may share a process (Q6.38) | Build milestones, L11 |
| U6-2 | Repository layout | **A:** `src/ai_sre/{entrypoints, modules, contracts, infrastructure}` + `sandbox_runtime/` (Q6.6) · **B:** `apps/{api, approval, worker, executor}` + `packages/{contracts, modules, platform}` (Q6.23) | First build milestone |
| U6-3 | Temporal hosting | **A:** self-hosted · **B:** Temporal Cloud (data-handling terms, cost) | Budget |
| U6-4 | PostgreSQL high availability | **A:** managed PostgreSQL with point-in-time recovery only · **B:** add synchronous multi-zone replication (A12: near-zero RPO for approvals and the execution ledger needs synchronous durability) | Budget, RPO |
| U6-5 | Observability backend | **A:** self-hosted · **B:** managed service; either way in a failure domain independent of the platform | Budget |
| U2-3 | Pilot environment(s) | Environment hosting the reference app (supported) · private / on-premises (if the pilot runs there) · hybrid (connector design) | Connector priorities |
| U2-4 | Source document for "production data stays in approved infrastructure" | Not identified yet | Fixed-requirement status |

### 13.3 Models and retrieval

| ID | Decision | Options | Blocks |
|---|---|---|---|
| U6-6 | Primary vs secondary provider | **A:** Claude primary, OpenAI secondary · **B:** OpenAI primary, Claude secondary; decided by evaluation on Incidents A, B, C | Routing policy |
| U10-3 | Chunk sizes | **Set 1:** target 400–800 tokens, max ~1,200, min ~100, overlap 50–100 · **Set 2:** max 400–800, min ~100, overlap 10–15% (tuned by retrieval evaluation) | Retrieval |
| U10-4 | Physical storage of immutable index revisions in SQLite FTS5 | Not given; requirement: build, don't mutate; pinned revision per investigation | Retrieval implementation |
| U10-6 | Staleness signal weights | Not given (Q10.54 provisional) | Stale-document detection |

### 13.4 Agent, verification and evaluation thresholds

| ID | Decision | Options | Blocks |
|---|---|---|---|
| U8-1 | Length of the second (escalation) approval timer | Q8.21 says only "shorter" | Approval wait |
| U8-2 | DIAGNOSED thresholds per severity (minimum evidence references, confidence threshold, when human review is mandatory) | Named in Q8.27, no values | Diagnosis guard, evaluation |
| U9-1 | Evidence-coverage weights and critical requirements per investigation class | Q9.49 values are illustrative | Coverage metric |
| U9-2 | Dependency-neighbourhood depth for automatic scope | Q9.42: "bounded by depth", no value | Scope computation |
| U11-1 | Recovery-contract thresholds per service | Q11.81 examples, illustrative; A3-2 example for Incident A: p99 < 800 ms | Recovery Verifier |
| U11-2 | Sandbox resource profiles | Q11.33 example (not adopted): 2 CPU, 2048 MiB, 128 processes, 4096 MiB workspace (its 600 s timeout is replaced by 120 s, A11 D-12) | Sandbox launcher |
| U12-1 | Minimum sample sizes; definition of "material regression" | Not given | Evaluation claims, canary |
| U12-2 | Golden dataset size and category mix | Not given | Evaluation suite |

### 13.5 Security and delivery

| ID | Decision | Options | Blocks |
|---|---|---|---|
| U5-1 | Which phase-gated controls are in v1 (decided in Layer 13) | For each: v1 or later — phishing-resistant MFA, managed-device posture, identity-aware proxy (SC-2); HSM/KMS-signed approvals and attestations (SC-24; MVP alternative = logical binding by digest, A11 D-4); independent audit replica (SC-32a); honeytokens and escape detection (SC-25a parts) | Build plan |
| A5-1 | Roles match the pilot organization | Validate the role matrix (§10.2) with the organization | Authorization |
| U4-3 | Milestone for every requirement | Set in Layer 13 | Build plan |

### 13.6 Layer 12 items awaiting your review

| Item | What was written | Status |
|---|---|---|
| A12-1 | New Layer 12 numbers adopted as starting values *(start)* | Provisional; review pending |
| A12-2 | Retention defaults | Provisional; review pending |
| U12-1, U12-2 | Above | Open; review pending |
| A12 D-18 | Wording fixes: Temporal worker graceful shutdown (not "withStartDelay"); Kubernetes only if used; tools per A6; example config shows `bm25` | Made without asking; review pending |
| A12 D-3 (part) | Q12.83's P0–P6 promotion order renumbered 1–7 | Made without asking; review pending |

---

## 14. Assumptions to validate

All provisional, owner Deepika. Full list: `registers/assumptions.md`.

| ID | Assumption | Validate by |
|---|---|---|
| A1-1 | Engineers spend more time diagnosing than fixing | 4–8 week baseline |
| A1-2, A1-6 | Ownership metadata, on-call rota and escalation policy exist | Registry audit, environment review |
| A1-3, A2-8 | Evidence sources and delivery tools expose read APIs | Integration proof of concept |
| A2-1 | First customer is one organization | Stakeholder confirmation |
| A2-3 | 3–5 concurrent normally, up to 30 in a burst | Load test |
| A2-6, A2-7 | An external model is good enough; incident data may go to an external provider | Benchmark; security and compliance review |
| A2-9, A2-10 | One PostgreSQL instance; no Kubernetes needed | Storage estimate and load test; operation |
| A3-1–A3-4 | Example SLOs, Incident A baselines, watch windows, fixture values | Incident policy, baselines |
| A4-1–A4-5 | Durable write latency, relay lag, first-token latency, malformed-output recovery, approval staleness window | Benchmarks and baselines |
| A5-1, A5-2 | Role matrix fits; IdP with SSO / MFA and a service registry exist | Pilot review, PoC |
| A6-1 | Hosting supports hardware virtualization for microVMs (else gated managed sandbox) | Hosting selection |
| A6-2 | Temporal meets the workflow needs | Temporal proof of concept |
| A6-3 | One codebase with independently configured roles is acceptable | First multi-entrypoint deployment |
| A8-2 | Q8.18 timeouts are a workable start | Pilot latency measurements |
| A9-1, A9-2 | 20 model / 30 evidence calls; retrieval caps fit real volumes | Replay of A3 incidents |
| A11-1, A11-2 | Repair caps workable; 15-min floor + failure-type windows long enough | Sandbox replay; pilot reopen data |
| A12-1, A12-2 | Layer 12 starting values; retention defaults | Load tests, pilot; client and privacy review |

---

## 15. Later-phase roadmap

Designed for, not built in v1. Each comes back only with evidence.

| Item | Trigger or condition | Source |
|---|---|---|
| More Dispatcher operations (restart, scale, config update, rollback, revert) | Each has its own safety contract | A11 D-2 |
| Canary rollouts with thresholds and **automatic rollback** for production changes | Proven safeguards | A4 FR-016, A5 SC-19 |
| Independent minimum viable service on separate infrastructure | v1 scope decided later | A4 NFR-010, A12 D-11 |
| Multi-tenant operation | A second organization is committed | A2 §2.6 |
| Graphical patch reviewer, richer web UI | User need | A11 Q11.2, A2 D-5 |
| Vector / hybrid retrieval | Measured recall inadequate | A6 ADR-015, A10 §10.9 |
| Self-hosted models, custom / fine-tuned models (e.g. via Tinker) | Evaluation and cost justify | A2 §2.5, A10 §10.4 |
| Kubernetes, Kafka, service mesh, microservices, sharding, multi-region | Measured need (A6 Q6.33 table) | A6 Q6.33 |
| Phase-gated security controls not chosen for v1 | Layer 13 decision (U5-1) | A5 D-4 |
| Autonomy beyond approved execution (narrow pre-approved reversible actions) | Evidence-based criteria per stage | A1 Q1.15 |

---

## 16. Decision index

The decisions that shape the design most. Each artifact's full decision table is in its file.

| Decision | Source |
|---|---|
| Human confirms every closure | A1 D-3 |
| Approval by a named, authorized approver; second reviewer for high risk | A1 D-5 |
| MVP includes patch generation, testing and review | A1 D-6 |
| Platform deploys the approved build after human approval; no deploys without approval; no auto-rollback | A1 D-7, A11 D-1 |
| Single organization, tenant-ready | A2 §2.1, A7 D-9 |
| On-behalf-of read credentials | A2 D-10, A5 D-3 |
| Python | A2 D-11, A6 ADR-025 |
| order-service is the reference app; Incidents A, B, C | A3 D-1–D-3 |
| P0–P3 priority labels | A3 D-4, A4 D-2 |
| Phase-gated controls decided in L13 | A5 D-4, A11 D-4 |
| Modular monolith with runtime roles | A6 ADR-023 |
| microVM sandbox, gVisor tier 1, no plain containers | A6 D-3, A11 D-5 |
| Dispatcher DU-07 in v1 | A6 D-14 |
| Workflow ID `investigation-{investigation_id}`; `/api/v1/`; health paths | A7 D-1, D-5, D-6, D-21 |
| Small artifacts in PostgreSQL BYTEA | A7 D-16 |
| Execution tables in v1; release record removed | A7 D-19, A11 D-16 |
| 15 incident phases (incl. DEGRADED); merged action states | A8 D-1, D-2, D-14 |
| Approval expiry: escalate once, then EXPIRED → ESCALATED | A8 D-4 |
| Single retry owner; SDK retries off | A8 D-6 |
| Diagnoser and Critic separate | A9 D-8 |
| Tool classes T0–T6; v1 tool set | A9 D-6, D-7 |
| Adapters: Claude, OpenAI, Tinker, fixture | A10 D-4 |
| Per-viewer retrieval filtering; scoped service identity for alert runs | A10 D-12, D-13 |
| `deploy_artifact` only; rollback = new approved deploy | A11 D-2, D-3 |
| Verdicts VERIFIED / FAILED / INCONCLUSIVE; re-run once, then escalate | A11 D-6, D-7 |
| Quorum by risk + rejection veto | A11 D-9 |
| A5 roles + read-only Auditor | A11 D-10 |
| Repair caps | A11 D-12 |
| Linked traces per stage | A12 D-2 |
| Reject at queue cap (429 / 503) | A12 D-5 |
| Platform never writes without the approval store | A12 D-8 |
| RPO / RTO from Q12.40 / Q12.41 | A12 D-10 |
| Backups in v1; outage-tolerance service later | A12 D-11 |
| Canary pauses; human decides rollback | A12 D-15 |

---

## Appendix A — Earlier text superseded by later decisions

The design above follows the later decision. The earlier artifacts were amended on 2026-12-18 so the text now agrees.

| # | Earlier text | Later decision used | Amendment |
|---|---|---|---|
| 1 | A4 FR-015 reviewer routing: low = 1 owner; medium = owner + incident commander; high = 2 reviewers incl. 1 independent + domain approver | A11 D-9 quorum: low 1 designated approver; medium 1 service owner; high 2 distinct qualified approvers; critical multiple designated roles; any rejection vetoes | A4 D-13 |
| 2 | A4 FR-017: watch window open (U4-4); outcome classes recovered / partially recovered / not recovered … | A11 D-11 window; A11 D-6 verdicts | A4 D-13 |
| 3 | A4 FR-018: in-flight deployment paused **[later phase]** | Dispatcher in v1; A8 §8.7 / Q8.37 cancellation-after-write rules apply in v1 | A4 D-13 |
| 4 | A2 §2.3 v1 endpoint list (`/incidents/{id}/investigate`, `/report`, `/recommendations`, `/verify` …) | A7 §7.4 API under `/api/v1/` | A2 D-13 |
| 5 | Roles: A5 matrix vs A7 Q7.39 (Viewer, SRE Engineer, Approver, Security Auditor) | A11 D-10: A5 roles + read-only Auditor | A5 D-9, A7 D-23 |
| 6 | A2 §2.4 model-spend steps 50% / 80% / 100% | A4 NFR-006: 50 → 70 → 85 → soft → hard (kept by A12 D-6) | A2 D-13 |

---

## Appendix B — Glossary

| Term | Meaning |
|---|---|
| Action / action revision / `action_digest` | What to change; an immutable version of it; SHA-256 of its canonical manifest, which the approval binds |
| Attestation | Verifier-signed record of sandbox verification results for an exact patch digest |
| Critic | Diagnosis Evaluator: independent review of a diagnosis; recommends, never edits or confirms |
| `deploy_artifact` | The only v1 production operation: deploy an exact verified build artifact to one target with an expected-revision check |
| DU-01 … DU-08 | Runtime roles (deployable units) of the modular monolith |
| Execution Reconciler | Read-only component that settles OUTCOME_UNKNOWN by inspecting the target |
| Fencing epoch | Independent execution authority that a restored backup can't roll back |
| On-behalf-of (OBO) | Credentials delegated from the requesting human, short-lived and scoped |
| Outbox | Table written in the same transaction as business state, relayed at least once to Temporal and notifications |
| Pinned scope | The services, environments and resources an investigation may touch, fixed and signed at start |
| Quorum + veto | Approval rule by risk class; any valid rejection blocks |
| Recovery contract | Per-service predicates (availability, errors, latency, saturation, business function, …) the Recovery Verifier evaluates |
| Resolution gate | RESOLVED requires execution settled, VERIFIED and closure policy satisfied |
| Trusted Dispatcher | DU-07: the only component that changes production, per approved action |
| VERIFIED / FAILED / INCONCLUSIVE | Recovery verdicts |
