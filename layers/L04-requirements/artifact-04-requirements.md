# Artifact 4 — Requirements Specification

**Layer:** L04 · Functional and Non-Functional Requirements
**Central question:** What must the system do, and how well must it do it?
**Built from:** [A1 — PRD](../L01-problem-discovery/artifact-01-prd.md), [A2 — Scope and Constraints](../L02-scope-constraints/artifact-02-scope.md), [A3 — Incident and Evidence Catalog](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md)
**Sources:** `inputs/conversation_log.docx` (final answers, Q4.1–Q4.34). The group discussion is used only for the conversation log.
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-17

> **Amended after L11 (2026-12-18, A11 D-1, D-2, D-11, D-12, D-16).** FR-016 is now partly v1: after human approval, the Trusted Dispatcher deploys the approved artifact (`deploy_artifact` only). Canary, automatic rollback and other operations stay later phase. The human release path is removed. T-1 patch row set to the 10-min repair-stage cap. U4-4 closed. See D-11.

> **Amended after L12 (2026-12-18, A12 D-2, D-5, D-10, D-11).** NFR-011 uses linked traces per stage. NFR-017 rejects new work (429 / 503) at the queue cap instead of "never reject". T-3 / T-4 take the Q12.40 / Q12.41 targets where they overlap. U4-5 closed: NFR-009 is v1, NFR-010 is later phase. See D-12.

> **Amended (2026-12-18, consistency pass for the AISRE System Design v0.1).** FR-015, FR-017 and FR-018 now state the later decisions they had not caught up with (A11 D-9, D-6, D-11; A8 §8.7). See D-13.

> **Layer rule (worksheet):** distinguish *what the system does* from *how well it must do it*. Every requirement must be measurable. A requirement that can't be tested is not yet a requirement. In Part C, every unmeasured value is marked **provisional**.

## Section tracker

The worksheet's seven sections are the seven fields every requirement carries. The [Requirements Register](#requirements-register) below holds the requirements, and each row cites the question it answers. All 34 questions are covered.

| Required section | Questions this section answers | Done |
|---|---|---|
| 4.1 Requirement ID | All (Q4.1–Q4.34): one or more IDs per question | ☑ |
| 4.2 Description | Q4.1–Q4.15 (functional), Q4.16–Q4.27 (non-functional), Q4.28–Q4.34 (quantified) | ☑ |
| 4.3 Priority | Q4.28, Q4.29 (stated as Must). Others TBD (D-6) | ☑ |
| 4.4 Measurement | Q4.16, Q4.19, Q4.26, Q4.28, Q4.29 | ☑ |
| 4.5 Acceptance criterion | Q4.1, Q4.17, Q4.19, Q4.26–Q4.34 | ☑ |
| 4.6 Validation method | Q4.17, Q4.19, Q4.24–Q4.29 | ☑ |
| 4.7 Related milestone | TBD for all. Set in Layer 13 (M0–M5) (D-6) | ☑ |

**Severity labels.** The final answers use Sev 1 / Sev 2 / Sev 3-and-below. Artifacts 2–3 use P0–P3. This artifact maps **Sev 1 = P0, Sev 2 = P1, Sev 3 and below = P2–P3** (D-2).

---

## Diagram A — Functional flow, v1 scope versus later phase (Q4.1–Q4.15)

```mermaid
flowchart TD
    S(["Submission<br/>API · CLI · monitoring"]) --> AU["Authenticate · authorize · validate<br/>FR-001, FR-007"]
    AU --> DD{"Duplicate or related?<br/>FR-005, FR-006"}
    DD -->|duplicate| ATT["Attach to existing incident<br/>count++ · no new page"]
    DD -->|new| P["Persist incident + outbox event<br/>FR-002, FR-003"]
    P --> ACK(["Acknowledge with ID<br/>NFR-P1"])
    P --> PG["Page on fast path (P0/P1)<br/>NFR-004"]
    P --> Q["Priority queue · worker lease<br/>NFR-007, NFR-017"]
    Q --> EV["Evidence collection<br/>FR-008"]
    EV --> DG["Diagnosis: deterministic stage → hypotheses<br/>→ claim verification → ranking<br/>FR-009, FR-010, FR-011"]
    DG -->|inconclusive| INC["Inconclusive record + handoff<br/>FR-012"]
    DG -->|accepted by human| PT["Patch in sandbox → tests → PR<br/>FR-013, FR-014"]
    PT --> RV{{"Human review + approval<br/>bound to commit hash · FR-015"}}
    RV --> DSP["v1: Trusted Dispatcher deploys<br/>the approved artifact · deploy_artifact only<br/>FR-016 (D-11)"]
    RV -. later phase .-> EX["Canary rollout + auto-rollback<br/>FR-016 later-phase part"]
    DSP --> VR["Recovery verification<br/>FR-017"]
    EX -.-> VR
    VR --> CL{{"Human confirms closure"}}
    X(["Cancel at any point<br/>FR-018"]) -.-> Q
    TL[("Append-only timeline<br/>FR-019")]

    classDef gate fill:#fdeee4,stroke:#c2410c,color:#16202a
    classDef later fill:#f3f5f7,stroke:#93a0ad,stroke-dasharray:4 3,color:#5b6876
    class RV,CL gate
    class EX later
```

## Diagram B — Time budget from detection to investigation (Q4.19, Q4.28, Q4.29, Q4.20)

```mermaid
flowchart LR
    T0["t0 alert fired<br/>at source"] --> T1["t1 received<br/>at intake edge"]
    T1 -->|"intake p95 ≤ 500 ms<br/>p99 ≤ 1.5 s · NFR-P1"| T4["t4 durable<br/>acknowledgement"]
    T4 -->|"publication p95 ≤ 1 s<br/>(P0/P1 lane ≤ 500 ms) · NFR-P2/P3"| W["event visible<br/>to workers"]
    W --> FD["first diagnosis<br/>(deterministic)<br/>P0 1 min · P1 2 min"]
    FD --> DX["full diagnosis<br/>P0 10 min · P1 15 min"]
    DX --> SL["soft limit<br/>P0 30 min · P1 1 h<br/>→ human decision"]
    SL --> HC["hard ceiling<br/>P0 4 h · P1 8 h<br/>→ automation stops"]
    T0 -. "t4−t0 p99 ≤ 30 s (P0/P1)<br/>page delivered t6−t0 p95 ≤ 60 s (P0)" .-> PG["page<br/>delivered"]
```

---

## 4.1 Requirement ID

**Answers:** all questions, through the register.

- `FR-nnn` = functional. `NFR-nnn` = non-functional.
- IDs already given in the final answers are kept: FR-001–FR-004 (Q4.1) and NFR-P2–NFR-P5 (Q4.29). NFR-P1 is used for Q4.28 so the intake-path IDs stay together (D-7).
- IDs are stable. A requirement that is superseded keeps its ID with status *superseded*, and is never reused.

## 4.2 Description

**Answers:** Q4.1–Q4.34.

- One sentence: *what* the system does (FR) or *how well* it does it (NFR).
- Where a requirement only applies after the later-phase execution milestone, its description says **[later phase]** (D-1).

## 4.3 Priority

**Answers:** Q4.28, Q4.29.

- **Must** wherever the final answers state it: NFR-P1–NFR-P5.
- Everything else is **TBD** until Layer 13 (D-6).

## 4.4 Measurement

**Answers:** Q4.16, Q4.19, Q4.26, Q4.28, Q4.29.

- Measured at the platform boundary, from server-side timing **plus** external synthetic probes (Q4.19, Q4.28).
- Always percentiles: p50, p95, p99, max. Never averages alone (Q4.19, Q4.26).
- Sliced by source, severity, region and load level (normal versus 10× burst).
- Source timestamps are used where clocks can be trusted. Clock skew is flagged (Q4.19).
- Stage timings must add up to the end-to-end total. Unexplained time ≤ 5% (Q4.26).

## 4.5 Acceptance criterion

**Answers:** Q4.1, Q4.17, Q4.19, Q4.26–Q4.34.

Each criterion is a pass/fail threshold, written in the register. Any value the final answers mark as unmeasured is labelled **(prov.)**.

## 4.6 Validation method

**Answers:** Q4.17, Q4.19, Q4.24–Q4.29.

| Method | Used for |
|---|---|
| Load and burst test (10× peak for 15 min) | Latency, concurrency, ack bounds |
| Fault injection and chaos (kill workers, broker or DB down, latency injection) | Crash recovery, degradation, event loss |
| Synthetic probes (every 30 s, from 3 locations) | Intake availability and latency in production |
| Restore and DR drills (quarterly / twice yearly) | RPO, RTO, MTD |
| Seeded tests (slow cases, flawed patches, regressions) | Observability, reviewer quality |
| Output and telemetry audits | Redaction, labelling of degraded outputs |

## 4.7 Related milestone

**Answers:** —

All requirements are **TBD**. Milestones M0–M5 are defined in Layer 13, which maps every requirement to one (D-6).

---

## Requirements Register

Columns follow the worksheet: ID · Description · Priority · Measurement · Acceptance criterion · Validation method · Milestone. **Q** is the question each row answers.

### A. Functional requirements

| ID | Q | Description | Priority | Measurement | Acceptance criterion | Validation method | Milestone |
|---|---|---|---|---|---|---|---|
| FR-001 | 4.1 | Accept and validate incident submissions (API, CLI, UI, monitoring integration). Authenticate, then authorize against org, environment and service | TBD | Submissions accepted vs rejected | Valid submissions receive a unique incident reference | Integration test | TBD |
| FR-002 | 4.1 | Persist incident and investigation records, with separate IDs. One incident can have several investigations | TBD | Records after restart | Records survive application restart | Restart test | TBD |
| FR-003 | 4.1 | Schedule investigations asynchronously and reliably (transactional outbox or equivalent). High severity notifies humans without waiting for the investigation | TBD | Incidents persisted without a scheduled investigation | Accepted incidents are never silently lost before execution | Fault injection | TBD |
| FR-004 | 4.1 | Expose investigation status and outcome | TBD | Status API | Engineers can retrieve current progress and outcome | API test | TBD |
| FR-005 | 4.2 | De-duplicate alerts. Use idempotent event ingestion plus a deterministic fingerprint (source, rule ID, service/host, environment). Use a dedup window, e.g. 30 min (prov.). Make the check atomic | TBD | Incidents created per duplicate burst | Retried webhook (×3) → 1 incident with occurrence count 3. Two simultaneous identical alerts → 1 incident. Every raw alert kept and linked. Notify only on creation, severity increase, escalation or reopen | Replay and concurrency test | TBD |
| FR-006 | 4.2 | Correlate related, non-identical alerts into a parent incident. Below a confidence threshold, *suggest* the grouping rather than merge. Allow manual merge and split. Flag flapping alerts | TBD | Grouping accuracy | Distinct failures are not merged silently. Low-confidence groupings are shown as suggestions | Seeded alert sets | TBD |
| FR-007 | 4.3 | Mandatory fields: org/tenant scope, canonical service ID, environment, observed timestamp, symptom, submission source, authenticated identity. Org scope and identity come from the auth context, never the request body. Conditional: region/cluster, external alert ID, repo, deployment ID, trace ID | TBD | Rejections by reason | Missing service → request for info. Ambiguous → candidate list. Unauthorized → rejected. Registry down → "identity resolution blocked". Raw alert preserved even if the investigation can't start | Contract tests | TBD |
| FR-008 | 4.4 | Evidence collection is bounded, asynchronous and capability-driven: plan → resolve providers → parallel queries → normalize → validate → persist → evaluate gaps → targeted follow-up. Read-only, least-privilege, **delegated per-requester (on-behalf-of), short-lived credentials** scoped to the incident (A5 D-3). One connector per source, each with its own timeout, retry, rate limit and circuit breaker. Immutable versioned evidence with provenance. Large payloads go to object storage | TBD | Per-source result state: complete · empty · partial · stale · unavailable · unauthorized · unsupported | Empty is never confused with unavailable. A failed source is recorded as a gap, never omitted. Collection never blocks incident creation, notification or routing | Connector contract tests, fault injection | TBD |
| FR-009 | 4.5 | Represent each hypothesis as a structured, versioned record: ID, investigation link, falsifiable claim, category, mechanism, supporting **and** contradicting evidence, predictions, missing evidence, next discriminating test, confidence band with rationale, status, provenance, version history. Always include an "other/unknown" slot | TBD | Schema validation | Contradicting evidence field is mandatory. No uncalibrated numeric probabilities | Schema tests | TBD |
| FR-010 | 4.6 | Generate diagnoses with a hybrid pipeline: frozen evidence snapshot → timeline → deterministic signals → bounded hypotheses (≤ 5 + other) → score on temporal fit, causal path, coverage, contradictions, specificity, prior likelihood → claim verification → rank with confidence band → discriminating tests → human review | TBD | Cited facts verified against evidence | Every cited fact exists in the evidence. Inferences are labelled. Model, prompt, ruleset and snapshot ID recorded. The deterministic stage still produces a timeline and change list if the model is unavailable | Output audit, model-down test | TBD |
| FR-011 | 4.7 | Compare conflicting hypotheses. Classify the conflict (genuine, unreliable evidence, both true, missing evidence). Weight evidence by quality and by how well it discriminates. Score on identical criteria. Weigh contradictions heavily. Test compatibility. Propose a tie-breaker test | TBD | Confidence gap | If the gap is small relative to evidence quality, output "inconclusive between A and B". No tie broken by default ordering | Seeded conflict cases (e.g. A3 Incident A, H1 vs H2) | TBD |
| FR-012 | 4.8 | Inconclusive diagnosis is a first-class state. Types: *insufficient evidence*, *inconclusive (competing)*, *inconclusive (no fit)*. Record holds reason code, confidence ceiling, remaining hypotheses, ruled-out causes, established facts, gaps, ranked next actions, suggested handoff, mitigation options that don't depend on the cause (human-approved), provenance | TBD | Record completeness | Never presented as a low-confidence guess or an empty result | Seeded A3 Incident C | TBD |
| FR-013 | 4.9 | Convert an accepted diagnosis into a proposed patch. Only from a human-accepted (or explicitly requested high-confidence) diagnosis. Check faster mitigations first. Patch brief → locate fault → **reproduce first** → smallest fix on an isolated sandbox branch with no production credentials → self-review → PR labelled AI-generated → owner review | TBD | Patches with reproduction | No patch from inconclusive or competing diagnoses. No automated merge. Every patch is logged and replayable | Pipeline tests | **MVP** (M-number set in L13) |
| FR-014 | 4.10 | Test patches in layers: reproduction (fails before, passes after, for the right reason) → static checks → existing suite vs baseline → new tests with mutation check → behavioural diff → traffic replay → staging under incident conditions → compatibility → independent review → canary | TBD | Verification level reported on the PR: **L0** unverified · **L1** reproduced and fixed · **L2** regression-hardened · **L3** realistic · **L4** production-confirmed | Higher-risk areas (auth, payments, migrations, infrastructure) need a higher level before full rollout | Test-harness checks | **MVP** (M-number set in L13) |
| FR-015 | 4.11 | Human review and authorization. Compute a risk tier → route reviewers by the A11 D-9 quorum (low: 1 designated approver. medium: 1 service owner. high: 2 distinct qualified approvers. critical: multiple designated roles. Any authorized rejection vetoes) (D-13) → one-page review package → checklist (written note for medium/high) → decision (approve, approve with conditions, request changes, reject, escalate). Expedited path for P0 | TBD | Approvals bound to commit hash | The agent can't approve its own patch. The requester can't be the sole approver. Any new commit, test or plan change invalidates the approval | Audit, seeded flawed patches | **MVP** (M-number set in L13) |
| FR-016 | 4.12 | Platform-executed rollout. **v1 (D-11, A11 D-1, D-2):** after human approval, the Trusted Dispatcher deploys the verified artifact with `deploy_artifact`, the only v1 operation: re-validate approval at execution, build once (signing decided in L13, A11 D-4), pre-deploy checks, per-service lock, expected-revision check. Rollback in v1 = a new approved `deploy_artifact` of the previous verified artifact (A11 D-3). **[later phase]:** canary with pre-agreed thresholds, **automatic rollback on breach**, staged expansion, human stop overrides, any other operation | TBD | Rollout stage records | Never proceeds on a stale approval. One change at a time per service | Staging rollout tests | TBD (v1 part per A11; rest later phase) |
| FR-017 | 4.13 | Verify recovery. Recovery definition fixed **before** the repair. Compare to baseline. Check symptom, user-impact and system-health signals from more than one source. Stabilization period, then an observation window of at least 15 min, extended by failure type (A11 D-11; U4-4 closed) (D-13). Check for hidden damage and regressions | TBD | Verdict: VERIFIED · FAILED · INCONCLUSIVE (A11 D-6; partial recovery and regression = FAILED) (D-13) | A missing source counts as a gap, not as healthy. Relapse monitoring after closure. **A human confirms closure** | Seeded recovery scenarios | TBD |
| FR-018 | 4.14 | Cancellation is a controlled state transition, not a delete. Options: stop the investigation / withdraw the incident / close as resolved. Authority checked, reason required, impact preview, work halted by type. After a production write has started, cancellation stops further work, reconciles and reports the true outcome; any reversal is a separate approved rollback action (v1, A8 §8.7 Q8.37; D-13) | TBD | Final-state summary | Never leaves production half-changed. Nothing deleted. Reversible. Idempotent and race-safe. Doesn't suppress future alerts | Race tests | TBD |
| FR-019 | 4.15 | One append-only timeline per incident covering every human, AI and system action. Each entry: timestamp (event and recorded), actor, action type, summary, reason, links, outcome, detail, integrity data. Views: stream, filters, key moments, causal links, swimlanes, metric overlay, replay. API and export | TBD | Completeness check against sources of truth | Corrections are new entries. Entries written before the next step proceeds. AI statements labelled | Periodic completeness check | TBD |

### B. Non-functional requirements

| ID | Q | Description | Priority | Measurement | Acceptance criterion | Validation method | Milestone |
|---|---|---|---|---|---|---|---|
| NFR-001 | 4.16 | Intake availability SLO | TBD | Successfully accepted eligible submissions ÷ total eligible submissions (success = authenticated, validated, durably persisted, dedup handled, scheduling recorded, ack within latency objective) | ≥ **99.9%** monthly (prov., may rise to 99.95–99.99%). A 202 followed by a lost incident counts as a failure | Synthetic probes, SLO reporting | TBD |
| NFR-002 | 4.17 | Recover from a worker crash without losing progress. Checkpoint after every step, leases plus heartbeats plus fencing, idempotent steps, stored model responses reused | TBD | Kill-worker tests | Crash detected ≤ 30 s. Resume ≤ 60 s. Loss ≤ one in-flight step. **0** duplicate pages, PRs, deployments or timeline entries. ≥ 99.9% complete without a human | Fault injection, chaos tests | TBD |
| NFR-003 | 4.18 | Database unavailability puts the platform in controlled degraded mode: NORMAL → DEGRADED → SAFE HOLD → RECOVERING → RESUMING. Each capability degrades by its own dependency on the database | TBD | Capability behaviour during an outage | No new production operations authorized. Intake goes to a durable buffer, or returns a retryable failure. Reconcile external state **before** retrying uncertain operations | DB outage drills | TBD |
| NFR-004 | 4.19 | Bound acknowledgement latency, measured at stages t0–t7 | TBD | Per-stage timestamps, per source and severity | t4−t1 p95 ≤ 2 s, p99 ≤ 5 s (hard breach line, see NFR-P1). t4−t0 p99 ≤ 30 s (P0/P1), ≤ 60 s (others). P0 page t6−t0 p95 ≤ 60 s, p99 ≤ 120 s. No alert unacknowledged > 2 min without paging platform on-call. Holds at 10× peak for 15 min. **0** alerts lost. Human ack per-severity timer, e.g. 5 min for P0 (all prov.) | Load test, synthetic alerts, source reconciliation | TBD |
| NFR-005 | 4.20 | Layered execution limits (D-4): per step, soft limit (human decision), hard ceiling (automation stops). Progress-based stop after 15 min with no new evidence or confidence change. Force-terminate after a 30 s grace period. Recovery doesn't reset the clock | TBD | Deadlines per scope | See **Table T-1**. A2's "time to first findings" kept alongside | Seeded long-running cases | TBD |
| NFR-006 | 4.21 | Layered spend limits, checked **before** each call: reserve-then-reconcile, call-count caps, a fixed degradation order (50% warn → 70% cheaper model → 85% stop optional work → soft: human → hard: stop). Safety functions exempt. Provider-side backstop | TBD | Cost per call, step and investigation, from a versioned price table | **Values left open (D-3):** Q4.21 figures vs A2 §2.4 caps. See **Table T-2** | Spend replay, invoice reconciliation | TBD |
| NFR-007 | 4.22 | Priority-aware, quota-bounded scheduling. Acceptance is separate from investigation. Group before scheduling. Priority score with ageing. Reserved capacity by severity. Preempt only at checkpoints. Per-service lock. Isolated investigations. Request coalescing | TBD | Queue state per investigation | No incident dropped. P0 preempts lowest priority at its next checkpoint. Deployments and rollbacks never preempted | Mixed-severity burst test | TBD |
| NFR-008 | 4.23 | Protect sensitive data with defence in depth: 4-level classification (public, internal, confidential, restricted), boundaries (access → collection → protection → validation → model gateway → output), field allowlisting, detection (field, regex, secret, entropy, contextual, recursive), redaction or pseudonymization. **Fail closed** | TBD | Residual sensitive-data scans | **0** credentials or restricted data reaching the model, evidence store, telemetry or outputs. Scanner down → affected evidence blocked, not bypassed. No automatic credential rotation without explicit policy | Seeded secrets, output audit | TBD |
| NFR-009 | 4.24 | Recovery guarantees for corruption: point-in-time recovery over a 14–35 day window, independent immutable backups, verified restores, corruption detection, preserve evidence first, restore to a new instance then cut over, partial restore. **v1 (D-12, A12 D-11).** | TBD | Achieved RPO and RTO in drills | See **Table T-3** (prov.). Unverified backups don't count | Quarterly restore drills | TBD |
| NFR-010 | 4.25 | Platform outage tolerance. Minimum viable service (intake, paging, read-only view, runbooks) on independent infrastructure. Manual mode ready. **[later phase] (D-12, A12 D-11).** | TBD | Downtime measured by external probes against the minimum service definition | **MTD 4 h** full platform. **RTO 1 h** minimum viable service, **2 h** full function. Per-function targets in **Table T-4** (prov.) | Drills twice yearly | TBD |
| NFR-011 | 4.26 | Performance observability: per-investigation stage waterfall, each segment classified as active, queue, external, human or fault. Aggregate percentiles. Queue, dependency, model, cost and quality metrics. Linked traces per stage, joined by span links and the incident ID (D-12, A12 D-2) | TBD | Stage coverage, unexplained time | 100% of stages timed. Unexplained time ≤ 5%. Metric freshness ≤ 30 s. Dominant delay found ≤ 2 min. ≥ 95% slow cases with classified cause. Regression flagged ≤ 1 h after deploy. **0** sensitive data in metrics. Overhead ≤ 2% (all prov.) | Seeded slow cases, load test | TBD |
| NFR-012 | 4.27 | Treat dependency degradation as its own state (healthy, degraded, failing, unknown), judged against baseline. Contain with timeouts, retry budgets, circuit breakers and bulkheads. Adapt per dependency type. Label degraded outputs | TBD | Fault injection per dependency | Degradation detected ≤ 2 min. Circuit opens ≤ 30 s. Intake and paging within normal SLO. **0** investigations stalled by one connector. **100%** of degraded diagnoses labelled with capped confidence (prov.) | Chaos tests | TBD |

### C. Quantified requirements (all values provisional until measured)

| ID | Q | Description | Priority | Measurement | Acceptance criterion | Validation method | Milestone |
|---|---|---|---|---|---|---|---|
| NFR-P1 | 4.28 | API intake acknowledgement latency | **Must** | Edge receipt → ack sent. Valid, authenticated requests only. Server-side plus probes | p95 ≤ **500 ms**, p99 ≤ **1.5 s** at expected peak. p95 ≤ 500 ms at 10× peak for 15 min. 2 s = hard breach line. Budget: edge 50 + auth 50 + validation 50 + durable write 250 + margin 100 ms | Load test, burst test, probes every 30 s from 3 locations | TBD |
| NFR-P2 | 4.29 | Event publication latency, all incidents | **Must** | Persistence timestamp → visible on the consumer topic, observed by a probe consumer | p95 ≤ **1 s**, p99 ≤ **3 s** at expected peak | Load test, probes every 30 s | TBD |
| NFR-P3 | 4.29 | Event publication latency, P0/P1 lane | **Must** | Same, severity lane only | p95 ≤ **500 ms**, p99 ≤ **2 s**, unaffected by low-severity floods | Mixed-severity burst test | TBD |
| NFR-P4 | 4.29 | No event lost or duplicated between persistence and publication | **Must** | Incidents persisted without a published event, after fault injection | **0** lost across 1,000 trials including relay and broker crashes. Duplicates handled by idempotent consumers | Fault injection, reconciliation job | TBD |
| NFR-P5 | 4.29 | Detect an unpublished backlog | **Must** | Age of the oldest unpublished outbox row | Alert within 30 s when age > 5 s | Seeded-delay test | TBD |
| NFR-013 | 4.30 | Maximum model-call duration (D-5) | TBD | Start, first token, end, status per call | **120 s** hard ceiling per call. Stall = no first token in 20 s, or 15 s silence while streaming. Per call type in **Table T-5**. Max 2 attempts, the 2nd on an alternate model or provider (same data-handling terms, A2 D-9). Circuit opens if > 20% of calls miss first-token in 2 min | Latency injection | TBD |
| NFR-014 | 4.31 | Attempts after malformed model output | TBD | Attempts per step and per call type | ≤ **3** per step (original → repair retry with the validation error → alternate model or provider). ≤ **5** per investigation per call type. Then deterministic output, labelled, confidence capped, handed to a human | Seeded malformed outputs | TBD |
| NFR-015 | 4.32 | Approval and request lifetimes, two clocks | TBD | Request age, approval age | **Approval validity:** 4 h (P0/P1), 24 h (P2–P3). Invalid after any change to commit, artifact, plan, target or environment. **Request expiry:** 30 min (P0), 2 h (P1), 24 h (P2–P3). Escalate at 50% of the time, then expire. Expiry never closes the incident | Timer tests | TBD |
| NFR-016 | 4.33 | Cumulative token limits, input and output separately, checked before each call. Tokens and dollars are both enforced, and whichever trips first applies | TBD | Tokens per call, step and investigation | See **Table T-6**. Alerts at 50/80/100%. Halt on no-progress spend (15 min) | Baseline and replay | TBD |
| NFR-017 | 4.34 | Concurrent investigation cap (D-8) | TBD | Running count, queue depth and age | **Ceiling 30**, v1 sized for **3–5** (A2 D-2). Reserved split by severity: **decided after load test**. Sub-caps (prov.): per team 10, per service 2, per incident family 1, queue 500 waiting, per responder 3. Beyond the concurrency cap: queue; at the queue cap (500): reject new work with 429 (rate / quota) or 503 + Retry-After (overload); accepted work never dropped (D-12, A12 D-5) | Bottleneck load test, mixed-severity burst | TBD |

---

## Tables referenced by the register

**T-1 Execution limits (NFR-005, Q4.20). Provisional.**

| Scope | P0 (Sev 1) | P1 (Sev 2) | P2–P3 (Sev 3 and below) |
|---|---|---|---|
| Single connector call | 30 s | 30 s | 60 s |
| Single LLM call | 120 s | 120 s | 120 s |
| Evidence collection phase | 3 min | 5 min | 10 min |
| First diagnosis shown (deterministic stage) | 1 min | 2 min | 5 min |
| Full diagnosis run | 10 min | 15 min | 30 min |
| Patch generation and testing (repair stage, A11 D-12) | 10 min | 10 min | 10 min |
| Soft limit, whole investigation | 30 min | 1 h | 4 h |
| Hard ceiling, whole investigation | 4 h | 8 h | 24 h |
| *Time to first findings (A2 §2.4)* | *2–5 min* | *5–10 min* | *10–15 / 15–20 min* |

**T-2 Spend limits (NFR-006). Left open (D-3).**

| Scope | Q4.21 value | A2 §2.4 value |
|---|---|---|
| Single model call | max cost e.g. $1 | — |
| Single step | 20 calls, $5 | — |
| Investigation P0 | $100 soft / $300 hard | $3.00–5.00 per incident (Critical) |
| Investigation P1 | $40 soft / $120 hard | $1.50–3.00 (High) |
| Investigation P2–P3 | $10 soft / $30 hard | $0.25–1.50 (Low–Medium) |
| Incident family | Shared, equal to the highest member's budget | — |
| Team per day | 3× median daily. Alert 70%, throttle low severity at 100% | — |
| Platform per day / month | From the approved budget. Alerts 50/80/100% | Monthly model budget $150 or $300 (U2-1) |

**T-3 Recovery guarantees by data tier (NFR-009, Q4.24; amended by D-12 from A12 Q12.40 / Q12.41). Provisional.**

| Data | RPO | RTO |
|---|---|---|
| Acknowledged incidents and intake records | 5 min | ≤ 30 min |
| Audit log and timeline | 0 | ≤ 1 h |
| Active investigation state and checkpoints | ≤ 5 min | ≤ 60 min |
| Evidence, hypotheses, diagnoses; patch and evidence artifacts | ≤ 5 min | ≤ 60 min |
| Approvals, execution ledger, deployment locks, rollout state | Near-zero, ideally 0 | ≤ 60 min |
| Configuration, service catalog, on-call data | ≤ 1 h | ≤ 1 h |
| Knowledge documents | ≤ 24 h | — |
| Historical observability data | ≤ 1 h | — |
| Derived retrieval indexes | Rebuildable | — |
| Historical analytics and replay corpus | ≤ 24 h | ≤ 4 h |

**T-4 Outage tolerance by function (NFR-010, Q4.25; RTOs amended by D-12 from A12 Q12.41). Provisional.**

| Function | Max tolerable outage | Target RTO | Interim workaround |
|---|---|---|---|
| Intake | 5 min | 15 min | Fallback channel, monitor-to-pager bypass |
| Paging and escalation P0/P1 | 5 min | 15 min | Direct paging path, cached on-call |
| Read access to active incidents and runbooks | 30 min | 30 min | Replica, cached snapshot, exported runbooks |
| Manual coordination | 0 | Always available | Independent of platform |
| Evidence collection and diagnosis | 4 h | 60 min | Humans query tools directly |
| Approval processing | — | 60 min | — |
| Patch, review and deployment workflow | 8 h | 120 min, subject to reconciliation | Normal release process, outside the platform |
| Timeline, audit, reporting | 24 h (buffered, no loss) | 4 h | Back-fill afterward |
| Historical analytics | 72 h | 4 h | None needed |

**T-5 Model-call limits by type (NFR-013, Q4.30). Provisional.**

| Call type | First token | Total | Stall |
|---|---|---|---|
| Classification, evidence summary | 10 s | 30 s | 10 s |
| Hypothesis generation and ranking (P0/P1) | 20 s | 90 s | 15 s |
| Hypothesis generation and ranking (P2–P3) | 30 s | 120 s | 20 s |
| Claim verification | 15 s | 60 s | 15 s |
| Patch drafting | 30 s | 120 s | 20 s |
| Hard ceiling, any call | — | 120 s | — |

**T-6 Token limits (NFR-016, Q4.33). Provisional.**

| Scope | Input | Output |
|---|---|---|
| Single call | 60K | 4K (8K patch drafting) |
| Single step (max 20 calls) | 300K | 20K |
| Investigation P0 | soft 1.5M / hard 4M | soft 100K / hard 250K |
| Investigation P1 | soft 800K / hard 2M | soft 60K / hard 150K |
| Investigation P2–P3 | soft 300K / hard 800K | soft 25K / hard 60K |
| Incident family | Shared pool = highest member's | Same |
| Team per day | 3× median | 3× median |

---

## Decisions recorded while building this artifact

All confirmed by Deepika, 2026-12-17.

| ID | Conflict found in the sources | Decision |
|---|---|---|
| D-1 | Q4.11/Q4.12 have the platform deploy the approved patch (canary, scoped credentials) and **roll back automatically on its own authority**. A1 D-4, A2 §2.6 and A3 (Q3.14) say v1 has no production write access, a human applies the change, and a human approves rollback. | Platform execution and auto-rollback are **later-phase requirements** (FR-016 and the related clauses in FR-018, NFR-003, NFR-006, NFR-010). **v1:** a human applies the approved change through the normal release process. **Amended by D-11.** |
| D-2 | Layer 4 uses Sev 1 / Sev 2 / Sev 3-and-below. A2 and A3 use P0–P3. | **Sev 1 = P0, Sev 2 = P1, Sev 3 and below = P2–P3.** |
| D-3 | Q4.21 per-investigation spend (P0 $100 / $300) vs A2 per-incident caps ($0.25–$5) and monthly budget ($150 or $300, U2-1). | **Both recorded, left open** (Table T-2). Added to open unknowns as U4-1. |
| D-4 | Q4.20 time limits vs A2 "time to first findings" (P0 2–5 min, …). | **Q4.20 values used.** A2's figures kept as the "time to first findings" row in T-1. |
| D-5 | Q4.30 model-call limits (120 s ceiling, 20 s first-token) vs A2's "20 s" example. | **Q4.30 values.** A2's 20 s was an example only. |
| D-6 | The worksheet needs Priority and Milestone for every requirement. The answers give "Must" for Q4.28–Q4.29 only, and milestones TBD. | **Priority and milestone TBD** unless the answer states them. Milestones are set in Layer 13. |
| D-7 | The final answers' internal cross-references use shifted question numbers (e.g. "Q4.17" for crash recovery, "Q4.18" for spend). No ID was given for Q4.28. | Register rows cite the worksheet's actual Q numbers. Q4.28 = **NFR-P1** (next to NFR-P2–P5). |
| D-8 | Q4.34 sets a 50 cap (10/10/30 split). A2 D-2: v1 sized for 3–5, ceiling 30. | **Ceiling 30, sized 3–5 (A2).** Reserved split decided after load test. Q4.34 sub-caps kept as provisional. |
| D-9 | A1 §1.7 left automatic code fixes out of the MVP, while FR-013 to FR-015 had milestone TBD. | **FR-013 (patch generation), FR-014 (patch testing) and FR-015 (patch review) are in the MVP.** A1 updated (A1 D-6). Deployment stays human-applied in v1 (D-1). **Amended by D-11.** |
| D-10 | A5 (Q5.6, Q5.13, Q5.24) requires on-behalf-of credentials; FR-008 said read-only least-privilege credentials. | FR-008 updated: delegated per-requester (on-behalf-of), short-lived, scoped (A5 D-3). |
| D-11 | Layer 11 (A11 D-1, D-2, D-11, D-12, D-16) brings platform execution into v1, removes the human release path, sets the repair-stage cap and the observation window. | **Amended after L11:** FR-016 split: approved `deploy_artifact` by the Trusted Dispatcher is v1; canary, auto-rollback and other operations stay later phase. T-1 "Patch generation and testing" = 10 min for all priorities (A11 D-12). U4-4 closed (A11 D-11). Amends D-1 and D-9. (Deepika, 2026-12-18) |
| D-12 | Layer 12 (A12 D-2, D-5, D-10, D-11) changes tracing, overload handling, recovery targets and backup scope. | **Amended after L12:** NFR-011 linked traces per stage; NFR-017 rejects at the queue cap (429 / 503), accepted work never dropped; T-3 / T-4 take the Q12.40 / Q12.41 values where they overlap, A4-only rows kept; U4-5 closed (NFR-009 v1, NFR-010 later phase). (Deepika, 2026-12-18) |
| D-13 | FR-015, FR-017 and FR-018 still carried text that later decisions changed (A11 D-9 quorum; A11 D-6 verdicts and D-11 window; v1 dispatcher cancellation rules, A8 §8.7). | **Text updated to the later decisions.** No new decision. (Deepika, 2026-12-18) |

## Assumptions (provisional)

Only values the final answers mark as provisional or unmeasured. Reviewed by Deepika, 2026-12-17: A4-1 to A4-5 kept. A4-6 to A4-8 removed from this table (their values stay in the requirements and tables, still provisional).

| ID | Assumption | Owner | Validate when / how | Affects |
|---|---|---|---|---|
| A4-1 | Durable write p95 100–250 ms, client RTT 100–300 ms | Deepika | Benchmark chosen datastore, measure real submitters (Q4.28) | NFR-P1 |
| A4-2 | Relay / CDC lag 100–500 ms | Deepika | Benchmark relay mechanism (Q4.29) | NFR-P2–P5 |
| A4-3 | Model first-token p95 2–8 s | Deepika | Provider baseline (Q4.30) | NFR-013 |
| A4-4 | Most malformed outputs recover on the first repair retry | Deepika | Baseline (Q4.31) | NFR-014 |
| A4-5 | Approval staleness window of hours, not days | Deepika | Deploy and change frequency (Q4.32) | NFR-015 |

## Unknowns (open)

| ID | Unknown | Owner | Blocks |
|---|---|---|---|
| U4-1 | Which spend limits apply: Q4.21 or A2 §2.4 (links to U2-1) | Deepika | NFR-006 |
| U4-2 | Reserved concurrency split under the 30 ceiling | Deepika | NFR-017 |
| U4-3 | Milestone for every requirement | Deepika | Layer 13 |
| U4-4 | Post-fix watch and stabilization window by priority. Team's current view: 15 min minimum for every incident; 15–30 min typical; a few hours for blocker / high-priority incidents (P0/P1). A3 says ≥ 15 min (A3-3), FR-017 says 30 min to several hours. To revisit once later layers give concrete data  **Closed by A11 D-11 (2026-12-18):** 15-min floor plus the Q11.86 failure-type windows after a stabilization period | Deepika | FR-017, A3-3 |
| U4-5 | Whether NFR-009 (independent, immutable backups in a separate account/region) and NFR-010 (minimum viable service on independent infrastructure, warm standby in a second region, Q4.25) are in v1, given A2's single environment (D-7) and ~$500/month budget (§2.4)  **Closed by A12 D-11 (2026-12-18):** NFR-009 in v1; NFR-010 later phase | Deepika | NFR-009, NFR-010, A2 §2.1/§2.4 |

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| Platform execution / auto-rollback | A1 §1.5 + D-4, A2 §2.6, A3 Q3.14 | D-1: later phase; execution amended by D-11 (v1, `deploy_artifact` only) |
| Severity labels | A2 §2.4, A3 D-4 | D-2: mapping |
| Spend limits | A2 §2.4, U2-1 | D-3: open |
| Time limits | A2 §2.4 | D-4 |
| Concurrency | A2 D-2 | D-8 |
| Patch generation, testing and review in the MVP | A1 §1.7 | D-9: A1 updated (A1 D-6) |
| Human confirms closure | A1 D-3 | Consistent (FR-017) |
| Alternate-provider fallback | A2 D-9 | Consistent: same data-handling terms (NFR-013, NFR-014) |

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (34) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(none recorded)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
