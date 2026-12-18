# Artifact 6 — System Architecture Document

**Layer:** L06 · System Architecture
**Central question:** What components do we need?
**Built from:** [A4 — Requirements](../L04-requirements/artifact-04-requirements.md), [A5 — Threat Model](../L05-threat-modeling/artifact-05-threat-model.md) (worksheet), plus [A1](../L01-problem-discovery/artifact-01-prd.md), [A2](../L02-scope-constraints/artifact-02-scope.md), [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md) and their decisions
**Sources:** `inputs/conversation_log.docx` (final answers, Q6.1–Q6.39). The group discussion is used only for the conversation log.
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-18

> **Amended after L11 (2026-12-18, A11 D-1, D-2, D-5, D-6, D-16).** The Trusted Dispatcher (DU-07) is in v1 for `deploy_artifact` only, after human approval. The CI/release hand-off where a human applies the change is removed. Automatic rollback stays later phase. Recovery verdicts are now VERIFIED / FAILED / INCONCLUSIVE. Sandbox decision D-3 is kept. See D-14 and D-15.

> **Layer focus (worksheet):** derive the architecture from responsibilities. Parts A and B (Q6.1–Q6.22) are complete before any technology is named in Part C (Q6.23–Q6.33).

**Phase markers (carried from A4 D-1 and A5 D-1).**
- **[later phase]**: automatic rollback triggered by the recovery verifier, and any dispatcher operation other than `deploy_artifact`.
- **v1 (D-14):** the Trusted Dispatcher (DU-07) deploys the approved artifact (`deploy_artifact` only) after human approval. It must deploy exactly the approved hash (A5 SC-23). No human release path.

## Section tracker

| Required section | Questions this section answers | Done |
|---|---|---|
| 6.1 Context diagram | Q6.34 | ☑ |
| 6.2 Container/process diagram | Q6.1–Q6.5, Q6.7, Q6.8, Q6.35, Q6.38 | ☑ |
| 6.3 Component diagram | Q6.6, Q6.9–Q6.22, Q6.36 | ☑ |
| 6.4 Technology selection | Q6.23–Q6.33 | ☑ |
| 6.5 Architecture Decision Records | Q6.23–Q6.34 (candidate stack) | ☑ |
| 6.6 Component ownership | Q6.3, Q6.8, Q6.10, Q6.15–Q6.21 | ☑ |
| 6.7 Trust boundaries | Q6.3, Q6.37–Q6.39 | ☑ |
| 6.8 Alternatives and trade-offs | Q6.5, Q6.23–Q6.33 | ☑ |

All 39 questions are covered.

**Architecture principles (from the final answers):**
- **Separation of concerns:** each component has one clear responsibility.
- **Responsiveness:** intake never waits for the investigation.
- **Durability:** accepted investigations survive crashes and restarts.
- **Security by design:** AI reasoning is separated from privileged execution.
- **Independent scalability:** investigation capacity grows without scaling the API.
- **Modularity:** modules stay independently maintainable and testable.
- **Observability:** every consequential operation is traceable.
- **Operational simplicity:** no distributed infrastructure without a justified requirement.
- **Human authority:** production changes need authorization.
- **Independent verification:** successful execution does not by itself establish recovery.

---

## 6.1 Context diagram

**Answers:** Q6.34

The documentation follows the **C4 model** (ADR-024):
- **Required:** C1 context, C2 container/process and C3 component views.
- **Added:** dynamic, deployment and trust-boundary views.
- **Rule:** every arrow names a real exchange (HTTPS, SQL transaction, workflow signal, scoped query, approved action reference).

At C1 the platform is a single box; FastAPI, PostgreSQL, Temporal and the modules are hidden.

### Diagram A — System context (C1)

```mermaid
flowchart LR
    MON["Monitoring system"] -->|signed alert · HTTPS| SYS
    ENG["On-call engineer"] -->|CLI / API · start, review, status| SYS
    APR["Authorized approver"] -->|review + approve specific action| SYS
    IDP["Identity provider"] -->|authenticated identities| SYS
    SYS(["AI SRE platform"])
    SYS -->|scoped read queries| OBS["Observability systems<br/>logs · metrics · traces · errors"]
    SYS -->|read code + history| SRC["Source repositories"]
    SYS -->|read deploy history| DEP["Deployment systems / CI"]
    SYS -->|retrieve runbooks| KNO["Knowledge sources"]
    SYS -->|sanitized inference requests| LLM["Model providers<br/>Claude · ChatGPT · Tinker (lower priority)"]
    SYS -->|updates + escalations| NOT["Notification systems"]
    SYS -->|"approved deploy_artifact only<br/>Trusted Dispatcher (v1, D-14)"| TGT["Target environment<br/>order-service"]

    classDef sys fill:#e8f0fe,stroke:#1a56db,color:#16202a
    class SYS sys
```

| Actor or external system | Interaction |
|---|---|
| Monitoring system | Submits incident alerts (signed) |
| On-call engineer | Starts investigations, reviews findings, monitors progress |
| Authorized approver | Reviews and authorizes specific proposed actions. A separate role from the engineer; whether one person may hold both follows the separation-of-duties policy (A5 SC-20) |
| Identity provider | Establishes user and service identities |
| Observability systems | Supply logs, metrics, traces and errors |
| Source repositories | Supply code and change history |
| Deployment systems | Supply deployment history. **v1 (D-14):** receive the approved `deploy_artifact` from the Trusted Dispatcher, with an expected-revision check and idempotency key |
| Knowledge sources | Provide runbooks and documentation |
| Model providers | Return inference results through the model gateway |
| Notification systems | Deliver updates and escalations |
| Target environment | Receives explicitly authorized changes |

## 6.2 Container/process diagram

**Answers:** Q6.1–Q6.5, Q6.7, Q6.8, Q6.35, Q6.38

### Decomposition (Q6.1, Q6.3, Q6.7)

- **Architecture style:** a **modular monolith**. One codebase, with explicit module boundaries enforced in CI, and a small number of **entrypoints**, each a separate runtime role (ADR-023).
- **Separate units, only where justified:** a module gets its own runtime only for:
  - a different credential class,
  - different isolation,
  - a distinct scaling profile,
  - a different failure or availability requirement,
  - a different owning team,
  - or because small size is itself a control (approval, verifier, executor) (Q6.5).
- **Security isolation from day one:** where the threat model requires it, isolation exists from the start and is not postponed for simplicity (Q6.5).

The request never stays open: intake acknowledges, and everything slow runs in the background.

### Synchronous versus asynchronous (Q6.2)

| Synchronous: inside the request | Asynchronous: durable workflow steps |
|---|---|
| Authenticate (identity from the token only) | Evidence collection through the tool gateway |
| Authorize against the live permission source; resolve the canonical service ID; fail closed on timeout | Sanitization, redaction, prompt assembly |
| Pin and sign the scope | Model analysis and diagnosis |
| Validate and normalize input; mask obvious secrets | Output validation with bounded retries |
| Idempotency check (exact key) | Diagnosis evaluation |
| Rate limiting and admission control (429/503) | Patch generation, sandbox tests, attestation |
| Persist the incident **and** an outbox row in one transaction | Waiting for human approval (a durable wait, not a held connection) |
| Write the intake audit entry | Execution by the Trusted Dispatcher (v1: `deploy_artifact` only, D-14) |
| Return **202 Accepted** with incident ID and status URL | Recovery verification over the observation window |
| Serve status reads from stored state | Notifications, enrichment, fuzzy grouping, triage label |
| Record approval and cancellation decisions (acted on later) | Audit replication, reconciliation sweeps |

- **Latency target:** A4 **NFR-P1** governs: p95 ≤ 500 ms, p99 ≤ 1.5 s, 2 s hard breach. Q6.2's "under 1–2 s" is read as the outer bound (D-7).
- **No model in the request path:** no model is called before acknowledgement.

### Background worker (Q6.4)

**Responsibilities:**
- acquire tasks from the workflow coordinator;
- execute permitted activities;
- rebuild context from persisted state, never from process memory;
- report progress;
- respect concurrency, timeout, retry, cancellation and budget limits;
- report health;
- shut down gracefully;
- use scoped identities only.

**Limits:** a worker never bypasses approval and never declares recovery from a model response.

**Workload isolation:** constraints differ by workload:
- evidence collection: network I/O and source rate limits;
- inference: provider quotas, tokens and spend;
- sandbox: CPU, memory and disk;
- approval: durable wait only;
- recovery: observation time.

Global plus per-category concurrency limits apply. Separate pools are added when measurements justify them. Slow model calls must not starve evidence collection for new critical incidents.

### Runtime roles (Q6.38 View 1)

**Proposed runtime roles, not mandatory services.** Which roles share a process in v1 is **open (U6-1)**.

| Unit | Logical modules | Credential class |
|---|---|---|
| DU-01 API | intake, identity, policy, incidents | Intake and authorized application access |
| DU-02 Outbox relay | publication, retry, hand-off reconciliation | Outbox access and workflow submission |
| DU-03 Investigation worker | evidence, retrieval, analysis, inference, evaluation, repair planning | Scoped telemetry reads (on-behalf-of, A5 D-3) and model-provider access |
| DU-04 Trusted verifier | sandbox control, test harness, attestation | Verification-specific signing authority |
| DU-05 Sandbox | generated code and tests | Disposable, restricted, no credentials |
| DU-06 Approval | authorization and approval records | Approval signing authority |
| DU-07 Dispatcher (v1: `deploy_artifact` only, D-14) | execution validation, action catalog, reconciliation | Scoped production-write authority |
| DU-08 Recovery verifier | post-change verification | Read-only health access |

Supporting process: a **migration** entrypoint runs schema changes as a deployment step (Q6.8, Q6.25).

### Shared versus separate across processes (Q6.8)

| Shared | Separate per process |
|---|---|
| Domain entities, business invariants, data contracts, repository interfaces, database schema, observability conventions | Database connections and pools, process memory, credentials, resource limits, scaling policy, lifecycle |

- **Concurrent updates:** API and worker updates to the same incident use explicit state transitions, transactional updates and version checks. Consequential steps re-validate before acting.

### API, PostgreSQL and Temporal (Q6.35)

Three facts must be visible:
1. **PostgreSQL is the system of record.**
2. **Temporal tracks workflow progress only.**
3. **The API never calls Temporal directly.** It writes an outbox row, and the outbox relay starts the workflow.

- **Who runs the logic:** the Temporal service does not run business logic; **Temporal workers** do.
- **Storage:** Temporal's persistence is separate from the application database. It may share a physical server in a small deployment, but uses a separate logical database, credentials and lifecycle.

### Diagram B — Containers and processes (C2)

```mermaid
flowchart TB
    CL["Monitoring system · engineers · approvers"] -->|HTTPS| API

    subgraph APP["One codebase · modular monolith · separate entrypoints"]
        API["DU-01 API<br/>FastAPI + Uvicorn<br/>authN · authZ · scope pin · validate · persist · 202"]
        RELAY["DU-02 Outbox relay"]
        WRK["DU-03 Investigation worker<br/>evidence · retrieval · analysis · model gateway<br/>evaluation · repair planning"]
        VER["DU-04 Trusted verifier<br/>sandbox control · harness · attestation"]
        APPR["DU-06 Approval<br/>authorization records · signing"]
        REC["DU-08 Recovery verifier<br/>read-only health checks"]
        DSP["DU-07 Trusted dispatcher<br/>v1: deploy_artifact only (D-14)"]
    end

    SBX["DU-05 Sandbox<br/>microVM per job · no creds · no network"]
    PG[("PostgreSQL<br/>system of record: incidents, evidence refs,<br/>diagnoses, approvals, audit, outbox")]
    TMP[("Temporal service + its own persistence<br/>workflow progress only")]
    OBJ[("Object store<br/>large artifacts by hash")]
    LLM["Model providers"]
    TGT["Deployment target<br/>expected-revision check · idempotency key"]

    API -->|SQL txn: incident + outbox row| PG
    RELAY -->|read outbox| PG
    RELAY -->|start workflow / signal| TMP
    TMP -->|task queues| WRK
    TMP --> VER
    TMP --> REC
    TMP -->|remediation queue| DSP
    WRK --> PG
    WRK --> OBJ
    WRK -->|HTTPS, egress allowlist| LLM
    VER -->|launch job by patch hash| SBX
    SBX -->|bounded result file| VER
    API -->|approval decision recorded| APPR
    APPR -->|signal| TMP
    DSP -->|deploy_artifact| TGT

    classDef later fill:#f3f5f7,stroke:#93a0ad,stroke-dasharray:4 3,color:#5b6876
    classDef untrusted fill:#fdeee4,stroke:#c2410c,color:#16202a
    class SBX untrusted
```

**Legend:**
- **Units:** DU boxes are runtime roles; their packing is open (U6-1).
- **Dashed:** later phase (no later-phase box remains in this diagram after D-14).
- **Orange:** untrusted.

## 6.3 Component diagram

**Answers:** Q6.6, Q6.9–Q6.22, Q6.36

### Module map (Q6.6)

Modules are organized by **responsibility and authority, not technical layer**: no `controllers/ models/ services/` split. They are logical responsibilities; closely related ones may share a package at first, as long as their interfaces stay explicit.

| Module | Responsibility | Authority |
|---|---|---|
| intake | Authentication, authorization, scope pinning, validation, submission | Trusted enforcement |
| identity | Identity resolution and authentication contracts | Trusted security |
| policy | Permission checks, target scope, action policies | Trusted enforcement |
| incidents | Incident identity, business state transitions, records | Trusted domain |
| workflow | Sequencing, scheduling, retries, timeouts, durable waits | Coordination only |
| evidence | Retrieval, normalization, redaction, provenance, tool mediation | Scoped read access |
| integrations | Adapters for monitoring, repositories, deployment systems | Capability-specific access |
| analysis | Prompt assembly, hypotheses, diagnosis proposals | Advisory only |
| inference | Provider communication, limits, failure handling (model gateway) | Restricted external access |
| evaluation | Supporting evidence, contradictions, uncertainty | Advisory assessment |
| validation | Schema, semantic, allowlist, secret checks | Trusted deterministic enforcement |
| repair_planning | Proposed patches and typed actions | Proposal only |
| sandbox_control | Isolated execution, tests, resource limits | Trusted controller of an untrusted environment |
| repair_verification | Test evidence evaluation and attestations | Trusted verification |
| approval | Authorization records, expiry, integrity-bound decisions | Trusted authorization |
| execution (v1: `deploy_artifact` only, D-14) | Approved execution, idempotency, reconciliation | Restricted production write |
| recovery | Independent recovery verification | Trusted read-only |
| notification | Updates to engineers and clients | No lifecycle authority |
| audit | Append-only consequential records | Trusted accountability |
| contracts | Shared typed schemas, IDs, message versions | None |
| infrastructure | Configuration, persistence clients, telemetry, wiring | Runtime-specific |

- **Module structure:** complex modules may use `public / domain / application / ports / adapters`. Simple modules do not need every layer.
- **Repository layout:** open (U6-2). Two layouts appear in the answers: `src/ai_sre/{entrypoints, modules, contracts, infrastructure} + sandbox_runtime/` (Q6.6) and `apps/{api, approval, worker, executor} + packages/{contracts, modules, platform}` (Q6.23).
- **Fixed in both layouts:** generated code never runs in the application process. Tests are split into unit, contracts, integration, architecture, security and end-to-end.

### Components identified (Part B)

| Q | Component | Owns | Must not |
|---|---|---|---|
| Q6.9 | **Incident Intake Gateway** (DU-01) | Receive, authenticate (signature on raw bytes before parsing), validate, deduplicate, admit, acknowledge | Run investigations |
| Q6.10 | **Incident Management** + repository + persistent storage | Incident identity, lifecycle rules, transitions, closure policy. References other components' records rather than copying them | Let the database decide legal transitions |
| Q6.11 | **Workflow coordinator** | Durable progress: versioned state machine, commit-before-dispatch, resume by reconstruction, per-step timeouts and retries, durable waits, cancellation, re-validation before each dispatch, deterministic decisions, stuck-work sweeper. Side-effect steps go to reconciliation, never blind re-dispatch | Call models, run tools, hold credentials, branch on free text, approve, verify, execute, be the only record |
| Q6.12 | **Model Gateway** (inference module) | All outbound inference: canonical interface, provider adapters, model selection, provider credentials, data-policy enforcement, context limits, timeouts, rate limits, cost accounting, response validation, fallback only where data policy allows (A2 D-9) | Decide root cause, authorize actions, treat valid JSON as truth |
| Q6.13 | **Knowledge Retrieval** | Ingestion, normalization, index, access filtering, ranking, freshness, provenance. Retrieved knowledge is untrusted; returns explicit "none found"; never fabricates | Unrestricted document access, authorization |
| Q6.14 | **Evidence collector / coordinator** | *How* evidence is collected: planning, scope enforcement, adapter choice, parallel collection, normalization, time alignment, sanitization, provenance, quality flags. The workflow decides *that* and *when* | Model calls, write capability, signing keys |
| Q6.15 | **Investigation Agent (diagnosis engine)** | Hypotheses with supporting and contradicting evidence, gaps, typed evidence requests, ranking, uncertainty. Outcomes: conclusive, leading but uncertain, inconclusive, insufficient evidence (A4 FR-012) | Hold credentials, fetch data, set state, declare resolved or safe, write memory, choose its model |
| Q6.16 | **Diagnosis Evaluator** | Structural, evidence, provenance, causal, temporal, contradiction, alternative, coverage, uncertainty and policy checks. Deterministic checks first; model-assisted review is supplementary | Approve changes, fabricate support |
| Q6.17 | **Repair Verifier** = Verification Runner (trusted launcher) + Sandbox Test Runner (untrusted) + Verifier Core (trusted judge) | Fresh sandbox per run, input by hash, test commands from protected policy, bounded results, attestation. Exit code 0 is evidence, not proof | Let the repair author control the judge |
| Q6.18 | **Approval Manager** | Request, review context, authentication, authorization, separation of duties, action binding, issuance, expiry, revocation, durable waiting, audit | Generate or apply patches |
| Q6.19 | **Trusted Action Executor / Dispatcher** (v1, D-14) | Typed action catalog (illustrative: REVERT_CONFIGURATION, ROLLBACK_DEPLOYMENT, RESTART_SERVICE, SCALE_SERVICE, APPLY_APPROVED_PATCH, each needing client approval), 8-step execution sequence, idempotency, fencing, ledger, reconciliation. **v1 (D-14):** only `deploy_artifact` (A11 D-2); the other catalog actions are later phase. Rollback in v1 = a new approved `deploy_artifact` (A11 D-3) | Self-approve, run model instructions, declare recovery |
| Q6.20 | **Recovery Verifier** | Criteria fixed before the change and covered by the approval hash; baseline snapshot; independent signals; staged evaluation; masking and regression checks; verdict (VERIFIED, FAILED, INCONCLUSIVE; names per A11 D-6, D-15); signed attestation; escalation. **Automatic rollback signal is [later phase]**; v1: a human decides rollback (A1), executed as a new approved `deploy_artifact` (A11 D-3) | Modify production, move thresholds, close incidents alone |
| Q6.21 | **Artifact Store** (thin library + object-store policy) | Write-once, content-addressed, encrypted, ACL'd. Database keeps references only (small immutable artifacts may be stored as PostgreSQL BYTEA behind the same adapter, A7 D-16) (ID, SHA-256, size, type, classification, trust label, producer, retention, scope version). Lifecycle PENDING → AVAILABLE → FAILED / DELETION_PENDING. Attestations and approvals are kept in the control-plane store, not here | Put bytes in rows, queue messages or workflow history |
| Q6.22 | **Platform Observability** (cross-cutting) | RED, USE and SLOs over intake, queue, workflow, evidence, model gateway, analysis quality, gates, executor, recovery, stores, security and business outcomes. Correlation IDs propagated end to end. Telemetry is separate from audit. An **independent monitoring path** avoids the platform being the only detector of its own failure | Use high-cardinality IDs as metric labels; sample audit events away |

### Model gateway relationship (Q6.36)

- **Gateway pattern:** the agent talks only to the model gateway, which uses ports and adapters (one adapter per provider) to reach the providers.
- **Two different capabilities:** the model gateway handles inference. The evidence tool mediator handles operational access. They stay separate.

### Diagram C — Modules inside runtime roles (C3, proposed mapping)

```mermaid
flowchart TB
    subgraph DU1["DU-01 API"]
        intake --> identity
        intake --> policy
        intake --> incidents
    end
    subgraph DU3["DU-03 Investigation worker"]
        workflow --> evidence
        evidence --> integrations
        evidence --> knowledge["knowledge retrieval (BM25)"]
        workflow --> analysis
        analysis --> inference["inference (model gateway)"]
        analysis --> validation
        validation --> evaluation
        evaluation --> repair_planning
    end
    subgraph DU4["DU-04 Trusted verifier"]
        sandbox_control --> repair_verification
    end
    subgraph DU6["DU-06 Approval"]
        approval
    end
    subgraph DU8["DU-08 Recovery verifier"]
        recovery
    end
    subgraph DU7["DU-07 Dispatcher · v1: deploy_artifact only (D-14)"]
        execution
    end
    SH["Shared, every unit: contracts · audit · notification · infrastructure"]

    repair_planning -->|patch by hash| sandbox_control
    repair_verification -->|signed attestation| approval
    approval -->|action ID only| execution
    execution -->|execution outcome| recovery

    classDef later fill:#f3f5f7,stroke:#93a0ad,stroke-dasharray:4 3,color:#5b6876
```

## 6.4 Technology selection

**Answers:** Q6.23–Q6.33. Each technology is selected against a responsibility identified in Parts A and B.

| Responsibility (Part A/B) | Technology | Source |
|---|---|---|
| HTTP interface (Intake, approval backend) | **FastAPI** served by **Uvicorn**. Only the API and the approval backend need HTTP; workers, verifier, executor and migrations do not. No privileged `execute(action_id)` endpoint | Q6.23 |
| Contracts and validation | **Pydantic v2**, strict, `extra="forbid"`, versioned models in a shared contracts package. Signed webhooks are verified on the raw bytes **before** parsing | Q6.23 |
| System of record | **PostgreSQL** (managed). HA settings open (U6-4) | Q6.24 |
| Database access | **SQLAlchemy 2.x** | Q6.24, candidate stack |
| Schema changes | **Alembic**: reviewed revisions, one migration job (never at app start-up), expand-and-contract, lint and drift checks | Q6.25 |
| Durable workflow | **Temporal** (Python SDK), subject to a proof of concept. Self-hosted vs Temporal Cloud open (U6-3) | Q6.26 |
| Model providers | **Claude and ChatGPT** for main tasks; primary/secondary decided later (U6-6); **Tinker** lower priority; deterministic **fixture adapter** for tests | Q6.27, D-5 |
| Provider differences | **Ports and adapters**: one `ModelProvider` protocol, Pydantic request/response contracts, thin adapters over official SDKs. LiteLLM, LangChain/LangGraph and a separate network gateway are deferred | Q6.28 |
| Runbook retrieval | **BM25**: in-process index for the small corpus; **SQLite FTS5** as the persistent option. Hybrid retrieval only if measured recall is inadequate | Q6.29, D-4 |
| Generated-code execution | **Single-use microVM per job** (e.g. Firecracker, or Kata with a microVM backend) on a dedicated credential-free host pool. **gVisor** only for tier-1 low-risk jobs. **Managed sandbox service** as fallback if microVMs can't be operated, only if it passes the gates. **No plain containers** as the boundary | Q6.30, D-3 |
| Large artifacts | **S3-compatible object storage** (added) | Q6.21 |
| Instrumentation | **OpenTelemetry** + Collector | Q6.31 |
| Metrics | **Prometheus** (+ Alertmanager) | Q6.31 |
| Dashboards | **Grafana** | Q6.31 |
| Traces / logs | **Tempo** when trace visualization is needed; **Loki** or the client's log backend when needed. Self-hosted vs managed open (U6-5); either way in a failure domain independent of the platform, with outside-in probes and a dead-man's switch | Q6.31 |
| Local development | **Docker Compose** for infrastructure; entrypoints as local processes | Q6.32 |
| Dependencies | **uv**, committed `uv.lock`, `--locked` installs | Q6.23, Q6.32 |
| Language | **Python** (closes A2 D-1) | D-6 |

**Local development (Q6.32):**
- **Real infrastructure:** real PostgreSQL with the same migrations and per-entrypoint roles (SQLite is not the app database locally, D-8); Temporal dev server; S3-compatible emulator; local OIDC stub with seeded roles; seeded registry; throwaway signing keys; OTel to a local collector.
- **Fakes behind ports:** scripted model fake; fixture telemetry including hostile log lines; signed-alert sender; mock external targets; a **local-only container sandbox** that refuses to run outside the local profile.
- **Scenario library:** scenarios run end to end locally and in CI.
- **Fault injection:** switches to kill a worker, drop a message or delay the database.
- **Guardrails:**
  - credential-free by default;
  - synthetic data only;
  - an environment guard against mixing local and production;
  - the same boundary checks as CI;
  - conformance tests for every fake;
  - **no "skip approval" shortcut**;
  - "lite" and "full" profiles.

**Deferred (Q6.33).** The listed evidence is what would justify adopting each one later.

| Technology | Adopt only when |
|---|---|
| Kubernetes | Deployment frequency, scale or availability needs, or existing client clusters |
| Service-per-module | Distinct scaling, ownership, availability or deployment needs |
| Kafka | Streaming, retention, replay or fan-out needs not met by current mechanisms |
| Redis/RabbitMQ as a second queue | A distinct caching or messaging workload with measured needs |
| Vector database | Semantic retrieval measurably improves results |
| Elasticsearch/OpenSearch | Corpus or search needs exceed the light implementation |
| LangGraph or another workflow framework | A demonstrated reasoning-specific orchestration need |
| Broad multi-provider AI framework | Adapter duplication or routing complexity becomes substantial |
| Custom-trained model | Existing models fail measured domain requirements |
| Self-managed GPUs | Sustained inference cost analysis justifies ownership |
| Service mesh | Large topology and concrete service-to-service control needs |
| Several transactional databases | Measured workload needs that one database can't meet |
| Sharding | Optimized PostgreSQL can't meet measured capacity |
| Multi-region active-active | Explicit regional availability or DR requirements |
| Large custom frontend | User research shows CLI/API plus minimal approval UI limits the work |

Deferring a technology does not defer the capability: health checks, process isolation and independent deployment still apply.

## 6.5 Architecture Decision Records

**Answers:** Q6.23–Q6.34. Numbering continues A2's register (D-11). Status = Proposed for all. Owner = Deepika for all.

### Candidate stack (worksheet)

| ADR | Responsibility | Candidate | Decision | Rationale | Alternatives considered | Revisit when |
|---|---|---|---|---|---|---|
| ADR-008 | Backend API | FastAPI (+ Uvicorn) | **Accept** | ASGI, typed contracts, dependency injection, OpenAPI, testability | Litestar (viable), Flask, Django REST, Starlette, aiohttp, serverless (deferred) | Cannot meet API, security or operational requirements |
| ADR-009 | Validation | Pydantic | **Accept** (v2, strict) | One typed contract set across API, workers, verifier, approval | Hand-written validation | Contract needs Pydantic can't express |
| ADR-010 | Database | PostgreSQL | **Accept** (managed) | Transactions, constraints, row-level security, outbox and lease patterns; portable | MySQL/MariaDB (fallback), distributed SQL, document store, event store, workflow store as sole record (rejected) | Measured capacity or multi-region need |
| ADR-011 | ORM | SQLAlchemy | **Accept** (2.x) | Fits PostgreSQL and Alembic | — | — |
| ADR-012 | Migrations | Alembic | **Accept** | Versioned, reviewable, Python-native | Manual SQL, auto-migrate at start-up, Django migrations (rejected); Flyway/Sqitch/dbmate (viable); declarative diff (drift detector only) | Migration discipline fails in practice |
| ADR-013 | Workflow engine | Temporal | **Accept, subject to proof of concept** | Durable replay, activities with timeouts and retries, timers and signals for approval waits, task queues per identity, versioning | Hand-built PostgreSQL state machine (fallback), Step Functions/Durable Functions (single-cloud), Airflow/Dagster/Prefect, Celery/RQ, Argo (rejected), Camunda, Restate/DBOS (spike) | PoC fails, or operating Temporal is too heavy |
| ADR-014 | Model providers | Claude and Tinker | **Replace:** Claude and ChatGPT for main tasks; primary/secondary later; Tinker lower priority; fixture adapter for tests | A2 D-6, D-5 | Single provider | Provider evaluation on Incidents A, B, C (accuracy, grounding, uncertainty, schema, repair, cost, latency, data governance) |
| ADR-015 | Retrieval | BM25 | **Accept** (in-process; SQLite FTS5 persistent) | Runbooks hold exact identifiers; low overhead, explainable | PostgreSQL FTS (not BM25), Elasticsearch/OpenSearch, pgvector, vector DB (deferred) | Recall@k shows misses on paraphrased terms → hybrid |
| ADR-016 | Execution | Restricted sandbox | **Accept**, specified as microVM per job; gVisor tier 1; gated managed sandbox fallback; no plain containers | Generated code assumed hostile (A5 §5.4) | Plain container (rejected), gVisor only (tier 1), full VM (highest risk), WebAssembly and language sandboxes (rejected) | KVM unavailable (A6-1) or managed service fails its gates |
| ADR-017 | Metrics | Prometheus | **Accept** | Standard metrics + PromQL + Alertmanager | Managed service (U6-5) | Hosting decision |
| ADR-018 | Dashboard | Grafana | **Accept** | Dashboards over Prometheus and Tempo | Managed service (U6-5) | Hosting decision |
| ADR-019 | Tracing | OpenTelemetry | **Accept** (+ Collector; Tempo when needed) | Vendor-neutral, so the backend stays reversible | Vendor SDKs | — |
| ADR-020 | Development environment | Docker Compose | **Accept** | Fast, offline, real database and engine, fakes behind ports | Shared cloud dev (rejected as main loop), per-dev cloud sandbox (optional), local Kubernetes (deployment testing only), all-in-one mode (rejected) | — |
| ADR-021 | Dependency management | uv | **Accept** | Reproducible lockfile, locked installs | — | — |

### Additional ADRs from this layer

| ADR | Decision | Source |
|---|---|---|
| ADR-022 | **Add** S3-compatible object storage for large artifacts; database keeps references only | Q6.21 |
| ADR-023 | Modular monolith, one codebase, multiple entrypoints; split only on the Q6.5 test | Q6.5–Q6.8 |
| ADR-024 | Document with C4 context, container and component views plus dynamic, deployment and trust-boundary views | Q6.34 |
| ADR-025 | Python is the implementation language (closes A2 D-1) | D-6 |

### Status of A2's ADRs after this layer

| ADR | Topic | Status now |
|---|---|---|
| ADR-001 | LLM provider selection | Narrowed by ADR-014; primary/secondary open (U6-6) |
| ADR-002 | PostgreSQL vs alternative | Decided by ADR-010 (HA open, U6-4) |
| ADR-003 | Monolith vs microservices | Decided by ADR-023 (v1 packing open, U6-1) |
| ADR-004 | Kubernetes vs managed containers | Kubernetes deferred (Q6.33); unchanged otherwise |
| ADR-005 | Single vs multiple providers | Multiple: ADR-014 |
| ADR-006 | External API vs self-hosted | External APIs for main tasks; Tinker lower priority (ADR-014) |
| ADR-007 | Production remediation permissions | Sandbox has no path to production (ADR-016, §6.7); dispatcher in v1 for `deploy_artifact` only (D-14) |

## 6.6 Component ownership

**Answers:** Q6.3, Q6.8, Q6.10, Q6.15–Q6.21. Ownership is recorded as **authority and data ownership** (D-10).

### Authoritative state (Q6.10)

| Question | Authoritative component |
|---|---|
| Is the incident open, mitigated or resolved? | Incident Management |
| Which investigation task is running? | Workflow coordinator |
| Was the repair approved? | Approval Manager |
| Did the external action execute? | Trusted Executor / Dispatcher execution ledger (v1, D-14) |
| Has service health recovered? | Recovery Verifier |

A completed workflow does not by itself mean the incident is resolved.

### Records owned (Q6.8 and Part B contracts)

| Component | Owns | Credentials it may hold | Must not hold |
|---|---|---|---|
| Incident Management | Incident identity, metadata, lifecycle state | Application DB (own tables) | Model or production credentials |
| Workflow coordinator | Durable execution progress and history | Workflow store | Collector, analysis, signing or production credentials |
| Evidence collector | Evidence metadata, artifact references | Scoped read-only, on-behalf-of | Model access, signing keys, write capability |
| Knowledge Retrieval | Knowledge catalog, index metadata, ingestion state | Document-source read | Unrestricted access |
| Investigation Agent | Hypotheses, diagnosis proposals | None (calls the gateway) | Any credential |
| Model Gateway | Provider configuration, routing, usage records | Provider API keys | Production credentials |
| Diagnosis Evaluator | Assessment records | Evidence read interface | Approval authority |
| Repair Verifier | Verification jobs, attestations | Sandbox launch, verifier signing key | Production, provider or approval keys |
| Approval Manager | Approval requests and decisions | Approval signing key | Patch or execution capability |
| Trusted Executor / Dispatcher (v1, D-14) | Execution ledger, reconciliation state | Scoped production write | Approval issuance |
| Recovery Verifier | Recovery verification records | Read-only health | Production write |
| Artifact Store | Artifact bytes and metadata | Object store | — |
| Audit | Append-only consequential history | Append-only store | Investigation or approval decisions |

## 6.7 Trust boundaries

**Answers:** Q6.3, Q6.37–Q6.39. This section builds on A5 §5.4.

### Identifying boundaries (Q6.39)

A boundary exists wherever data, execution control or authority crosses between components with different security assumptions. Each component is scored on five questions:
1. **Input trust:** can attacker-controlled data reach it?
2. **Execution capability:** can it run arbitrary code or commands?
3. **Credential authority:** what can its credentials reach or change?
4. **Data sensitivity:** does it handle secrets, customer data, approvals or security records?
5. **Blast radius:** what happens if it is compromised?

Components with materially different answers get separate boundaries.

| Zone | Components | Controls |
|---|---|---|
| Z0 External input | Engineers, monitoring, external telemetry | All input potentially hostile; authenticate where applicable |
| Z1 Intake / control | API, identity, policy | AuthN, authZ, schema validation, rate limits, scope pinning |
| Z2 Investigation | Agent, evidence collection, gateway | Scoped tools, prompt-data separation, output validation, restricted identities |
| Z3 Inference | External model providers | Data minimization, redaction, approved providers, controlled egress |
| Z4 Untrusted compute | Generated code, sandbox | Strong isolation (microVM), limits, no network, no secrets |
| Z5 Approval | Approval service, signing | Human authorization, scope checks, action binding, expiry, revocation |
| Z6 Protected data | Databases, audit, secrets | Restricted roles, encryption, integrity, access logging, recovery |
| Z7 Privileged execution | Dispatcher (v1: `deploy_artifact` only, D-14) | Typed actions, independent validation, idempotency, scoped credentials |
| Z8 Production | Target applications and infrastructure | Target-side permissions, conditional operations, change auditing |

These are security classifications, not nine networks or nine services.

### Three kinds of boundary (Q6.38)

| Boundary | Drawn as | Enforced by | Question it answers |
|---|---|---|---|
| Module | Solid box inside a unit | Import rules, architecture tests in CI | Who may call whom in the code? |
| Deployment unit | Dashed box | Separate image, workload identity, per-unit DB role, network policy, resource limits | Which credentials and fate does this code share? |
| Account / network | Larger dashed zone | IAM, segmentation, account policy, separate keys | How far can a compromise or outage spread? |

- **Import rules:** they stop accidental violations, not a compromised process.
- **Containers:** separate Docker containers that share privileged host access, credentials or mounts are not a security boundary.
- **Testing each boundary:** each one is tested with architecture, crash, credential-matrix, unauthorized read/write, connectivity and egress, adversarial sandbox, tampering/replay and cross-account tests.

### Diagram D — Sandbox, approval and dispatcher (Q6.37)

```mermaid
flowchart LR
    subgraph Z4["Z4 Untrusted compute"]
        SBX["Sandbox<br/>generated code"]
    end
    subgraph Z5a["Trusted verification"]
        VER["Verifier<br/>reproduces + signs attestation"]
    end
    subgraph Z5["Z5 Approval"]
        APP{{"Approval service<br/>signs approval bound to action hash"}}
    end
    HUM["Human approver<br/>step-up MFA"]
    subgraph Z7["Z7 Privileged execution"]
        DSP["Trusted dispatcher · v1: deploy_artifact only (D-14)<br/>fetches records by ID · recomputes hash"]
    end
    SBX -->|"bounded output = untrusted claim"| VER
    VER -->|"valid, unexpired, hash-bound attestation"| APP
    HUM -->|decision| APP
    APP -->|"action ID, never a command"| DSP
    SBX -. "NO PATH · network policy + identity" .-x DSP
    SBX -. "NO PATH" .-x APP

    classDef untrusted fill:#fdeee4,stroke:#c2410c,color:#16202a
    classDef later fill:#f3f5f7,stroke:#93a0ad,stroke-dasharray:4 3,color:#5b6876
    class SBX untrusted
```

Each arrow is a hand-off of authority backed by a different kind of evidence, not a request.
- **No path from the sandbox:** it has no route to the approval service, the dispatcher or the signing keys. This is enforced by network policy and identity.
- **The dispatcher trusts nothing upstream:** it fetches the signed records by ID and re-verifies them itself (A5 SC-23).

## 6.8 Alternatives and trade-offs

**Answers:** Q6.5, Q6.23–Q6.33

| Decision | Chosen | Main alternative | Trade-off accepted |
|---|---|---|---|
| Architecture style (Q6.5–Q6.7) | Modular monolith + entrypoints | Service per module | Microservices bring network failures, latency, distributed consistency, partial failures, deployment coordination, more identities and pipelines, cost. Monolith needs CI-enforced boundaries |
| Background execution (Q6.23) | Temporal | FastAPI BackgroundTasks | BackgroundTasks don't survive restarts, keep no steps, can't wait durably. Temporal adds a cluster and determinism rules |
| Workflow engine (Q6.26) | Temporal | Hand-built state machine on PostgreSQL | Fewer dependencies vs subtle timer/lease/recovery bugs |
| Database (Q6.24) | PostgreSQL | MySQL / document store | Single-writer scaling limits accepted at this volume |
| Migrations (Q6.25) | Alembic, one job | Auto-migrate at start-up | Autogenerate output needs human review |
| Providers (Q6.27–Q6.28) | Thin adapters over official SDKs | LiteLLM / LangChain | Some duplication per provider; no second orchestration framework |
| Retrieval (Q6.29) | BM25 | Vector / hybrid | Weaker on synonyms; simpler, explainable, no embeddings |
| Sandbox (Q6.30) | microVM; gVisor tier 1; gated managed fallback | Hardened plain containers | Medium operating burden (KVM, image pipeline) vs shared-kernel escape risk. "Relaxing isolation later is easy; tightening it after an incident is not" |
| Observability (Q6.31) | OTel + Prometheus + Grafana | Managed service | Self-hosting effort vs data-handling and cost (U6-5) |
| Local dev (Q6.32) | Compose + real PostgreSQL + fakes | Shared cloud dev / local Kubernetes | Fakes need maintenance and conformance tests |
| Infrastructure (Q6.33) | Defer Kubernetes, Kafka, mesh, vector DB, etc. | Adopt early | Capabilities still required; only the tools are deferred |

---

## Decisions recorded while building this artifact

| ID | Conflict / question | Decision |
|---|---|---|
| D-1 | Deployment layout differs across answers: Q6.5 (6–8 services), Q6.7 (modular monolith, few entrypoints), Q6.38 (DU-01–DU-08, relay and recovery may share a process in v1), Q6.20 (recovery inside the approval+verification unit). Group: modular monolith. | Modular monolith in one codebase (ADR-023). DU-01–DU-08 listed as **proposed runtime roles**. **v1 packing left open (U6-1).** |
| D-2 | Q6.3/Q6.5/Q6.8/Q6.19 make the Trusted Dispatcher the sole production writer; Q6.20 lets the recovery verifier trigger rollback without a human. A4 D-1, A5 D-1 and A1 (human approves rollback) say platform execution is later phase. | Applied A5 D-1: dispatcher (DU-07) and automatic rollback are **later phase**. v1: hand-off to the CI/release process, where a human applies the change (group Q6.19: "hand over to CI pipeline"). **Amended by D-14.** |
| D-3 | Sandbox isolation (A5 U5-1). | **Q6.30 accepted for v1**: microVM per job, gVisor only for tier-1 jobs, gated managed sandbox as fallback, no plain containers. Closes the sandbox part of A5 U5-1. |
| D-4 | Q6.29 contradicts itself (PostgreSQL full-text vs BM25). | **BM25 in-process, SQLite FTS5 as persistent option.** PostgreSQL FTS not used. |
| D-5 | Providers: candidate stack "Claude and Tinker"; A2 D-6 Claude, ChatGPT + Tinker; Q6.27 Claude primary, OpenAI secondary, Tinker conditional. | **Claude and ChatGPT for main tasks; primary/secondary decided later (U6-6); Tinker lower priority.** Consistent with A2 D-6; A2 not edited. Deterministic fixture adapter for tests (Q6.27). |
| D-6 | A2 D-1 left the language open; Layer 6 assumes Python. | **Python.** A2 D-1 updated (A2 D-11). |
| D-7 | Q6.2 targets the synchronous path at "under 1–2 s"; A4 NFR-P1 sets p95 ≤ 500 ms, p99 ≤ 1.5 s. | **A4 NFR-P1 governs.** |
| D-8 | Q6.24 allows SQLite for local dev and tests; Q6.32 says real PostgreSQL locally. | **PostgreSQL locally (Q6.32).** SQLite only as the BM25 index store (D-4). |
| D-9 | Two repository layouts (Q6.6 vs Q6.23). | **Left open (U6-2).** |
| D-10 | Component ownership: answers give authority and data ownership; ADRs name "Backend Engineer". | 6.6 shows **authority and data ownership only**. ADR owners = Deepika. |
| D-11 | ADR numbering: A2 uses ADR-001–007; answers use ADR-6-xxx. | **Continue at ADR-008.** A6 records the status of ADR-001–007. |
| D-12 | Recovery verdict names in Q6.20 (RECOVERY_VERIFIED, RECOVERY_FAILED, PARTIAL_RECOVERY, RECOVERY_INCONCLUSIVE, REGRESSION_DETECTED) differ from A7 Q7.13. | **A7 names used** (A7 D-15): RECOVERED, PARTIALLY_RECOVERED, NOT_RECOVERED, REGRESSION_DETECTED, INCONCLUSIVE. **Amended by D-15.** |
| D-13 | Q6.21 keeps all artifact bytes out of the database; A7 Q7.17 stores small immutable artifacts in PostgreSQL BYTEA. | **A7 D-16 applies**: small artifacts in BYTEA, large in object storage, behind one storage adapter; size threshold set at build time. |
| D-14 | Layer 11 (A11 D-1, D-2, D-16) brings the Trusted Dispatcher into v1 and removes the human release path. | **Amended after L11:** DU-07 is v1 for `deploy_artifact` only, after human approval. Automatic rollback and other catalog actions stay later phase. Diagrams A–D updated. Amends D-2. (Deepika, 2026-12-18) |
| D-15 | Layer 11 (A11 D-6) sets recovery verdict names from Q11.88. | **Amended after L11:** verdicts are **VERIFIED, FAILED, INCONCLUSIVE**. Partial recovery and regression count as FAILED. Amends D-12. (Deepika, 2026-12-18) |

## Assumptions (provisional)

| ID | Assumption | Owner | Validate when | Section |
|---|---|---|---|---|
| A6-1 | The hosting environment offers hardware virtualization (bare metal or nested) for microVMs; otherwise the gated managed sandbox applies (Q6.30 asks to verify at selection) | Deepika | Hosting selection | 6.4 (ADR-016) |
| A6-2 | Temporal meets the workflow needs (Q6.26 "subject to proof of concept") | Deepika | Temporal proof of concept | 6.4 (ADR-013) |
| A6-3 | A common codebase with coordinated schema evolution is acceptable, and runtime roles can be configured independently (stated as provisional in Q6.8) | Deepika | First multi-entrypoint deployment | 6.2 |

## Unknowns (open)

| ID | Unknown | Owner | Blocks |
|---|---|---|---|
| U6-1 | v1 packing of DU-01–DU-08: which roles share a process. The answers differ: Q6.3/Q6.5 keep the collector and analysis apart; Q6.38 puts both in DU-03 | Deepika | L13 milestones, L11 |
| U6-2 | Repository layout: Q6.6 vs Q6.23 | Deepika | L13 M0 |
| U6-3 | Temporal self-hosted vs Temporal Cloud (data-handling terms, cost) | Deepika | U2-1 budget |
| U6-4 | Managed PostgreSQL HA settings (synchronous multi-zone replication, point-in-time recovery) | Deepika | U2-1 budget, L12 |
| U6-5 | Observability backend: self-hosted vs managed service; must be in an independent failure domain | Deepika | U2-1 budget |
| U6-6 | Which of Claude and ChatGPT is primary and which is secondary | Deepika | Provider evaluation on Incidents A, B, C |

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| Platform execution and auto-rollback | A1 §1.5, A4 D-1, A5 D-1 | D-2: later phase; dispatcher amended by D-14 (v1, `deploy_artifact` only); auto-rollback still later phase |
| Sandbox tier open | A5 U5-1 | D-3: microVM (Q6.30) |
| Language open | A2 D-1 | D-6: Python; A2 updated |
| Providers | A2 D-6 | D-5: consistent |
| Intake latency | A4 NFR-P1 | D-7: NFR-P1 governs |
| Credentials for evidence | A5 D-3 | Consistent: on-behalf-of in DU-03 |
| Large payloads to object storage | A4 FR-008 | Consistent (ADR-022) |
| Fallback provider only if data policy allows | A2 D-9 | Consistent (model gateway, Q6.12) |
| CLI + API + optional thin view | A2 D-5 | Consistent: large custom frontend deferred (Q6.33) |
| Kubernetes | A2 ADR-004, A2-10 | Consistent: deferred |
| Human confirms closure | A1 D-3 | Consistent: workflow completion ≠ resolution |
| Diagnosis outcomes incl. inconclusive | A4 FR-012 | Consistent (Q6.15) |

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (39) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(none recorded)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
