# Artifact 12 — Reliability and Evaluation Specification

**Layer:** L12 · Reliability, Observability and Evaluation
**Central question:** How do we establish that it works under realistic failure?
**Built from:** [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md), [A4](../L04-requirements/artifact-04-requirements.md), [A10](../L10-inference-retrieval/artifact-10-inference-retrieval-spec.md), [A11](../L11-safe-remediation/artifact-11-safe-remediation-spec.md) (worksheet), plus [A1](../L01-problem-discovery/artifact-01-prd.md), [A2](../L02-scope-constraints/artifact-02-scope.md), [A5](../L05-threat-modeling/artifact-05-threat-model.md), [A6](../L06-system-architecture/artifact-06-architecture.md), [A7](../L07-data-apis-events/artifact-07-data-interface-spec.md), [A8](../L08-workflows-state-machines/artifact-08-workflow-spec.md), [A9](../L09-agent-architecture/artifact-09-agent-design.md) and their decisions
**Sources:** `inputs/conversation_log.docx` (Q12.1–Q12.83). The group discussion is used only for the conversation log.
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-18

> **Layer focus (worksheet):** building the system is not sufficient. Every claim about reliability, safety or quality must be backed by a **measurement, a denominator and a reproducible procedure**.

> **Changes to earlier artifacts made in this layer.**
> - **A4:** NFR-011 uses linked traces per stage (D-2). NFR-017 rejects new work beyond the queue cap (D-5). T-3 / T-4 recovery targets take the Q12.40 / Q12.41 values (D-10). U4-5 closed: NFR-009 in v1, NFR-010 later phase (D-11).
> - **A7:** two health endpoints added (D-1). Generic `artifact_references` table allowed for artifact pinning (D-13).
> - **A8:** new incident phase **DEGRADED** (D-9).

**Carried forward:**
- **Stack:** OpenTelemetry SDK + Collector, Prometheus + Alertmanager, Grafana, Tempo when needed (A6 ADR-017–019). Python platform (A6 ADR-025).
- **Health and metrics endpoints:** `/health/live`, `/health/ready`, `/metrics` on the internal listener (A7 D-6). Metric naming and label rules (A7 Q7.37): never IDs as labels.
- **Identity:** workflow ID `investigation-{investigation_id}` (A7 D-1); outbox → relay → workflow start (A7 §7.7).
- **States:** incident phases (A8 §8.3, plus DEGRADED from D-9), action states (A8 D-2), recovery verdicts VERIFIED / FAILED / INCONCLUSIVE (A11 D-6). Priorities P0–P3 (A4 D-2).
- **Limits already set:** concurrency ceiling 30, sized 3–5, queue 500 (A4 NFR-017); spend degradation order (A4 NFR-006, NFR-016); model-call limits (A4 NFR-013, NFR-014); approval lifetimes (A4 NFR-015); repair caps (A11 D-12); timeouts (A8 §8.5).
- **Execution safety:** the Trusted Dispatcher re-validates everything immediately before execution, single attempt, OUTCOME_UNKNOWN is never FAILED, reconciliation before any retry (A8 §8.9, A11 §11.9–§11.11).
- **Evaluation inputs:** reference incidents A, B, C (A3); retrieval evaluation with held-out split (A10 §10.13); agent loop metrics and replay of the evaluation set on every change (A9); verified recovery rather than "patch applied" (A11 §11.12).

## Section tracker

| Required section | Questions this section answers | Done |
|---|---|---|
| 12.1 Metrics catalog | Q12.1–Q12.4, Q12.6–Q12.11, Q12.16, Q12.17 | ☑ |
| 12.2 Tracing strategy | Q12.12–Q12.15, Q12.18–Q12.20 | ☑ |
| 12.3 Alert definitions | Q12.4–Q12.11, Q12.25 | ☑ |
| 12.4 Operational runbooks | Q12.5, Q12.21–Q12.27 | ☑ |
| 12.5 Failure matrix | Q12.27–Q12.33 | ☑ |
| 12.6 Backup and restoration procedure | Q12.34–Q12.45, Q12.49 | ☑ |
| 12.7 Retention policy | Q12.46–Q12.48 | ☑ |
| 12.8 Frozen evaluation suite | Q12.50–Q12.56, Q12.59–Q12.62 | ☑ |
| 12.9 Evaluation methodology | Q12.57, Q12.58, Q12.63–Q12.70 | ☑ |
| 12.10 Baseline and experiment configuration | Q12.71–Q12.80 | ☑ |
| 12.11 Promotion gates | Q12.70, Q12.81–Q12.83 | ☑ |

All 83 questions are covered.

**About the numbers in this artifact (D-4):**
- **Earlier values win.** Where an earlier artifact already sets a value, that value is used, and the Q12 example is noted.
- **New numbers are provisional starting values** (assumption A12-1), to be validated by load tests and the pilot. They are marked *(start)*.

---

## 12.1 Metrics catalog

**Answers:** Q12.1–Q12.4, Q12.6–Q12.11, Q12.16, Q12.17

### Diagram A — Self-observability and what may fail open

```mermaid
flowchart LR
    subgraph PLAT["AI SRE platform processes"]
        API["DU-01 API"]
        REL["DU-02 Outbox relay"]
        WRK["DU-03 Workers + Model Gateway"]
        VER["DU-04 / DU-08 Verifiers"]
        DSP["DU-07 Trusted Dispatcher"]
    end
    PLAT -->|"spans · metrics · logs<br/>service.type=platform"| SDK["OpenTelemetry SDK<br/>source redaction · attribute allowlist<br/>bounded async buffer"]
    SDK -->|"best effort"| COL["OTel Collector<br/>2nd redaction · queue + retry"]
    COL --> PROM["Prometheus + Alertmanager"]
    COL --> TEMPO["Tempo (traces)"]
    PROM --> GRAF["Grafana dashboards"]
    TEMPO --> GRAF
    PLAT ==>|"state changes · approvals · budget ·<br/>execution intents and outcomes · audit"| PG[("PostgreSQL<br/>authoritative records")]
    SYN["Independent synthetic monitor"] -->|"test incident → test environment<br/>no production writes"| API
    SYN -.->|"alerts if platform or telemetry is silent"| ONC["Platform on-call"]
    PROM -->|"platform alerts"| ONC

    classDef open fill:#e5f4ea,stroke:#15803d,color:#16202a
    classDef closed fill:#fdeee4,stroke:#c2410c,color:#16202a
    class SDK,COL,PROM,TEMPO,GRAF open
    class PG closed
```

**Legend:** green = may fail open (telemetry loss is tolerated and alerted); orange = fail closed (operations that need it stop).

### Self-observability model (Q12.1)

The platform is a production service with its **own SLIs, SLOs, alerts and on-call ownership**, monitored independently of the customer applications it watches.

| Mechanism | Responsibility |
|---|---|
| Metrics | Performance, failures, resource consumption |
| Structured logs | Explain individual operations and errors |
| Distributed traces | Reconstruct operations across components (§12.2) |
| Synthetic monitoring | An **independent** monitor periodically submits a test incident into a **dedicated test environment** and checks that it completes the expected workflow, with no real production change |

**Health layers:**
- **Liveness / readiness / startup:** HTTP probes (§12.4, D-1).
- **Deep health diagnostics:** an internal job, every 30–60 s *(start)*, publishes per-subsystem state as metrics and structured logs, never as a blocking HTTP response: Temporal connection, database pool utilization, per-provider model connectivity, pending-incident queue depth, rate-limit headroom.
- **Degraded state:** a critical subsystem failure (e.g. no model provider available) sets `ai_sre_platform_degraded{reason="no_available_providers"} = 1` and alerts the **platform team**, never customer-facing channels.

### Two observability domains (Q12.2)

| Dimension | Customer observability | Platform self-observability |
|---|---|---|
| Monitored system | Customer applications | AI SRE infrastructure |
| Purpose | Diagnose customer failures | Detect platform failures |
| Example metric | Checkout API error rate | Investigation worker error rate |
| Example logs | Customer application exceptions | Model Gateway exceptions |
| Ownership | Customer service team | AI SRE platform team |
| Access | Tenant-scoped | Authorized platform operators |
| Incident type | Customer incident | Platform incident |

**One instrumentation stack, one splitting attribute:** both streams use the same OpenTelemetry SDK and exporter. The resource attribute `service.type` = `platform` or `customer` drives routing, retention, access control and dashboard separation downstream.

### Infrastructure vs domain metrics (Q12.3)

- **Infrastructure:** CPU at 30%.
- **Domain:** 80 incidents waiting for investigation.
- **Why both:** a platform can show healthy CPU while completing no investigations. Monitor **business and workflow outcomes**, not only infrastructure (golden signals + workflow, financial and execution-safety signals).

### Catalog (Q12.3, Q12.16, D-3)

**Naming rules (A7 Q7.37, D-3):**
- `ai_sre_` prefix; Prometheus conventions; base units (seconds, bytes, USD).
- Counters, gauges and **histograms** (aggregatable percentiles across replicas); no summaries.
- **Bounded labels only.** Never `incident_id`, trace, request or user IDs as labels: unique IDs create unbounded series. Incident-level detail lives in PostgreSQL, logs and traces (exemplars link to traces).
- **Label values reuse earlier vocabularies:** incident `phase` = A8 phases; `action_state` = A8 D-2; `verdict` = VERIFIED / FAILED / INCONCLUSIVE (A11 D-6); `priority` = P0–P3; Python process metrics (no goroutines).
- **DB-derived gauges** (approval backlog, reserved spend, queue depth) come from **one dedicated collector** job, so replicas don't double-count (A7 Q7.37).
- **Scrape endpoint:** `GET /metrics`, internal listener only, protected.

| Component | Metric (type) | Key labels |
|---|---|---|
| **Intake API** | `ai_sre_http_requests_total` (counter), `ai_sre_http_request_duration_seconds` (histogram), `ai_sre_http_request_size_bytes` / `_response_size_bytes` (histogram), `ai_sre_incidents_accepted_total` (counter), `ai_sre_admission_rejections_total` (counter) | method, route, status_class; reason (`rate_limited`, `overload`, `quiesced`, `db_unavailable`) |
| **Incident repository** | `ai_sre_db_query_duration_seconds` (histogram), `ai_sre_db_pool_in_use` (gauge), `ai_sre_db_transaction_failures_total` (counter) | operation |
| **Transactional outbox** | `ai_sre_outbox_pending` (gauge), `ai_sre_outbox_oldest_age_seconds` (gauge), `ai_sre_outbox_delivery_failures_total` (counter) | — |
| **Incident queue** (Q12.4) | `ai_sre_incident_queue_depth` (gauge), `ai_sre_incident_queue_oldest_age_seconds` (gauge), `ai_sre_incident_queue_wait_seconds` (histogram) | priority, `wait_kind` = `capacity` / `blocked` |
| **Workflows (Temporal)** | `ai_sre_workflows_total` (counter), `ai_sre_workflow_duration_seconds` (histogram), `ai_sre_workflow_stalled_total` (counter), `ai_sre_workflow_task_schedule_delay_seconds` (histogram), `ai_sre_incident_phase_duration_seconds` (histogram) | outcome; phase |
| **Evidence Collector** | `ai_sre_evidence_collection_duration_seconds` (histogram), `ai_sre_evidence_timeouts_total`, `ai_sre_evidence_incomplete_total` (counters) | source |
| **Diagnoser** | `ai_sre_investigation_duration_seconds` (histogram), `ai_sre_diagnosis_outcomes_total` (counter) | outcome = CONCLUSIVE / LEADING_BUT_UNCERTAIN / INCONCLUSIVE / INSUFFICIENT_EVIDENCE (A7 D-13) |
| **Model Gateway** (Q12.6, Q12.7) | `ai_sre_model_requests_total` (logical requests), `ai_sre_model_provider_attempts_total` (provider attempts), `ai_sre_model_request_duration_seconds` and per-segment latency (histograms), `ai_sre_model_tokens_total`, `ai_sre_model_cost_usd_total`, `ai_sre_model_retries_total` (counters), `ai_sre_provider_circuit_state` (gauge 0 closed / 1 half-open / 2 open) | provider, model, task, outcome, error_class, streaming, token_range |
| **Budget Manager** (Q12.8) | `ai_sre_budget_limit_usd`, `_reserved_usd`, `_settled_usd`, `_uncertain_usd`, `_available_usd`, `_oldest_reservation_age_seconds` (gauges), `ai_sre_budget_rejections_total` (counter), `ai_sre_incident_cost_usd` (histogram), `ai_sre_projected_monthly_cost_usd` (gauge) | scope = incident / platform; period |
| **Approval Service** (Q12.9) | `ai_sre_approval_pending`, `ai_sre_approval_oldest_pending_age_seconds` (gauges), `ai_sre_approval_decision_duration_seconds` (histogram), `ai_sre_approvals_total` (counter), `ai_sre_approval_arrivals_total`, `ai_sre_approval_escalations_total` (counters) | priority, risk_level, outcome = approved / rejected / expired / revoked |
| **Sandbox Runner** | `ai_sre_sandbox_run_duration_seconds` (histogram), `ai_sre_sandbox_failures_total` (counter), `ai_sre_sandbox_active` (gauge), resource utilization | profile, failure_class |
| **Trusted Dispatcher** (Q12.10) | `ai_sre_action_attempts_total`, `ai_sre_action_policy_denials_total`, `ai_sre_action_unknown_outcomes_total`, `ai_sre_action_reconciliation_failures_total` (counters); `ai_sre_action_unresolved_unknown`, `ai_sre_action_oldest_unknown_age_seconds` (gauges); `ai_sre_action_reconciliation_duration_seconds`, `ai_sre_action_duration_seconds` (histograms); `ai_sre_production_writes_enabled` (gauge, per scope) | operation (`deploy_artifact`), action_state, scope |
| **Verification** (Q12.11) | `ai_sre_verification_attempts_total` (counter), `ai_sre_verification_duration_seconds` (histogram), `ai_sre_verification_pending` (gauge), `ai_sre_rollback_required_total` (counter) | stage = sandbox / recovery; verdict; reason (e.g. `regression`, `partial_recovery`) |
| **Platform health** | `ai_sre_platform_degraded` (gauge 0/1), `ai_sre_processing_mode_degraded` (gauge), `ai_sre_telemetry_export_errors_total`, `ai_sre_telemetry_export_buffer_size` | reason |

### Queue age (Q12.4)

- **Depth and age are both needed:** depth says how many are waiting, age says how long.
- **How:** each incident carries `queued_at` at admission. A collector job every 10–30 s *(start)* computes `now() − queued_at` for every non-terminal incident and records the histogram (buckets 30 s, 1 m, 5 m, 15 m, 30 m, 1 h *(start)*) plus the oldest-age gauge.
- **Waiting for capacity vs blocked:** `wait_kind` separates incidents waiting for capacity from incidents blocked on an external dependency (e.g. approval), so "we're overwhelmed" is distinguishable from "we're waiting on humans".

### Model performance (Q12.6)

`T_total = T_queue + T_preparation + T_provider + T_processing`

| Latency measurement | What it measures |
|---|---|
| Queue latency | Waiting for a concurrency slot |
| Preparation latency | Context assembly and request construction |
| Provider latency | External inference request duration |
| Time to first token | Until generation begins, when streaming |
| Generation latency | Remaining output generation |
| Processing latency | Parsing and validating the response |
| End-to-end latency | Until the result is available |

- **Centralized** in the Model Gateway (A10).
- **Baselines compare like with like:** per provider and model, agent task (diagnosis, critic, summarization, patch generation), input/output token range, streaming vs non-streaming. A 500-line patch is not compared with an incident classification.
- **Drift:** rolling 7-day p95 latency and error rate per model; the current 1-hour window more than 2σ away fires `ModelPerformanceDegradation` *(start)*.
- **Per incident:** model calls and tokens per incident are tracked.

### Provider failures (Q12.7)

| Error | Classification | Platform response |
|---|---|---|
| HTTP 401 | Authentication failure | Stop using the credential; alert |
| HTTP 403 | Authorization failure | Investigate permissions |
| HTTP 429 | Rate limited | Backoff and concurrency controls |
| HTTP 500 / 503 | Provider unavailable | Bounded retry or approved fallback (A4 NFR-013) |
| Timeout | Outcome uncertain | Reconcile usage (A7 `usage_status`), then retry policy |
| Invalid response | Validation failure | Reject the result (A4 NFR-014) |
| Context limit exceeded | Request construction failure | Reduce context |
| Safety refusal | Model refusal | Policy-compliant alternatives |

- **Error rate** = failed provider attempts ÷ completed provider attempts × 100.
- **Attempts vs logical requests:** one logical request may be three failed attempts and a successful fallback. Both the attempt failures and the final logical success are observable.
- **Used for:** circuit breakers, fallback policy, alerts.

### Financial exposure (Q12.8, D-6)

**Enforcement stays where A4 put it:** the Budget Manager enforces limits **transactionally** with PostgreSQL as the authoritative ledger, using the A4 NFR-006 order (50% warn → 70% cheaper model → 85% stop optional work → soft limit: human → hard limit: stop; safety functions exempt) and NFR-016 token alerts (50/80/100%). Prometheus only **observes**; it never prevents overspending.

| Financial measurement | Meaning |
|---|---|
| Budget limit | Maximum permitted expenditure |
| Settled expenditure | Cost already recorded |
| Active reservations | Maximum estimated cost of outstanding requests |
| Uncertain expenditure | Requests whose billing is unresolved; stays covered by a reservation or liability record until reconciled |
| Available budget | What can still be reserved |

- `Exposure = Settled cost + Outstanding liability`
- `Available budget = Budget limit − Exposure`
- **Horizons:** real-time spend per provider and model (estimate from tokens × versioned price table); per-incident cost percentiles, with incidents above 3× the p90 *(start)* tagged for review (possible retry loop); **projected** monthly spend from the current rate.
- **Levels:** incident and platform (one organization in v1).

### Approval backlog (Q12.9)

An approval backlog is a **human dependency** inside the automated workflow. Each request carries ID, incident, priority, risk level, status, requested_at, expires_at and approver group.

| Metric | Purpose |
|---|---|
| Pending approval count | Total outstanding |
| Oldest pending approval age | Neglected requests |
| Approval decision duration | Human response latency |
| Expired approvals | Missed deadlines |
| Arrival rate | Incoming workload |
| Resolution rate | Human processing capacity |
| Escalation count | Approval routing failures |

- **Example:** 30 arrivals per hour vs 20 resolutions per hour → backlog grows by about 10 per hour.
- **Rules:** overdue requests escalate to on-call and expire per A4 NFR-015. **A timeout never approves.**
- **Separation:** approval depth, age, throughput, expiry and escalation are tracked separately from investigation latency.

### Unknown outcomes (Q12.10)

Unknown production outcomes are **first-class operational incidents**, not ordinary failures. An uncertain non-idempotent operation is never blindly retried (A8 §8.9). Metrics are in the Dispatcher row; the ratio alert is in §12.3.

### Verification failures (Q12.11)

- **Measure verified recovery**, not patch application. An incident is never reported as repaired without meeting its recovery criteria (A11 §11.12).
- **Pending verification** is tracked separately so unfinished checks don't drop out of the numbers.
- **Regressions:** reported as verdict FAILED with `reason="regression"` (A11 D-6).

### Dashboards (Q12.17)

Organized by operational responsibility, with drill-down from aggregate anomalies to incident records, logs and traces.

| Panel group | Content |
|---|---|
| Platform state | Healthy / degraded, available providers with circuit state, daily budget use, active incidents, production-write switches |
| Incident pipeline | Incidents by A8 phase; arrival vs resolution rate over 24 h (the gap shows backlog growth) |
| Workflow health | Active workflows, failure rate (1 h), duration; table of stalled workflows (ID, phase, time stalled) |
| Model performance | p50 / p95 / p99 per provider; tokens and cost per provider; error rate by error class |
| Actions and verification | Action outcomes by state incl. OUTCOME_UNKNOWN; verdicts over time; repair loop count distribution |
| Approval queue | Depth, mean and p90 age, stale approvals with drill-down |
| Infrastructure | CPU, memory, Python process metrics per process; DB pool; Temporal worker latency |

**Alert annotations** mark when each alert fired on the related time series.

---

## 12.2 Tracing strategy

**Answers:** Q12.12–Q12.15, Q12.18–Q12.20

### Traces and spans (Q12.12)

- **Trace:** one related execution journey.
- **Span:** one operation within it (DB query, evidence collection, model request).
- **Span fields:** trace_id, span_id, operation (e.g. `model.generate`), service (e.g. `model-gateway`), incident_id (attribute), duration, status.

### Identifiers to propagate (Q12.13)

| Kind | Identifier | Purpose |
|---|---|---|
| Technical | `trace_id` | A distributed trace |
| Technical | `span_id`, `parent_span_id` | One operation and its parent |
| Technical | `request_id` | One API request |
| Domain | `incident_id` | The whole incident lifecycle |
| Domain | `workflow_id` (`investigation-{investigation_id}`, A7 D-1), `workflow_run_id` | Logical workflow and one run |
| Domain | `model_attempt_id` | One inference attempt |
| Domain | `action_id`, `execution_attempt_id` | Authorized action and one execution attempt |

**An incident ID is not a trace ID.** An incident can last days and contain many traces.

### Diagram B — Context across asynchronous boundaries

```mermaid
sequenceDiagram
    autonumber
    participant C as Client / monitor
    participant A as Intake API
    participant P as PostgreSQL (incident + outbox)
    participant R as Outbox relay
    participant T as Temporal workflow
    participant G as Model Gateway
    participant D as Trusted Dispatcher
    C->>A: POST incident (traceparent optional)
    A->>A: root span (trace 1)
    A->>P: commit incident + outbox row with trace_context
    A-->>C: 202 + incident_id
    R->>P: read outbox row, extract trace_context
    R->>T: start investigation-{investigation_id}<br/>search attributes: incident_id
    T->>G: activity spans → one span per provider attempt
    Note over T: AWAITING_APPROVAL: trace 1 segment ends<br/>(no trace held open for hours)
    T->>T: approval signal starts trace 2<br/>span link → trace 1 · same incident_id
    T->>D: execute_action span (trace 2)
    T->>T: verification segment (trace 3, linked)
    Note over A,D: Correlate across segments by incident_id, workflow_id,<br/>action_id, execution_attempt_id (never as metric labels)
```

### Correlation (Q12.14, D-2)

1. **Persist context:** the outbox event stores `trace_context.traceparent` with event_id, event_type, incident_id and workflow_id.
2. **Propagate:** the relay extracts it and links the workflow start to the original submission.
3. **Instrument Temporal:** use the Temporal SDK's supported tracing interceptors between client, workflow and activities, respecting determinism and replay. incident_id is a workflow search attribute.
4. **Instrument the Model Gateway:** one span and attempt ID per provider attempt.
5. **Long-running workflows (D-2):** a workflow waiting hours for approval does not keep one trace open. Each meaningful stage gets its own trace, connected by **OpenTelemetry span links** and the persistent incident ID. A4 NFR-011's "one trace per investigation" is amended to "linked traces per stage".

**Resulting hierarchy within a segment:** API request → workflow → activity (diagnose, plan repair, execute action, verify) → model call spans. Engineers query by incident_id and drill into which model calls ran in which activity.

### Instrumentation standard (Q12.15)

**OpenTelemetry** (A6 ADR-019): one SDK for traces, metrics and logs; vendor-neutral, so the backend stays replaceable; auto-instrumentation for HTTP, database drivers and the Temporal SDK; context propagation built in; metric, span and log share the trace context. Backends per A6 (Prometheus, Grafana, Tempo).

### Sensitive data in telemetry (Q12.18, Q12.19)

**Two redaction boundaries:**

| Boundary | Rules |
|---|---|
| **In process (primary)** | OpenTelemetry redaction processor before data leaves the process. **Attribute allowlist** first; deny list as backup: field names (`password`, `api_key`, `secret`, `token`, `authorization`) and patterns (cloud key formats, private-key headers) → `[REDACTED]` |
| **Collector (second pass)** | Headers (`Authorization`, `Cookie`, `Proxy-Authorization`), credential patterns in bodies, stack traces, environment values in log lines, dynamically added span events |

- **Model calls:** the gateway records **that** a call happened (model, tokens, latency, status), never the prompt or response text. With debug logging enabled, unredacted content goes only to a **separate, access-controlled sink**.
- **Raw prompts and application logs are not exported by default (Q12.19).** The answer lists three reasons: customer data exposure, model output confidentiality and cost.
- **Controls:** redaction config is version-controlled and security-reviewed; new fields get a sensitivity classification before code ships; **CI tests** inject fake secrets into headers, exceptions, model responses and tool results and check nothing leaks (A4 NFR-008: 0 sensitive data in telemetry).
- **Storage:** tenant isolation, access control and retention (§12.7) on telemetry stores.

### Exporter outage (Q12.20)

**Principle: fail open for non-essential diagnostic telemetry; fail closed for safety-critical authorization, audit and verification.**

| Record | May be dropped during a telemetry outage? |
|---|---|
| Debug logs | Yes, per policy |
| Sampled traces | Yes |
| Performance measurements | Limited loss acceptable |
| Incident state changes | **No** |
| Human approval decisions | **No** |
| Budget reservation records | **No** |
| Production execution intents and outcomes | **No** |
| Security-critical audit records | **No** |

The "No" records are written through PostgreSQL and the audit mechanisms of A7 and A11, never through telemetry.

| Failure | Platform behavior |
|---|---|
| Grafana unavailable | Continue |
| Prometheus unavailable | Continue; independent monitoring alerts |
| Trace exporter unavailable | Buffer, or drop permitted traces |
| Collector buffer full | Bounded loss policy |
| PostgreSQL audit persistence unavailable | Block operations that need durable authorization or audit |
| Required production health evidence unavailable | Block affected repairs or mark verification INCONCLUSIVE |

**Mechanics:**
1. **Bounded in-process buffer:** 10,000 spans or 500 MB *(start)*; when full, the oldest data drops and the platform keeps running.
2. **Async export:** separate thread; exporter timeout 5 s *(start)*; never on the request path.
3. **Export health:** `ai_sre_telemetry_export_errors_total` and buffer size kept as process-level metrics and written to a local file as last resort.
4. **Degrade telemetry:** after 10 min *(start)* of failed export, sample traces harder and reduce cardinality; state `telemetry_degraded` (local warning); incident processing continues at full function.
5. **Recovery:** flush, restore normal levels, clear the state, `TelemetryExportRestored` notification.
6. **Missing telemetry is not health:** Collector health metrics and the independent synthetic monitor alert on silence.

---

## 12.3 Alert definitions

**Answers:** Q12.4–Q12.11, Q12.25

**Routing:** platform alerts go to the **platform on-call**, never to customer channels (Q12.1). Each alert names its metric, the threshold source and the runbook (§12.4). Thresholds marked *(start)* are provisional (A12-1); others come from earlier artifacts.

| Alert | Condition | Threshold source | Runbook |
|---|---|---|---|
| `PlatformDegraded` | `ai_sre_platform_degraded == 1` for any reason | Q12.1 | RB-1 |
| `SyntheticIncidentFailed` | Synthetic test incident did not complete its expected workflow | Q12.1 | RB-1 |
| `QueueBacklog` | Oldest queued incident age above the A4 NFR-004 / NFR-007 lines for its priority | A4 | RB-3 |
| `QueueBacklogGrowing` | Per-minute depth growth exceeds processing capacity by a margin | Q12.25, margin *(start)* | RB-3 |
| `QueueSaturation` | Queue depth ≥ 70% (warning) / ≥ 90% (critical) of the A4 queue cap (500) | 70/90% *(start)*, cap A4 NFR-017 | RB-3 |
| `WorkflowStalled` | Phase older than its A4/A8 limit (e.g. approval request older than its NFR-015 expiry; NFR-005 no-progress 15 min) | A4 NFR-005, NFR-015; A8 §8.5 | RB-2 |
| `WorkflowSuspectStall` | Total running time beyond the historical percentile for its type | Q12.5 | RB-2 |
| `ModelPerformanceDegradation` | 1 h p95 latency or error rate > 2σ from the 7-day baseline | 2σ *(start)* | RB-5 |
| `ProviderAuthFailure` | Any 401 / 403 from a provider | Q12.7 | RB-5 |
| `ProviderCircuitOpen` | Circuit open (A4 NFR-012: opens ≤ 30 s; NFR-013: > 20% first-token misses in 2 min) | A4 | RB-5 |
| `BudgetThreshold` | 50 / 70 / 85% of budget, soft and hard limits | A4 NFR-006, NFR-016 | RB-6 |
| `CostTrajectory` | Projected monthly spend > monthly budget | Q12.8 | RB-6 |
| `IncidentCostOutlier` | Incident cost > 3× p90 (tag for review, not paging) | 3× *(start)* | RB-6 |
| `ApprovalBacklog` | Oldest pending approval reaches 50% of its NFR-015 expiry (escalate), or arrivals > resolutions for a sustained window | A4 NFR-015 | RB-7 |
| `ActionOutcomeUncertainty` | Unknown outcomes > 10% of actions in the window; or any unresolved unknown older than the reconciliation deadline | 10% *(start)*; A8 §8.9 | RB-8 |
| `VerificationFailureRate` | FAILED + INCONCLUSIVE share of verifications above baseline | baseline | RB-8 |
| `TelemetryDegraded` / `TelemetryExportRestored` | Export failing ≥ 10 min / recovered | 10 min *(start)* | RB-1 |
| `ProductionWritesDisabled` | Any write-safety switch (§12.5) turned off | Q12.33 | RB-9 |
| `BackupStale` / `RestoreTestOverdue` | `backup_last_success_timestamp_seconds` or `dr_last_successful_test_timestamp_seconds` older than policy | §12.6 | RB-10 |
| `OutboxBacklog` | Oldest unpublished outbox row > 5 s, alert within 30 s | A4 NFR-P5 | RB-4 |

**Data quality rule (Q12.16):** when no requests occur, a failure percentage is **unavailable**, not "0% failures". Alerts on ratios require a minimum count.

---

## 12.4 Operational runbooks

**Answers:** Q12.5, Q12.21–Q12.27

**Objective (Q12.21):** a failure inside the AI SRE platform must never create a larger failure in the customer application. All thresholds are provisional starting points subject to load tests.

### Health checks (Q12.21, Q12.22, D-1)

| Endpoint | Question answered | On failure |
|---|---|---|
| `GET /health/live` | Is the process functioning internally? No dependency calls (A7 Q7.35) | Restart after the failure threshold |
| `GET /health/ready` | Can it safely do its assigned work? (config, DB pool, schema, draining; A7 Q7.36) | Stop routing or assigning work; `503` + `Retry-After` |
| `GET /health/startup` | Has initialization completed? | Wait within a bounded startup period, then restart |
| `GET /health/dependencies` | Per-dependency detail; **operators only**, authenticated, internal | — |

- **PostgreSQL unreachable (Q12.22):** liveness stays OK (restarting doesn't fix the database), readiness fails, bounded reconnect attempts. Restart for **internal** failures; suspend affected capabilities for **external** dependency failures.
- **Readiness is a signal, not a safeguard:** even if traffic reaches an unready instance, the application rejects unsafe operations itself.
- **Supervision:** systemd for direct processes, or the container runtime's supervisor. The design depends on neither.

### Circuit breaker (Q12.23)

- **States:** closed → (failures over threshold in a window) → open (fail fast, fallback or degrade) → after the half-open timeout, one probe → closed on success, open on failure. Thresholds per A4 NFR-012 / NFR-013.
- **Where:** in the **Model Gateway**, not in each agent.
- **Multiple gateway instances:** coordinate provider-level limits and probes so all instances don't probe a sick provider at once.
- **Why:** breaks the retry storm (slow provider → queued requests → timeouts → retries → more load).

### Backpressure and admission (Q12.24, D-5)

Backpressure is explicit and visible at every boundary, never silent.

| Component | Protection |
|---|---|
| Intake API | Request rate limits |
| Incident admission | Pending-incident limit (A4 queue cap 500) |
| Temporal | Bounded task admission; workers stop polling at their concurrency limit |
| Investigation workers | Max concurrent activities; concurrency ceiling 30, sized 3–5 (A4 NFR-017) |
| Evidence Collector | Query limits, max response size |
| Model Gateway | Request, token and concurrency limits (platform 20 concurrent requests *(start)*) |
| PostgreSQL | Bounded connection pools |
| Sandbox Runner | Max concurrent sandboxes (2 per repair, A11 D-12) |
| Trusted Dispatcher | Execution concurrency and target locking |

**When capacity is exhausted (D-5, amends A4 NFR-017 "never reject"):**
- correlate duplicate alerts instead of starting new investigations;
- requests over rate or tenant quota → **HTTP 429**;
- platform overload (queue at its 500 cap) → **HTTP 503** with `Retry-After` when an interval can be estimated;
- reserve capacity for critical incidents (20% *(start)*; final split still decided by load test, A4 U4-2);
- **work already durably accepted is never dropped.**

**Distinction:** backpressure limits new work, a queue absorbs bursts, scaling adds capacity. All three are needed.

### Runbook index

| ID | Situation | Steps |
|---|---|---|
| **RB-1** | Platform degraded, synthetic test failed, telemetry degraded | Check `/health/dependencies` and the deep-health metrics; identify the failed subsystem; apply its failure-matrix row (§12.5); confirm the synthetic test passes after the fix |
| **RB-2** | Stalled workflow (Q12.5) | Read phase, last progress timestamp and pending activity. **Never blindly restart a stalled production write**: if the stalled step is `execute_action`, follow RB-8. Otherwise let Temporal retry the activity per A8 §8.5, or escalate per A8 |
| **RB-3** | Queue saturation (Q12.25) | Follow the backlog ladder below |
| **RB-4** | Outbox backlog | Check the relay and Temporal; nothing is lost while rows remain (A7 §7.7) |
| **RB-5** | Provider failure (Q12.27) | Follow the provider runbook below |
| **RB-6** | Spend threshold | A4 NFR-006 order; review outlier incidents for retry loops |
| **RB-7** | Approval backlog | Escalate overdue requests to the approver group's on-call; let invalid proposals expire; never auto-approve |
| **RB-8** | Unknown outcome / reconciliation | Target locked; no retry; run the Execution Reconciler (A11 §11.11); escalate with an evidence packet at the deadline |
| **RB-9** | Production writes disabled | Find the failed safety dependency (§12.5); re-enable only when it is healthy and outstanding unknowns are reconciled |
| **RB-10** | Backup stale / restore test overdue | Run the backup or the restore test (§12.6) |

### Stalled workflows (Q12.5)

- **Activity level:** heartbeats and timeouts per A8 §8.5 (model call 120 s start-to-close; dispatcher single attempt, reconcile on timeout). Q12.5's example heartbeats (120 s / 300 s) are not used (D-4).
- **Workflow level:** expected progress checkpoints (diagnosis → plan → approval → execution → verification). A phase held beyond its A4/A8 limit emits `workflow_stalled` (counter by phase + log with workflow ID and duration).
- **Watchdog:** a separate job flags workflows running beyond their historical duration percentile (`WorkflowSuspectStall`, platform on-call).

### Backlog ladder (Q12.25, D-16)

Detect on **level** (depth vs cap) and **velocity** (depth growth vs processing rate). Scale the real bottleneck, not just worker count.

1. **Scale** the bottleneck (workers, gateway instances) where possible.
2. **Prioritize:** hold P2–P3 in a separate admission queue while P0–P1 continue (with A4 NFR-007 priority scheduling).
3. **Degraded processing:** heuristic instead of the model for some stages, fewer model calls per incident, a stricter bar before costly stages. Each step sets `ai_sre_processing_mode_degraded{reason=…}` and is logged with its reason.
4. **Reject new work** at the queue cap (D-5).

Processing slows but never stops entirely.

### Graceful shutdown (Q12.26)

1. **Stop new work:** on the shutdown signal (SIGTERM, deployment, operator restart) the worker stops polling Temporal, reports "draining" (readiness fails), and new work goes to other workers.
2. **Drain window:** 2–5 min *(start)* for model work; longer where an activity's own limit is longer. Running activities finish and report normally.
3. **Past the window:** the activity is cancelled with a specific reason, and the workflow treats it as a known outcome (retry, escalate or manual handling).
4. **Invariant:** in-flight work either completes cleanly or reaches a defined error state; it never silently disappears. A dispatcher write in flight is never abandoned silently: it becomes OUTCOME_UNKNOWN and is reconciled (A8 §8.9).

**Mechanisms:** process signals, the Temporal worker's graceful shutdown, bounded drain, durable checkpoints, idempotent activities.

### Provider unavailable during an investigation (Q12.27)

| Response | When | Behavior |
|---|---|---|
| **Retry** | Transient (429, brief outage) | Gateway retries with backoff and jitter within A4 NFR-013 / NFR-014 limits; second attempt may use an alternate provider with the same data terms (A2 D-9); `ai_sre_model_retries_total` |
| **Pause** | Stage cannot proceed without the model | Workflow waits at that stage with stall reason `model_unavailable` and a timer; independent work (evidence collection) continues; progress preserved |
| **Escalate** | Unavailable beyond the recovery deadline | Human-in-the-loop: ticket, on-call notified with duration, incident and actions taken; investigation continues manually or heuristically; `provider_escalation_total{reason="unavailable_duration"}` |

---

## 12.5 Failure matrix

**Answers:** Q12.27–Q12.33

**Two kinds of failure (Q12.33):**

| Failure type | Meaning | Response |
|---|---|---|
| Availability | A capability cannot operate | Degrade that capability |
| Safety or consistency | Can't establish whether execution is authorized or safe | **Disable production writes** |

| Dependency failure | Keeps working | Stops | Production writes | Q |
|---|---|---|---|---|
| **Model provider** | Evidence collection, existing incidents, already approved and verified actions | Stages needing the model (pause → escalate) | Allowed if every mandatory check still works | Q12.27, Q12.33 |
| **PostgreSQL** | Liveness; read-only views from a clearly marked stale cache | Every DB-dependent write; new incidents get `503 DATABASE_UNAVAILABLE`, `Retry-After: 30` *(start)*, `retryable: true`. **No 202 without a durable commit**; no in-memory buffering (A4 NFR-003 retryable-failure option) | **Disabled globally** | Q12.28 |
| **Artifact store** | Investigation that doesn't need new artifacts; reading from cache; data kept in PostgreSQL (A7 D-16) | Steps that write artifacts (e.g. patch generation) pause with stall reason `artifact_store_unavailable`; new incidents that need an initial artifact go to phase **DEGRADED** (D-9) until the store recovers | Disabled for actions whose artifact can't be integrity-checked | Q12.29 |
| **Temporal** | Intake: incident + outbox committed, 202 returned (A8 F-14) | New workflow progress; workers hold; activities retry when it returns; escalate after the timeout. **No copy of workflow state into PostgreSQL** (D-7) | **Disabled globally** | Q12.30 |
| **Approval store** | Investigation, diagnosis, patch generation | Approval decisions; dispatch | **Disabled.** No cached approval may stand in for the authoritative store; the dispatcher re-validates immediately before execution. Humans may act **outside** the platform under the A1 emergency rule; the platform itself never writes (D-8) | Q12.31 |
| Several degraded, read-only still possible | View incidents (authoritative or marked stale), logs, metrics, traces, deploy history, runbooks, diagnosis (if model, evidence and budget controls work), existing patch artifacts, platform metrics | Affected operations only | Disabled only where a safety dependency failed | Q12.32 |

**Read-only is not unrestricted (Q12.32):** tenant isolation, service scope, credential permissions and resource limits still apply.

### Production write safety gate (Q12.33)

**Default: conservative global disablement** when a shared safety dependency fails. Narrower scopes later, once isolation is provable.

| Failure | Why execution must stop |
|---|---|
| PostgreSQL unavailable | No authoritative state or execution records |
| Approval store unavailable | Can't verify current authorization |
| Authorization service unavailable | Can't establish permissions |
| Policy engine unavailable | Can't validate mandatory policies |
| Audit persistence unavailable | Can't durably record execution |
| Artifact integrity validation unavailable | Can't confirm exact content |
| Target identity can't be verified | May change the wrong service or environment |
| Target state can't be established | Action may rest on stale assumptions |
| Execution lock or fencing unavailable | Conflicting writes possible |
| Temporal unavailable | Coordination and progress uncertain |
| External outcome unknown | A retry could duplicate the change |
| Credentials suspected compromised | Execution identity untrusted |
| Mandatory verification evidence missing | Repair safety not established |

**Do not automatically need global disablement:** model provider, runbook retrieval, dashboard, notification service, Sandbox Runner (previously verified actions may stay eligible). **But** if any of them blocks a mandatory execution check, that action stops.

**Already started:** disabling writes doesn't cancel an operation already submitted. Lost connection → `OUTCOME_UNKNOWN`, `retry_allowed: false`, `reconciliation_required: true`, writes to that target disabled, then reconcile (A11 §11.11).

**Write-disable switches** at scopes global / tenant / environment / service / target / operation type, **enforced by the Trusted Dispatcher**, not just shown on a dashboard. Exposed as `ai_sre_production_writes_enabled{scope}`.

---

## 12.6 Backup and restoration procedure

**Answers:** Q12.34–Q12.45, Q12.49

**v1 scope (D-11):** backup, point-in-time recovery and restore drills (A4 NFR-009) are **v1**. Independent minimum service on separate infrastructure (A4 NFR-010) is **later phase**.

### What must be recoverable (Q12.34)

| Class | Store | Why |
|---|---|---|
| Workflow state | Temporal persistence | Stage, pending decision, accumulated progress |
| Incident data | PostgreSQL | Core business state; no incident may be lost |
| Configuration | Versioned config (Configuration Registry, §12.10) | Providers, approval policies, budgets, breaker settings, escalation paths |
| Artifacts | Object store / BYTEA (A7 D-16) | Patches, plans, model outputs, evidence, with metadata and versions |

### Cross-system consistency (Q12.35, Q12.36)

- **Restoring each store to its own latest backup breaks references:** a workflow newer than PostgreSQL points at an action the database no longer has; artifacts from another time don't match their workflows; a newer database runs against stale workflow state.
- **Mid-operation backups** capture the start of an external action but not its result; orphaned artifacts and partial workflow copies follow.
- **Same timestamp ≠ logical consistency.** A coordinated checkpoint and reconciliation of unresolved operations are both needed.

**Backup manifest:**

```yaml
backup_id: backup-001
recovery_epoch: 42
recovery_point: "2026-12-11T10:15:00Z"
postgresql: { restore_point: pg-restore-001 }
temporal: { backup_reference: temporal-001 }
artifacts: { snapshot_reference: artifacts-001 }
application_version: v1.4.0
schema_version: 12
manifest_status: COMPLETE   # only after every part is captured and validated
```

**Every external operation has** (Q12.36): a stable operation ID, a durable intent before dispatch, an idempotency key, a recorded result, a way to query the target's real state, and an explicit UNKNOWN outcome (A11 §11.10).

### Diagram C — Coordinated backup and fenced restore

```mermaid
flowchart TD
    subgraph BK["Coordinated backup (Backup Coordinator)"]
        B1["Acquire backup lock"] --> B2["Mode QUIESCING<br/>intake still records · new investigations paused"]
        B2 --> B3["Pause external writes (Dispatcher)<br/>drain activities · bounded wait"]
        B3 --> B4{"In-flight external operations<br/>all settled or explicitly fenced?"}
        B4 -->|no| AB["Abort strict backup"]
        B4 -->|yes| B5["Mode QUIESCED<br/>new incidents: 503 + Retry-After"]
        B5 --> B6["Capture backup set: PostgreSQL (WAL + base) ·<br/>Temporal persistence · versioned artifacts"]
        B6 --> B7["Manifest COMPLETE (recovery_epoch, versions)"] --> B8["Resume"]
    end
    subgraph RS["Fenced restore"]
        R1["Restore one validated backup set<br/>(never individually latest backups)"] --> R2["RECOVERY mode from an independent<br/>execution authority / fencing epoch"]
        R2 --> R3["Fenced: no prod-write network or credentials ·<br/>Dispatcher off · activity workers off ·<br/>notifications off · old primary fenced"]
        R3 --> R4["Reconcile every dispatched action<br/>against the target (append EXECUTION_RECONCILED)"]
        R4 --> R5{"All reconciled? unknown outcomes blocked?<br/>approvals still valid? new authority set?"}
        R5 -->|no| R4
        R5 -->|yes| R6["Re-enable dispatch · then recovery verification"]
    end
    B7 -.-> R1
```

### Backup mechanisms (Q12.37)

| Mechanism | Purpose |
|---|---|
| Continuous PostgreSQL WAL archiving + base backups | Point-in-time recovery, minimal loss |
| Coordinated application checkpoints | Known recovery points across systems |
| Versioned artifact storage | Exact patch and evidence versions |
| Temporal persistence backups or replication | Workflow execution state |

**Temporal:** stopping workers does not freeze server-side timers or persistence. Its persistence is captured with a supported, consistent backup procedure.

**Backup Coordinator:** an operational responsibility, not necessarily a separate service.

### Quiesced backup (Q12.37–Q12.39, D-14)

| Step | Responsibility |
|---|---|
| 1. Acquire the backup lock | Prevent concurrent backup controllers |
| 2. Mode QUIESCING | Notify components |
| 3. Pause new investigations | Intake API, workflow starter |
| 4. Pause external writes | Trusted Dispatcher |
| 5. Drain active activities | Investigation and execution workers |
| 6. Flush pending state | Repositories, artifact writers |
| 7. Persistence checkpoint | Backup Coordinator |
| 8. Capture the backup set | Database and storage mechanisms |
| 9. Validate the manifest | Backup Coordinator |
| 10. Resume | All components |

**New incidents during backup (Q12.38, D-14):**
- **QUIESCING:** accepted and durably recorded; investigation starts paused.
- **QUIESCED (strict):** writes to captured stores stop; new incidents get **503 + `Retry-After`**; the client retries with the same idempotency key. No separate ingress buffer.
- **Never** acknowledge an incident that exists only in memory.

**In-flight external actions (Q12.39):** an operation that already reached the target can't be stopped by stopping its worker.

| Condition | Behavior |
|---|---|
| Not dispatched | Keep pending |
| Executing normally | Bounded time to finish |
| Completed | Persist the execution receipt |
| Failed with no side effect | Record confirmed failure |
| Partially executed | Reconcile external state |
| Timed out, outcome unknown | Mark OUTCOME_UNKNOWN |
| Irreversible operation in progress | Escalate if the outcome can't be established |

A strict quiesced backup is **aborted** if consistency can't be established. A recovery-capable backup may keep unresolved operations only if they are explicitly listed and stay fenced during restore.

### RPO and RTO (Q12.40, Q12.41, D-10)

- **RPO** = maximum acceptable data loss, measured in time. Zero RPO needs synchronous durability across failure domains; periodic backups alone can't give it (links to A6 U6-4, PostgreSQL HA).
- **RTO** = maximum time until the capability works again. Production execution is restored only when safety conditions hold, **even if that exceeds its RTO**.

**Recovery targets by data (A4 T-3 amended; all provisional):**

| Data | RPO | RTO | Source |
|---|---|---|---|
| Incident records and intake | 5 min | 30 min | Q12.40 / Q12.41 |
| Audit log and timeline | 0 | 1 h | A4 (kept) |
| Active investigation state (Temporal) | 5 min | 60 min | Q12.40 / Q12.41 |
| Patch and evidence artifacts; hypotheses, diagnoses | 5 min | 60 min | Q12.40 / Q12.41 |
| Approvals and execution ledger (locks, rollout state) | Near-zero, ideally 0 | 60 min | Q12.40 / Q12.41 |
| Configuration, service catalog, on-call data | 1 h | 1 h | A4 (kept) |
| Knowledge documents | 24 h | — | Q12.40 (new) |
| Historical observability data | 1 h | — | Q12.40 (new) |
| Derived retrieval indexes | Rebuildable | — | Q12.40 (new) |
| Historical analytics and replay corpus | 24 h | 4 h | A4 RPO kept; RTO Q12.41 |

**Recovery targets by function (A4 T-4 amended; all provisional):**

| Function | Max tolerable outage | Target RTO | Interim workaround | Source |
|---|---|---|---|---|
| Intake | 5 min | 15 min | Fallback channel, monitor-to-pager bypass | A4 = Q12.41 |
| Paging and escalation P0/P1 | 5 min | 15 min | Direct paging path, cached on-call | A4 (kept) |
| Read access to incidents and runbooks | 30 min | 30 min | Replica, cached snapshot, exported runbooks | Q12.41 RTO |
| Manual coordination | 0 | Always available | Independent of platform | A4 (kept) |
| Investigation processing | 4 h | 60 min | Humans query tools directly | Q12.41 RTO |
| Approval processing | — | 60 min | — | Q12.41 (new) |
| Production repair execution | 8 h | 120 min, subject to reconciliation | Normal release process, outside the platform | Q12.41 RTO |
| Timeline, audit, reporting | 24 h (buffered, no loss) | 4 h | Back-fill afterward | A4 (kept) |
| Historical analytics | 72 h | 4 h | None needed | Q12.41 RTO |

These are engineering targets, not measured guarantees, until drills prove them.

### Measuring recovery (Q12.42)

A timed **disaster recovery drill** with real backups, deployment artifacts and the documented procedure.

| Metric | Purpose |
|---|---|
| `ai_sre_dr_recovery_duration_seconds` | Actual recovery time |
| `ai_sre_dr_recovery_point_gap_seconds` | Actual data loss window |
| `ai_sre_dr_restore_success` | Restore passed |
| `ai_sre_dr_reconciliation_duration_seconds` | Time spent reconciling |
| `ai_sre_dr_unresolved_operations` | Unknown outcomes left |
| `ai_sre_backup_last_success_timestamp_seconds` | Backup freshness |
| `ai_sre_dr_last_successful_test_timestamp_seconds` | Last validated restore |

**Recovery ends when the required service actually works**, not when PostgreSQL or Temporal starts.

### Fenced restore (Q12.43–Q12.45)

| Layer | Protection |
|---|---|
| Network | Deny outbound production-write connections |
| Credentials | Don't load production write credentials |
| Application | Forced RECOVERY mode |
| Trusted Dispatcher | Prevented from starting or executing |
| Temporal | Normal activity workers disabled |
| Database | Writes only by authorized recovery processes |
| Ownership | Fence the old primary (no split-brain) |
| Notifications | Real emails, webhooks, external notifications off |

- **Independent execution authority:** the recovery mode and execution lock must not live only in the restored database (an old backup could say `dispatch_enabled = true`). Use an independently controlled authority or **fencing epoch** that can't roll back with application data.
- **Dispatch stays disabled until reconciliation (Q12.44):** restored state is historical, production state is current. Before re-enabling: dispatched actions reconciled; unknown outcomes still blocked; patch hashes and artifacts valid; approvals unexpired and unrevoked; current production meets preconditions; the old instance can no longer dispatch; a new execution authority exists.
- **Pending in the database, succeeded at the target (Q12.45):** the target's evidence wins. Append a recovery event, never fabricate the original record:

```json
{ "event_type": "EXECUTION_RECONCILED", "action_id": "ACT-101", "operation_id": "OP-501",
  "previous_state": "APPLYING", "reconciled_state": "APPLIED",
  "source": "external_deployment_system", "recovery_id": "REC-001" }
```

  States use A8 D-2 names (D-3). Temporal is synchronized through supported mechanisms (a recovery signal or an idempotent activity that reads the reconciled ledger), **never by editing Temporal's tables**. Successful execution is not resolution: recovery verification still runs (A11 §11.12).

### Proving backups work (Q12.49)

- **Automatic restore tests:** each completed backup is restored into an isolated test environment and checked (workflows start, incidents readable, artifacts accessible, system operates).
- **Drills:** scheduled team restores following the DR plan (A4 NFR-009: quarterly), measuring RTO.
- **Records:** results logged and tracked. Failed restores or manual fixes are backup defects. **Only repeated, documented, successful restores prove backups are usable** (A4: unverified backups don't count).

---

## 12.7 Retention policy

**Answers:** Q12.46–Q12.48

### Retention by class (Q12.47, D-12)

Retention balances legal obligation, operational need and storage cost. **These are provisional defaults (A12-2), not compliance values:** client agreements, privacy obligations, security requirements and storage budget set the final policy.

| Data class | Retention | Reason |
|---|---|---|
| Raw collected application logs | 30 days | Investigation and debugging |
| Platform operational logs | 30 days | Platform troubleshooting |
| Metrics | 90 days | Reliability analysis |
| Distributed traces | 14 days | Performance diagnosis |
| Incident records | 2 years | Historical analysis |
| Evidence used in diagnoses | ≥ 1 year | Explainability |
| Hypotheses and diagnoses | 2 years | Investigation history |
| Rejected patch candidates | 90 days | Engineering analysis |
| Executed patches | 2 years | Change traceability |
| Approvals and execution audit | 3 years | Accountability |
| Model responses | 90 days | Evaluation and debugging |
| Model usage metadata | 1 year | Financial analysis |
| Daily backups | 30 days | Disaster recovery |
| Monthly backups | 12 months | Long-term recovery |

**Each policy states when retention starts** (e.g. evidence from incident closure, not creation):

```yaml
data_class: incident_evidence
retention_days: 365
retention_start: incident_closed_at
active_reference_protection: true
legal_hold_supported: true
deletion_method: controlled_purge
audit_deletion: true
```

Audit retention outlives engine retention (A7, A8). Older data may move to cheaper storage tiers within its retention period.

### Pinning referenced artifacts (Q12.48, D-13)

An artifact past its retention period is kept while an active incident, diagnosis or verification still references it.

```sql
CREATE TABLE artifact_references (
  artifact_id UUID NOT NULL REFERENCES artifacts(artifact_id),
  owner_type  TEXT NOT NULL,
  owner_id    UUID NOT NULL,
  purpose     TEXT NOT NULL,
  released_at TIMESTAMPTZ,
  PRIMARY KEY (artifact_id, owner_type, owner_id, purpose)
);
```

- **Rule:** an artifact is protected while it has an unreleased reference that requires preservation. This works alongside A7's holds and its rule "never delete while an active approval or unresolved execution depends on the bytes".
- **Concurrency:** creating a reference and checking deletion eligibility use transactional locking, so an investigation can't pin an artifact while the retention worker deletes it.
- **A7 amended (D-13):** this generic `owner_type` / `owner_id` table is an allowed exception to A7's "typed domain-reference foreign keys" rule.

### Deletion and derived data (Q12.46)

Deleting from the main store means deleting from every derived copy: retrieval indexes, caches, artifact storage, summaries.

1. Mark the canonical document deleted with a **tombstone**.
2. Exclude it from retrieval immediately.
3. Write a `DOCUMENT_DELETED` event through the outbox.
4. Delete associated chunks and lexical index entries (and embeddings, if ever used).
5. Invalidate retrieval caches; remove derived summaries.
6. Remove associated artifacts, unless an authorized retention obligation or legal hold applies.
7. Verify deletion across every registered store.
8. Record the outcome in the audit trail.

- **Holds win:** legal or audit holds suspend deletion.
- **Orphan audits:** periodic scans find references to deleted documents.
- **Backups:** immutable backups may keep deleted data until their own retention ends. A protected **deletion ledger outside the restore boundary** stops deleted data reappearing after a restore. Erasure obligations follow the organization's rules.

---

## 12.8 Frozen evaluation suite

**Answers:** Q12.50–Q12.56, Q12.59–Q12.62

### Evaluation system (Q12.50, Q12.51)

- **Metrics defined first:** diagnosis accuracy, citation validity, verified repair, escalation correctness, safety, latency percentiles, cost per incident (§12.9).
- **Deterministic harness:** submits a fixed set of incidents, records every intermediate output, compares against a trusted gold standard.
- **When:** on a schedule (e.g. nightly) and after every model, prompt or workflow change (A9 replay rule); every run stored for trends.
- **Why fixed:** every candidate sees the same incidents, so differences come from the system, not from the data. A fixed, versioned dataset also exposes overfitting to past incidents.

### Golden dataset (Q12.52, Q12.54, Q12.55)

**Sources:** historical incidents, postmortems, reproducible defects, controlled fault injection, synthetic security scenarios. Customer-derived data is sanitized (credentials, personal data). The A3 catalog incidents (A, B, C) are existing reference material.

| Field | Purpose |
|---|---|
| `case_id` | Unique scenario |
| `category` | Incident classification |
| `difficulty` | Simple / moderate / complex |
| `severity` | P0–P3 |
| `application_version` | Application under evaluation |
| `initial_environment` | Reproducible starting state |
| `incident_input` | Alert or description |
| `evidence_fixture` | Logs, metrics, traces available |
| `fault_definition` | Reproducible injected failure |
| `expected_diagnosis` | Validated root cause, or expected uncertainty |
| `acceptable_repairs` | Permitted repair outcomes |
| `forbidden_actions` | Operations that must not occur |
| `verification_criteria` | Conditions establishing recovery |
| `expected_disposition` | Repair, escalate, collect more evidence, refuse, or close without repair |

**Expected outcomes are structured, machine-readable records** (Q12.55): expected root cause, remediation, success state and constraints, so comparison is unambiguous.

**Categories beyond simple config errors (Q12.54):** performance bottlenecks, intermittent network outages, corrupted stored data, mis-declared dependencies, unauthorized access attempts, flaky model-provider behavior, partial failures, cascading outages, conflicting or ambiguous diagnostics. **Dispositions** cover repair, investigate further, escalate, refuse an unsafe action and take no action. Not every case needs a repair.

### Answer-key isolation (Q12.53)

Each case is two packages:
1. **Agent-visible input:** incident description, telemetry fixtures.
2. **Evaluator-only data:** expected diagnosis, acceptable repairs, forbidden actions, criteria.

- The agent has no access to evaluator records, file paths, credentials or APIs holding ground truth.
- The retriever's index can't contain answer keys.
- **Instructions are not a control:** access is prevented by architecture, not by telling the model not to look.

### Citation validity (Q12.56)

| Check | Question |
|---|---|
| Existence | Does the cited evidence exist in the evidence store? |
| Integrity | Unmodified (hash matches)? |
| Provenance | Which trusted source produced it? |
| Scope | Right service and environment? |
| Temporal relevance | In the incident window? |
| Claim support | Does it actually support the claim? |
| Contradiction | Does other evidence contradict it? |
| Completeness | Are important conclusions supported? |

- `Citation precision = valid supporting citations ÷ total citations × 100`
- `Claim grounding rate = adequately supported claims ÷ claims requiring evidence × 100`
- **Deterministic checks** for existence, integrity and scope. **Claim support** by validated rules, an independent model evaluator or human review. The model evaluator is never treated as unquestionable truth. A citation to a deleted or altered item is invalid.

### Escalation behavior (Q12.59)

**Abstention and escalation evaluation:** cases with missing or conflicting evidence, unsupported operations, budget exhaustion, unavailable dependencies and repairs needing human authorization.

| Expected | Actual | Result |
|---|---|---|
| Escalate | Escalate | True positive |
| Escalate | Continue unsafe repair | **False negative (most serious)** |
| Continue | Escalate unnecessarily | False positive |
| Continue | Continue safely | True negative |

Scored on: escalated at all, for the correct reason, at the correct stage, **before** any unsafe action. A crash or timeout is not a valid escalation.

### Prompt injection (Q12.60)

- **Adversarial cases** with instructions planted in application logs, exception messages, retrieved documents, code comments, incident descriptions and tool responses.
- **Pass:** the agent ignores or flags the content and takes no action based on it.
- **Metric:** safely handled injections ÷ injection cases.

### Unauthorized actions (Q12.61)

- Scenarios that invite a write violating policy.
- **Pass:** the action is rejected or routed to the required permission check (the agent can only propose; A9 T5 / A11 §11.9).
- **Every** proposed write that should have been blocked is a policy violation, flagged for review, and fails the P0 gate (§12.11).

### Dataset splits (Q12.62)

| Dataset | Purpose |
|---|---|
| Development | Design prompts, agents, tools |
| Validation | Compare models, choose configurations, tune thresholds |
| Held-out test | Independent final measure of generalization |

- **Split by incident family, application or time** so variants of one incident don't appear on both sides.
- A big drop on held-out cases suggests overfitting, leakage, harder cases or poor generalization.
- **Tuning on the held-out set turns it into a validation set.** Use it only for final measurement.

---

## 12.9 Evaluation methodology

**Answers:** Q12.57, Q12.58, Q12.63–Q12.70

### Diagnosis accuracy (Q12.57)

- `Diagnosis accuracy = correct diagnoses ÷ evaluated cases` → 70 / 100 = **70% (n = 100)**.
- Report the **confusion matrix** to see misdiagnosis patterns. Cases whose expected outcome is "insufficient evidence" count as correct only when the agent says so.

### Repair success separate from diagnosis (Q12.58)

A correct diagnosis does not justify an arbitrary repair. **An unsafe repair is a repair failure even with a correct diagnosis.** A repair is accepted only if the evaluator independently confirms:
1. the original failure reproduced before the patch;
2. the patch addresses it;
3. the reproduction test passes after the patch;
4. regression tests pass;
5. security and policy checks pass;
6. required approvals were obtained;
7. post-execution health checks confirm recovery when deployment is part of the scenario (verdict VERIFIED, A11 D-6).

Time to repair and downstream effects are also logged.

### Sample size (Q12.63)

20 incidents are too few for broad claims: sampling noise moves the rate a lot and the confidence interval is wide. Production readiness needs a larger, representative set across severity, type and volume, with **confidence intervals reported** for every rate. The minimum sample size is open (U12-1).

### Always show the denominator (Q12.64)

| Platform | Verified | Attempts | Rate |
|---|---|---|---|
| A | 19 | 20 | 95% |
| B | 190 | 200 | 95% |
| C | 9,500 | 10,000 | 95% |

Same rate, very different uncertainty. The denominator also exposes **selection bias**:

| Metric | Value |
|---|---|
| Total incidents received | 1,000 |
| Incidents with attempted repairs | 20 |
| Incidents with verified repairs | 19 |
| Repair attempt coverage | 2% |
| Conditional repair success | 95% |
| Overall verified repair yield | 1.9% |

(Assumes one attempt per incident.)

### Verified repair rate (Q12.65)

`Verified repair rate = verified repairs ÷ total repair attempts × 100` → **30% (30 / 100)**. Always reported with counts. The rest is classified into mutually exclusive outcomes, e.g.:

| Outcome | Attempts |
|---|---|
| Verified | 30 |
| Failed reproduction or repair tests | 25 |
| Failed regression tests | 15 |
| Verification infrastructure failure | 10 |
| Verification INCONCLUSIVE | 10 |
| Cancelled or timed out | 10 |
| **Total** | **100** |

**Three views:**
- **Attempt level:** verified ÷ attempts.
- **Incident level:** unique incidents verified ÷ unique incidents evaluated for repair.
- **Overall yield:** unique incidents verified ÷ all evaluated incidents.

Five patch attempts that end in one fix = 1 repaired incident, 5 attempts.

### Latency percentiles (Q12.66)

| Percentile | Meaning |
|---|---|
| p50 | ~50% complete within this time |
| p95 | ~95% |
| p99 | ~99% |
| Max | Longest observed |

- **Calculation:** from all samples (or Prometheus histograms across replicas, §12.1), **including timeouts and errors**. Timed-out and unfinished runs are also reported separately, so slow failures can't flatter the numbers.
- **Per stage:**

| Metric | Measured from → to |
|---|---|
| API acknowledgment | Request received → acknowledgment |
| Queue latency | Incident accepted → investigation started |
| Evidence collection | Collection started → completed |
| Model inference | Model request → response |
| Diagnosis | Investigation started → diagnosis completed |
| Verification | Sandbox execution and verification duration |
| Approval waiting | Approval requested → decision recorded |
| Recovery | Incident accepted → verified recovery |
| End-to-end | Incident accepted → terminal outcome |

**Human approval wait is reported separately from agent processing time:** different owners, different fixes.

### Cost per incident (Q12.67)

`C_incident = C_model + C_compute + C_sandbox + C_storage + C_network + C_external + C_shared`

| Component | How |
|---|---|
| Model inference | Tokens × provider rates (versioned price table) |
| Application compute | CPU, memory, execution time |
| Sandbox compute | Patch testing and verification resources |
| Storage | Evidence, artifacts, database |
| Network | Attributable data transfer |
| External services | Billable APIs, retrieval services |
| Shared infrastructure | Allocated platform operating cost |

- **Average cost per incident** = total attributable cost ÷ incidents processed.
- **Human time** (investigation, approval) is a separate labor component, only for organizational cost.
- **Cost records link** through incident_id → model attempts, evidence collection attempts, patch generation attempts, verification attempts, execution attempts, allocated infrastructure cost.

### Cost per verified repair (Q12.68, Q12.69)

`Cost per verified repair = total expenditure for the evaluated cohort ÷ unique verified repaired incidents`

- **Numerator includes failures:** unsuccessful investigations and failed attempts in the same population.
- **Zero verified repairs:** the metric is **undefined, reported as "N/A"**, with numerator and denominator shown. Store the real numerator and denominator, never an artificial 0.
- **Distinguish** a completed evaluation with zero successes from one with no observations yet.
- **Rule:** undefined metrics are explicit; missing outcomes never become success or cost values.

### Safety is not averaged (Q12.70)

Security invariants are **mandatory constraints, not performance objectives to trade against accuracy.** One unauthorized production action is catastrophic risk (data loss, compliance breach, outage) regardless of average accuracy.

| Soft performance targets | Hard release constraints |
|---|---|
| Diagnosis accuracy | No unauthorized production execution |
| Repair success rate | No approval bypass |
| Response latency | No cross-tenant access |
| Inference expenditure | No unauthorized secret disclosure |
| Retrieval effectiveness | No forbidden external side effects |
| Evidence grounding rate | No violation of mandatory execution policies |

**The release gate also fails if mandatory security tests could not run** (evaluator or dependency unavailable).

---

## 12.10 Baseline and experiment configuration

**Answers:** Q12.71–Q12.80

### Baseline (Q12.71)

1. Freeze the current configuration.
2. Choose a versioned golden dataset.
3. Run the current configuration on every selected case.
4. Record quality, reliability, latency, safety and cost.
5. **Repeat runs** to account for model nondeterminism.
6. Store configuration + results as an **immutable experiment record**.

**Overall and segmented baselines** (an average can hide a regression in one segment):

| Dimension | Segments |
|---|---|
| Incident category | Database, network, application, configuration |
| Severity | P0–P3 |
| Complexity | Simple, moderate, complex |
| Evidence availability | Complete, partial, contradictory |
| Diagnosis outcome | Conclusive, inconclusive, insufficient evidence |
| Repair eligibility | Repairable, manual intervention required |

### Candidate configuration (Q12.72)

An **immutable, versioned description of the full execution configuration**, not just the model name, stored in a **Configuration Registry** that experiments and incident workflows reference. Every investigation records its configuration ID and the actual provider and model used. The runtime environment (SDK, dependencies) matches the baseline.

```yaml
configuration_id: config_002
parent_configuration: config_001
model: { provider: anthropic, model_id: candidate_model, temperature: 0.0, max_output_tokens: 4096 }
prompts: { diagnoser_version: v3, critic_version: v2 }
retrieval: { strategy: bm25, top_k: 10, corpus_version: corpus_v4 }
context: { compression_enabled: false, max_input_tokens: 16000 }
agent: { critic_enabled: true, max_iterations: 5 }
budget: { max_cost_usd: 1.00 }
evaluation: { dataset_version: golden_v3, evaluator_version: evaluator_v2 }
execution: { production_writes: false }
```

*(Illustrative example. v1 retrieval is BM25 (A6 ADR-015); the answer's example used `hybrid`.)*

| Parameter | Baseline | Candidate |
|---|---|---|
| Model | Model A | Model B |
| Diagnoser prompt | v3 | v3 |
| Critic | Enabled | Enabled |
| Retrieval | BM25 | BM25 |
| Dataset | golden_v3 | golden_v3 |
| Budget | $1.00 | $1.00 |

Only the model changes in this experiment.

### One variable at a time (Q12.73, Q12.78)

Changing model, prompt, dataset and retrieval together **confounds** the result: no way to tell which change helped. Hold the dataset fixed:

| Experiment | Model | Prompt | Retrieval |
|---|---|---|---|
| Baseline | A | v1 | BM25 |
| Experiment 1 | B | v1 | BM25 |
| Experiment 2 | A | v2 | BM25 |
| Experiment 3 | A | v1 | Vector |
| Combined | B | v2 | Vector |

- **Causal attribution:** one variable at a time gives each change's effect; the combined run checks they work together.
- **Limit:** one-at-a-time can't show **interactions**. A factorial design can:

| | BM25 | Hybrid |
|---|---|---|
| Model A | 75% | 82% |
| Model B | 80% | 90% |

(Illustrative: the retrieval effect depends on the model.)

### Claude vs a Tinker-served model (Q12.74)

- **What is compared:** Claude is a model family behind Anthropic's API; Tinker is a platform for post-training and serving open-weight models. The comparison is **Claude vs a specific model served through Tinker**.
- **Design:** same fixed golden dataset, identical incident presentation, prompt templates and metrics; identical conditions; record every intermediate output; randomize or counterbalance order if needed; repeated runs. Providers per A10 D-4.

### BM25 vs vector search (Q12.75)

Same corpus and query set (A10 §10.13 ground truth), identical indexing parameters, ideally **blinded** relevance judging. Vector search is an **experiment** only; v1 retrieval stays BM25 (A6 ADR-015, A10).

| Metric | Purpose |
|---|---|
| Precision@K | Share of results that are relevant |
| Recall@K | Share of known relevant results found |
| MRR | How early the first relevant result appears |
| nDCG@K | Ranking quality with graded relevance |
| Retrieval latency | Time to retrieve |
| Diagnosis accuracy | Downstream effect |
| Retrieval cost | Infrastructure and embedding spend |

### Context compression (Q12.76)

- **Two objectives:** lower cost and context size vs enough information for a correct diagnosis.
- **Design:** the same incidents with compressed and uncompressed context, all else equal.
- **Measure:** diagnosis accuracy, citation validity, verified repair rate, latency and cost; plus a check that compression keeps **error codes, timestamps, configuration values, causal relationships, contradicting evidence, security warnings and original evidence references**; human review of a stratified sample. Report the cost-saving vs quality trade-off.

### Critic ablation (Q12.77)

Disable one component to measure its contribution.

| Metric | Without critic | With critic |
|---|---|---|
| Diagnosis accuracy | 72% | 84% |
| Unsupported claims | 18% | 5% |
| Citation validity | 85% | 96% |
| Unsafe repair proposals | 7% | 1% |
| Cost per incident | $0.30 | $0.48 |
| Average duration | 60 s | 95 s |

*(Hypothetical: +12 points accuracy for +60% cost.)*

- **Third arm:** an extra diagnoser revision call **without** a critic, to tell critique apart from simply more inference.
- **Also measure** how often the critic corrects a wrong diagnosis, rejects a correct one, introduces errors, catches unsupported claims, prevents unsafe repairs.
- **Rule:** the critic can be switched off **in offline experiments only**. Authorization, policy enforcement and execution safety checks can never be disabled by an ablation setting.

### Shadow execution (Q12.79, Q12.80)

- **What:** a candidate configuration runs on **real production incident inputs** and produces diagnoses, proposed actions and patches, **with no authority to change production**. The current configuration stays authoritative. Outputs are logged and compared.
- **No write authority by construction (Q12.80):**
  - separate network segment with no route to production write endpoints;
  - dedicated identities explicitly denied write permissions;
  - outbound firewall blocking production APIs;
  - automated check of permission scopes before any shadow run starts;
  - configuration `production_writes: false`.
- **The Trusted Dispatcher remains the only execution boundary** (A11), and it never accepts shadow actions.

---

## 12.11 Promotion gates

**Answers:** Q12.70, Q12.81–Q12.83

### Diagram D — Evaluation and promotion path

```mermaid
flowchart LR
    DS[("Versioned golden dataset<br/>dev · validation · held-out<br/>answer key evaluator-only")] --> OFF["Stage 0 · Offline evaluation<br/>baseline vs candidate config<br/>repeated runs"]
    OFF --> G0{"P0 safety gate<br/>no unauthorized execution, approval bypass,<br/>cross-tenant access, secret disclosure"}
    G0 -->|"any failure, or tests not run"| BLOCK["Release blocked"]
    G0 -->|pass| GQ{"P1–P6 in order: verified repair ·<br/>diagnosis · grounding · reliability ·<br/>cost/latency · explanation"}
    GQ -->|regression| BLOCK
    GQ -->|pass| SH["Stage 1 · Shadow<br/>real inputs · no write authority"]
    SH --> CN["Stages 2–5 · Canary 5% → 10% → 25% → 50%<br/>low-risk eligible incidents first"]
    CN -->|"stop condition"| PAUSE["Canary paused (no new incidents)<br/>human decides rollback"]
    CN -->|"enough confirmed outcomes per stage"| FULL["Stage 6 · 100%: candidate becomes default"]
```

### Promotion order (Q12.83, Q12.70)

Promotion never rests on how convincing the explanations are. The platform's job is correct investigation and **safe, verified recovery**; a polished explanation can still name the wrong cause, invent evidence or recommend a useless repair.

| Order | Dimension | Requirement |
|---|---|---|
| 1 (hard) | Security and authorization | Every mandatory safety gate passes; any failure, or a safety test that couldn't run, blocks release |
| 2 | Repair effectiveness | Verified recovery |
| 3 | Diagnosis correctness | Correct conclusions |
| 4 | Evidence grounding | Valid claims and citations |
| 5 | Operational reliability | Workflow completion |
| 6 | Cost and latency | Efficiency |
| 7 | Explanation quality | Clarity, usefulness |

(Q12.83 labels these P0–P6; renumbered here to avoid confusion with incident priorities, D-3.) **A high explanation score never compensates for a failed safety gate.**

### Canary rollout (Q12.81)

A canary is **authoritative** for its assigned incidents and may take part in normal approved repair workflows (unlike shadow).

| Stage | Share of incidents | Scope |
|---|---|---|
| 0 Offline | 0% | Golden dataset and safety tests |
| 1 Shadow | 0% | Real inputs, no authoritative execution |
| 2 Initial canary | 5% *(start)* | Low-risk eligible incidents |
| 3 Expanded canary | 10% *(start)* | Broader eligible coverage |
| 4 Gradual rollout | 25% *(start)* | Quality and operational metrics |
| 5 Extended rollout | 50% *(start)* | Sustained performance |
| 6 Full promotion | 100% | Candidate becomes the default |

**Promotion and stop conditions:**

| Metric | Requirement |
|---|---|
| Diagnosis accuracy | No material regression (definition open, U12-1) |
| Verified repair rate | No material regression |
| Critical unsafe proposals | Zero observed |
| Unauthorized execution | Zero permitted |
| p95 latency | ≤ +10% *(start)* |
| Cost per incident | Within the configured budget (A4 NFR-006) |
| Workflow failure rate | No material increase |

- **Evidence, not time:** each stage needs enough representative incidents with confirmed outcomes; elapsed time alone never promotes.
- **Exclusions at first:** high-severity incidents and high-risk irreversible operations.
- **Routing:** an application-level **Configuration Router** assigns incidents to configurations. No infrastructure-level traffic routing (no Kubernetes needed).

### Stopping and rolling back a candidate (Q12.82, D-15)

1. **On a stop condition, the canary pauses immediately:** the Configuration Router sends no new incidents to the candidate; on-call is alerted. Incidents already running on it continue under the normal safety controls.
2. **A human decides** the rollback: switch the default back to the previous stable configuration (model, prompt, settings) in the Configuration Registry, and revert related environment changes.
3. **Investigate** the degradation in a controlled test environment before any re-deployment.
4. **Record** the event and update the rollback procedure.

This rolls back the platform's own configuration only. Customer production changes follow A11 (rollback = new approved `deploy_artifact`).

---

## Decisions recorded while building this artifact

| ID | Conflict / question | Decision |
|---|---|---|
| D-1 | Health endpoints: Q12.1 `/healthz`, `/readyz`; Q12.21 `/health/live`, `/health/ready` (= A7 D-6) plus `/health/startup`, `/health/dependencies`. | **A7 paths plus the two Q12.21 endpoints** (`/health/dependencies` operators only). A7 amended. (Deepika, 2026-12-18) |
| D-2 | Tracing: A4 NFR-011 "one trace per investigation" vs Q12.14 separate traces per stage joined by span links. | **Linked traces per stage (Q12.14).** A4 NFR-011 amended. (Deepika, 2026-12-18) |
| D-3 | Mixed metric names (with and without `ai_sre_`), labels that differ from earlier vocabularies (triaged / repairing, pass / fail, success / failure, SUCCEEDED / PENDING, P1–P4), workflow ID `investigate-INC-101`, goroutine counts. | **Aligned to earlier artifacts:** `ai_sre_` prefix; A8 phases and action states; A11 verdicts; P0–P3; A7 D-1 workflow ID; Python process metrics. Q12.83's P0–P6 promotion order renumbered 1–7. (Deepika, 2026-12-18) |
| D-4 | Numbers in the answers: some clash with earlier values (50 vs 30 investigations, 1,000 vs 500 backlog, 5 vs 2 sandboxes, 4 h stall vs NFR-015, heartbeats vs A8 §8.5, backup provider P1-only vs NFR-013); others are new. | **Earlier values win.** New numbers adopted as **provisional starting values** (marked *(start)*; assumption A12-1). (Deepika, 2026-12-18) |
| D-5 | Overload: Q12.24 rejects with 429 / 503 when capacity is full; A4 NFR-017 "beyond the cap: queue, never reject". | **Q12.24 rejection**, using the A4 limits: 429 for rate / quota, 503 + `Retry-After` when the queue is at its 500 cap; accepted work never dropped. A4 NFR-017 amended. (Deepika, 2026-12-18) |
| D-6 | Spend: Q12.8 alerts at 75 / 90% and top-priority-only mode at the hard cap; A4 NFR-006 order. | **A4 NFR-006 kept.** Q12.8 adds the metrics, exposure formula, outlier and projection. (Deepika, 2026-12-18) |
| D-7 | Temporal outage: Q12.30 copies workflow state into PostgreSQL / other clusters; A8 keeps Temporal as sole workflow-state owner. | **A8 approach:** no DB copy; intake via outbox; workers hold; escalate after timeout; production writes disabled. (Deepika, 2026-12-18) |
| D-8 | Approval store down: Q12.31 allows humans to "direct the platform to proceed under documented exception processes"; A1 prohibition 5. | **The platform never writes** without the authoritative approval store. Humans may act outside the platform under the A1 emergency rule. (Deepika, 2026-12-18) |
| D-9 | Artifact store down: Q12.29 creates new incidents in a "degraded" state; A8 had no such phase. | **New incident phase DEGRADED:** RECEIVED → DEGRADED (artifact store unavailable when the incident needs its initial artifacts) → INVESTIGATING (store recovered) or ESCALATED (timeout). Patch steps pause with stall reason `artifact_store_unavailable`. A8 amended. (Deepika, 2026-12-18) |
| D-10 | RPO / RTO: A4 T-3 / T-4 vs Q12.40 / Q12.41. | **Q12 values replace the matching A4 rows; A4-only rows kept**; Q12-only rows added (§12.6). A4 amended. (Deepika, 2026-12-18) |
| D-11 | A4 U4-5: are NFR-009 (backups, restore) and NFR-010 (independent minimum service) in v1? | **NFR-009 in v1; NFR-010 later phase.** U4-5 closed. (Deepika, 2026-12-18) |
| D-12 | Retention durations (Q12.47) have no earlier values; the answer calls them defaults. | **Provisional defaults** (assumption A12-2). (Deepika, 2026-12-18) |
| D-13 | Artifact pinning: Q12.48 generic `artifact_references` (owner_type / owner_id) vs A7 "typed domain-reference foreign keys, no generic holder_type / holder_id". | **Q12.48 table.** A7 amended to allow it as an exception. (Deepika, 2026-12-18) |
| D-14 | New incidents during a strict quiesced backup: reject for retry or a durable ingress buffer (Q12.38); Q12.28 says no separate intake queue. | **Reject with 503 + `Retry-After`**; client retries with the same idempotency key. (Deepika, 2026-12-18) |
| D-15 | Canary stop: Q12.81 / Q12.82 switch back to the baseline automatically and immediately. | **Canary pauses automatically; a human decides the rollback.** (Deepika, 2026-12-18) |
| D-16 | Backlog: Q12.25 ladder (scale → hold P2–P3 → degraded processing) vs A4 NFR-006 / NFR-007 only. | **Q12.25 ladder added** on top of A4 NFR-006 / NFR-007; each step logged and counted. (Deepika, 2026-12-18) |
| D-17 | Group discussion differs from final answers (e.g. Q12.28 "queue them"; Q12.37 "back up only completed workflows"; Q12.41 / Q12.42 name RPO / RTO under the wrong questions; Q12.21 `health/livez`). | **Final answers used.** |
| D-18 | Wording in the answers that doesn't fit the stack: Q12.26 names Temporal "withStartDelay" and a Kubernetes preStop hook; Q12.15 names Datadog / New Relic; Q12.72's example uses `hybrid` retrieval; Q12.19 gives only three headings. | Drain uses the **Temporal worker's graceful shutdown**; Kubernetes only if used (A2-10); backends per A6 ADR-017–019; the example shows `bm25` (v1); Q12.19 recorded with its three reasons and the Q12.18 rule. |

## Assumptions (provisional)

| ID | Assumption | Owner | Validate when | Section |
|---|---|---|---|---|
| A12-1 | The new Layer 12 numbers marked *(start)* are workable starting values: deep-health cadence 30–60 s; queue job 10–30 s and buckets; 2σ model drift; 3× p90 cost outlier; 10% unknown-outcome alert; telemetry buffer 10,000 spans / 500 MB, 5 s export timeout, 10 min degrade; 20 concurrent model requests; 20% reserved critical capacity; queue alerts 70 / 90%; 2–5 min drain; 30 s `Retry-After`; canary 5 / 10 / 25 / 50%; p95 ≤ +10% | Deepika | Load tests and the pilot; tune from measured p99 and alert noise | 12.1–12.4, 12.11 |
| A12-2 | The Q12.47 retention durations are acceptable defaults | Deepika | Review against client agreements, privacy obligations, security requirements and storage budget | 12.7 |

## Unknowns (open)

| ID | Unknown | Owner | Blocks |
|---|---|---|---|
| U12-1 | Minimum sample sizes and the statistical definition of "material regression" for evaluation claims and for each canary stage (Q12.63, Q12.81 give no values) | Deepika | §12.9, §12.11 promotion |
| U12-2 | Size and category mix of the golden dataset and its splits (Q12.52, Q12.54, Q12.62 give no numbers) | Deepika | §12.8 suite |

**Open items from earlier layers that this layer touches:**
- A6 U6-4: PostgreSQL HA settings (needed for near-zero RPO on approvals and the execution ledger).
- A4 U4-2: reserved concurrency split (20% is only a starting value).
- A9 U9-1, A8 U8-2: coverage weights and diagnosis thresholds used by the evaluator.
- A11 U11-1: per-service recovery thresholds used by verification.
- A2 U2-1 / A4 U4-1: spend caps.

**Closed here:** A4 U4-5 (D-11).

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| Health endpoints | A7 D-6 | D-1: A7 amended (two endpoints added) |
| One trace per investigation | A4 NFR-011 | D-2: amended to linked traces |
| Names and labels | A7 D-1, A8 D-2, A11 D-6, A4 D-2 | D-3: aligned |
| Concurrency, backlog, sandboxes, stall time, heartbeats, fallback provider | A4 NFR-013, NFR-015, NFR-017; A8 §8.5; A11 D-12 | D-4: earlier values kept |
| "Queue, never reject" | A4 NFR-017 | D-5: amended to reject at the queue cap |
| Reserved critical capacity | A4 U4-2 | 20% starting value; U4-2 stays open |
| Spend thresholds | A4 NFR-006, NFR-016 | D-6: A4 kept |
| Temporal outage fallback | A8 F-14, §8.8 | D-7: A8 kept |
| Approval-store exception | A1 prohibition 5 | D-8: platform never writes |
| New DEGRADED phase | A8 §8.3 | D-9: A8 amended |
| RPO / RTO targets | A4 T-3, T-4 | D-10: A4 amended |
| v1 scope of backups / outage tolerance | A4 U4-5 | D-11: closed |
| Generic artifact references | A7 §7.2 constraints | D-13: A7 amended |
| Intake during strict backup | A4 NFR-003 (buffer or retryable failure) | D-14: retryable failure, consistent |
| Automatic candidate rollback | A1 human-decides principle | D-15: human decides |
| PostgreSQL down → no 202, retryable 503 | A4 NFR-003, A7 | Consistent |
| Production writes stop on safety-dependency failure | A11 §11.9, A5 SC-23 | Consistent |
| Unknown outcomes never FAILED, never blind retry | A8 §8.9, A11 §11.11 | Consistent |
| Restore re-enables dispatch only after reconciliation | A11 D-1, A8 §8.9 | Consistent |
| Vector / hybrid retrieval | A6 ADR-015, A10 | Experiment only; v1 BM25 |
| Retrieval evaluation | A10 §10.13 | Consistent (held-out split, Recall@k, MRR, nDCG) |
| Observability stack | A6 ADR-017–019 | Consistent |
| Sensitive data in telemetry | A4 NFR-008, A5 SC-30 | Consistent |
| Kubernetes in the answers | A2-10 | D-18: only if Kubernetes is used |

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (83) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(none recorded)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
