# Artifact 2 — Scope and Constraints Document

**Layer:** L02 · Scope and Constraints
**Central question:** What are we allowed to build?
**Built from:** [A1 — Product Requirements Document](../L01-problem-discovery/artifact-01-prd.md)
**Sources:** `inputs/conversation_log.docx` (final answers, Q2.1–Q2.23), `inputs/group_discussion_layer2.docx` (raw team thinking)
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-17

> **Amended after L11 (2026-12-18, A11 D-1, D-2, D-16).** The non-goal "production write access for the platform" is lifted for one action: a separate Trusted Dispatcher deploys an approved build (`deploy_artifact`) in v1, only after human approval. The worker, the model and the sandbox still have no production write access. See D-12.

> **Amended (2026-12-18, consistency pass for the AISRE System Design v0.1).** The §2.3 endpoint list is superseded by A7 §7.4; the §2.4 50 / 80 / 100% spend steps are superseded by A4 NFR-006. See D-13.

> **Layer rule (worksheet):** constraints come before technology. Set the boundaries, budgets and assumptions before choosing any tool. Where the log names a product, this artifact keeps only the products the worksheet's own questions name (PostgreSQL in Q2.21, Kubernetes in Q2.9) and records them as **provisional**. Every other product name is replaced by the role it plays, and final selection happens in Layer 6 (Q6.23–Q6.33, the candidate-stack ADRs).

## Section tracker

| Required section | Questions answered | Done |
|---|---|---|
| 2.1 Supported environments | Q2.1, Q2.3, Q2.4, Q2.5, Q2.6 | ☑ |
| 2.2 Supported application types | Q2.2, Q2.7 | ☑ |
| 2.3 Deployment boundaries | Q2.8, Q2.9, Q2.10, Q2.13, Q2.14 | ☑ |
| 2.4 Budget constraints | Q2.15, Q2.16, Q2.17, Q2.18 | ☑ |
| 2.5 Provider assumptions | Q2.11, Q2.12, Q2.19 | ☑ |
| 2.6 Explicit non-goals | Q2.8, Q2.9, Q2.10, Q2.11, Q2.12, Q2.13 | ☑ |
| 2.7 Unresolved dependencies | Q2.20, Q2.21, Q2.22, Q2.23 | ☑ |

All 23 questions map to at least one section.

---

## Diagram A — v1 scope and trust boundaries (Q2.1, Q2.4–Q2.6, Q2.8–Q2.14)

```mermaid
flowchart TB
    ENG["Engineers"] --> IFACE["CLI + HTTP API<br/>optional thin read-only view"]
    subgraph ORG["One engineering organization · single tenant, tenant-ready"]
        subgraph PLAT["AI SRE platform · modular monolith, containerized"]
            API["API process"] --> WK["Worker process<br/>async investigations"]
            API --> DB[("Incident store<br/>provisional: PostgreSQL")]
            WK --> DB
            WK --> GW["Model gateway"]
            WK --> POL["Execution policy check<br/>independent of model"]
        end
        subgraph SRC["Existing systems · READ-ONLY access"]
            OBS["Logs · metrics · traces · alerts"]
            DEP["Deploy history · source repo"]
            CAT["Service catalog · ownership"]
        end
        subgraph SBX["Disposable sandbox · no prod credentials · auto-destroyed"]
            T["Apply repair + run tests"]
        end
        PR["Validation report + patch<br/>as change request"]
        HUM{{"Human review + approval"}}
        DSP["Trusted Dispatcher · v1 (D-12)<br/>deploy_artifact only, after approval"]
        PROD["Production"]
    end
    IFACE --> API
    SRC -->|"alerts + deploy events"| API
    WK -->|"read only"| SRC
    POL --> T --> PR --> HUM
    GW --> LLM["Model providers<br/>Claude · ChatGPT · open-source via Tinker"]
    HUM -->|"approved"| DSP -->|"deploy_artifact"| PROD
    WK -. "NO write access" .-x PROD
    T -. "network blocked" .-x PROD

    classDef ro fill:#e5f4ea,stroke:#15803d,color:#16202a
    classDef danger fill:#fdeee4,stroke:#c2410c,color:#16202a
    class OBS,DEP,CAT ro
    class PROD,HUM danger
```

## Diagram B — Model-provider outage behaviour (Q2.19)

```mermaid
flowchart TD
    C["Model call"] --> OK{"Response within<br/>task timeout?"}
    OK -->|yes| N["Continue investigation"]
    OK -->|no| R["Retry: exponential backoff + jitter<br/>bounded attempts"]
    R -->|recovered| N
    R -->|repeated failure| CB["Circuit breaker OPEN<br/>stop calling this provider"]
    CB --> FB{"Pre-tested fallback provider<br/>AND data policy allows it?"}
    FB -->|yes| N
    FB -->|no| DEG["Degraded mode<br/>keep ingesting, collecting evidence,<br/>rule-based correlation, notifying"]
    DEG --> SAVE["Persist state:<br/>evidence, completed stages,<br/>hypotheses, pending tasks"]
    SAVE --> REP["Partial report:<br/>facts + 'AI analysis unavailable'"]
    REP --> SEV{"Critical incident?"}
    SEV -->|yes| ESC(["Page on-call now<br/>never wait on the model"])
    SEV -->|no| WAIT["Queue for resume"]
    CB -. "half-open probe succeeds" .-> RES["Resume from last<br/>completed stage"]
    WAIT --> RES
```

---

## 2.1 Supported environments

**Answers:** Q2.1, Q2.3, Q2.4, Q2.5, Q2.6

**Tenancy (Q2.1)**
- v1 serves **one engineering organization** (single tenant).
- v1 is **tenant-ready**: an organization identifier exists in the data model from day one, so multi-tenancy later is not a rewrite (see 2.3 and 2.6).

**Infrastructure (Q2.3)**

| Environment | v1 position | Reason |
|---|---|---|
| The environment hosting the reference Python app | **Supported** | The reference scenario must work end to end |
| Private / on-premises | Supported **if the pilot org runs there** | Needed for internal or restricted apps. Group view: sensitive data (payments, legal) stays on private infrastructure |
| Hybrid | Supported **by design** (connector interface), not tested in v1 | Real organizations spread services across environments |
| Multiple cloud providers | Later, on demand | Avoids unneeded integrations |
| Edge / specialized | Later | Specialized operational needs |

**Integration with existing monitoring (Q2.4)**
- **Integrate with what already exists. Don't duplicate it.** All integrations go through one integration layer that the platform owns.
- Three ways data comes in:
  - **APIs**: fetch on demand.
  - **Webhooks**: alerts arrive automatically.
  - **Event ingestion**: a continuous feed of important events.
- Normalized evidence keeps its source, timestamp, service, environment and a reference back to the original record. Normalizing must not destroy the original context: an engineer can always open the source tool and see the raw evidence.

**Data access permissions (Q2.5): least privilege, read-only**

| Source | Permission | Why |
|---|---|---|
| Logs | Read / search, filter by service, environment and time | Exceptions, stack traces, correlation IDs |
| Metrics | Query, including history | Abnormal resource use and performance |
| Traces | Read spans, durations, errors, parent–child links | Follow requests across services |
| Alerts | Receive notifications, read metadata and severity | Detect and understand incidents |
| Deployment systems | Read deployment history | Identify recent changes |
| Source repositories | Read code and commits | Inspect potentially faulty code |
| Service catalog | Read ownership and dependencies | Affected services and responsible team (A1 UC-7) |

**Credentials (updated by A5 D-3):** the agent reads these sources with the **requester's delegated (on-behalf-of), read-only, short-lived credentials**, scoped to the incident's pinned scope and minted by the tool gateway. Never a shared agent account (A5 §5.6, SC-13).

**Not granted in v1:**
- deleting logs or monitoring data,
- changing monitoring config,
- changing production infrastructure,
- deploying applications,
- modifying databases.

These match A1's hard prohibitions.

**Deployment history and source access (Q2.6)**
- **From source control:**
  - commits, pull requests, commit messages and diffs,
  - branch and merge history,
  - repository ownership,
  - release tags.
- **From the release / deployment system:**
  - deploy time, version and the commit SHA it maps to,
  - build and test results,
  - deploy status (succeeded, failed, rolled back),
  - environment,
  - configuration changes,
  - who started the deploy,
  - rollback history.
- **How the data arrives:** APIs on demand, plus deploy events pushed to the platform. The events keep a live deployment timeline.
- **How correlation works (reference scenario):**
  1. Identify the service and when the failure started.
  2. List the deploys before it.
  3. Pull the commit and diff for each.
  4. Match the changes against runtime evidence, e.g. `Missing configuration value` errors in the logs.
  5. Form a **hypothesis**: the deploy is a strong candidate.
  6. Still check whether the config changed on its own, whether every instance got the new version, and whether another dependency is to blame.
- The group also listed **saved history and provenance**: evidence and past changes are kept with their origin (consistent with A1 §1.3).

## 2.2 Supported application types

**Answers:** Q2.2, Q2.7

**Languages (Q2.2)**
- **Not chosen yet. This is an open decision** (D-1). Note: the reference scenario is a Python web app.
- The language will be chosen on four criteria:
  - how many services use it,
  - how critical those services are to the business,
  - how often they have incidents,
  - whether the teams actively maintain them.
- "Supporting a language" means more than reading its code. The platform must understand the language-specific information needed to investigate and resolve incidents.
- Group view: the most used language, Python.

**Data the platform is built and tested on (Q2.7): synthetic first, with a hard boundary**

| Use | Synthetic fixtures / staging fault injection | Real incidents |
|---|---|---|
| Development, regression tests, adversarial cases, demo, load tests | ✅ | ❌ |
| Validation and **effectiveness claims** | ❌ | ✅ replayed in place, read-only, in a controlled environment |

- **Prohibited:**
  - effectiveness claims based on synthetic data,
  - mixing synthetic and real results,
  - raw real data on developer machines,
  - picking which incidents to report after seeing the results.
- **Why synthetic first:** safety and privacy, reproducibility, and evaluation that can be measured.

## 2.3 Deployment boundaries

**Answers:** Q2.7, Q2.8, Q2.9, Q2.10, Q2.13, Q2.14

**Interface (Q2.8)**
- **The HTTP API is the product. The CLI is a client of it.**
- One thin, **read-only** rendered view is allowed for people who won't use a terminal. A sophisticated dashboard is deferred.
- v1 endpoints:
  - `POST /incidents`
  - `POST /incidents/{id}/investigate`
  - `GET /incidents/{id}`
  - `GET /incidents/{id}/evidence`
  - `GET /incidents/{id}/report`
  - `POST /incidents/{id}/recommendations`
  - `POST /incidents/{id}/verify`
  - `GET /incidents/{id}/timeline`
- Exact contracts are defined in Layer 7. **Superseded (D-13):** the v1 API is the one in A7 §7.4, under `/api/v1/`; the list above is the Layer 2 sketch.
- Required in v1 even without a dashboard:
  - authentication and access control by role,
  - audit logs,
  - error handling,
  - human approval for risky actions.
- How the interface grows: CLI + API → basic web view (incident list, details, evidence, recommendations, recovery status) → advanced dashboard. Build each step only when users actually need it.

**Runtime and deployment (Q2.9)**
- **v1 runs on a single VM or a managed container service. No Kubernetes.**
- The workload doesn't need orchestration yet:
  - 5–10 users,
  - a few investigations a day,
  - one API,
  - a small number of workers,
  - one database.
- Kubernetes would add cluster, networking, manifest, autoscaling, secrets and security work for a small team.
- **Containerize from the start**, so a later move to Kubernetes is cheap.
- Signals to revisit:
  - many workers that need to scale independently,
  - several services with high-availability needs,
  - multiple teams and environments,
  - complex rollout requirements.

**Code structure (Q2.10)**
- **One modular monolith**: a single deployable backend.
- Internal modules:
  - incident management,
  - alert processing,
  - evidence collection,
  - root-cause analysis,
  - remediation planning,
  - recovery verification.
- Modules call each other in-process, not over the network. Each has a clear interface.
- **Separate processes ≠ microservices.** The API and the investigation worker run as separate processes from the same codebase.
- Pull a module out into its own service only when it has a measured need:
  - evidence collection, if query volume grows,
  - AI investigation, if it needs its own compute,
  - alert processing, if event volume is high,
  - remediation, if it needs stricter security isolation,
  - verification, if it needs its own scheduling.

**Multi-tenancy boundary (Q2.13)**
- **Not built in v1. Designed for.**
- Every tenant-owned record carries an organization ID.
- That ID comes from the **authenticated context, never from user input**.
- Isolation is enforced in the backend and in the database. The AI model is **never** trusted to enforce tenant isolation.
- When multi-tenancy is built, it adds:
  - tenant identification and data isolation,
  - per-organization users, roles and SSO,
  - per-tenant credentials, stored encrypted, rotatable, scoped and audited,
  - tenant-aware search and AI context (indexes, embeddings, prompts, caches, fine-tuning data),
  - per-tenant configuration, rate limits and quotas (to stop one tenant starving the others),
  - the tenant lifecycle: create, suspend, export, delete.
- Starting point for the data: one shared database with tenant-aware tables. Large or regulated tenants can move to dedicated databases later.

**Execution boundary (Q2.14)**
- **AI-generated repairs run only in a disposable sandbox. The sandbox never reaches production.**
- Sandbox contents: a copy of the code, its dependencies, a temporary config, a throwaway test database, simulated external services, and test data.
- Isolation layers:
  1. **Compute:** its own compute with CPU, memory and time limits.
  2. **Database:** its own temporary database, **never** the production one.
  3. **Credentials:** short-lived sandbox-only credentials. No production database, cloud, cluster or deploy credentials, and no org-wide admin tokens.
  4. **Network:** allowlisted only. Production endpoints are blocked.
  5. **Lifetime:** automatically destroyed after a time limit or when validation finishes.
- The **execution policy check runs independently of the model**. If the model proposes an unsafe command, the infrastructure rejects it.
- A sandbox run produces a **reviewable output**: a validation report, the patch, and logs, sent as a change request for an engineer to review.
- The report says "passed sandbox validation", **not** "verified in production". This matches A1: a human approves the change, the Trusted Dispatcher deploys exactly the approved build (D-12), and recovery is verified independently.
- Group view: test in isolation, and move to production only if it succeeds.

**Data boundary (Q2.7):** see 2.2. Real incident data never leaves the controlled environment.

## 2.4 Budget constraints

**Answers:** Q2.15, Q2.16, Q2.17, Q2.18

> All figures below are **illustrative planning numbers from the log, marked provisional**. None of them is a measured value or a current provider price.

**Infrastructure ceiling (Q2.15)**
- Set an explicit monthly ceiling, split by category, with alerts at **70%, 85% and 100%**.
- Example from the log: **$500/month**:
  - compute $100,
  - database $75,
  - storage and backups $25,
  - LLM usage $150,
  - monitoring and networking $50,
  - contingency $100.
- Use managed services and the organization's existing tools first: monitoring, logging, CI/CD, cloud accounts.
- **Defer** Kubernetes, dedicated GPUs, microservices, distributed databases and large-scale streaming until a *measured* bottleneck justifies them.
- Track:
  - monthly cost,
  - cost per investigation,
  - LLM cost per incident,
  - compute utilization,
  - storage growth,
  - integration API usage,
  - cost per active engineer.
- Retention policies stop logs, temp files and sandboxes from piling up.

**Model spend per incident (Q2.16)**
- Per call: `cost = (input tokens / 1M) × input price + (output tokens / 1M) × output price`. An incident's cost is the sum of its calls.
- Target per incident = monthly model budget ÷ expected incidents. Example: $300 ÷ 200 = **$1.50 average**. See Decision D-3 for the clash with the $150 LLM line in Q2.15.
- Budget by severity (illustrative):

| Severity | Example | Target per incident |
|---|---|---|
| Low | Minor app error | $0.25–0.50 |
| Medium | API errors affecting some users | $0.50–1.50 |
| High | Payment service outage | $1.50–3.00 |
| Critical | Multiple services down | $3.00–5.00 |

- **Keep model calls down:**
  - Collect evidence without the model where possible. A typical run is about 3 calls: summary → root-cause analysis → remediation recommendation.
  - Verification uses deterministic checks first.
  - Route models by task: rules or small models for classification and summarizing, a stronger model only for complex root-cause analysis.
- **The platform enforces spending limits. The agent does not police itself:**
  - maximum tokens, calls and retries per incident,
  - per-severity caps and a maximum duration,
  - at 50% of budget: continue,
  - at 80%: prioritize the remaining tasks,
  - at 100%: stop optional calls and write up findings,
  - **Superseded (D-13):** the enforced order is A4 NFR-006 (50% warn → 70% cheaper model → 85% stop optional work → soft limit: human → hard limit: stop).
  - budget exhausted with the cause still unclear: **escalate**.
- The platform never claims a root cause because the money ran out, and never silently stops a critical investigation.
- Judge cost against quality: **cost per *successful* investigation = total model spend ÷ number of successful investigations**.

**Concurrent incidents (Q2.17)**
- Sizing rule: `required concurrency = incident arrival rate × average investigation time`.
- **Provisional v1 target:**
  - 5–10 investigations running normally,
  - up to 30 in a burst,
  - anything beyond that queued by priority,
  - capacity reserved for critical incidents.
- See Decision D-2: the group proposed 3–5.
- How the platform keeps up:
  - Investigations are asynchronous, through priority queues (P0 critical → P3 low). Alerts are deduplicated and related ones grouped into one incident.
  - Backpressure when the queue is overloaded. Per-incident limits on model calls and tokens. Rate limits on integrations. No retry storms.
  - Group view: if a P0 arrives and capacity is full, pause low-priority investigations and restart them later.
- Adding workers does **not** add LLM capacity. Provider rate limits and tokens-per-minute caps still apply.
- Measure:
  - active investigations, queue wait and queue depth,
  - worker utilization,
  - LLM rate-limit errors,
  - failure rate,
  - P95 investigation time.

**Investigation time limit (Q2.18)**
- Time budget by severity (provisional):

| Priority | Example | Time to first findings |
|---|---|---|
| P0 | Payment service down | 2–5 min |
| P1 | Several APIs returning errors | 5–10 min |
| P2 | Higher latency in one service | 10–15 min |
| P3 | Minor issue | 15–20 min |

- A P0 needs **fast first findings**. Deeper analysis can continue in the background.
- Each stage has its own budget. Example for a 10-minute run:
  - understand the incident: 1 min,
  - collect evidence: 3 min,
  - correlate: 2 min,
  - root-cause analysis: 3 min,
  - write the report: 1 min.
- Stop conditions:

| Condition | What happens |
|---|---|
| Enough evidence | Findings and recommendations |
| Time budget used up | Partial report, then escalate |
| Evidence unavailable | Explain what's missing, continue only if it helps |
| No progress (3 steps with no new evidence and no change in confidence) | Stop and hand to a human |

- The API returns an investigation ID straight away. Work runs in workers.
- Status moves through: queued → collecting evidence → evaluating hypotheses → report available → awaiting engineer / escalated.
- Loop guards:
  - limits on calls, tokens, tool use and retries,
  - duplicate-evidence detection,
  - tracking of rejected hypotheses,
  - human takeover.
- **The investigation timeline is not the incident timeline.** An investigation can finish while the incident stays open. A timer running out never closes an incident (consistent with A1 D-3).
- Group view: build first, measure on real incidents, then set the timeout.

## 2.5 Provider assumptions

**Answers:** Q2.11, Q2.12, Q2.19

**No custom model in v1 (Q2.11)**
- Use an **existing foundation model**, given **engineering context** (past incidents, runbooks, postmortems, known failure patterns) and **tool integrations**.
- Escalation path, only when evaluation shows it's needed:
  1. prompt engineering,
  2. retrieval,
  3. fine-tuning (adapts an existing model),
  4. training from scratch (only if no existing model can meet a critical requirement).
- Group view: training needs datasets, infrastructure cost and many hours of training and validation. Use open-source or frontier models instead.
- **Team decision (D-6):** external managed model APIs (e.g. Claude, ChatGPT), and open-source models via Tinker. Details come in later layers.

**No GPU infrastructure in v1 (Q2.12)**
- Most of the workload needs no GPU at all: log, metric and trace queries, metadata processing, and calls to an external model API.
- What could justify owning GPUs:
  1. high, predictable AI workload,
  2. lower total cost than API usage (including operations staff, sitting idle, and redundancy),
  3. data that is not allowed to leave the organization,
  4. fine-tuning or custom models,
  5. latency or availability guarantees an external provider can't meet.
- Group view: lakhs of investigations a day, building or fine-tuning our own model, or sensitive data.
- `net benefit = current API cost − total self-hosting cost`, compared at **equal model quality and throughput**.
- Path:
  1. managed model APIs,
  2. experiments on rented cloud GPUs,
  3. dedicated GPUs once demand is predictable and utilization high,
  4. specialized model serving.
- **A model gateway sits between the platform and every provider**, so the incident workflow never depends on one vendor.

**Model provider unavailable (Q2.19).** See Diagram B.
- The model is important but **must not be a single point of failure**.
- Retries use exponential backoff with jitter and respect the provider's retry-after signal.
- A circuit breaker cycles closed → open → half-open.
- Every call has a timeout set per task. Example: 20 s.
- A **fallback provider** is used only if it was **tested in advance** (API format, capabilities, context size, tool calling, structured output) **and** the data policy allows incident data to go to it.
- In degraded mode, **everything except AI analysis keeps running**:
  - alert ingestion and incident creation,
  - evidence retrieval and rule-based correlation,
  - past-incident lookup,
  - notifications and recovery monitoring.
- Engineers get a **partial report** listing the observed facts and stating that AI analysis is unavailable.
- State is saved and the investigation **resumes from the last completed stage**.
- For critical incidents, the on-call engineer is paged straight away. Response never waits on a model.
- Test failures before going live:
  - the primary provider down,
  - both providers down,
  - rate limits,
  - slow responses,
  - bad credentials,
  - network loss,
  - recovery in the middle of an investigation.
- Group view: retry a few times, then time out, save state and progress, and report or escalate.

**Provider assumptions this layer rests on**

| ID | Assumption | Fallback if false |
|---|---|---|
| PA-1 | An external managed model can do the root-cause reasoning on our incident evidence | Retrieval → fine-tuning → custom model (Q2.11 path) |
| PA-2 | Incident data may be sent to an external model provider | Masking, private model hosting, or a different deployment |
| PA-3 | The provider supports tool calling, structured output and enough context | A different model or provider. Redesign the workflow |
| PA-4 | Provider pricing keeps the per-incident budget sustainable | Model routing, caching, self-hosting evaluation |
| PA-5 | The provider is available enough, and failure falls back to degraded mode | Gateway + tested fallback provider |

## 2.6 Explicit non-goals

**Answers:** Q2.8, Q2.9, Q2.10, Q2.11, Q2.12, Q2.13

Not in v1. Each item has a trigger for when to revisit it.

| Non-goal for v1 | Revisit when |
|---|---|
| Multiple independent organizations (multi-tenant operation) | A second organization is committed. The data model is already tenant-ready |
| Multi-cloud and edge environments | Pilot demand |
| A sophisticated dashboard | Users actually need visual monitoring or collaboration |
| Kubernetes | Measured need for orchestration, independent scaling or high availability |
| Microservices | A module has a measured independent scaling, deployment or security need |
| Training a custom model | Evaluation shows existing models can't meet a critical requirement |
| Owning GPU infrastructure | Cost, control or latency case is proven at equal quality |
| Production write access for the platform, beyond `deploy_artifact` | A1 trust ladder widens "approved execution". **Amended (D-12):** approved `deploy_artifact` through the Trusted Dispatcher is in v1 |
| Effectiveness claims from synthetic data | Never |

Carried over from A1: no autonomous production remediation, no deploys without human approval, no automatic rollback (A1 D-7), and nothing on the hard-prohibition list.

## 2.7 Unresolved dependencies

**Answers:** Q2.20, Q2.21, Q2.22, Q2.23

**Telling fixed requirements from assumptions (Q2.20)**

| Test | Fixed requirement | Assumption |
|---|---|---|
| **Source** | External, documented, owned: contract, regulation, signed budget, provider terms, approved PRD statement | Comes from inside the team ("we think…") |
| **Consequence if false** | We break an agreement or a legal duty | We change the design |
| **Verifiable by** | Checking a document | Measurement, a spike, an evaluation, or a conversation |

- Every item has one of four states: **Fixed · Validated assumption (with evidence and date) · Open assumption (with a validation plan) · Unknown**.
- An untestable statement is rewritten until it can be tested. "Fast" becomes "first finding within 3 min for P0".
- **Validation priority = impact × uncertainty.** Validate first the items that are high-impact and expensive to reverse.
- Where an item can't be validated yet, **keep the design reversible**:
  - model access behind a swappable interface,
  - a tenant ID in the data model,
  - containerized deployment,
  - configuration kept outside the code.
- **Promotion and demotion:** an assumption becomes validated when evidence meets a threshold agreed in advance. A "fixed" requirement is demoted if nobody can produce its source.
- The register is reviewed at every layer boundary and before any big commitment.
- Group view: fixed = incident scope, models, server, usage limit, cost. Assumption = time to solve.

**Fixed requirements v1 (each must have a named source before submission)**

| Requirement | Source |
|---|---|
| Human approval for high-risk remediation | A1 §1.5 |
| AI never runs destructive production operations | A1 §1.5 hard prohibitions |
| Every incident has an auditable history | A1 §1.3 |
| Integrate with existing monitoring | Q2.4 |
| Credentials are never exposed to the AI model | Q2.13, Q2.14 |
| Production data stays in approved infrastructure | Org security policy — **source to be confirmed** |

**Decision vs the assumption behind it (Q2.21).** Example: PostgreSQL.

| Element | Content |
|---|---|
| Decision (provisional) | Use PostgreSQL for incident records, reports, service metadata and relationships |
| Reasoning | Relational data, transactions, indexing, mature, low operational overhead |
| Assumption behind it | Incident volume, evidence size, concurrent writes and retention stay within one instance's capacity |
| Unknowns | Incidents per day, evidence size per incident, concurrent workload, how storage grows |
| Validation | Storage estimate, e.g. 100/day × 5 MB × 90 days ≈ 45 GB before indexes and backups, plus representative load tests |
| Revisit triggers | Query latency over target · write contention · storage growing faster than planned · large artifacts slowing queries · HA not met |
| First response if exceeded | Indexing, partitioning, caching, read replicas, moving raw artifacts to object storage. **Not** an automatic replacement |

The decision can be *accepted* while its assumption is still *unverified*. Each decision record links to the assumption IDs it rests on.

**Assumptions that would break the architecture if they changed (Q2.22)**

| Assumption | If it fails | Protection built in now |
|---|---|---|
| Provider availability | Investigations stall | Gateway, degraded mode, tested fallback |
| Model capabilities (tools, structured output, context size) | Workflow redesign | Gateway capability checks (L10) |
| Model cost | Unsustainable per-incident cost | Routing, token budgets, caching |
| Data may go to an external model | External API unusable | Masking, private hosting option |
| Data volume | Storage and retrieval redesign | Object storage for raw evidence, database for metadata |
| Concurrency stays small | Bottlenecks | Asynchronous queue and workers from v1 |
| Existing tools expose usable APIs | Evidence gaps | Standard connector interface, custom connectors |
| Network can reach private infrastructure | No evidence from private infrastructure | Environment-side agents, outbound-only connections |
| Services have known ownership and dependencies | Routing fails | Ownership registry (A1 UC-7) |
| Engineers will allow approved execution | Product stays advisory | Remediation designed as a separable stage |

**Most critical to validate first:**
1. Model availability and dependence on one provider.
2. Whether data may leave the organization.
3. Workload and concurrency.
4. Whether the integrations can actually supply the evidence.

Group view: the model we choose might not fit our requirements.

**How unresolved decisions are recorded (Q2.23)**
- One **decision register** (index) plus one **ADR per decision**, version-controlled with the code. Pull requests serve as the approval step.
- Every ADR contains:
  1. title,
  2. context,
  3. options considered,
  4. proposed decision,
  5. rationale and trade-offs,
  6. **one accountable owner** plus reviewers,
  7. validation criteria **agreed before the experiment**,
  8. the assumption IDs it depends on,
  9. a review date and the conditions that reopen it,
  10. status: proposed / under evaluation / accepted / rejected / superseded / deferred.
- Lifecycle: identify → set out context and alternatives → assign an owner → define validation → run experiments → decide and approve → monitor and revisit.
- Group view: requirements document, PRD, and saving state and logs at each step.

**Open decision register (from Q2.23)**

| ID | Decision area | Status | Owner | Validation / acceptance condition |
|---|---|---|---|---|
| ADR-001 | LLM provider selection | Under evaluation | Deepika | Meets agreed accuracy and latency targets on incident fixtures |
| ADR-002 | PostgreSQL vs alternative | Proposed | Deepika | Meets query-latency and storage targets under representative load |
| ADR-003 | Monolith vs microservices | Proposed (modular monolith) | Deepika | Measured independent scaling or security need |
| ADR-004 | Kubernetes vs managed containers | Unresolved (lean: managed containers) | Deepika | Measurable operational or scaling benefit |
| ADR-005 | Single vs multiple model providers | Under evaluation | Deepika | Simulated primary outage: investigation continues with acceptable degradation |
| ADR-006 | External API vs self-hosted model | Unresolved | Deepika | Cost/control/latency case at equal quality |
| ADR-007 | Production remediation permissions | Awaiting security review | Deepika | Sandbox cannot reach production credentials or infrastructure |


---

## Decisions recorded while building this artifact

All nine reviewed by the team (Deepika, 2026-12-17). D-1 and D-3 are left open.

| ID | Conflict found in the sources | Decision |
|---|---|---|
| D-1 | The final Q2.2 answer gives criteria for choosing languages but never chooses one. The group said Python. The reference scenario is a Python app. | **Left open.** The language is not chosen yet. Only the Q2.2 criteria are recorded. **Closed by D-11: Python.** |
| D-2 | Concurrency: the group said 3–5 at most. The final log says 5–10 normally and up to 30 in a burst. Q2.20 also lists "3 to 5 concurrent workflows" as an assumption. | Use the final log's figures as the **provisional design ceiling** (5–10 normal, 30 burst), but **size v1 workers for the group's 3–5** until load tests run. Both stay open assumptions (A2-3). |
| D-3 | The budget figures don't agree: Q2.15 puts **$150/month** on LLM usage. Q2.16 uses a **$300/month** model budget. | **Left open.** Both figures stay illustrative (U2-1). |
| D-4 | Workload estimates differ across answers: "a few incidents a day" (Q2.9, Q2.15), 200/month (Q2.16), 6 per minute in a spike (Q2.17), 100/day (Q2.21 storage example). | One **workload profile** is the input to every sizing decision: normal ≈ a few/day, spike = burst load-test case, 100/day = storage stress case. Real numbers come from incident history (U2-2). |
| D-5 | Dashboard: the group said "no dashboard" (Q2.15) and also "at least a minimal dashboard" (Q2.8). The final answer allows a thin read-only view. | CLI + HTTP API are the product. One thin **read-only** view is optional. No sophisticated dashboard. |
| D-6 | The group's Q2.15 list says "no model". The final answers use an external LLM API. | v1 uses external managed model APIs (e.g. Claude, ChatGPT) and can also use open-source models via Tinker. Details come in later layers. No custom model. |
| D-7 | Q2.3: the final answer rates public cloud, private and hybrid all "High", which clashes with the limited budget. | v1 is tested only in the environment hosting the reference app. Private and hybrid are supported through the connector design and validated at pilot (U2-3). |
| D-8 | Product names in the log (queues, monitoring tools, CI tools, SSO providers) break the Layer 2 rule of no tool selection. | Replaced by the role each one plays. PostgreSQL and Kubernetes are kept only where the worksheet's own question names them, and marked provisional. Selection happens in L6. |
| D-9 | Q2.19's final answer adds a fallback provider. Sending incident data to a second provider may break the data policy. | A fallback is allowed only if it is pre-tested **and** passes the data-policy check (PA-2). Revisited in L10 (Q10.39). |
| D-10 | A5 (Q5.6, Q5.13, Q5.24) requires on-behalf-of credentials; §2.1 said read-only least-privilege credentials per source. | §2.1 updated: delegated per-requester (on-behalf-of), read-only, short-lived, scoped credentials (A5 D-3). |
| D-11 | D-1 left the implementation language open. A6 (Layer 6) builds on Python throughout (FastAPI, Temporal Python SDK, uv). | **Python** chosen; closes D-1 (A6 D-6, ADR-025). |
| D-12 | Layer 11 (A11 D-1, D-2, D-16) brings platform execution into v1. | **Amended after L11:** the §2.6 non-goal "production write access for the platform" is narrowed. A separate Trusted Dispatcher may deploy an approved build (`deploy_artifact`) after human approval. Worker, model and sandbox keep no production write access (§2.3 execution boundary unchanged). (Deepika, 2026-12-18) |
| D-13 | §2.3 endpoint list and §2.4 spend steps were never updated after A7 §7.4 and A4 NFR-006. | **Marked superseded:** API per A7 §7.4 (`/api/v1/`); spend order per A4 NFR-006. No new decision. (Deepika, 2026-12-18) |

## Assumptions (provisional)

| ID | Assumption | Owner | Validate when / how | Affects |
|---|---|---|---|---|
| A2-1 | The first customer is a single organization | Deepika | Stakeholder confirmation | Tenancy (2.1) |
| A2-2 | The pilot org's critical services are mostly Python | Deepika | Service inventory by language, criticality and incident frequency | 2.2 |
| A2-3 | Concurrency of 3–5 normal, up to 30 burst | Deepika | Load test with burst alerts | 2.4 |
| A2-4 | Investigation time budgets (P0 2–5 min … P3 15–20 min) | Deepika | Run on synthetic and historical incidents. Tune by P95 | 2.4 |
| A2-5 | Per-severity model cost caps | Deepika | Pilot token and cost tracking against cost per successful investigation | 2.4 |
| A2-6 | An external managed model is good enough (PA-1) | Deepika | Benchmark on incident fixtures | 2.5 |
| A2-7 | Incident data may go to an external provider (PA-2) | Deepika | Security and compliance review | 2.5, D-9 |
| A2-8 | Existing tools expose read APIs for logs, metrics, traces, deploys and source | Deepika | Integration proof of concept | 2.1 |
| A2-9 | One PostgreSQL instance handles v1 data volume | Deepika | Storage estimate + load test | 2.7 |
| A2-10 | VM or managed containers are enough without Kubernetes | Deepika | Deploy and monitor utilization and operational effort | 2.3 |

## Unknowns (open, need an owner)

| ID | Unknown | Owner | Blocks |
|---|---|---|---|
| U2-1 | The single monthly model-budget figure ($150 vs $300) | Deepika | Per-incident caps |
| U2-2 | Real incident volume and spike profile | Deepika | Concurrency, storage, cost |
| U2-3 | Which environment(s) the pilot org runs on | Deepika | 2.1, connector priorities |
| U2-4 | Source document for "production data stays in approved infrastructure" | Deepika | Fixed-requirement status |

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| None found. Read-only access (Q2.5), sandbox-only execution with human review (Q2.14), and "investigation end ≠ incident closure" (Q2.18) are consistent with A1 §1.5 and decisions D-3 and D-4. | A1 | — |

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (23) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(none recorded in the group discussion)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
