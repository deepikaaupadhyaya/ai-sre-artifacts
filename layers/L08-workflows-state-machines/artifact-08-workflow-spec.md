# Artifact 8 — Workflow Specification

**Layer:** L08 · Distributed Workflows and State Machines
**Central question:** How does long-running work survive failure?
**Built from:** [A6 — System Architecture](../L06-system-architecture/artifact-06-architecture.md), [A7 — Data and Interface Specification](../L07-data-apis-events/artifact-07-data-interface-spec.md) (worksheet), plus [A1](../L01-problem-discovery/artifact-01-prd.md), [A2](../L02-scope-constraints/artifact-02-scope.md), [A4](../L04-requirements/artifact-04-requirements.md), [A5](../L05-threat-modeling/artifact-05-threat-model.md) and their decisions
**Sources:** `inputs/conversation_log_2.docx` (Q8.1–Q8.11), `inputs/conversation_log_3.docx` (Q8.12–Q8.24), `inputs/conversation_log_4.docx` (Q8.25–Q8.39 and lifecycle tables), `inputs/conversation_log_5.docx` (Q8.40–Q8.48). The group discussion is used only for the conversation log.
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-18

> **Amended after L11 (2026-12-18, A11 D-1, D-2, D-6, D-7, D-9, D-11, D-12, D-16).** The `remediation` queue and `execute_action` (Trusted Dispatcher, `deploy_artifact` only) are **v1**. The human release hand-off, `release_record` and `reconcile_release` are removed; the reconciler checks dispatcher executions (`reconcile_execution`). Approval handling is quorum + rejection veto (was "first valid decision wins"). Recovery verdicts are VERIFIED / FAILED / INCONCLUSIVE; FAILED re-runs verification once, a second consecutive FAILED escalates. Sandbox verification timeouts follow the A11 repair caps. See D-13.

> **Amended after L12 (2026-12-18, A12 D-9).** New incident phase **DEGRADED**: RECEIVED → DEGRADED when the artifact store is unavailable as the incident needs its initial artifacts; DEGRADED → INVESTIGATING when the store recovers, or ESCALATED on timeout. Now 15 phases. See D-14.

> **Layer focus (worksheet):** every state and transition must be explicit.

**Carried forward:**
- **Workflow ID:** `investigation-{investigation_id}` (A7 D-1).
- **Ordering and transitions:** `incident_sequence` orders events, `state_version` guards transitions (A7 D-2). The outbox and dispatcher start workflows (A7 §7.7).
- **APIs:** `/api/v1/` (A7 D-5); approval decisions use `POST /api/v1/approval-requests/{id}/decisions` and cancellation uses `POST /api/v1/investigations/{id}/cancellations` (A7 §7.4, D-9).
- **Execution (D-13):** platform-executed production writes are v1 for `deploy_artifact` only, through the Trusted Dispatcher (A11 D-1, D-2). **[later phase]:** other operations and automatic rollback.

## Section tracker

| Required section | Questions this section answers | Done |
|---|---|---|
| 8.1 Temporal workflow definition | Q8.1–Q8.3, Q8.10, Q8.12–Q8.16 | ☑ |
| 8.2 Activity inventory | Q8.10, Q8.11, Q8.15, Q8.16 | ☑ |
| 8.3 State machine diagram | Q8.25, Q8.26, Q8.39 | ☑ |
| 8.4 State transition table | Q8.25–Q8.38 | ☑ |
| 8.5 Retry and timeout policies | Q8.17, Q8.18, Q8.40–Q8.44 | ☑ |
| 8.6 Approval wait design | Q8.19–Q8.21, Q8.29–Q8.31 | ☑ |
| 8.7 Cancellation behavior | Q8.22, Q8.36, Q8.37 | ☑ |
| 8.8 Replay strategy | Q8.4–Q8.9, Q8.13, Q8.23, Q8.24 | ☑ |
| 8.9 Reconciliation strategy | Q8.11, Q8.32–Q8.34, Q8.42, Q8.45, Q8.48 | ☑ |
| 8.10 Failure scenarios | Q8.3, Q8.4, Q8.11, Q8.14, Q8.32, Q8.33, Q8.40–Q8.48 | ☑ |

All 48 questions are covered.

**What a senior engineer designs for (Q8.40–Q8.48):**
- **Lost operations:** work that silently disappears.
- **Duplicate operations:** the same work done twice.
- **Partial failures:** some steps succeed, others don't.
- **Ambiguous outcomes:** the platform can't tell whether something happened.
- **Cascading failures:** retries that make an unhealthy system worse.

---

## 8.1 Temporal workflow definition

**Answers:** Q8.1–Q8.3, Q8.10, Q8.12–Q8.16

**Choice of engine (Q8.12).** Temporal (A6 ADR-013) replaces background threads plus database flags. It provides:
- durable event history and replay;
- durable timers and signals;
- per-step retry and timeout policy;
- versioning;
- a Python SDK.

Alternatives considered:
- **Step Functions / Durable Functions:** cloud lock-in.
- **Restate / DBOS:** younger ecosystems.
- **Celery / RQ:** no durable workflow state; this is the current problem with better plumbing.
- **Airflow / Prefect / Dagster:** batch DAG tools.
- **Cadence:** Temporal's predecessor.

**Why not one HTTP request (Q8.3).** A full run takes 27+ minutes including the approval wait. Tied to one request it would suffer:
- gateway timeouts;
- disconnects and lost progress;
- client retries creating duplicates;
- pinned connections;
- no status, no cancellation, no human input;
- deploys killing in-flight work.

A failed HTTP request does not mean the operation failed. Instead the platform uses **asynchronous request–reply**: 202 Accepted, a durable workflow, and a status/SSE timeline (A7 §7.4, §7.9).

**Normal function vs durable workflow (Q8.2):**
- **State:** durable history, not local variables.
- **Recovery:** resumable by replay.
- **Side effects:** move into activities.
- **Code:** deterministic.
- **Waits:** durable.
- **Failure handling:** declared policy.
- **Identity:** an addressable workflow ID, used with signals and queries.
- **Versioning:** replay-compatible changes.

### InvestigationWorkflow

| Attribute | Value |
|---|---|
| Workflow type | `InvestigationWorkflow` |
| Workflow ID | `investigation-{investigation_id}`, persisted before the first start; `request_id = outbox event_id` (A7 §7.7) |
| Task queue | `investigation` |
| Input | References only: `incident_id`, `investigation_id`, expected `state_version` |
| Started by | Outbox dispatcher, never the API directly (A6 Q6.35) |
| Signals | `approval_decided` (from the Approval Service outbox), `severity_changed`, `cancel_requested` (Temporal cancel is the primary path) |
| Queries | `get_progress` → current phase, completed steps, pending step, waiting-for |
| Search attributes | investigation_id, incident_id, phase, severity, outcome |
| Child workflows | One per large independent unit, to keep histories small |
| Run timeout | Unset; bounded by per-phase limits and the approval timer (Q8.18) |

**Separation of responsibilities (Q8.10).**
- **The workflow decides:**
  - sequencing, branches and parallel fan-out;
  - the state machine;
  - per-call policy;
  - durable waits;
  - mapping results to transitions;
  - cancellation and compensation;
  - queries.

  It performs **no I/O** and holds **no credentials**.
- **Activities act:**
  - one narrow external operation each;
  - serializable inputs, small results (large payloads become references);
  - deterministic idempotency keys;
  - typed retryable / non-retryable errors;
  - heartbeats;
  - outcomes recorded in the audit store.

  They make **no orchestration decisions**.
- **Model output is input, not authority.** The workflow validates any agent-proposed next step against allowed tools, scope, iteration limits, remaining time and budget before acting on it (Q8.9).

**Sequence (Q8.1).** Independent evidence steps run in parallel and join; dependent steps are strictly ordered. Every transition goes through the guarded domain transition service (§8.4).

### Diagram C — Investigation workflow

```mermaid
flowchart TD
    S(["InvestigationWorkflow<br/>id = investigation-{investigation_id}<br/>queue: investigation"]) --> L["load_incident · repository"]
    L --> T1["transition RECEIVED → INVESTIGATING · repository"]
    T1 --> E{{"parallel · evidence queue"}}
    E --> E1["collect_logs"] & E2["collect_metrics"] & E3["collect_traces"] & E4["collect_deploy_history"] & E5["retrieve_runbooks"]
    E1 & E2 & E3 & E4 & E5 --> J["join → ANALYZING"]
    J --> H["generate_hypotheses · analysis"]
    H --> DX["diagnose_incident · analysis"]
    DX --> V["evaluate_diagnosis (Critic) · analysis"]
    V -->|supported| D["DIAGNOSED → plan_remediation / generate_patch · analysis"]
    V -->|not supported| INC["INCONCLUSIVE → more evidence or ESCALATED"]
    D --> VP["verify_patch · verification (sandbox)"]
    VP -->|fail| D
    VP -->|pass| RA["request_approval · repository<br/>AWAITING_APPROVAL"]
    RA --> W{"durable wait: approval signal<br/>vs timer (NFR-015)"}
    W -->|"quorum met, no veto"| AP["APPROVED → REMEDIATING<br/>execute_action · remediation<br/>Trusted Dispatcher · deploy_artifact"]
    W -->|rejected| RJ["route by reason → REMEDIATION_PLANNING or ESCALATED"]
    W -->|timer| ESC["escalate once, shorter timer<br/>then EXPIRED → ESCALATED"]
    AP -->|OUTCOME_UNKNOWN| RC["reconcile_execution · repository (read-only)"]
    AP -->|APPLIED| VR["verify_recovery · verification<br/>VERIFYING_RECOVERY"]
    RC -->|APPLIED| VR
    VR -->|VERIFIED| RS["RESOLVED · await human closure"]
    VR -->|"FAILED: re-run once"| VR2["verify_recovery again"]
    VR2 -->|VERIFIED| RS
    VR2 -->|"2nd FAILED"| BK["ESCALATED"]
    VR -->|"INCONCLUSIVE / FAILED pointing elsewhere"| BK2["INVESTIGATING / REMEDIATION_PLANNING / ESCALATED"]
    X["cancel request (signal / Temporal cancel)"] -.-> CN["cleanup in shielded scope<br/>investigation CANCELLED"]
```

```python
@workflow.defn
class InvestigationWorkflow:
    def __init__(self) -> None:
        self.phase = "RECEIVED"
        self.approval_request_id: str | None = None
        self.decisions: dict[str, dict] = {}   # approver_id -> decision (A11 D-9)

    @workflow.signal
    def approval_decided(self, event: dict) -> None:
        # A11 D-9: collect one decision per distinct approver for the current request.
        # Any valid rejection vetoes; approval needs the Q11.60 quorum for the risk class.
        # Duplicates and stale requests ignored.
        if event["approval_request_id"] == self.approval_request_id:
            self.decisions.setdefault(event["approver_id"], event)

    @workflow.query
    def get_progress(self) -> dict: ...

    @workflow.run
    async def run(self, ref: InvestigationRef) -> InvestigationOutcome:
        try:
            ctx = await act(load_incident, ref, queue="repository")            # exits if closed/merged/missing
            await transition(ref, "INVESTIGATING")
            evidence = await asyncio.gather(*[act(c, ref, queue="evidence") for c in COLLECTORS])
            await transition(ref, "ANALYZING")
            hyps = await act(generate_hypotheses, ref, queue="analysis")
            draft = await act(diagnose_incident, ref, queue="analysis")            # Diagnoser (A9 §9.2)
            diag = await act(evaluate_diagnosis, draft, queue="analysis")          # Critic (A9 §9.8); revision loop A9 §9.9
            if not diag.supported:
                return await self.inconclusive(ref)                            # INCONCLUSIVE -> more evidence or ESCALATED
            await transition(ref, "DIAGNOSED")
            for rework in range(MAX_REWORK):
                await transition(ref, "REMEDIATION_PLANNING")
                patch = await act(generate_patch, ref, queue="analysis")
                await transition(ref, "VERIFYING")
                if (await act(verify_patch, patch, queue="verification")).passed:
                    break
            else:
                return await self.escalate(ref, "REWORK_EXHAUSTED")
            decision = await self.await_approval(ref, patch)                   # §8.6
            if decision != "APPROVED":
                return await self.route_non_approval(ref, decision)
            await transition(ref, "APPROVED")
            await transition(ref, "REMEDIATING")
            outcome = await act(execute_action, ref.action_revision_id, queue="remediation")  # Trusted Dispatcher, deploy_artifact (A11 §11.9)
            if outcome.state == "OUTCOME_UNKNOWN":
                outcome = await act(reconcile_execution, ref, queue="repository")  # §8.9, read-only
            await transition(ref, "VERIFYING_RECOVERY")
            verdict = await act(verify_recovery, ref, queue="verification")
            if verdict == "FAILED":                                            # A11 D-7: re-run once
                verdict = await act(verify_recovery, ref, queue="verification")
            return await self.route_recovery(ref, verdict)                     # VERIFIED -> RESOLVED; 2nd FAILED -> ESCALATED
        except asyncio.CancelledError:
            await asyncio.shield(self.cleanup_after_cancel(ref))               # §8.7
            raise
```

This is illustrative orchestration logic. `act` wraps `workflow.execute_activity` with the §8.5 policy for that activity; `transition` calls the `apply_transition` repository activity.

**Workers and queues (Q8.14, Q8.15, D-7).**
- **How work is picked up:** workers long-poll Temporal task queues. They never scan the incident table for work.
- **Who runs the code:** the Temporal service stores history and queues; workers run the code.
- **No worker available:** tasks wait durably, and schedule-to-start / schedule-to-close timeouts keep counting.

| Queue | Activities | Scaling signal |
|---|---|---|
| `investigation` | Workflow tasks | Workflow-task latency |
| `repository` | load_incident, apply_transition, request_approval, record_*, reconcile_execution, mark_investigation_cancelled | DB latency |
| `evidence` | collect_logs/metrics/traces/deploy_history, retrieve_runbooks | Observability API throughput |
| `analysis` | generate_hypotheses, diagnose_incident, evaluate_diagnosis (Critic), generate_patch (through the Model Gateway) | Model rate limits, budget |
| `verification` | verify_patch (sandbox), verify_recovery | CPU, memory, sandbox capacity |
| `remediation` (v1, D-13) | execute_action (Trusted Dispatcher, `deploy_artifact` only) | Production safety limits |

**Queue rules:**
- Queues are per capability or security boundary, not per incident or per activity.
- A queue is a routing mechanism, not an authorization boundary.
- How queues map to runtime processes stays open (A6 U6-1).

## 8.2 Activity inventory

**Answers:** Q8.10, Q8.11, Q8.15, Q8.16

**Splitting rule:** activities are cut at meaningful **recovery boundaries**, never as one large `investigate_entire_incident` and never one per trivial computation.

**Idempotency key** = a stable logical operation ID, e.g. `{investigation_id}:{step}:{iteration}`. It is never the attempt number or a random value. The attempt ID changes on each try; the operation ID does not (Q8.40).

| Activity | Queue | Input → output | Idempotency / dedup | Retry class | Permission |
|---|---|---|---|---|---|
| `load_incident` | repository | ref → incident context | Read-only | Transient DB errors | App DB read |
| `apply_transition` | repository | transition command (operation_id, expected phase + version, target, basis) → committed result | `transition_operations` uniqueness; replay returns the stored result | Transient only; a version conflict is **reassessed**, not retried (§8.4) | App DB write (own tables) |
| `collect_logs`, `collect_metrics`, `collect_traces`, `collect_deploy_history` | evidence | pinned scope + time window → evidence artifact refs | Reuse the canonical persisted artifact for the same operation ID | Transient | On-behalf-of read-only (A5 D-3) |
| `retrieve_runbooks` | evidence | scope + query → ranked passages + provenance | Read-only | Transient | Document read |
| `generate_hypotheses`, `diagnose_incident`, `evaluate_diagnosis` (Critic, A9 §9.8), `generate_patch` | analysis | evidence snapshot ref + prompt version → result ref | **Model Operation Registry** (§8.9): check-then-call, persist before return | §8.5 model policy | Model Gateway only |
| `verify_patch` | verification | patch revision + digest → signed attestation ref | One sandbox job per patch digest | Transient infra only | Sandbox launch (A6 DU-04) |
| `request_approval` | repository | action revision + attestation → approval_request_id | Unique per action revision | Transient | App DB |
| `escalate_approval`, `notify_*` | repository | request → notification record | Unique (event_id, channel) claim (A7 §7.8) | Transient | Notification |
| `reconcile_execution` | repository | action revision + execution attempt → reconciliation record | Unique per execution attempt | Read-only probes, bounded | Read-only deploy / production state |
| `verify_recovery` | verification | execution ref + pre-fixed criteria → verification run (VERIFIED / FAILED / INCONCLUSIVE) | Unique per (execution, run) | Bounded; missing data = INCONCLUSIVE; FAILED re-run once (A11 D-7) | Read-only health |
| `release_resources`, `mark_investigation_cancelled`, `annotate_ticket` | repository | state → done | Keyed by investigation + step | Transient | App DB |
| `execute_action` (v1, D-13: `deploy_artifact` only) | remediation | action ID only → execution ledger entry | One key per execution, shared by its attempts; fencing token | **Single attempt** for non-idempotent writes; reconcile on timeout | Scoped production write |

**Activity contract fields (Q8.16):**
- input and output;
- logical operation ID;
- per-attempt timeout;
- retry policy;
- required permission;
- failure classification;
- idempotency strategy;
- observability (trace ID, latency, outcome, attempt).

## 8.3 State machine diagram

**Answers:** Q8.25, Q8.26, Q8.39

**Incident phase model:** model A, the 14 phases plus **DEGRADED** (15, D-14), with **`RECEIVED`** replacing ACCEPTED as the initial state (D-1, Q8.26). A7's 202 response field `status: "ACCEPTED"` describes the HTTP acceptance, not the phase.

**Rules for what counts as a state:**
- States are mutually exclusive, meaningful, and entered by a defined event.
- Conditions that can occur in several states (pending_review, needs_more_evidence, needs_manual_handling, cancel_requested, approval_overdue) are **attributes**, not states.

### Diagram A — Incident phase

```mermaid
stateDiagram-v2
    direction TB
    [*] --> RECEIVED
    RECEIVED --> INVESTIGATING : investigation claimed
    RECEIVED --> DEGRADED : artifact store unavailable (D-14)
    DEGRADED --> INVESTIGATING : artifact store recovered
    DEGRADED --> ESCALATED : timeout
    INVESTIGATING --> ANALYZING : evidence collected or gaps recorded
    ANALYZING --> DIAGNOSED : independent evaluation supports diagnosis
    ANALYZING --> INCONCLUSIVE : diagnosis requirements not met
    INCONCLUSIVE --> INVESTIGATING : new evidence / authorized reinvestigation
    DIAGNOSED --> REMEDIATION_PLANNING : remediation appropriate and in scope
    REMEDIATION_PLANNING --> VERIFYING : immutable repair artifact produced
    VERIFYING --> REMEDIATION_PLANNING : rework required
    VERIFYING --> AWAITING_APPROVAL : verification + safety gates pass
    AWAITING_APPROVAL --> APPROVED : valid approval recorded
    AWAITING_APPROVAL --> REMEDIATION_PLANNING : rejected with rework reason
    AWAITING_APPROVAL --> ESCALATED : rejected / expired after escalation
    APPROVED --> REMEDIATING : execution preconditions revalidated
    REMEDIATING --> VERIFYING_RECOVERY : action outcome established
    VERIFYING_RECOVERY --> RESOLVED : VERIFIED (resolution gate)
    VERIFYING_RECOVERY --> INVESTIGATING : FAILED, diagnosis doubted
    VERIFYING_RECOVERY --> REMEDIATION_PLANNING : FAILED, new fix possible
    VERIFYING_RECOVERY --> ESCALATED : 2nd consecutive FAILED, or INCONCLUSIVE
    ESCALATED --> INVESTIGATING : authorized reinvestigation
    RESOLVED --> INVESTIGATING : reopened
    RESOLVED --> CLOSED : human confirms closure (A1 D-3)
    CLOSED --> [*]
    note right of ESCALATED
        Reachable from every non-terminal phase
        (stall, cancellation, policy block, unknown outcome)
    end note
```

### Diagram B — Remediation action (D-2)

```mermaid
stateDiagram-v2
    direction LR
    [*] --> PROPOSED
    PROPOSED --> AWAITING_AUTHORIZATION : verified, approval requested
    PROPOSED --> CANCELLED
    AWAITING_AUTHORIZATION --> AUTHORIZED : valid approval
    AWAITING_AUTHORIZATION --> REJECTED
    AWAITING_AUTHORIZATION --> EXPIRED : no decision after escalation
    AWAITING_AUTHORIZATION --> CANCELLED
    AUTHORIZED --> APPLYING : all execution guards pass + atomic claim
    AUTHORIZED --> CANCELLED : not yet claimed
    AUTHORIZED --> EXPIRED : approval validity lapsed
    APPLYING --> APPLIED
    APPLYING --> FAILED : verified no effect
    APPLYING --> PARTIALLY_APPLIED
    APPLYING --> OUTCOME_UNKNOWN : timeout / crash / no confirmation
    OUTCOME_UNKNOWN --> APPLIED : reconciled
    OUTCOME_UNKNOWN --> FAILED : reconciled NOT_APPLIED
    OUTCOME_UNKNOWN --> PARTIALLY_APPLIED : reconciled PARTIAL
    REJECTED --> [*]
    EXPIRED --> [*]
    CANCELLED --> [*]
    APPLIED --> [*]
    FAILED --> [*]
    PARTIALLY_APPLIED --> [*]
    note right of OUTCOME_UNKNOWN
        Never mapped to FAILED by exhaustion.
        Target stays locked; rollback = new action
    end note
```

**What the action states mean:**
- **In v1** (D-13): `APPLYING` = claimed by the Trusted Dispatcher with the write-ahead intent recorded; `APPLIED` / `FAILED` / `PARTIALLY_APPLIED` / `OUTCOME_UNKNOWN` are set by `execute_action`, and by `reconcile_execution` (§8.9) when the outcome is unknown.
- **Not completion:** `AUTHORIZED` means permission exists; `APPLYING` means claimed for execution. Neither means the change succeeded.

### Separate entity states (Q8.25 lifecycle tables)

| Entity | States |
|---|---|
| Incident status | OPEN, RESOLVED, CLOSED |
| Incident phase | Diagram A |
| Investigation | PENDING, RUNNING, WAITING, CANCELLATION_REQUESTED, CANCELLING, COMPLETED, FAILED, CANCELLED |
| Diagnosis | PROPOSED, EVALUATING, VALIDATED, INCONCLUSIVE, INVALIDATED (A7 `conclusion_state` holds the outcome) |
| Repair (patch revision) | GENERATED, TESTING, TEST_FAILED, READY_FOR_REVIEW, SUPERSEDED |
| Approval request | PENDING, ESCALATED, APPROVED, REJECTED, EXPIRED, CANCELLED |
| Remediation action | Diagram B |

Example, approval expired:
- incident: `OPEN` / phase `ESCALATED`;
- investigation: `COMPLETED`;
- diagnosis: `VALIDATED`;
- repair: `READY_FOR_REVIEW`;
- approval: `EXPIRED`;
- action: `EXPIRED`.

Nothing is ambiguous about what happened.

### Who owns which truth (Q8.39)

| Fact | Owner |
|---|---|
| Canonical business state of incidents and related entities | **PostgreSQL**, written only through the guarded domain transition service |
| Execution mechanics: completed activities, timers, signals | Temporal history |
| Real-world target state | The target systems |
| Evidence and immutable outputs | Artifact storage (A7 §7.2) |
| Dashboards, search, tickets, chat, caches | Rebuildable projections, never consulted to decide state |

`APPROVED` is a projected incident phase. Authorization itself lives in the approval and action records.

## 8.4 State transition table

**Answers:** Q8.25–Q8.38

### Incident phase transitions

| From | To | Guard (all must hold) | Trigger / owner |
|---|---|---|---|
| — | RECEIVED | Valid, authenticated, deduplicated incident committed with outbox start intent | Intake API (A7 §7.7) |
| RECEIVED | INVESTIGATING | Investigation claimed by its workflow | Workflow → apply_transition |
| RECEIVED | DEGRADED | Artifact store unavailable when the incident needs its initial artifacts (A12 D-9); stall reason `artifact_store_unavailable` recorded | Workflow |
| DEGRADED | INVESTIGATING | Artifact store available again; initial artifacts written | Workflow |
| DEGRADED | ESCALATED | Artifact store still unavailable at the phase timeout | Workflow |
| INVESTIGATING | ANALYZING | Required evidence collected, or gaps explicitly recorded | Workflow |
| ANALYZING | DIAGNOSED | **Q8.27 guard**: (A) specific, falsifiable cause distinct from trigger, contributing factors and symptoms; (B) supported by traceable evidence references, independent where possible, collection complete or waived with a reason; (C) timeline alignment and mechanism stated, explaining all major symptoms and the affected scope; correlation alone is insufficient; (D) alternatives ruled out with evidence or left open with justification; (E) confidence recorded and meeting the severity threshold (U8-2); (F) proposer and approver identified; **AI-only diagnoses are not self-validating**, so human review is required at or above the severity threshold; (G) provenance captured (model, prompt version, inputs, first recorded output); (H) no in-flight evidence tasks, no open contradictions, expected `state_version` | Diagnosis Evaluator → apply_transition (returns the list of unmet conditions) |
| ANALYZING | INCONCLUSIVE | Diagnosis requirements not met | Workflow |
| INCONCLUSIVE | INVESTIGATING | New evidence or authorized reinvestigation | Workflow / engineer |
| DIAGNOSED | REMEDIATION_PLANNING | Remediation appropriate and within scope | Workflow |
| REMEDIATION_PLANNING | VERIFYING | Immutable repair artifact (patch revision + digest) produced | Workflow |
| VERIFYING | AWAITING_APPROVAL | **Q8.28 guard**: full required suite ran on the exact revision; reproduction test fails before and passes after; no regressions vs baseline; build, lint, types, static analysis and security scans pass; results reproducible. A failure may be waived only if it is classified with evidence, outside the blast radius, not on a non-waivable test (auth, data integrity, payment, safety, reproduction), a subset of the baseline failures, owned and tracked, and approved by a qualified human who is not the generator. A pass percentage is never a condition | Repair Verifier |
| VERIFYING | REMEDIATION_PLANNING | Regression, target-fix failure, or unknown failure cause | Repair Verifier |
| AWAITING_APPROVAL | APPROVED | Valid approval record (A7 §7.4); not expired or revoked | Approval Service signal → apply_transition |
| AWAITING_APPROVAL | REMEDIATION_PLANNING | Rejected with a rework reason (PATCH_UNSAFE, INSUFFICIENT_VERIFICATION, EXCESSIVE_BLAST_RADIUS) | Workflow |
| AWAITING_APPROVAL | INVESTIGATING | Rejected as DIAGNOSIS_DISPUTED | Workflow |
| AWAITING_APPROVAL | ESCALATED | Rejected (CHANGE_WINDOW_RESTRICTED, HUMAN_TAKEOVER, POLICY_VIOLATION, INCIDENT_ALREADY_MITIGATED) **or** expired after one escalation (§8.6). Expiry needs evidence the approval actually expired, not just a timer firing | Workflow |
| APPROVED | REMEDIATING | **Q8.29 execution guards**: action AUTHORIZED; approval matches this action and incident; approver authority current; not expired or revoked; action hash = payload; patch hash = verified artifact; attestation valid; target scope matches; production preconditions hold; action still relevant; policy permits; no accepted cancellation; not already executed; no conflicting action owns the target; blast-radius limits met; **atomic claim**. A signal alone is never enough | Trusted Dispatcher (`execute_action`, v1) |
| REMEDIATING | VERIFYING_RECOVERY | Action outcome established well enough to assess recovery (§8.9) | execute_action / reconcile_execution |
| VERIFYING_RECOVERY | RESOLVED | Verdict VERIFIED over the full window and the A11 resolution gate (A11 D-6; window: 15-min floor + Q11.86 failure-type windows, A11 D-11) | Recovery Verifier |
| VERIFYING_RECOVERY | INVESTIGATING / REMEDIATION_PLANNING / ESCALATED | **Q8.35**: FAILED or INCONCLUSIVE (A11 D-6). FAILED re-runs verification once; a second consecutive FAILED → ESCALATED; critical paths, security or compliance → ESCALATED at once (A11 D-7). The action stays APPLIED; incident status stays OPEN | Recovery Verifier → workflow |
| any non-terminal | ESCALATED | Stall, rework exhausted, policy block, unknown outcome, cancellation with human takeover (D-11) | Workflow / engineer |
| ESCALATED | INVESTIGATING | Authorized reinvestigation | Engineer |
| RESOLVED | INVESTIGATING | Reopened | Engineer |
| RESOLVED | CLOSED | Human confirms closure (A1 D-3) | Engineer |

### Action transitions (Q8.29–Q8.33, Q8.36, Q8.37)

| From | To | When |
|---|---|---|
| AWAITING_AUTHORIZATION | REJECTED | Terminal for that revision. The **workflow does not fail**; it routes by structured reason (Q8.30). Free-text feedback goes to the agent as data only |
| AWAITING_AUTHORIZATION | EXPIRED | No decision after escalation. **Never** treated as approval or rejection (Q8.31) |
| AUTHORIZED | APPLYING | All Q8.29 guards pass + atomic claim |
| APPLYING | OUTCOME_UNKNOWN | Crash mid-execution (Q8.32) or timeout (Q8.33). Backed by a write-ahead intent and a per-step ledger. Never recorded as FAILED or APPLIED |
| PROPOSED / AWAITING_AUTHORIZATION / AUTHORIZED (unclaimed) | CANCELLED | Q8.36 |
| APPLYING | APPLIED / PARTIALLY_APPLIED / OUTCOME_UNKNOWN + `cancel_requested` | Q8.37: cancellation after the write started. CANCELLED only if no external effect is verified. A reversal is a **separate authorized rollback action** |

### Preventing invalid transitions (Q8.38)

Six layers:
1. **Legal transition graph:** the tables above; anything else is rejected.
2. **Reason-specific guards,** evaluated against the current authoritative records.
3. **Optimistic concurrency:** `UPDATE … WHERE phase = :expected AND state_version = :expected` (A7 §7.2).
4. **Reassess on conflict, never blindly retry.** The outcome is one of: already applied (return the prior result); still applicable (re-check guards); no longer relevant (discard, with audit); incompatible (reject); or escalate.
5. **Idempotent transition commands:** a stable `operation_id` stored in `transition_operations`; a retried activity gets the original result and no second event.
6. **One transaction** per transition: dedup → lock → guards → conditional update → event (next `incident_sequence`) → `transition_operations` row → outbox.

**Cross-entity claims:** execution claims also lock the cancellation marker, approval validity, action state and resource ownership under one protocol. Optimistic locking on the incident row alone is not enough here.

**No direct field writes:** code never runs `incident.status = x`. Temporal schedules an activity that calls `incident.transition(target, context, expected_version)`.

## 8.5 Retry and timeout policies

**Answers:** Q8.17, Q8.18, Q8.40–Q8.44

**Delivery guarantees (Q8.40, Q8.41):**
- **Retrying after a worker crash is at-least-once.** Combined with idempotency and reconciliation, the business effect is **effectively once** where the target supports it.
- **At-most-once is allowed only for:** optional UI notifications, best-effort debug messages and cache hints, and even then with a write-ahead record and drop-rate alerting.
- **Never at-most-once:** incident submission, approval decisions, audit records, workflow initiation, production execution tracking.

**Exactly-once (Q8.42)** is impossible for arbitrary external effects:
- From the caller's side, "never arrived", "applied but reply lost" and "still running" look identical (the Two Generals problem).
- Recording an effect and performing it cannot be made atomic.

**What the platform does instead:**
- classify each operation as idempotent, keyed, conditional or non-idempotent;
- keyed at-least-once for idempotent operations;
- **single attempt + write-ahead + reconcile** for non-idempotent ones;
- compensate duplicates that slip through;
- keep the target locked while the outcome is unknown;
- record honestly what is known and what is not.

### One retry owner (Q8.43, Q8.44)

**Why one owner:** nested retries multiply. With workflow 5 × client 3 × SDK 3, one operation can become 45 backend requests, and 90 with a gateway retrying twice.

| Layer | Role | Configuration |
|---|---|---|
| Temporal activity retry policy | **Sole retry owner**: attempts, backoff, deadline | Bounded attempts, exponential backoff + jitter, schedule_to_close, non-retryable types |
| Activity / service client / Model Gateway | One attempt per activity attempt; classifies the error; checks dedup and budget | No retry loop; typed errors (RateLimited(retry_after), Timeout, InvalidRequest, PolicyRefusal) |
| Provider SDK / HTTP library | Transport only | `max_retries=0`; timeout taken from the propagated deadline |
| Gateway / mesh | Protects the backend | No retries for model calls |
| Circuit breaker / rate limiter | Shared protection | Opens on sustained failure, fails fast |

**Fallbacks:** a fallback to another provider is a workflow decision after retries are exhausted, and only if data policy allows it (A2 D-9).

### Model-call policy (D-5, D-6)

```python
MODEL_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=2),
    backoff_coefficient=2.0,
    maximum_interval=timedelta(seconds=30),
    maximum_attempts=3,                                   # A4 NFR-014
    non_retryable_error_types=["InvalidCredentials", "PermissionDenied",
                               "InvalidInput", "BudgetExhausted", "PolicyViolation"],
)
# start_to_close=120 s (A4 D-5), schedule_to_close=5 min, heartbeat for streaming calls,
# provider client timeout 90 s, first token 20 s (A4 D-5)
```

| Failure | Strategy |
|---|---|
| 503, network failure | Retry with backoff |
| 429 | Retry after the indicated delay |
| 504 / timeout after possible inference | Check the Model Operation Registry first, then retry (§8.9); account for possible charges |
| 401 / 403 / 400 | Stop. Fix credentials, permissions or request |
| Provider quota or incident budget exhausted | Stop inference |
| Malformed structured output | Controlled regeneration (a new reasoning operation within the A4 NFR-014 budget), not a transport retry |

### Timeouts (Q8.18)

| Operation | Client timeout | Start-to-close | Schedule-to-close |
|---|---|---|---|
| PostgreSQL query | 5 s | 15 s | 45 s |
| Prometheus query | 30 s | 45 s | 3 min |
| Model inference | 90 s | 120 s | 5 min |
| Source repository retrieval | 30 s | 60 s | 3 min |
| Sandbox verification (per revision; A11 D-12) | < 120 s (just below start-to-close) | 120 s | 10 min (repair-stage cap) |

| Limit | Catches |
|---|---|
| Client/HTTP timeout | Hung connection. Set slightly below start_to_close so failures are clean and typed |
| start_to_close | One attempt running too long |
| heartbeat_timeout | Dead or wedged worker; also the cancellation delivery point |
| schedule_to_start | Missing workers. Used only where queue waiting is itself a failure |
| schedule_to_close | Total time for a step, including retries |
| Workflow phase timeout | A stage over its budget (timer raced against the activity). Ties to A2 investigation time budgets |
| Workflow run timeout | Unset for human-wait workflows; per-state limits apply instead |
| Approval wait | §8.6 |

These values are a provisional starting point (A8-2). Final values come from measured p99 latency plus margin.

## 8.6 Approval wait design

**Answers:** Q8.19–Q8.21, Q8.29–Q8.31

**How a decision reaches the workflow:**
1. The engineer decides through `POST /api/v1/approval-requests/{id}/decisions` (A7 §7.4, D-9). Identity comes from the session.
2. The Approval Service checks: role and service ownership, request ID, action and patch hash, request version, expiry, and that this approver has not already decided.
3. It persists the decision **and an outbox row** in one transaction.
4. The dispatcher sends Signal `approval_decided` to `investigation-{investigation_id}`.

**Why not signal Temporal directly from the API:** a crash after commit would lose the signal, which is the Layer 7 dual-write problem.

**The signal is not authorization.** The Trusted Dispatcher (v1, A5 SC-23, A11 §11.9) re-reads the authoritative approval, attestation, hash, expiry, target and current policy immediately before execution.

**Handler rules:**
- valid decisions for the current `approval_request_id` are collected, one per distinct approver; **any valid rejection vetoes**; approval completes only when the Q11.60 quorum for the risk class is met (A11 D-9);
- duplicates and stale requests are ignored;
- early deliveries are buffered;
- a changed patch means a new request, and an old approval never authorizes new content;
- approve, reject and request_changes are all supported;
- quorum (N distinct approvers) is workflow logic;
- the decision is persisted to the audit store through an idempotent activity.

**Query vs Signal vs Update:**
- **Query:** reads state, used for `get_progress`.
- **Signal:** an asynchronous message. Acceptance by Temporal does not mean the workflow processed it.
- **Update:** returns a result. An alternative if acknowledgement is needed.

**Durable wait (Q8.20):**

```python
self.phase = "AWAITING_APPROVAL"
self.approval_request_id = await act(request_approval, ref, queue="repository")
try:
    await workflow.wait_condition(lambda: self.decision is not None,
                                  timeout=approval_validity(severity))      # NFR-015: 4 h P0/P1, 24 h P2/P3
except asyncio.TimeoutError:
    await act(escalate_approval, ref, queue="repository")                   # backup approver / on-call lead
    try:
        await workflow.wait_condition(lambda: self.decision is not None,
                                      timeout=ESCALATION_WINDOW)            # shorter second timer (U8-1)
    except asyncio.TimeoutError:
        return await self.approval_expired(ref)                             # action EXPIRED -> incident ESCALATED
```

- **Who holds the wait:** the timer is stored in Temporal (`TimerStarted`). The worker evicts the workflow, so no Python process is held during the wait.
- **What wakes it:** either the signal or `TimerFired`, and any worker can then resume it.
- **Restarts:** the wait survives deploys, crashes and scaling to zero.
- **Time source:** deadlines come from `workflow.now()`.

**Expiry (Q8.21, Q8.31, D-4).** Expiry is a defined business outcome, not an error.

| Step | What happens |
|---|---|
| First deadline (A4 NFR-015) | Approval request → ESCALATED; notify backup approver / on-call lead; start the shorter second timer |
| Second deadline | Approval request and action → **EXPIRED**; no change applied; incident phase → **ESCALATED** (status stays OPEN) |
| Cleanup (activities) | Notify requester and approvers; invalidate the approval link or token; release held resources; write the audit record |
| Workflow end | Completes normally with outcome `EXPIRED_NOT_APPLIED`, not as a failure |
| Late decision | Rejected (expired) |

**Never:**
- silent auto-approval;
- an unbounded wait;
- treating expiry as a workflow failure.

**Rejection (Q8.30).** The action goes to REJECTED, and the workflow continues by reason:

| Reason | Next step |
|---|---|
| PATCH_UNSAFE | Safer repair + verify |
| DIAGNOSIS_DISPUTED | Reopen evaluation (INVESTIGATING) |
| INSUFFICIENT_VERIFICATION | More verification |
| EXCESSIVE_BLAST_RADIUS | Narrower remediation |
| CHANGE_WINDOW_RESTRICTED | Stop; consider scheduling or mitigation |
| INCIDENT_ALREADY_MITIGATED | Verify current health |
| HUMAN_TAKEOVER | Hand off |
| POLICY_VIOLATION | Block the path, escalate |

**Cancellation during the wait:** a cancel races the wait, so a paused investigation can still be cancelled.

## 8.7 Cancellation behavior

**Answers:** Q8.22, Q8.36, Q8.37

**Request path:**
- **Endpoint:** `POST /api/v1/investigations/{investigation_id}/cancellations` (A7 §7.4, D-9).
- **API:** authenticates, authorizes (an unauthorized attempt is recorded and notified), then persists the request and an outbox row.
- **Response:** 202 with `CANCELLATION_REQUESTED`, never `CANCELLED` straight away.
- **Delivery:** the dispatcher calls `handle.cancel()` on `investigation-{investigation_id}`.
- **Cancel vs terminate:** cancellation is a request, not a kill. Termination is an operator's last resort.

**Inside the workflow:**
1. `WorkflowExecutionCancelRequested` is recorded; `asyncio.CancelledError` is raised at the current await point.
2. Cleanup runs in an `asyncio.shield`-ed scope (release_resources, mark_investigation_cancelled, annotate_ticket, reconcile in-flight outcomes), then re-raises.
3. Running activities only see cancellation through **heartbeats**. Cancellation type per call:
   - **TRY_CANCEL:** read-only work (log and metric fetches).
   - **WAIT_CANCELLATION_COMPLETED:** sandbox verification and anything holding resources.
   - **ABANDON:** fire-and-forget only.
4. Model calls already sent can't be recalled. The client aborts streaming and persists partial output if useful.
5. Timers and signal waits end immediately. Parallel branches each run their cleanup. Child workflows: propagate cancellation to dependent children and wait for them.

**Scope (Q8.36).** Cancelling an investigation is **not** cancelling the incident. Status stays OPEN, artifacts and history are kept, and unused execution authority is invalidated.

| Entity state | Permitted |
|---|---|
| Investigation PENDING | CANCELLED (start prevented: delivery `skipped`, A7 §7.7) |
| Investigation RUNNING / WAITING | CANCELLATION_REQUESTED → CANCELLING → CANCELLED |
| Approval PENDING | CANCELLED |
| Action PROPOSED / AWAITING_AUTHORIZATION | CANCELLED |
| Action AUTHORIZED | CANCELLED only if not claimed or dispatched |
| Action APPLYING | Q8.37 path |
| Action APPLIED | Stays APPLIED |
| Incident phase | → ESCALATED (a human now owns the work, D-11) |

**After a production write started (Q8.37):**
- Cancellation means **stop further work**, not undo.
- The workflow halts at the next safe boundary, freezes, and reconciles (§8.9).
- It reports the true outcome (APPLIED / PARTIALLY_APPLIED / OUTCOME_UNKNOWN) flagged `cancel_requested`.
- CANCELLED is used only when no external effect is verified.
- Any reversal is a separate authorized rollback action.
- The incident is not closed until the real production state is known.
- For production work, no activity cancellation type proves production is safe; only reconciliation does.

## 8.8 Replay strategy

**Answers:** Q8.4–Q8.9, Q8.13, Q8.23, Q8.24

**What survives a crash (Q8.4, Q8.5).**
- **Lost** (process-local): locals, call stack, coroutine position, in-memory agent conversation, unpersisted model responses, in-memory retry counters, connections.
- **Kept:** committed PostgreSQL records, persisted artifacts, recorded activity results, durable timers and signals, recorded approval decisions.
- **Recovery:** Temporal rebuilds the **logical** workflow state; it does not restore a process snapshot.

| State | Must survive | Owner |
|---|---|---|
| Business | Incident ID, service, environment, severity, phase, status | PostgreSQL |
| Execution | Workflow/run ID, completed activities, pending ops, timers, signals (signals sent while no worker runs are queued) | Temporal |
| Investigation | Evidence, hypotheses, diagnoses, confidence, model outputs | PostgreSQL + artifacts |
| Remediation | Patch hash, base commit, attestation, execution ledger | PostgreSQL + artifacts |
| Authorization | Approver, approved action, target, expiry, policy version | Approval records |
| Reliability | Idempotency keys, outbox, operation attempts, consumption records | PostgreSQL + Temporal |
| AI-specific | Model and prompt versions, evidence snapshot IDs, runbook versions, structured responses, tool args and results, iteration count and stop criteria, budget consumed and reserved, patch and attestation hashes | PostgreSQL + artifacts |
| In-flight activity | Attempt count, **heartbeat checkpoint details** | Temporal |

**Guarantees that make resumption possible (Q8.6):**
- durable initiation (outbox);
- durable scheduling and completion;
- recoverable execution;
- at-least-once activities with idempotent effects;
- deterministic replay;
- durable waiting;
- bounded retries;
- eventual reconciliation.

Recovery differs by operation:

| Operation | On recovery |
|---|---|
| Metrics | Re-query the same pinned range |
| Diagnosis | Look up the persisted result first |
| Patch | Reuse the immutable patch |
| Sandbox | Resume a checkpoint or recreate |
| Approval | Deduplicate by ID |
| Production change | Reconcile before any retry |

Treating every operation as equally safe to retry is a serious mistake.

**How replay works (Q8.8):**
1. The worker loads the history.
2. The workflow re-runs from the top.
3. Each command is matched to its recorded event. If completed, the recorded result is returned without calling the activity. If scheduled but incomplete, the worker waits. If nothing is recorded, that is the **frontier**, and execution goes live from there.
4. Locals rebuild as a by-product.
5. Timers, signals, `workflow.now()` and `workflow.uuid4()` replay from history.

The sticky cache is an optimization only.

**Determinism rules (Q8.9):**

| Not allowed in workflow code | Use instead |
|---|---|
| LLM call, PostgreSQL query, HTTP, local files | Activity |
| `datetime.now()` | `workflow.now()` |
| `random`, `uuid.uuid4()` | `workflow.random()`, `workflow.uuid4()` |
| `time.sleep()` | Durable timer / `workflow.sleep` |
| Changing env vars, mutable globals, unordered iteration affecting commands | Explicit input, local state, stable ordering |

**Agent reasoning:** the agent can still reason dynamically. Its output becomes a recorded activity result that deterministic code validates.

**Workflow sandbox:** the Temporal Python workflow sandbox helps catch non-determinism. It is **not** a security boundary; generated code still runs in the A6 microVM sandbox.

**Three histories, kept separate (Q8.7, Q8.24):**

| History | Audience | Store |
|---|---|---|
| Temporal execution history | Platform engineers: replay, recovery, "last ActivityTaskCompleted" | Temporal |
| Incident domain events | Responders: business timeline | PostgreSQL `domain_events` (A7 §7.5) |
| Security audit | Security, administrators | Protected append-only (A5 SC-31) |

**Rules that keep them separate:**
- **No direct writes from workflow code:** the workflow never inserts domain events itself, because replay would repeat the write. It schedules an idempotent repository activity that commits transition + event + outbox in one transaction. If the commit lands but Temporal misses the completion, the retry returns the stored result.
- **Readable Temporal history:** stable activity names, summaries and search attributes. Small results in history, large ones as references. Secrets redacted before payloads enter history, using a data converter for sensitive payloads.
- **Independent retention:** business history outlives Temporal's closed-workflow retention.
- **Operational metrics:** attempt counts, schedule-to-start latency, durations, timeouts, workflow-task failures, history size, tokens and cost, incident state divergence.

**Deploying new code over running workflows (Q8.23):**

| Strategy | Use |
|---|---|
| **Worker Versioning** (pinned) | Default for investigations (minutes to days): old runs stay on old workers, new runs on new; drain then retire |
| **Patching** `workflow.patched("id")` → `deprecate_patch` → remove | Auto-upgraded long runs that must pick up fixes; unique, never-reused patch IDs; patch before deploying |
| **Backward-compatible contracts** | Workflow, activity and signal payloads; event and DB schemas (new fields get defaults) |
| **Replay tests in CI** | Histories covering collecting, waiting on model, generating patch, awaiting approval, cancelling, executing, recovering from failures |
| **New workflow type** | Major redesign; V2 starts only for investigations with no running V1 |
| **Continue-as-new** | Very long runs; carries serializable versioned state and pending signals |
| **Last resort** | Fix forward (failed workflow tasks retry), reset (later activities may re-run, so idempotency is required), terminate + restart |

**Deployment order:** DB migrations (expand) → compatible activities → replay tests → new worker version → route new runs → drain old → retire compatibility code.

**Security fixes are special:** the executor blocks unsafe paths, affected approvals are revoked, and impacted runs are migrated, cancelled or restarted with fresh verification. Current policy is enforced regardless of which version a workflow started on.

## 8.9 Reconciliation strategy

**Answers:** Q8.11, Q8.32–Q8.34, Q8.42, Q8.45, Q8.48

### Model calls: Model Operation Registry (Q8.11)

**Problem:** the provider answered, but the worker crashed before Temporal recorded completion. The work was done and billed, yet Temporal retries. (If the crash happens *after* completion is recorded, replay simply returns the result.)

**Registry design:**
- Each record has a stable `operation_id` (e.g. `{investigation_id}:generate-diagnosis:iteration-01`), `input_hash`, evidence snapshot, prompt version, provider, model, status, attempt count, provider request ID, result reference and lease.
- `operation_id` is **unique**; reuse with different input is rejected.
- A deliberate second reasoning iteration gets a new ID.

**Algorithm, on every attempt:**
1. If SUCCEEDED, return the stored result. No model call.
2. Claim atomically (lease + ownership token). Never hold a transaction across the call.
3. Reconcile an earlier uncertain attempt: provider request ID, result retrieval or provider idempotency if supported; check remaining budget and deadline.
4. Call with the same pinned inputs.
5. **Persist the validated result before returning**, with an insert-if-absent guarded by the ownership token.
6. Return the reference.

**Residual risk:** a crash between the provider's reply and the write means one repeat call. That costs tokens, not correctness. The registry is also the A7 `model_calls` / `model_attempts` record.

### Workflow starts

Outbox delivery rows, a deterministic workflow ID, and the two-way sweeper (A7 §7.7).

### Production change outcomes (D-3, D-13)

**Execution Reconciler.** A logical component in the trusted remediation subsystem, run as a dedicated worker or scheduled process with read-only identity. It does not depend on the worker that ran the operation.

- **v1 (D-13):** `reconcile_execution` checks Trusted Dispatcher operations (`deploy_artifact`). It reads the target-side key ledger, operation ID, deployed digest, production state and attribution, and writes the reconciliation record that sets the action outcome (A11 §11.11).

**Triggers:**
- an activity timeout;
- an expired execution lease;
- the operation registry showing a crashed dispatcher;
- an authenticated provider webhook;
- startup recovery plus a **periodic sweeper**, which is independent of Temporal so reconciliation works even if Temporal or the original workflow is gone;
- an authorized operator request.

### Diagram D — Reconciliation

```mermaid
flowchart TD
    U["Outcome uncertain<br/>(dispatcher timeout / crash / lost response)"] --> F["Step 0 Freeze: record OUTCOME_UNKNOWN via guarded transition<br/>hold target lock · fence executor"]
    F --> LV{"Step 1 Liveness:<br/>remote still running?"}
    LV -->|alive / unknown| WAIT["wait · cancel · fence<br/>no follow-up write"] --> LV
    LV -->|stopped| W2["Step 2 wait out propagation window"]
    W2 --> P["Step 3 predicates from write-ahead intent<br/>(pre-state / post-state)"]
    P --> PR["Step 4 read-only probes, strongest first:<br/>idempotency key → resource version → audit log →<br/>current state → conditional probe → health (corroboration only)"]
    PR --> C{"Step 5 verdict + confidence"}
    C --> A1["APPLIED → verify recovery"]
    C --> A2["NOT_APPLIED → re-dispatch same key, fresh authorization"]
    C --> A3["REJECTED → revise + re-authorize"]
    C --> A4["PARTIAL → resume / human<br/>rollback = new approved action"]
    C --> A5["DIVERGED → human with evidence packet"]
    C --> A6["UNKNOWN → bounded read-only retries → ESCALATED<br/>never converted to FAILED"]
    A1 & A2 & A3 & A4 & A5 & A6 --> R["Step 6 record reconciliation + transition + event + outbox in one transaction"]
```

**Rules:**
- **A timeout is a local deadline (Q8.45).** No retry, resume or rollback while the remote is alive or unknown. Poll status, request cancellation (a "cancelled" reply is evidence, not proof), or fence credentials or leases. If none of that works, escalate with an evidence packet.
- **"Not found" is not proof of absence** unless queued or in-flight work is ruled out. Conflicting evidence is never resolved by picking a side. Risky operations need **two independent sources**.
- **Desired state ≠ our success.** A target at the desired revision may have been changed by someone else. The record keeps `desired_state_satisfied` and `operation_attribution` separate, and recovery still needs independent verification. This also keeps effectiveness metrics honest.
- **Record shape:** reconciliation_id, action_id, operation_id, previous and determined action state, provider status, observed revision, desired_state_satisfied, operation_attribution, external_operation_terminal, evidence_refs, reconciled_by. Immutable or versioned.
- **Bounded effort:** retry read-only probes with backoff until a deadline, then ESCALATED. OUTCOME_UNKNOWN is **never** converted to FAILED because attempts ran out. Execution restrictions on the target stay until an authorized operator or reliable evidence clears them.

## 8.10 Failure scenarios

**Answers:** Q8.3, Q8.4, Q8.11, Q8.14, Q8.32, Q8.33, Q8.40–Q8.48

| # | Scenario | Platform behavior | Q |
|---|---|---|---|
| F-1 | Investigation tied to an HTTP request | Not allowed: 202 + durable workflow + status/SSE | Q8.3 |
| F-2 | Worker crashes mid-investigation | Another worker replays history; the in-flight activity retries idempotently from its heartbeat checkpoint | Q8.4, Q8.6 |
| F-3 | Deploy while investigations are active | Pinned worker versions, replay-tested; signals queued during the gap | Q8.5, Q8.23 |
| F-4 | No worker polling a queue | Tasks wait durably; schedule timeouts fire; empty pollers list alerts; resumes automatically | Q8.14 |
| F-5 | Model call succeeds, worker crashes before completion | Registry check-then-call; at most one repeat call | Q8.11 |
| F-6 | Model provider down | Temporal retry policy (3 attempts, backoff, 5 min); workflow decides fallback if data policy allows; else ESCALATED | Q8.17 |
| F-7 | Retries stacked across layers | Only Temporal retries; SDK `max_retries=0`; circuit breaker | Q8.43, Q8.44 |
| F-8 | Approval unanswered | NFR-015 timer → escalate once → EXPIRED → incident ESCALATED | Q8.20, Q8.21, Q8.31 |
| F-9 | Two workers race incompatible transitions | Conditional update; loser reassesses | Q8.38 |
| F-10 | Crash during a production write | OUTCOME_UNKNOWN + write-ahead ledger → reconciliation | Q8.32 |
| F-11 | Timeout while remote may still be running | Liveness first; lock held; no follow-up write | Q8.33, Q8.45 |
| F-12 | Unknown production outcome | Reconciliation verdicts; next write only on NOT_APPLIED with fresh authorization | Q8.48 |
| F-13 | **PostgreSQL unavailable** during evidence collection | **May continue:** Temporal replay and timers; reading recorded results; log, metric and trace collection *if* no fresh DB authorization lookup is needed; writing evidence artifacts to independent storage (registered later); monitoring an in-flight action read-only. **Must stop:** accepting incidents (API returns 503, A7 §7.4), transitions, diagnosis confirmation, approval recording and revocation checks, execution claims and production changes, resolution, **new model inference** (budget and registry unavailable). The workflow holds `WAITING_FOR_DATABASE`, `production_execution_allowed=false`; the dashboard shows state as stale. **On recovery:** register pending artifacts, reconcile ambiguous commits, reload state, revalidate authorization; never run an action whose approval expired during the outage | Q8.46 |
| F-14 | **Temporal unavailable** while incidents arrive | Intake continues: incident (RECEIVED) + outbox committed, 202 returned; dispatcher retries with backoff; nothing lost (A7 §7.7) | Q8.47 |
| F-15 | Expired approval reused | Rejected at the execution guards and the dispatcher's execution-time checks (A11 §11.9) | Q8.29 |
| F-16 | Cancellation after the write started | Reconcile; true outcome + `cancel_requested`; rollback = new action | Q8.37 |
| F-17 | Verification fails after an applied repair | Action stays APPLIED; incident → INVESTIGATING / REMEDIATION_PLANNING / ESCALATED | Q8.35 |
| F-18 | Incompatible workflow code deployed | Replay tests block it; if it slipped through: fix forward, patch, or reset | Q8.23 |

---

## Decisions recorded while building this artifact

| ID | Conflict / question | Decision |
|---|---|---|
| D-1 | Two incident state models in the answers: 14 phases (ACCEPTED … CLOSED, plus status and entity states) vs Q8.25's 6 states (RECEIVED, INVESTIGATING, DIAGNOSED, REPAIRING, RESOLVED, CLOSED). Q8.26 and the group: initial RECEIVED. | **14 phases, starting at RECEIVED** (replaces ACCEPTED), plus a separate incident status and entity states. Q8.25's "REPAIRING" maps to REMEDIATION_PLANNING … VERIFYING_RECOVERY. **Amended by D-14.** |
| D-2 | Action state names differ (lifecycle table, Q8.30–Q8.33, Q8.48, A7 Q7.9). | **Merged set**: PROPOSED, AWAITING_AUTHORIZATION, AUTHORIZED, APPLYING, APPLIED, FAILED, PARTIALLY_APPLIED, OUTCOME_UNKNOWN, REJECTED, EXPIRED, CANCELLED. INDETERMINATE and UNKNOWN become OUTCOME_UNKNOWN. Rollback is a new action. Reconciliation verdicts live on the reconciliation record. Supersedes A7 Q7.9's conceptual lifecycle. |
| D-3 | Executor reconciliation (Q8.32–Q8.34, Q8.37, Q8.45, Q8.48) vs executor later phase. | **Reconciler also used in v1** to check the human release outcome (`reconcile_release`, read-only). Executor-specific parts (fencing the executor, re-dispatch) are later phase. **Amended by D-13.** |
| D-4 | Approval wait: 24 h (Q8.20) vs A4 NFR-015 (4 h P0/P1, 24 h P2/P3); expiry options (Q8.21). | **NFR-015 validity; on expiry escalate once with a shorter timer; then EXPIRED, no change applied, incident ESCALATED.** Never auto-approve. |
| D-5 | Model-call limits: Q8.18 table and Q8.44 (120 s / 5 min) vs Q8.18 code (3 min / 15 min). | **120 s attempt, 5 min total, 90 s client** (matches A4 D-5). |
| D-6 | Model retry attempts: Q8.44 (5) vs A4 NFR-014 (≤ 3). | **A4 NFR-014: 3 attempts.** |
| D-7 | Task routing: capability queues (final) vs priority queues P1/P2/P3 (group). | **By capability.** |
| D-8 | Workflow ID in the answers: `incident-<id>`, `investigation/INC-001`, `investigation-{incident_id}`; Q8.1 "one investigation per incident". | **A7 D-1 applies:** `investigation-{investigation_id}`; an incident may have several investigations. |
| D-9 | Q8.19 approval endpoint `POST /api/v1/incidents/{id}/approvals` and Q8.22 cancel endpoint `POST /api/v1/incidents/{id}/cancel` differ from A7. | **A7 endpoints apply**: `/approval-requests/{id}/decisions` and `/investigations/{id}/cancellations`. |
| D-10 | Group discussion differs from final answers (Q8.21 "retry" on expiry; Q8.32 "PENDING"; Q8.33 "UNCERTAIN"; Q8.37 "CANCELLED"; Q8.40 "not delivered more than once"; Q8.18 "10 mins"). | **Final answers used** (conversation log is the primary source). |
| D-11 | The answers don't say which incident phase follows cancelling an investigation. ESCALATED is defined as "automated handling requires human intervention". | **Incident phase → ESCALATED** after investigation cancellation; status stays OPEN. **Confirmed by Deepika.** |
| D-12 | Layer 9 (A9 D-8) separates the Diagnoser from the Critic (Independent Diagnosis Evaluator). | **Amended after L9:** new `diagnose_incident` activity on the `analysis` queue; `evaluate_diagnosis` is the Critic. Revision loop per A9 §9.9. |
| D-13 | Layer 11 (A11 D-1, D-2, D-6, D-7, D-9, D-11, D-12, D-16): dispatcher in v1, human release path removed, new verdicts, quorum approvals, repair caps. | **Amended after L11:** `remediation` queue and `execute_action` are v1 (`deploy_artifact` only); `reconcile_release` / `release_record` removed, replaced by `reconcile_execution`; approval = quorum + rejection veto (was first valid decision wins); verdicts VERIFIED / FAILED / INCONCLUSIVE, FAILED re-run once then ESCALATED; sandbox verification 120 s per revision, 10 min repair stage; recovery window per A11 D-11. Diagrams A, C, D updated. Amends D-3. (Deepika, 2026-12-18) |
| D-14 | Layer 12 (A12 D-9, Q12.29) creates new incidents in a degraded state when the artifact store is down. | **Amended after L12:** new phase **DEGRADED** (RECEIVED → DEGRADED → INVESTIGATING / ESCALATED). Diagram A updated. Amends D-1. (Deepika, 2026-12-18) |

## Assumptions (provisional)

| ID | Assumption | Owner | Validate when | Section |
|---|---|---|---|---|
| A8-2 | The Q8.18 timeout values are a workable starting point; Q8.18 says they are illustrative and should come from measured p99 latency | Deepika | Latency measurement in the pilot | 8.5 |

## Unknowns (open)

| ID | Unknown | Owner | Blocks |
|---|---|---|---|
| U8-1 | Length of the second (escalation) approval timer; Q8.21 says only "shorter" | Deepika | §8.6 implementation |
| U8-2 | Per-severity thresholds for DIAGNOSED: minimum evidence references, confidence threshold, and the severity at which human review becomes mandatory (Q8.27 names them, no values) | Deepika | §8.4 guard, L12 evaluation |

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| Action lifecycle names | A7 Q7.9 (said Layer 8 decides) | D-2 |
| Executor reconciliation | A4 D-1, A5 D-1, A6 D-2, A7 D-10 | D-3: reconciler used in v1 for the release outcome. **Amended by D-13:** reconciles dispatcher executions |
| Approval wait length | A4 NFR-015 | D-4: consistent |
| Model-call timeouts and attempts | A4 D-5, NFR-014 | D-5, D-6: consistent |
| Workflow ID, endpoints | A7 D-1, §7.4 | D-8, D-9 |
| Diagnosis outcomes incl. inconclusive | A4 FR-012, A7 D-13 | Consistent (INCONCLUSIVE phase) |
| Recovery verdict names | A7 D-15 | **Amended by D-13:** VERIFIED → RESOLVED (A11 D-6) |
| Recovery watch window | A4 U4-4 | Closed by A11 D-11; VERIFYING_RECOVERY uses it |
| Human confirms closure | A1 D-3 | Consistent (RESOLVED → CLOSED by a human) |
| Generated code in the microVM sandbox; the Temporal workflow sandbox is not a security boundary | A6 D-3 | Consistent |
| Investigation active-state set for A7's partial unique index (example used QUEUED/RUNNING) | A7 §7.2 | Now PENDING, RUNNING, WAITING, CANCELLATION_REQUESTED, CANCELLING |
| Fallback provider only if data policy allows | A2 D-9 | Consistent |

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (48) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(none recorded)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
