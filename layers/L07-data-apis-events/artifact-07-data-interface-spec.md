# Artifact 7 — Data and Interface Specification

**Layer:** L07 · Data Architecture, APIs and Event Design
**Central question:** How is the incident lifecycle represented as data?
**Built from:** [A4 — Requirements](../L04-requirements/artifact-04-requirements.md), [A6 — System Architecture](../L06-system-architecture/artifact-06-architecture.md) (worksheet), plus [A1](../L01-problem-discovery/artifact-01-prd.md), [A2](../L02-scope-constraints/artifact-02-scope.md), [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md), [A5](../L05-threat-modeling/artifact-05-threat-model.md) and their decisions
**Sources:** `inputs/conversation_log.docx` (Q7.1–Q7.17), `inputs/conversation_log_1.docx` (Q7.18–Q7.27), `inputs/conversation_log_2.docx` (Q7.28–Q7.41), `inputs/conversation_log_3.docx` (Q7.42–Q7.53), `inputs/conversation_log_4.docx` (Q7.54–Q7.64). The group discussion is used only for the conversation log.
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-18

> **Amended after L11 (2026-12-18, A11 D-1, D-6, D-16).** Execution records (ActionExecution, ExecutionAttempt, responses, reconciliations) are now **v1**: the Trusted Dispatcher records `deploy_artifact` there. The v1 `ReleaseRecord` is removed with the human release path. Recovery verdicts are now VERIFIED / FAILED / INCONCLUSIVE. See D-19 and D-20.

> **Amended after L12 (2026-12-18, A12 D-1, D-13).** Two health endpoints added: `/health/startup` and `/health/dependencies` (operators only). A generic `artifact_references` table (owner_type / owner_id) is allowed for artifact pinning. See D-21 and D-22.

> **Amended (2026-12-18, consistency pass for the AISRE System Design v0.1).** The Q7.39 human role list is superseded by A11 D-10. See D-23.

> **Layer focus (worksheet):** every object the platform and the agent produce must have a defined structure, an owner and an identity. If it cannot be stored, referenced and replayed, it is not yet designed.

**Conventions used throughout:**
- **IDs:** platform IDs are UUIDv7 (RFC 9562), with UUIDv4 as the fallback (D-14).
- **Time:** every timestamp is UTC `TIMESTAMPTZ`.
- **Money:** fixed-precision `NUMERIC`, never floats.
- **Hashes:** SHA-256.
- **Examples:** IDs such as `INC-001` are illustrative fixture values.
- **Tenancy:** every scoped table carries `organization_id`. v1 has a single organization, so the value is fixed (D-9, A2-1).
- **Execution (D-19):** platform-executed production writes are v1 for `deploy_artifact` only, through the Trusted Dispatcher, recorded in the execution tables. **[later phase]:** any other operation and automatic rollback.

## Section tracker

| Required section | Questions this section answers | Done |
|---|---|---|
| 7.1 Entity relationship diagram | Q7.1–Q7.17, Q7.18, Q7.19, Q7.22 | ☑ |
| 7.2 PostgreSQL schema | Q7.15, Q7.17–Q7.27 | ☑ |
| 7.3 Pydantic contracts | Q7.3–Q7.16, Q7.28, Q7.32, Q7.33 | ☑ |
| 7.4 API specification | Q7.28–Q7.41 | ☑ |
| 7.5 Event schemas | Q7.16, Q7.42–Q7.46, Q7.53 | ☑ |
| 7.6 Event sequencing rules | Q7.47–Q7.50 | ☑ |
| 7.7 Outbox design | Q7.43, Q7.54–Q7.59, Q7.63, Q7.64 | ☑ |
| 7.8 Idempotency rules | Q7.20, Q7.49, Q7.60–Q7.63 | ☑ |
| 7.9 SSE timeline design | Q7.51, Q7.52 | ☑ |

All 64 questions are covered.

---

## 7.1 Entity relationship diagram

**Answers:** Q7.1–Q7.17, Q7.18, Q7.19, Q7.22

### Diagram A — Incident lifecycle entities

```mermaid
erDiagram
    SERVICE ||--o{ SERVICE_TARGET : "deployed as"
    ENVIRONMENT ||--o{ SERVICE_TARGET : "hosts"
    SERVICE_TARGET ||--o{ DEPLOYMENT : "versions"
    SERVICE_TARGET ||--o{ INCIDENT : "primary target"
    INCIDENT ||--o{ EXTERNAL_ALERT : "deduplicated by"
    INCIDENT ||--o{ INCIDENT_STATE_HISTORY : "state_version rows"
    INCIDENT ||--o{ INVESTIGATION : "has"
    INVESTIGATION ||--o{ INCIDENT_EVIDENCE : "attaches"
    EVIDENCE ||--o{ INCIDENT_EVIDENCE : "reused via"
    INVESTIGATION ||--o{ HYPOTHESIS : "generates"
    HYPOTHESIS ||--o{ HYPOTHESIS_EVALUATION : "assessed by"
    HYPOTHESIS_EVALUATION ||--o{ HYPOTHESIS_EVIDENCE : "cites"
    EVIDENCE ||--o{ HYPOTHESIS_EVIDENCE : "supports / contradicts"
    INVESTIGATION ||--o{ DIAGNOSIS : "revisions"
    DIAGNOSIS }o--o{ HYPOTHESIS_EVALUATION : "selected / rejected"
    INCIDENT ||--o{ ACTION : "proposes"
    ACTION ||--o{ ACTION_REVISION : "immutable revisions"
    ACTION_REVISION }o--o| DIAGNOSIS : "justified by"
    INCIDENT ||--o{ PATCH : "proposes"
    PATCH ||--o{ PATCH_REVISION : "immutable revisions"
    ACTION_REVISION }o--o{ PATCH_REVISION : "uses"
    ACTION_REVISION ||--o{ APPROVAL_REQUEST : "submitted for"
    APPROVAL_REQUEST ||--o{ APPROVAL_DECISION : "decided by"
    APPROVAL_DECISION ||--o{ ACTION_EXECUTION : "authorizes (v1, D-19)"
    ACTION_EXECUTION ||--o{ EXECUTION_ATTEMPT : "attempts"
    ACTION_EXECUTION ||--o{ VERIFICATION_RUN : "verified by"
    VERIFICATION_RUN ||--o{ VERIFICATION_OBSERVATION : "measures"
```

### Diagram B — Supporting entities: model calls, budget, artifacts, events, idempotency

```mermaid
erDiagram
    INVESTIGATION ||--o{ MODEL_CALL : "makes"
    MODEL_CALL ||--o{ MODEL_ATTEMPT : "retries / fallbacks"
    MODEL_ATTEMPT ||--|| BUDGET_RESERVATION : "reserved before dispatch"
    BUDGET_ACCOUNT ||--o{ BUDGET_ALLOCATION : "holds"
    BUDGET_RESERVATION ||--o{ BUDGET_ALLOCATION : "spans accounts"
    BUDGET_RESERVATION ||--o{ USAGE_LEDGER_ENTRY : "reserve / settle / release"
    ARTIFACT ||--o{ ARTIFACT_VERSION : "immutable versions"
    ARTIFACT_BLOB ||--o{ ARTIFACT_VERSION : "stores bytes"
    ARTIFACT_VERSION ||--o{ ARTIFACT_SPAN : "cited sections"
    ARTIFACT_VERSION ||--o{ ARTIFACT_LINEAGE : "derived from"
    ARTIFACT ||--o{ ARTIFACT_UPLOAD_SESSION : "ingested via"
    EVIDENCE ||--o{ EVIDENCE_ARTIFACT : "typed reference"
    ARTIFACT_VERSION ||--o{ EVIDENCE_ARTIFACT : ""
    PATCH_REVISION ||--o{ PATCH_ARTIFACT : "diff bytes"
    ARTIFACT_VERSION ||--o{ PATCH_ARTIFACT : ""
    INCIDENT ||--o{ DOMAIN_EVENT : "incident_sequence 1..n"
    DOMAIN_EVENT ||--|| OUTBOX_EVENT : "same transaction"
    OUTBOX_EVENT ||--o{ OUTBOX_DELIVERY : "one per target"
    DOMAIN_EVENT ||--o{ PROCESSED_EVENT : "per consumer"
    IDEMPOTENCY_RECORD }o--o| INCIDENT : "resource_id"
```

### Entity catalogue

| Entity | Q | Identity | Mutability | Key rule |
|---|---|---|---|---|
| **Incident** | Q7.1 | `incident_id` UUIDv7, minted at first acceptance; `incident_reference` (human, e.g. INC-001); `state_version` | Mutable current state, versioned | External IDs are attributes, never the key. A UUID grants no access. Identity is not deduplication (§7.8) |
| Identifiers kept separate | Q7.1 | `incident_id`, `incident_reference`, `external_alert_id`, `request_id`, `idempotency_key`, `workflow_id` = `investigation-{investigation_id}` (D-1), `workflow_run_id`, `trace_id`, `event_id`, `correlation_id` | — | One incident has many requests, traces, events and runs |
| **Service registry**: Service, Environment, ServiceTarget, Deployment, Team | Q7.2 | `service_id`, `environment_id`, `target_id`, `deployment_id` | Service identity immutable (rename changes display name/aliases) | An incident references a **ServiceTarget**, not free strings. A new release is a Deployment, not a new target |
| IncidentClassification, IncidentAffectedTarget | Q7.2 | `classification_id` | Append (reclassification history) | Reclassifying keeps the incident ID |
| **Evidence** | Q7.3, Q7.4 | `evidence_id` | **Immutable** record + snapshot content | Common envelope + type payload (LOG, METRIC, TRACE, DEPLOYMENT_CHANGE, CONFIG_DIFF, CODE_DIFF, RUNBOOK, ERROR_GROUP, HEALTH_CHECK, HUMAN_OBSERVATION; extensible). The record never carries interpretation. "Unavailable" is distinct from "not applicable" |
| IncidentEvidence | Q7.3, Q7.22 | (incident_id, evidence_id) | Link; soft-removed | Evidence is reusable across incidents |
| EvidenceSnapshot | Q7.5, Q7.6 | `evidence_snapshot_id` | Immutable | The exact evidence set an evaluation saw |
| **Hypothesis** | Q7.5 | `hypothesis_id` | Statement versioned, status changes | Holds causal_claim, predicted_observations, falsifying_observations, created_by, model_attempt_id |
| HypothesisEvaluation | Q7.5 | `evaluation_id`, revision | Insert-only | Never overwrites an earlier assessment |
| HypothesisEvidence | Q7.5 | (evaluation_id, evidence_id) | Insert-only | Relationship SUPPORTS / CONTRADICTS / NEUTRAL / INCONCLUSIVE, strength, explanation |
| **Diagnosis** | Q7.6 | `diagnosis_id`, revision within the investigation | **Immutable**; superseded, never edited | `conclusion_state` uses the A4 FR-012 / A6 outcomes (D-13). `conclusion_summary`, not root_cause_summary. Ordered causal chain with roles TRIGGER, ROOT_CAUSE, CONTRIBUTING_FACTOR, FAILURE_MECHANISM, SYMPTOM. Structured confidence_assessment (score + method + margin + sufficiency); a threshold alone never makes it conclusive. Ruling out needs contradicting evidence, not a low rank |
| Diagnosis supporting entities | Q7.6 | DiagnosisHypothesis, DiagnosisClaim, DiagnosisClaimEvidence, DiagnosisGap, EvaluationRun, DiagnosisReview, DiagnosisLifecycleEvent, DiagnosisOutcome | Logical | Not necessarily separate tables in v1 |
| **Action** / **ActionRevision** | Q7.7, Q7.9 | `action_id` (stable), `action_revision_id` (immutable), `action_digest` | Revisions insert-only | Diagnosis = why; action = what to change. They are linked by **ActionJustification** (justification, not authority). Risk is set by trusted policy, not by diagnosis confidence. Any change to target, parameters, artifacts or safety conditions = new revision |
| Typed action catalog | Q7.7, Q7.9 | `action_type` | — | Illustrative: UPDATE_CONFIG, ROLLBACK_DEPLOYMENT, SCALE_SERVICE, RESTART_WORKLOAD, TOGGLE_FEATURE_FLAG, SHIFT_TRAFFIC, PROPOSE_PATCH, CREATE_PULL_REQUEST, DEPLOY_APPROVED_ARTIFACT, COLLECT_EVIDENCE, ESCALATE_INCIDENT. Each has a parameter schema, target types, policy and executor capability. Only a small subset is executable; others stay recommendations |
| ActionPlan, ActionDependency | Q7.9 | — | — | REQUIRES / ALTERNATIVE_TO / CONFLICTS_WITH / COMPENSATES_FOR. **v1:** a ranked list of independent proposals |
| ActionPolicyDecision | Q7.7 | `policy_decision_id` | Immutable | decision, required_approver_role, conditions; bound to action_digest |
| **Patch** / **PatchRevision** | Q7.8 | `patch_id`, `patch_revision_id`, `diff_digest` | Revisions immutable | Unified diff against a pinned `base_commit_sha`, stored as an artifact. A patch is not an action: PR, deploy and apply are separate actions |
| **ApprovalRequest / ApprovalDecision / Consumption / Revocation** | Q7.10, Q7.23 | `request_id`, `approval_id` | Decision immutable; revocation, invalidation, consumption appended | Bound to action_revision + digest; preserves what the approver saw (presentation), identity and authority, policy context, separation of duties, validity, emergency path. "Still valid?" is a view, never a column |
| ActionExecution / ExecutionAttempt (v1, D-19) | Q7.11 | `execution_id`, `attempt_id`, attempt_no | Insert-only | One idempotency key per execution, shared by its attempts. Outcomes not_sent / rejected / applied / failed_definitive / **unknown** / cancelled. Unknown is never mapped to failed. Fencing token or lease per attempt |
| ExecutionResponse / Interpretation / Verified effect (v1, D-19) | Q7.12 | — | Raw immutable; new interpretation supersedes | A provider "200/202" is a claim, not success |
| **VerificationRun / VerificationObservation / VerificationPolicy** | Q7.13 | `verification_id`, `observation_id` | Immutable once complete | Outcomes **VERIFIED, FAILED, INCONCLUSIVE** (D-20; partial recovery and regression = FAILED). Derived from policy and observations, never chosen by the model. Per-observation PASS / FAIL / UNKNOWN / NOT_APPLICABLE |
| **ModelCall / ModelAttempt / ModelUsage / ModelOutputValidation** | Q7.14 | `model_call_id`, `model_attempt_id` | Immutable | One logical call, many attempts (retries, fallbacks). Records inputs by artifact version and span, configuration, output, usage, cost, validation |
| **BudgetPolicy / Account / Reservation / Allocation / UsageLedgerEntry / PricingSnapshot** | Q7.15 | `reservation_id` | Ledger insert-only; reservation status versioned | Reserve atomically **before** dispatch: B_available = B_limit − B_charged − B_reserved ≥ C_max_estimate, across every applicable account (incident, organization, provider) |
| **DomainEvent** | Q7.16 | `event_id` | Insert-only | §7.5 |
| **Artifact / ArtifactVersion / ArtifactBlob / ArtifactReference / ArtifactSpan / ArtifactLineage / UploadSession** | Q7.17 | `artifact_id`, `artifact_version_id`, `blob_id`, `content_digest` | Version content sealed | §7.2. Content equality never implies equal ownership or access |

**Grounding chain (Q7.17).** stored bytes (blob) → artifact version → artifact span (e.g. lines 18402–18404) → evidence → hypothesis evaluation → diagnosis claim.

### Relationship rules (Q7.19, Q7.22)

- **Foreign keys:** one-to-many links use a **NOT NULL foreign key** with `ON DELETE RESTRICT`. Deletion goes through a retention workflow.
- **Composite keys for scope:** where scope consistency matters, use a **composite foreign key**, e.g. diagnosis `(incident_id, investigation_id)` → investigations. This stops a diagnosis citing another incident's investigation. The same pattern applies to evidence, patches, approvals and executions.
- **Association tables** handle many-to-many links. Never use comma lists, unchecked UUID arrays or IDs buried in JSONB.
- **Derived paths stay derived.** patch → diagnosis → hypothesis → evidence is not duplicated. A direct patch-revision-to-evidence link exists only when the evidence bears on the patch itself (`motivates`, `reproduces`, `validates`, `regression`, `context`, `contradicts`).
- **Link at the revision level** (`patch_revision_id`), not the patch.
- **Current-version pointers:** a "current diagnosis" is an explicit pointer or projection, never "latest timestamp".

## 7.2 PostgreSQL schema

**Answers:** Q7.15, Q7.17–Q7.27

### Tables (Q7.18)

A record gets its own table when it has its own identity or lifecycle, a 1:n or n:m shape, its own access rules, versioning, inbound references, independent queries, or accountability. Value objects stay in columns or JSONB.

| Area | Tables | Class (Q7.21) |
|---|---|---|
| Registry | services, environments, service_targets, deployments, teams | Mutable reference data, audited |
| Incident | incidents | Mutable operational, versioned |
| | incident_state_history, incident_classifications, incident_affected_targets, external_alerts | Immutable facts |
| Investigation | investigations | Mutable status |
| Evidence | evidence, incident_evidence, evidence_snapshots, evidence_snapshot_items | Immutable (links soft-removed) |
| Hypotheses | hypotheses, hypothesis_versions, hypothesis_evaluations, hypothesis_evidence | Versions and evaluations immutable |
| Diagnosis | diagnoses (+ diagnosis_hypotheses, diagnosis_claims, diagnosis_claim_evidence, diagnosis_gaps, diagnosis_reviews as needed) | Immutable, superseded |
| Actions | actions, action_revisions, action_justifications, action_policy_decisions | Revisions immutable |
| Patches | patches, patch_revisions, patch_revision_evidence, patch_reviews | Revisions and reviews immutable |
| Approval | approval_requests, approval_presentations, approval_decisions, approval_revocations, approval_invalidations, approval_consumptions, approval_state (projection) | Immutable except projection |
| Execution (v1, D-19) | action_executions, execution_attempts, attempt_authorization_checks, target_state_probes, execution_responses, response_interpretations, outcome_reconciliations | Immutable |
| Verification | verification_policies, verification_runs, verification_observations | Immutable once complete |
| Model | model_calls, model_attempts, model_usage, model_output_validations | Immutable |
| Budget | budget_policies, budget_accounts, budget_reservations, budget_allocations, usage_ledger_entries, pricing_snapshots | Ledger immutable; reservation status versioned |
| Artifacts | artifacts, artifact_versions, artifact_blobs, artifact_upload_sessions, artifact_spans, artifact_lineage, artifact_lifecycle_events, artifact_retention_policies, artifact_holds, typed association tables (evidence_artifacts, patch_artifacts, model_attempt_artifacts) | Version content sealed; lifecycle appended |
| Events | domain_events, outbox_event, outbox_delivery, processed_events | Events immutable; delivery mutable |
| Idempotency | idempotency_records | Mutable until completed; partitioned by time |
| Audit | audit_records | Protected append-only (A5 SC-31) |

### Core DDL (illustrative; final form in Alembic revisions)

```sql
-- Q7.19 / Q7.24 / Q7.47: incident with state version and event counter
CREATE TABLE incidents (
  incident_id          UUID PRIMARY KEY,
  organization_id      UUID NOT NULL,                        -- fixed in v1 (D-9)
  incident_reference   TEXT NOT NULL UNIQUE,
  target_id            UUID NOT NULL REFERENCES service_targets(target_id),
  title                TEXT NOT NULL,
  status               TEXT NOT NULL,
  severity             TEXT NOT NULL,
  state_version        BIGINT NOT NULL DEFAULT 1 CHECK (state_version >= 1),
  last_event_sequence  BIGINT NOT NULL DEFAULT 0 CHECK (last_event_sequence >= 0),
  detected_at          TIMESTAMPTZ NOT NULL,
  created_by           TEXT NOT NULL,
  created_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at           TIMESTAMPTZ NOT NULL DEFAULT now(),   -- display only, never ordering
  schema_version       INTEGER NOT NULL
);

CREATE TABLE investigations (
  investigation_id  UUID PRIMARY KEY,
  incident_id       UUID NOT NULL REFERENCES incidents(incident_id) ON DELETE RESTRICT,
  workflow_id       TEXT NOT NULL UNIQUE,                    -- 'investigation-' || investigation_id (D-1)
  status            TEXT NOT NULL,
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (incident_id, investigation_id)
);

CREATE TABLE diagnoses (
  diagnosis_id      UUID PRIMARY KEY,
  incident_id       UUID NOT NULL,
  investigation_id  UUID NOT NULL,
  revision          INTEGER NOT NULL CHECK (revision >= 1),
  conclusion_state  TEXT NOT NULL,
  conclusion_summary TEXT,
  evidence_snapshot_id UUID NOT NULL,
  confidence_assessment JSONB,                               -- heuristic, not calibrated probability
  supersedes_diagnosis_id UUID REFERENCES diagnoses(diagnosis_id),
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  FOREIGN KEY (incident_id, investigation_id)
    REFERENCES investigations (incident_id, investigation_id) ON DELETE RESTRICT,
  UNIQUE (investigation_id, revision)
);
CREATE INDEX idx_diagnoses_incident_created ON diagnoses (incident_id, created_at DESC, diagnosis_id);

-- Q7.20: alert-occurrence dedup (occurrence, not alert rule)
CREATE TABLE external_alerts (
  external_alert_record_id UUID PRIMARY KEY,
  incident_id      UUID NOT NULL REFERENCES incidents(incident_id) ON DELETE RESTRICT,
  integration_id   UUID NOT NULL,
  target_id        UUID NOT NULL REFERENCES service_targets(target_id),
  external_occurrence_id TEXT NOT NULL,
  first_received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_external_alert_occurrence UNIQUE (integration_id, target_id, external_occurrence_id)
);

-- Q7.25: gap-free state history keyed by state_version
CREATE TABLE incident_state_history (
  incident_id      UUID NOT NULL REFERENCES incidents(incident_id),
  state_version    BIGINT NOT NULL,
  prev_version     BIGINT,
  change_type      TEXT NOT NULL,
  from_status      TEXT,
  to_status        TEXT,
  changes          JSONB NOT NULL,                           -- {field: [old, new]}
  actor_type       TEXT NOT NULL,
  actor_id         TEXT NOT NULL,
  cause_command_id UUID NOT NULL,
  basis_refs       JSONB,                                    -- verification_run_id, approval_id, ...
  committed_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (incident_id, state_version),
  CHECK ((state_version = 1) = (prev_version IS NULL)),
  CHECK (prev_version IS NULL OR prev_version = state_version - 1)
);

-- Q7.22: revision-level patch-to-evidence link, scoped to the incident
CREATE TABLE patch_revision_evidence (
  patch_revision_id UUID NOT NULL,
  evidence_id       UUID NOT NULL,
  incident_id       UUID NOT NULL,
  role              TEXT NOT NULL CHECK (role IN
                    ('motivates','reproduces','validates','regression','context','contradicts')),
  strength          SMALLINT CHECK (strength BETWEEN 1 AND 5),
  evidence_content_hash BYTEA NOT NULL CHECK (octet_length(evidence_content_hash) = 32),
  span_id           UUID REFERENCES artifact_spans(artifact_span_id),
  rationale         TEXT,
  linked_by_type    TEXT NOT NULL CHECK (linked_by_type IN ('human','agent_run','rule')),
  linked_by         TEXT NOT NULL,
  model_call_id     UUID REFERENCES model_calls(model_call_id),
  linked_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (patch_revision_id, evidence_id, role),
  FOREIGN KEY (patch_revision_id, incident_id) REFERENCES patch_revisions (patch_revision_id, incident_id),
  FOREIGN KEY (incident_id, evidence_id) REFERENCES incident_evidence (incident_id, evidence_id)
);
```

The event, outbox and idempotency tables are in §7.5, §7.7 and §7.8.

### Uniqueness against duplicates (Q7.20)

| Constraint | Protects against |
|---|---|
| PRIMARY KEY (incident_id) | Duplicate internal identity (alone it does **not** stop duplicate incidents) |
| UNIQUE (incident_reference) | Duplicate human reference |
| UNIQUE (integration_id, target_id, external_occurrence_id) | Repeated delivery of the same alert **occurrence** |
| idempotency_records PK (§7.8) | Repeated attempts at the same API operation |
| Partial unique index where an invariant requires it, e.g. one queued/running investigation per incident (states set in L8) | Prohibited simultaneous states |

- **No blanket uniqueness on (service, environment).** Two independent failures can hit the same service at once.
- **Deduplication vs correlation:** exact deduplication is a database rule. Semantic correlation is a separate domain decision.
- **No orphan on conflict:** if an alert-uniqueness conflict occurs after a tentative insert, the transaction rolls back before the existing incident is returned.

### Immutability (Q7.21, Q7.23)

There are four classes of data:
- **Immutable facts** (insert-only): no UPDATE, DELETE or TRUNCATE for any application role.
- **Immutable versions:** content is frozen; a change creates a new version row.
- **Derived state:** a view or projection, never the source of truth.
- **Mutable operational data:** every change writes a history row and an event in the same transaction.

What falls in the immutable set:
- **Approval:** request, presentation, decision, policy context, quorum, invalidation, revocation, consumption, emergency authorization and its review, action policy decision.
- **Execution history:** execution, attempt, probe, response, interpretation and reconciliation records (v1, D-19).
- **Verification:** plan, run and observations.
- **What decisions reference:** action and patch revisions, artifact versions and blobs, evidence, the diagnosis relied on, model calls, the budget ledger, domain events, the outbox and audit.

**Approval history (Q7.23):**
- approval_requests: immutable reviewed content.
- approval_decisions: append-only.
- approval_revocations: append-only.
- approval_state: a controlled projection.
- execution_authorizations: immutable after binding.
- audit_records: protected append-only.

### Concurrency (Q7.24, Q7.25)

**Default: optimistic, compare-and-swap.**

```sql
BEGIN;
UPDATE incidents
   SET status = :new_status, state_version = state_version + 1, updated_at = now()
 WHERE incident_id = :incident_id
   AND state_version = :expected_version
   AND status = ANY (:legal_predecessors)
RETURNING state_version;               -- 0 rows => conflict or illegal transition
INSERT INTO incident_state_history (...) VALUES (... :expected_version + 1, :expected_version ...);
-- domain_event + outbox rows with the next incident_sequence (§7.6), same transaction
COMMIT;
```

**The loser reloads and re-decides:**
- If its change is now invalid, it abandons.
- If the change is independent, it reapplies at the new version.
- If the change was already made, it is treated as success with no write.
- If the change genuinely conflicts, a human or a precedence rule decides.

It never just bumps the expected version and retries. A trigger can reject any UPDATE where `NEW.state_version <> OLD.state_version + 1`.

**What bumps `state_version`:** lifecycle-relevant state only (status, severity, assignment, classification, primary deployment, merge/split). High-churn data (alert counts, last-seen) lives outside it.

**Ordering:** never by timestamps. `now()` is the transaction start time, not commit order.

**Pessimistic or atomic** (`SELECT … FOR UPDATE`, conditional updates) is used for budget reservation, execution reservation, approval consumption, event-sequence allocation and shared capacity. Never hold a lock while waiting on a model, a provider or a human.

| Mechanism | Use |
|---|---|
| Optimistic version | Ordinary incident transitions |
| Pessimistic row lock | Contested, security-sensitive rows |
| Atomic conditional update | Budget and capacity |
| Unique constraint | Idempotency, execution uniqueness |
| Serializable | Complex cross-record invariants |
| Advisory lock | Cooperative coordination only, never a substitute for constraints |

### Columns versus JSONB (Q7.26)

Hybrid model.
- **Column:** anything the database filters, joins, aggregates, constrains, partitions, secures on, or uses in events, audit answers or idempotency decisions, plus fixed vocabularies (enum or CHECK).
- **JSONB:** type-specific detail that is read back whole, is sparse, or changes with sources (e.g. the evidence type payload, labels, confidence_assessment). It is validated by a versioned Pydantic contract.
- **Never JSONB:** critical relationships.

### Migrations (Q7.27)

- **Tooling:** Alembic with SQLAlchemy (A6 ADR-012).
- **Files:** numbered, immutable migration files. **Never edit an applied migration**; fixes are new migrations.
- **Direction:** forward-only by default, with a rollback/restore plan for risky steps.
- **Expand-and-contract:** data is never destroyed until it is copied, verified and proven unused.
- **Roles:** a dedicated migration role owns the objects; application roles hold DML only, which also protects the insert-only tables.
- **Pipeline:** review → ephemeral database → tests → staging → production, through one migration job. No manual DDL except a logged break-glass path.
- **Recovery:** backups and restore capability.

### Artifact storage (Q7.17)

- **Metadata:** always in PostgreSQL.
- **Small immutable artifacts** (small diffs, test summaries, sanitized responses) are stored as **PostgreSQL BYTEA**; **large** ones go to private S3-compatible object storage. Both sit behind one `ArtifactStorage` adapter (put_staged / finalize / open_read / stat / delete). This changes A6 Q6.21 (D-16). The size threshold is set at build time.

**Ingestion lifecycle:**
- **Normal path:** RESERVED → UPLOADING → VALIDATING → FINALIZING → SEALED.
- **Exception states:** FAILED, QUARANTINED, MISSING, CORRUPTED.
- **Digest:** the platform computes it; a client hash is only a claim.
- **Reconciliation:** a worker repairs DB/storage mismatches (reserved without object, object without metadata, digest mismatch → quarantine).
- **Sealing:** the final metadata transaction writes the event through the outbox.

**Four independent status dimensions:**
- **Ingestion:** RESERVED … SEALED, FAILED.
- **Integrity:** NOT_VERIFIED, VERIFIED, MISSING, CORRUPTED.
- **Security:** PENDING_SCAN, CLEARED, RESTRICTED, QUARANTINED.
- **Retention:** ACTIVE, EXPIRED, DELETION_PENDING, DELETED.

Plus separate holds.

**Constraints:**
- UNIQUE (artifact_id, version_number).
- Valid blob foreign keys.
- Sealed content is immutable.
- size ≥ 0.
- The current version belongs to its parent artifact.
- Typed domain-reference foreign keys (no generic holder_type/holder_id). **Exception (D-22):** the `artifact_references` pinning table (A12 §12.7) uses `owner_type` / `owner_id`.
- Consistent organization ownership.

**Retention:**
- Dependency-aware deletion: never delete while an active approval or unresolved execution depends on the bytes.
- Expired content resolves to an explicit **tombstone**, never silently to another version.
- Garbage collection is mark-and-sweep with a grace period.

**v1 scope:** the Q7.17 "V1 implement" list. Deduplication, seekable compression, chunk indexes and tiering come later.

## 7.3 Pydantic contracts

**Answers:** Q7.3–Q7.16, Q7.28, Q7.32, Q7.33

All contracts share these settings:
- Pydantic v2, `extra="forbid"`, `strict=True`.
- Versioned, in the shared `contracts` package (A6 ADR-009).
- No ORM objects serialized directly.
- Field limits shown are illustrative; exact limits are set at build time.

```python
from typing import Annotated, Literal
from uuid import UUID
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime, AnyUrl

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

Sha256 = Annotated[str, Field(pattern=r"^sha256:[0-9a-f]{64}$")]

# ---- Q7.28 incident submission (D-11: main contract + reject ambiguous target) ----
class Source(Strict):
    system: Annotated[str, Field(max_length=64)]
    instance: Annotated[str, Field(max_length=64)] | None = None
    integration_id: UUID
    source_event_id: Annotated[str, Field(min_length=1, max_length=200)]   # occurrence id, dedup
    source_url: AnyUrl | None = None

class TargetHint(Strict):
    service_hint: Annotated[str, Field(max_length=128)] | None = None
    environment_hint: Annotated[str, Field(max_length=64)] | None = None
    resource: dict[str, Annotated[str, Field(max_length=128)]] | None = None   # cluster, namespace, workload

class Signal(Strict):
    type: Literal["metric", "log", "trace"]
    name: Annotated[str, Field(max_length=200)]
    query: Annotated[str, Field(max_length=2000)] | None = None
    value: float | None = None
    window_start: AwareDatetime | None = None
    window_end: AwareDatetime | None = None

class IncidentSubmission(Strict):
    schema_version: Literal["2026-11-01"]
    source: Source
    occurred_at: AwareDatetime                     # reject implausible future values
    status: Literal["firing", "resolved"]          # 'resolved' attaches, never closes
    title: Annotated[str, Field(min_length=1, max_length=200)]
    description: Annotated[str, Field(max_length=4096)] | None = None
    reported_severity: Literal["critical", "high", "medium", "low"] | None = None   # policy input only
    target: TargetHint | None = None
    dedup_key: Annotated[str, Field(max_length=256)] | None = None
    labels: dict[str, Annotated[str, Field(max_length=256)]] = {}
    signals: list[Signal] = Field(default_factory=list, max_length=20)   # small values, never bulk logs
    links: list[dict[str, str]] = Field(default_factory=list, max_length=10)
# Target resolution: integration binding -> resource identifiers -> mapping rules.
# If it resolves to zero or several targets, the request is rejected (422), never guessed.
# incident_id, created_at, initial state and state_version are server-set, never caller-set.

class IncidentAccepted(Strict):
    incident_id: UUID
    incident_reference: str
    investigation_id: UUID
    status: Literal["ACCEPTED"]
    workflow_start_status: Literal["PENDING", "STARTED"]
    duplicate: bool
    status_url: str

# ---- Q7.3 / Q7.4 evidence envelope ----
class EvidenceRecord(Strict):
    evidence_id: UUID
    organization_id: UUID
    incident_id: UUID
    investigation_id: UUID
    target_id: UUID
    deployment_id: UUID | None
    evidence_type: Literal["LOG", "METRIC", "TRACE", "DEPLOYMENT_CHANGE", "CONFIG_DIFF",
                           "CODE_DIFF", "RUNBOOK", "ERROR_GROUP", "HEALTH_CHECK", "HUMAN_OBSERVATION"]
    schema_version: int
    source_system: str
    integration_id: UUID | None
    external_record_id: str | None
    collector_identity: str
    tool_call_id: UUID | None
    query_ref: str | None
    adapter_version: str
    observed_at: AwareDatetime | None
    window_start: AwareDatetime | None
    window_end: AwareDatetime | None
    collected_at: AwareDatetime
    recorded_at: AwareDatetime
    payload: dict                                  # validated per evidence_type
    artifact_version_id: UUID | None
    content_digest: Sha256
    normalization_version: str
    redaction_version: str
    completeness: Literal["complete", "partial", "truncated", "sampled", "unavailable"]
    sample_count: int | None
    known_limitations: list[str]
    data_classification: Literal["public", "internal", "confidential", "restricted"]
    trust_label: Literal["untrusted"]              # A5: all collected content is untrusted
    retention_policy_id: str
    parent_evidence_ids: list[UUID] = []

# ---- Q7.5 hypotheses ----
class HypothesisEvidenceLink(Strict):
    evidence_id: UUID
    relationship: Literal["SUPPORTS", "CONTRADICTS", "NEUTRAL", "INCONCLUSIVE"]
    strength: Annotated[int, Field(ge=1, le=5)] | None = None
    explanation: Annotated[str, Field(max_length=1000)]

class HypothesisEvaluation(Strict):
    evaluation_id: UUID
    hypothesis_id: UUID
    revision: int
    confidence_score: Annotated[Decimal, Field(ge=0, le=1)] | None
    confidence_method: Literal["HEURISTIC", "CALIBRATED"]
    evidence_snapshot_id: UUID
    assessment: str
    remaining_unknowns: list[str]
    evidence: list[HypothesisEvidenceLink]
    evaluated_at: AwareDatetime

# ---- Q7.6 diagnosis ----
class CausalLink(Strict):
    role: Literal["TRIGGER", "ROOT_CAUSE", "CONTRIBUTING_FACTOR", "FAILURE_MECHANISM", "SYMPTOM"]
    statement: str
    evidence_ids: list[UUID]

class Diagnosis(Strict):
    diagnosis_id: UUID
    incident_id: UUID
    investigation_id: UUID
    revision: int
    conclusion_state: Literal["CONCLUSIVE", "LEADING_BUT_UNCERTAIN", "INCONCLUSIVE", "INSUFFICIENT_EVIDENCE"]
    primary_hypothesis_version_id: UUID | None
    conclusion_summary: str
    causal_chain: list[CausalLink]
    evidence_snapshot_id: UUID
    evidence_cutoff_at: AwareDatetime
    confidence_assessment: dict                    # score, method, margin, sufficiency, coverage ...
    reason_code: str
    decision_policy_version: str
    produced_by: Literal["agent", "deterministic_evaluator", "human"]
    supersedes_diagnosis_id: UUID | None
    created_at: AwareDatetime

# ---- Q7.7 / Q7.9 action revision ----
class ActionRevision(Strict):
    action_revision_id: UUID
    action_id: UUID
    revision: int
    purpose: Literal["mitigation", "remediation", "diagnosis", "communication", "prevention"]
    action_type: str                               # from the typed catalog
    action_schema_version: int
    target_id: UUID
    resource_refs: list[str]
    parameters: dict                               # validated against the action_type schema
    rationale: str
    risk_class: str                                # set by trusted policy, not the model
    blast_radius: str
    reversibility: Literal["reversible", "partially_reversible", "irreversible"]
    preconditions: list[str]
    expected_effect: str
    verification_plan: dict
    rollback_plan_ref: str | None
    artifact_version_ids: list[UUID]
    action_digest: Sha256
    expires_at: AwareDatetime
    supersedes_revision_id: UUID | None

# ---- Q7.8 patch revision ----
class PatchRevision(Strict):
    patch_revision_id: UUID
    patch_id: UUID
    incident_id: UUID
    diagnosis_id: UUID | None
    repository_id: str
    base_commit_sha: Annotated[str, Field(pattern=r"^[0-9a-f]{40}$")]
    target_branch: str | None
    diff_artifact_version_id: UUID
    diff_digest: Sha256
    files_changed: list[str]
    lines_added: int
    lines_removed: int
    generated_by: str
    model_attempt_id: UUID | None
    revision: int
    supersedes_patch_revision_id: UUID | None

# ---- Q7.32 approval decision request (identity, role, time come from the session) ----
class ApprovalDecisionRequest(Strict):
    decision: Literal["approve", "reject", "request_change", "defer"]
    action_id: UUID
    action_revision: int
    action_digest: Sha256
    diff_digest: Sha256 | None
    presentation_id: UUID
    acknowledgements: list[str]                    # every risk the presentation flagged
    rationale: Annotated[str, Field(max_length=4000)] | None = None   # required for reject/exception
    reason_codes: list[str]
    conditions: dict | None = None
    valid_for: str | None = None                   # ISO 8601 duration; may shorten, never extend (A4 NFR-015)

# ---- Q7.33 patch review ----
class PatchReviewFinding(Strict):
    path: str
    hunk_no: int
    line: int | None
    category: str
    statement: Annotated[str, Field(max_length=1000)]
    evidence_ids: list[UUID] = []

class PatchReviewRequest(Strict):
    outcome: Literal["approve", "reject", "request_changes"]
    diff_digest: Sha256
    base_commit_sha: str
    viewed: dict                                   # files, hunks_complete, presentation_id
    reason_codes: list[Literal["introduces_regression", "unsafe_in_production", "wrong_root_cause",
        "insufficient_validation", "scope_too_broad", "security_concern",
        "violates_policy_or_standards", "conflicts_with_other_change", "suspicious_content", "other"]]
    severity_of_finding: Literal["blocking", "major", "minor"] | None = None
    rationale: Annotated[str, Field(max_length=4000)] | None = None   # required for reject
    findings: list[PatchReviewFinding] = []
    suggested_direction: Literal["revise", "abandon", "alternative_exists", "needs_more_evidence"] | None = None
    disposition: Literal["block_this_revision", "block_patch_approach"] | None = None

# ---- Q7.11 execution attempt (v1, D-19) ----
class ExecutionAttempt(Strict):
    attempt_id: UUID
    execution_id: UUID
    attempt_no: int
    idempotency_key: str                           # same for all attempts in the execution
    request_hash: Sha256
    outcome: Literal["not_sent", "rejected", "applied", "failed_definitive", "unknown", "cancelled"]
    failure_stage: Literal["dns", "connect", "tls", "send", "awaiting_response",
                           "response_parse", "target_error"] | None
    retryable: bool
    retry_decision: Literal["retry", "stop", "escalate"]
    fencing_token: int
    started_at: AwareDatetime
    ended_at: AwareDatetime | None

# ---- Q7.13 verification ----
class VerificationObservation(Strict):
    observation_id: UUID
    check_id: str
    metric_name: str
    baseline_value: Decimal | None
    observed_value: Decimal | None
    threshold: Decimal
    comparison_operator: Literal["lt", "lte", "gt", "gte", "eq"]
    unit: str
    sample_count: int
    result: Literal["PASS", "FAIL", "UNKNOWN", "NOT_APPLICABLE"]
    evidence_id: UUID | None
    observed_at: AwareDatetime

class VerificationRun(Strict):
    verification_id: UUID
    incident_id: UUID
    execution_id: UUID | None                      # v1 (D-19); None for baseline runs
    action_revision_id: UUID
    verification_type: Literal["post_remediation", "baseline", "regression", "follow_up"]
    verification_policy_id: str
    policy_version: int
    baseline_window: tuple[AwareDatetime, AwareDatetime]
    observation_window: tuple[AwareDatetime, AwareDatetime]
    observations: list[VerificationObservation]
    coverage_status: Literal["complete", "partial", "insufficient"]
    outcome: Literal["VERIFIED", "FAILED", "INCONCLUSIVE"]   # D-20 (A11 D-6)
    reason_code: str
    verifier_identity: str
    verifier_version: str

# ---- Q7.14 / Q7.15 model attempt and budget reservation ----
class ModelAttempt(Strict):
    model_attempt_id: UUID
    model_call_id: UUID
    attempt_no: int
    provider_id: str
    model_id: str                                  # pinned model version
    prompt_version: str
    input_artifact_version_ids: list[UUID]
    input_span_ids: list[UUID]
    truncation_applied: bool
    output_artifact_version_id: UUID | None
    finish_reason: str | None
    input_tokens: int | None
    output_tokens: int | None
    latency_ms: int
    cost_amount: Decimal | None
    reservation_id: UUID
    validation_outcome: Literal["valid", "schema_invalid", "semantic_invalid", "security_blocked", "truncated"]   # "truncated" added by A10 D-3
    usage_status: Literal["PENDING", "CONFIRMED", "UNCERTAIN", "ESTIMATED", "RECONCILED", "NO_CHARGE"]           # added by A10 D-9

class BudgetReservation(Strict):
    reservation_id: UUID
    incident_id: UUID
    investigation_id: UUID
    model_attempt_id: UUID
    budget_policy_version: str
    provider_id: str
    model_id: str
    pricing_snapshot_id: UUID
    reserved_input_tokens: int
    reserved_output_tokens: int
    reserved_amount: Decimal
    currency: Annotated[str, Field(min_length=3, max_length=3)]
    settled_amount: Decimal | None
    released_amount: Decimal | None
    status: Literal["reserved", "dispatched", "settled", "released", "expired"]
    expires_at: AwareDatetime
    idempotency_key: str
    version: int
```

The event envelope contract is in §7.5, and the error contract in §7.4.

## 7.4 API specification

**Answers:** Q7.28–Q7.41

**Conventions:**
- **Prefix:** business endpoints live under **`/api/v1/`** (D-5).
- **Versioning (Q7.40):** URI major versions. Events, artifacts, actions and policies are versioned independently. Breaking vs compatible changes follow the Q7.40 table (adding an enum value or changing units counts as breaking). Lifecycle: introduce → parallel → deprecate → observe → sunset → remove, with periods agreed with integration owners.
- **Pagination:** keyset (`limit` + cursor), with a server maximum.
- **Writes:** mutating calls require `Idempotency-Key` (§7.8).
- **Server-set fields:** identity, role, tenant and timestamps always come from the session and the server clock, never from the request body.

### Endpoints

| Method | Path | Q | Purpose | Success |
|---|---|---|---|---|
| POST | `/api/v1/incidents` | Q7.28 | Submit an incident (monitoring integration, permission `incidents:create`) | 202 Accepted + `Location` |
| GET | `/api/v1/incidents/{incident_id}` | Q7.29 | Current state: summary plus pointers and counts, `state_version`, `ETag: "v{state_version}"`, staleness flag; `?as_of_version=`, `?as_of=`, `?min_version=` (read-your-writes) | 200 / 304 |
| GET | `/api/v1/incidents/{incident_id}/history?after_version=` | Q7.29 | Field-level state deltas from incident_state_history | 200 |
| GET | `/api/v1/incidents/{incident_id}/{evidence\|hypotheses\|diagnoses\|actions\|approvals}` | Q7.29 | Paginated, filterable sub-resources (no bulk content) | 200 |
| GET | `/api/v1/incidents/{incident_id}/events?after_sequence=&until_sequence=&limit=&event_type=` | Q7.30, Q7.42 | Public timeline: a sanitized projection of domain events, ordered by `incident_sequence` | 200 |
| GET | `/api/v1/incidents/{incident_id}/events/stream` | Q7.51, Q7.52 | SSE (§7.9) | 200 `text/event-stream` |
| GET | `/api/v1/patches/{patch_id}` | Q7.31 | Handle, status, revision list | 200 |
| GET | `/api/v1/patches/{patch_id}/revisions/{revision_id}` | Q7.31 | Revision metadata and review context (validation results with `skipped` distinct from `pass`, provenance, risk, rationale claims labeled fact/inference/assumption) | 200 |
| GET | `…/revisions/{revision_id}/files`, `…/diff`, `…/files/{n}/hunks` | Q7.31 | Manifest, raw diff (proxied, `nosniff`, `no-store`), structured hunks | 200 |
| POST | `/api/v1/patches/{patch_id}/revisions/{revision_id}/reviews` | Q7.31, Q7.33 | Hash-bound review (approve / reject / request_changes). `If-Match: "<diff_digest>"`; mismatch → 409 | 201 |
| POST | `…/revisions/{revision_id}/comments` | Q7.31 | Hunk-anchored comments | 201 |
| POST | `/api/v1/approval-requests/{request_id}/decisions` | Q7.32 | One immutable decision per approver. Step-up token; `If-Match: "<action_digest>"`. Never executes. The response states whether execution is now authorized and the quorum state | 201 |
| POST | `/api/v1/investigations/{investigation_id}/cancellations` | Q7.34 | Stop one investigation (graceful / immediate). Does **not** close the incident | 202 + `Location` |
| POST | `/api/v1/agent-runs/{run_id}/cancellations` | Q7.34 | Stop a runaway run | 202 |
| POST | `/api/v1/agent-halts` | Q7.34 | Emergency kill switch by scope (organization, service, deployment) | 202 |
| GET | `/api/v1/cancellations/{cancellation_id}` | Q7.34 | Follow propagation | 200 |
| GET | `/api/v1/artifacts/{artifact_id}/versions/{version_id}` | Q7.41 | Logical metadata: no paths, bucket names or permanent URLs | 200 |
| GET | `/api/v1/artifacts/{artifact_id}/versions/{version_id}/content` | Q7.41 | Exact version bytes through an **authenticated proxy** for sensitive artifacts (patches, authorization reports). Short-lived signed URLs only for large, less sensitive exports where data policy allows | 200 |
| GET | `…/versions/{version_id}/preview`, `/api/v1/artifact-spans/{span_id}` | Q7.17 | Bounded preview, exact authorized span | 200 |
| POST | `/api/v1/incidents/{incident_id}/artifacts`, `/api/v1/artifacts/{id}/versions`, `/api/v1/artifact-uploads/{id}/complete` | Q7.17 | Reserve, upload session, finalize | 201 / 202 |
| POST | `…/versions/{id}/holds`, `…/versions/{id}/deletion-requests` | Q7.17 | Retention hold; policy-controlled deletion (no raw delete) | 201 / 202 |

**Incident submission (Q7.28):**
- **Request:** `IncidentSubmission` (§7.3). `Idempotency-Key` is mandatory, 8–200 characters; missing → 400.
- **Response:** `IncidentAccepted` with `workflow_start_status: PENDING`.
- **Monitoring retries:** for a monitoring sender, the key is derived from `source.system + ":" + source_event_id` (§7.8).

**Cancellation (Q7.34):**
- **Fields:**
  - `mode`;
  - `reason_code`, from a controlled vocabulary: wrong_direction, cost_concern, safety_concern, superseded_by_human, suspected_prompt_injection, duplicate_investigation, other;
  - `rationale`, required for safety, injection and other;
  - `in_flight_actions`: let_finish / block_unstarted_only / request_abort;
  - `pending_approvals`: suspend / leave;
  - `preserve_partial_results`, default true; nothing is deleted.
- **No If-Match required:** `If-Match` is optional, because stopping reduces risk. The response reports `stopped_at_version` and its effects.

### Operational endpoints (Q7.35–Q7.37)

All operational endpoints share these rules:
- They run on an **internal listener** only, restricted by network policy, never routed through the public gateway.
- They sit outside `/api/v1`, with no tenant context.
- GET and HEAD only, `no-store`, no info-level logging per request.

| Path | Q | Rule |
|---|---|---|
| `/health/live` | Q7.35 | Constant `200 ok`. No database or downstream calls. A heartbeat watchdog returns 503 if the event loop is wedged. Dependency outages never fail liveness |
| `/health/ready` | Q7.36 | `200 ok` / `503 not ready` + `Retry-After`. Checks config, database pool, schema compatibility and draining. Per-check detail only on an authenticated internal endpoint |
| `/health/startup` | A12 D-1 | `200` once initialization has completed; until then the orchestrator waits within a bounded startup period, then restarts |
| `/health/dependencies` | A12 D-1 | Per-dependency detail; authenticated, operators only, internal listener |
| `/metrics` | Q7.37 | Prometheus/OpenMetrics text, pull model. Reads in-memory state only; DB-derived gauges (outbox backlog, queue depth) are computed in the background. The scrape completes in under 1 s |

**Metric groups (Q7.37):**
- **RED:** request rate, errors and duration.
- **USE:** pools and queues.
- **Domain:** transitions, optimistic-lock conflicts, idempotent replays, approval outcomes, execution outcomes including unknown, verification verdicts.
- **Platform health:** outbox backlog and oldest age, consumer lag, budget reservations granted/denied, model latency, tokens and cost.

**Naming and label rules:**
- Prometheus naming conventions.
- Histograms over summaries.
- A `build_info` gauge.
- **Never** use as labels: incident_id, user, request or trace IDs, hashes or error text. Bounded enums only, with exemplars for drill-down.

### Errors (Q7.38)

**Format:** RFC 9457 `application/problem+json` on every endpoint, with a stable `code` and no information beyond what the caller is entitled to.

**Status rules:**
- **401** + `WWW-Authenticate` when not authenticated.
- **403** when authenticated but not entitled to something the caller may know exists.
- **404** (concealed) when existence itself would leak.
- Clients do not auto-retry 401/403 without re-authenticating.

| Status | Code | Situation |
|---|---|---|
| 400 | INVALID_REQUEST | Malformed request, missing Idempotency-Key |
| 401 | AUTHENTICATION_REQUIRED / TOKEN_EXPIRED | Missing, invalid or expired credential |
| 401/403 | STEP_UP_REQUIRED | Assurance too low (approval) |
| 403 | AUTHORIZATION_DENIED / SCOPE_MISSING | Not entitled / token lacks scope |
| 403 | SEPARATION_OF_DUTIES | Proposer or author cannot approve |
| 403 | AGENT_IDENTITY_NOT_PERMITTED | Human-only operation |
| 403/423 | POLICY_BLOCKED | Change freeze, maintenance window |
| 404 | RESOURCE_NOT_FOUND | Absent or hidden (incl. cross-scope) |
| 409 | IDEMPOTENCY_IN_PROGRESS | Same key, first request still running (+ `Retry-After`) |
| 409 | STATE_VERSION_CONFLICT | Stale `expected_version` in the body |
| 409 | INVALID_STATE_TRANSITION | Not allowed in the current state |
| 409 | ACTION_DIGEST_MISMATCH | Reviewed or approved content changed |
| 412 | PRECONDITION_FAILED | `If-Match` failed |
| 413 | PAYLOAD_TOO_LARGE | Body over limit |
| 415 | UNSUPPORTED_MEDIA_TYPE | Wrong format |
| 422 | VALIDATION_FAILED | Contract validation failed; ambiguous target |
| 422 | IDEMPOTENCY_KEY_PAYLOAD_MISMATCH | Same key, different request or route (D-7) |
| 429 | RATE_LIMIT_EXCEEDED | Over rate |
| 503 | DEPENDENCY_UNAVAILABLE | Required capability unavailable (fail closed) |
| 500 | INTERNAL_ERROR | Unexpected failure |

### Authentication and authorization (Q7.39)

Builds on A5 SC-1 to SC-4 and A6 §6.7. Authentication answers "who is calling"; authorization answers "may they do this"; resource scope covers which services, environments and incidents; contextual policy covers current conditions; and every decision is audited.

| Principal | Authentication |
|---|---|
| Dashboard user | OIDC through the identity provider (an ID token is not an API access token) |
| CLI engineer | OAuth 2.0 flow for CLI clients |
| Monitoring integration | Signed webhook, mTLS or workload token |
| Internal services, worker, approval service, dispatcher | Separate workload identities, short-lived credentials |
| Prometheus scraper | Restricted network identity or authenticated scrape |

- **Token validation:** signature, `iss`, `aud`, `sub`, `exp`, `nbf`, scopes, organization context, allowed algorithms. Opaque tokens are introspected.
- **Authorization layers:** RBAC + resource-based + attribute/context policy, which guards against broken object-level authorization.
- **Human permission matrix (Q7.39):** Viewer, SRE Engineer, Approver, Security Auditor, as listed in the answer; "directly execute a production action through AI SRE" is No for every role. It is proposed and must be validated with the organization (A5-1). **Superseded (D-23):** the role set is A11 D-10 (A5 roles + read-only Auditor).
- **Separation of duties:** holding several roles never satisfies an independent-approval requirement twice.
- **Workload matrix:** as in Q7.39; no internal service is trusted just because it is inside the network.

## 7.5 Event schemas

**Answers:** Q7.16, Q7.42–Q7.46, Q7.53

**Rules:**
- **What an event is:** a domain event is a past-tense fact. Commands (StartInvestigation, VerifyPatch) are separate, directed to one handler, and need authorization.
- **No authority from events:** `approval.granted` grants nothing. The dispatcher re-verifies the protected approval record (A5 SC-23).
- **Granularity:** one event per meaningful domain change, not per row write and not a generic "incident updated". Several changes in one transaction emit separate events with a shared cause.
- **Payload:** delta plus minimum identifying context, `from`/`to` values, and the **basis** (verification_run_id, approval_id, diagnosis_id). Events carry references and hashes, **never** logs, prompts, diffs, raw responses, secrets or signed URLs.
- **Event ownership:** only the owning module publishes its events. The model may propose event-like output, but cannot publish authoritative approval, execution or recovery events. Producers are authenticated and authorized per event type; the sandbox can never publish `approval.granted` (Q7.45).

### Envelope: CloudEvents 1.0 (Q7.44, Q7.45)

```json
{
  "specversion": "1.0",
  "id": "0193a5e2-7c41-7b0e-9f1a-2d5c8e4b6a10",
  "source": "/ai-sre/diagnosis-evaluation",
  "type": "com.aisre.diagnosis.completed",
  "subject": "incidents/INC-001",
  "time": "2026-12-01T10:04:12Z",
  "datacontenttype": "application/json",
  "dataschema": "https://schemas.aisre.internal/diagnosis.completed/1",
  "incidentid": "…",
  "sequence": 14,
  "organizationid": "…",
  "correlationid": "…",
  "causationid": "…",
  "actortype": "agentrun",
  "actorid": "…",
  "aggregatetype": "diagnosis",
  "aggregateid": "…",
  "aggregateversion": 2,
  "recordedat": "2026-12-01T10:04:12.481Z",
  "traceparent": "00-…-…-01",
  "dataclassification": "internal",
  "data": { "diagnosis_id": "…", "revision": 2, "conclusion_state": "CONCLUSIVE", "basis_refs": { "evidence_snapshot_id": "…" } }
}
```

| Group | Fields | Rule |
|---|---|---|
| CloudEvents required | `id`, `source`, `specversion`, `type` | `id` minted once in the recording transaction (§7.6) |
| CloudEvents optional, required by the platform | `subject`, `time` (occurred_at), `datacontenttype`, `dataschema` (carries the schema version) | — |
| Platform extensions | `incidentid`, `sequence` (= incident_sequence), `organizationid`, `correlationid`, `causationid`, `actortype`/`actorid`, `aggregatetype`/`aggregateid`/`aggregateversion`, `recordedat`, `dataclassification` | `source` and `actorid` are claims, not proof |
| Tracing | `traceparent`, `tracestate` (Distributed Tracing extension) | — |
| Workflow-originated events | `workflowid`, `workflowrunid`, `workflowversion`, `stepid`, `stepattempt` | — |

- **Destination:** there is no "destination" field on events. The producer states what happened; the infrastructure routes it. Commands do name a handler.
- **Naming (D-4):** CloudEvents `type` = `com.aisre.<aggregate>.<event>`. The timeline and SSE show the dotted short name (`diagnosis.completed`). The version lives in `dataschema`.

### Event catalogue

| Aggregate | Events | Authoritative producer |
|---|---|---|
| incident | `incident.accepted`, `incident.classified`, `incident.reclassified`, `incident.severity_changed`, `incident.assigned`, `incident.status_changed`, `incident.merged`, `incident.split`, `incident.resolved`, `incident.reopened`, `incident.closed` | Incident Management |
| investigation | `investigation.started`, `investigation.cancelled` | Workflow |
| evidence | `evidence.collected`, `evidence.attached`, `evidence.detached` | Evidence Management |
| hypothesis | `hypothesis.proposed`, `hypothesis.revised`, `hypothesis.evaluated`, `hypothesis.status_changed` | Diagnosis Evaluation |
| diagnosis | `diagnosis.completed`, `diagnosis.superseded`, `diagnosis.marked_stale`, `diagnosis.confirmed` | Diagnosis Evaluation |
| action | `action.proposed`, `action.blocked`, `action.not_selected` | Repair Planning |
| patch | `patch.generated`, `patch.reviewed` | Repair Planning / review |
| repair | `repair.verification.completed` | Trusted Repair Verifier |
| approval | `approval.requested`, `approval.granted`, `approval.rejected`, `approval.revoked`, `approval.expired` | Approval Service |
| execution (v1, D-19) | `execution.started`, `execution.attempt_finished`, `execution.outcome_unknown`, `execution.succeeded` | Trusted Dispatcher |
| verification | `recovery.verified`, `verification.regressed` (a regression is reported with verdict FAILED, D-20) | Recovery Verifier |
| model / budget | `model.attempt.completed`, `budget.reservation.granted`, `budget.reservation.settled`, `budget.exhausted` | Model Gateway / Budget |
| artifact | `artifact.reserved`, `artifact.sealed`, `artifact.version_created`, `artifact.attached`, `artifact.derived`, `artifact.quarantined`, `artifact.integrity_failed`, `artifact.hold_placed`, `artifact.expired`, `artifact.deleted` | Artifact Management (access events go to the protected audit stream) |

### Storage

```sql
CREATE TABLE domain_events (
  event_id           UUID PRIMARY KEY,                     -- CloudEvents id
  organization_id    UUID NOT NULL,
  incident_id        UUID NOT NULL REFERENCES incidents(incident_id),
  incident_sequence  BIGINT NOT NULL,
  event_type         TEXT NOT NULL,                        -- com.aisre.<aggregate>.<event>
  schema_version     INTEGER NOT NULL,
  source_module      TEXT NOT NULL,
  aggregate_type     TEXT NOT NULL,
  aggregate_id       UUID NOT NULL,
  aggregate_version  BIGINT,
  actor_type         TEXT NOT NULL,
  actor_id           TEXT NOT NULL,
  correlation_id     UUID,
  causation_id       UUID,
  occurred_at        TIMESTAMPTZ NOT NULL,
  recorded_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  data_classification TEXT NOT NULL,
  payload            JSONB NOT NULL,
  payload_digest     BYTEA,
  UNIQUE (incident_id, incident_sequence)
);
```

### History and Temporal (Q7.42, Q7.53)

**Rebuilding history (Q7.42):**
- the `/events` timeline;
- point-in-time state (`as_of_version`, `as_of`);
- cause/correlation chains;
- filtered views (reasoning, change record, agent activity);
- an NDJSON export with a manifest up to a fixed sequence;
- `timeline/verify` against the audit hash chain (A5 SC-31).

Replaying events rebuilds any read model.

**Temporal history is never the public timeline (Q7.53).** Exposing it would cause seven kinds of coupling:
1. **Semantic:** `ActivityTaskCompleted` has no business meaning.
2. **Technology:** an engine swap would break public contracts.
3. **Refactoring:** splitting `CollectEvidence` into three activities would change the timeline.
4. **Identity and lifecycle:** run IDs and Continue-As-New fragment the history.
5. **Retention:** audit retention outlives engine retention.
6. **Security:** serialized arguments and failures would leak.
7. **Availability:** an engine outage would block reading history.

The PostgreSQL event store stays readable when Temporal is down. The group's concern, that Temporal history "can be wrongly used for evidence", is covered by the security and semantic points.

## 7.6 Event sequencing rules

**Answers:** Q7.47–Q7.50

1. **Two counters (D-2).**
   - `incident_sequence` orders **every** event of an incident: timeline, SSE `id`, and consumer gap detection.
   - `state_version` orders incident state changes only (optimistic locking, history).
   - `aggregate_version` on an event is the version of the aggregate it changed.
   - None of these is interchangeable with the others.
2. **Assigned centrally, in the committing transaction (Q7.47).**
   - The writer runs `UPDATE incidents SET last_event_sequence = last_event_sequence + 1 … RETURNING last_event_sequence`. This row lock serializes appends per incident.
   - A rollback also rolls back the increment.
   - `UNIQUE (incident_id, incident_sequence)` backs this up.
   - Result: committed sequences are contiguous.
3. **Not timestamps, UUIDv7 or broker offsets.** `occurred_at` and `recorded_at` are both stored. The sequence is the **committed** order, not necessarily physical order; causal order uses `causationid`, workflow dependencies and transition validation.
4. **Order does not equal validity.** The domain state machine rejects invalid transitions before their events commit. Example: patch → execution → approval, perfectly ordered, is still rejected.
5. **Per incident, not global (Q7.48).** Nothing needs a global order, and requiring one costs throughput and availability.
6. **Event ID ≠ content (Q7.46).** `event_id` (UUIDv7) is minted once in the recording transaction and stored on the outbox row. It is never minted in the relay or broker client, and never derived from payload, timestamp or hash. Identical payloads are different events. Content hashes are for integrity only.
7. **Duplicates (Q7.49).**
   - Consumers keep `processed_events (consumer_name, event_id)`, written in the **same transaction** as the handler's effects.
   - The key is per consumer, so one consumer's processing never blocks another's.
   - Consumers skip anything already recorded, keyed on identity, never on payload equality.
   - Second guard: a per-incident `last_applied_sequence`.
8. **Out of order (Q7.50).** Each consumer keeps `last_applied_sequence N` per incident:

| Incoming sequence | Meaning | Action |
|---|---|---|
| ≤ N | Duplicate or stale | Ack and skip |
| = N + 1 | Next | Apply, advance N, drain the buffer |
| > N + 1 | Gap | Hold in a bounded per-incident buffer (count, bytes, a few seconds) and repair: wait briefly → fetch missing sequences from `/events?after_sequence=N` or the event store → if unavailable, resync from a snapshot at the current sequence → if repair fails, dead-letter and alert. Never skip the gap or apply early |

Extra signals of a missed event: a `from_status` that doesn't match the consumer's view; a referenced version the consumer hasn't seen. `occurred_at` is never used to judge "early".

## 7.7 Outbox design

**Answers:** Q7.43, Q7.54–Q7.59, Q7.63, Q7.64

### Why an outbox (Q7.54–Q7.56)

PostgreSQL and Temporal have two commit points, and there is no coordinator between them.

| Failure | Result |
|---|---|
| PostgreSQL commits, Temporal call fails or the process crashes | **Stranded incident**: nothing durable says "start it" |
| Temporal starts, PostgreSQL commit fails | **Orphan workflow** (Q7.55) |

- **Reordering doesn't help:** it only changes which inconsistency you get.
- **Calling Temporal inside the DB transaction doesn't help:** it still fails if the commit fails afterwards, and it holds locks across a network call.
- **2PC isn't available:** Temporal, object storage and model providers have no prepare phase, and 2PC couples availability.

**What replaces atomicity:** the transactional outbox, idempotent operations, inbox deduplication, sagas with compensation for multi-step remediation, two-way reconciliation, and the system of record committed first. The result is eventual consistency with a bounded, observable inconsistency window.

**Foundations:**
- **Authority:** PostgreSQL holds business state; Temporal holds workflow progress.
- **Delivery:** at least once.
- **Deduplication:** idempotency keys for the API, stable workflow IDs for workflows.
- **Dispatcher coordination:** row locks plus leases.
- **Unknown outcomes:** reconciliation comes before any unsafe retry.

### Diagram C — Intake, outbox and dispatcher (Q7.54, Q7.57–Q7.59)

```mermaid
sequenceDiagram
    participant M as Monitoring / client
    participant API as Intake API
    participant PG as PostgreSQL
    participant D as Outbox dispatcher
    participant T as Temporal
    M->>API: POST /api/v1/incidents + Idempotency-Key
    API->>PG: BEGIN
    API->>PG: claim idempotency_record (ON CONFLICT DO NOTHING)
    API->>PG: insert incident (state_version 1), external_alert, investigation
    API->>PG: insert domain_event (incident_sequence 1) + outbox_event + outbox_delivery(temporal-start)
    API->>PG: store response on idempotency_record
    API->>PG: COMMIT
    API-->>M: 202 Accepted (incident_id, investigation_id, workflow_start_status PENDING)
    loop poll + LISTEN/NOTIFY wake-up
        D->>PG: claim due rows FOR UPDATE SKIP LOCKED, set in_flight + lease, COMMIT
        D->>T: StartWorkflow(id = investigation-{investigation_id}, request_id = event_id, REJECT_DUPLICATE)
        alt started or already started
            D->>PG: mark delivered
        else transient error
            D->>PG: pending, next_attempt_at = backoff + jitter
        else permanent error
            D->>PG: failed_permanent + alert operator
        end
    end
    Note over D,T: Crash after start, before mark: lease expires, retry, same workflow ID = no-op, then delivered
```

### Tables (D-3, Q7.58)

```sql
CREATE TABLE outbox_event (                                -- insert-only
  event_id           UUID PRIMARY KEY REFERENCES domain_events(event_id),
  message_kind       TEXT NOT NULL CHECK (message_kind IN ('EVENT','COMMAND')),
  message_type       TEXT NOT NULL,                        -- e.g. StartInvestigation, incident.accepted
  incident_id        UUID NOT NULL,
  investigation_id   UUID,
  incident_sequence  BIGINT NOT NULL,
  payload            JSONB NOT NULL,                       -- references only
  created_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (incident_id, incident_sequence)
);

CREATE TABLE outbox_delivery (                             -- mutable, one row per event and target
  event_id           UUID NOT NULL REFERENCES outbox_event(event_id),
  target             TEXT NOT NULL,                        -- 'temporal-start', 'notification', ...
  state              TEXT NOT NULL DEFAULT 'pending'
                     CHECK (state IN ('pending','in_flight','delivered','skipped','failed_permanent')),
  attempts           INTEGER NOT NULL DEFAULT 0,
  next_attempt_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  lease_until        TIMESTAMPTZ,
  locked_by          TEXT,
  claim_version      BIGINT NOT NULL DEFAULT 0,            -- fencing token
  last_error         TEXT,                                 -- redacted
  delivered_at       TIMESTAMPTZ,
  PRIMARY KEY (event_id, target)
);
CREATE INDEX outbox_delivery_due ON outbox_delivery (next_attempt_at)
  WHERE state IN ('pending','in_flight');
```

- **Shared transaction:** the incident, investigation, domain event, outbox event, delivery rows and idempotency result all commit in **one transaction**. Repository calls must not commit on their own.
- **Workflow-start status:** the `temporal-start` delivery row is the single tracker; there is no separate workflow_start table. The API's `workflow_start_status` is derived from it.
- **One start per investigation:** enforced by `investigations.workflow_id UNIQUE`, plus one `StartInvestigation` delivery per investigation.

### Dispatcher (Q7.58)

- **Discovery:**
  - Database polling is the v1 mechanism.
  - LISTEN/NOTIFY is an optional wake-up only, never the sole mechanism, since it is not durable.
  - Change data capture (e.g. Debezium) is evaluated at larger scale.
- **Claim:**
  - Short transaction, small batches.
  - `FOR UPDATE OF d SKIP LOCKED` over rows that are due (`pending` and due, or `in_flight` with an expired lease).
  - Set `in_flight`, lease (e.g. 60 s), `locked_by`, `attempts + 1`, then **commit before calling Temporal**. Locks are never held across the network call.
  - Leases are renewed for long calls.
- **Call:** `StartWorkflow(id = "investigation-{investigation_id}", request_id = event_id)`.
  - Conflict policy FAIL while the workflow is running, then reconcile.
  - Reuse policy REJECT_DUPLICATE after it closes, including after failure.
  - The namespace is persisted, so retries cannot route to a different namespace.
- **Outcomes:**

| Outcome | Action |
|---|---|
| Started, or already started (identity confirmed) | `delivered`, optionally record the run ID |
| Transient (unavailable, timeout, rate limit, resource exhausted) | `pending`, `next_attempt_at` = exponential backoff + jitter (e.g. 1 s doubling to a 5-min ceiling); no cap on attempts for this target |
| Permanent (invalid workflow type or config, unauthorized destination) | `failed_permanent` → blocked, visible, pages an operator |
| Investigation cancelled or incident closed | `skipped` with reason (or the first activity exits cleanly) |

- **Retry budget:** reclaim-only attempts (after a crash) do not count toward a permanent-failure threshold.
- **Metrics:**
  - `outbox_pending_total`;
  - **`outbox_oldest_pending_age_seconds`**;
  - dispatch attempts and failures;
  - delivery latency;
  - expired leases;
  - blocked count;
  - `dispatcher_last_success_timestamp`.

### Crash after start, before marking (Q7.59)

The record under-reports progress, which is the safe direction. Recovery works like this:
1. The lease expires.
2. Another instance (or the restarted one) reclaims the row.
3. It sends the same workflow ID and request ID.
4. Temporal answers "already started", or the same run.
5. The row is marked delivered.

No manual repair is needed. Edge cases from Q7.59:
- A workflow that already completed is still success.
- A workflow an operator terminated counts as "exists", and the restart decision belongs to a human.
- A closed or merged incident is skipped.
- Two dispatchers racing end in the same state.
- A slow dispatcher with an expired lease: the final update is guarded by `locked_by` / `claim_version`.

### Orphan workflows and reconciliation (Q7.55, Q7.57)

- **Workflow input:** a reference (`incident_id`, `investigation_id`, expected version), never the truth itself.
- **First activity checks:** it validates that:
  - the incident and investigation exist;
  - service and environment match;
  - the investigation is eligible and not cancelled;
  - the workflow ID matches;
  - the authorization context is still valid.
- **DB unreachable vs record missing:** unreachable → bounded retry. Reachable but missing → terminal, non-retryable failure, integrity alert.
- **Side-effect gate:** every side effect is gated behind the budget reservation and cancel-marker checks, both keyed to a real investigation record. An orphan cannot spend money or contact anyone.
- **Two-way sweeper:**
  - Open incidents with no confirmed workflow get the same idempotent start.
  - Running workflows whose incident is missing or closed are terminated as an audited action, after a short grace period and a primary read.
- **Never back-filled:** an incident record is never created from a workflow.

### Event-driven consumers (Q7.43)

- **Pub/sub:** producers don't know their subscribers. Consumers tolerate duplicates (§7.6) and dead-letter permanent failures with an alert.
- **Not a second orchestrator:** event consumers never compete with Temporal's role as the workflow orchestrator.
- **v1 delivery:** PostgreSQL outbox + polling dispatcher with per-target delivery tracking.

### Kafka (Q7.64)

**Deferred (A6 Q6.33).** PostgreSQL plus the outbox is enough for v1, and the outbox stays even if Kafka is added later. Any one of these conditions, sustained and measured, would justify Kafka:
- event rate around 2,000–5,000/s, or outbox writes becoming a noticeable share of primary write load;
- more than about 8–10 independent consumers owned by different teams;
- frequent replay or backfill over months of history;
- stream processing (joins, windows);
- fan-out to analytics or ML pipelines;
- multi-region distribution;
- consistent sub-100 ms delivery under load;
- consumer isolation from the primary database;
- the Kafka Connect ecosystem;
- absorbing alert-storm bursts.

The group's "a few thousand" figure falls in the same range.

## 7.8 Idempotency rules

**Answers:** Q7.20, Q7.49, Q7.60–Q7.63

```sql
CREATE TABLE idempotency_records (
  organization_id  UUID NOT NULL,
  principal_id     TEXT NOT NULL,                         -- from the credential, never the body
  idempotency_key  TEXT NOT NULL CHECK (length(idempotency_key) BETWEEN 8 AND 200),
  operation        TEXT NOT NULL,                         -- canonical: incident.create, approval.submit, ...
  request_hash     BYTEA NOT NULL CHECK (octet_length(request_hash) = 32),
  state            TEXT NOT NULL CHECK (state IN ('in_progress','completed','failed_final')),
  response_status  INTEGER,
  response_body    JSONB,
  response_headers JSONB,
  resource_type    TEXT,
  resource_id      UUID,
  attempts         INTEGER NOT NULL DEFAULT 1,
  created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
  completed_at     TIMESTAMPTZ,
  locked_until     TIMESTAMPTZ,
  expires_at       TIMESTAMPTZ NOT NULL,
  PRIMARY KEY (organization_id, principal_id, idempotency_key)
);
CREATE INDEX idx_idempotency_expiry ON idempotency_records (expires_at);
```

Q7.61 also partitions this table by `created_at`. PostgreSQL requires the partition key in every unique constraint, and adding `created_at` to the key would let the same key repeat. So v1 keeps the table unpartitioned, and a scheduled job deletes rows past `expires_at` (D-17).

### Rules

1. **Required** on every mutating request (POST, non-idempotent PATCH; also used on PUT/DELETE). Missing → 400.
2. **Generation (Q7.61):**
   - **Clients:** the key is client-generated, once per **logical operation**, before the first attempt, and persisted by the client. It is reused verbatim on every retry; a new key means a new operation. It is random (UUIDv4/UUIDv7/ULID, ≥ 122 bits), never derived from payload, timestamp or hash.
   - **Machine senders with an occurrence ID:** the key is derived from it (`source.system + ":" + source_event_id`), so a redelivered webhook carries the same key.
   - **Internal callers:** keys come from stable identifiers: `event_id` for event consumers, `workflow_id + activity_id` for Temporal activities, `command_id` for commands. Never a fresh random value inside a retried activity.
3. **Scope (D-8, Q7.61):**
   - Uniqueness is `(organization_id, principal_id, idempotency_key)`, taken from the credential, so callers can't collide with or probe each other.
   - `operation` is bound at first use; the same key on a different route is a conflict.
   - The caller is authenticated and authorized **before** any lookup or replay. A key is not a credential.
4. **Fingerprint:**
   - `request_hash = SHA-256` over a structured canonical envelope: operation + resource identity + canonical validated payload (sorted keys, normalized numbers, UTF-8), plus relevant headers and path parameters.
   - Volatile transport fields are excluded.
   - The fingerprint is a consistency check, never the identity.
5. **Claim atomically with the effect:** `INSERT … ON CONFLICT DO NOTHING RETURNING 1` inside the same transaction as the effect, the outbox rows and the stored response.
   - If a row is inserted, this request is the first attempt.
   - If no row is inserted, `SELECT` the existing record. Under READ COMMITTED a concurrent winner's row is read with a new statement.
   - A crash before COMMIT leaves no record, so a retry runs fresh.
6. **Responses:**

| Existing record | Response |
|---|---|
| completed, same operation + hash | Replay stored status and body, `Idempotent-Replay: true`. No new effect, no new events |
| in_progress, lease valid | **409** `IDEMPOTENCY_IN_PROGRESS` + `Retry-After` |
| in_progress, lease expired | Take over only through a guarded update on `locked_until`, and only if the effect is idempotent or recorded |
| same key, **different hash or operation** | **422** `IDEMPOTENCY_KEY_PAYLOAD_MISMATCH`; no effect; never return the earlier result (D-7) |
| failed_final | Replay the stored deterministic error |
| expired and purged | Treated as new; retention must outlast the sender's longest retry horizon (e.g. 7 days) |

7. **What gets stored:**
   - **Stored:** deterministic outcomes, including 422 and state-conflict 409s.
   - **Not stored:** transient failures (500, 503, timeouts, deadlocks, serialization failures). The claim rolls back so the retry can run.
8. **Long operations:**
   - Commit an `in_progress` claim with a lease.
   - Proceed through individually idempotent steps.
   - Complete the record at the end.
9. **Beyond the database:**
   - events go through the outbox, so a replay writes no second row;
   - workflow starts use the deterministic workflow ID + request ID (Q7.63);
   - downstream services get a derived key (`key + ":" + step`);
   - notifications and providers get the provider's idempotency header or a unique `(event_id, channel)` claim row;
   - executions (v1, D-19) get one key per execution, shared by its attempts.
10. **Workflow identity (Q7.63, D-1):** `workflow_id = "investigation-{investigation_id}"`, persisted before the first dispatch, plus `request_id = event_id`.

| Situation | Policy |
|---|---|
| Same ID running | Conflict policy FAIL, then reconcile the existing execution |
| Same ID completed or failed | Reuse policy REJECT_DUPLICATE |
| Engineer authorizes a new investigation | New investigation, new workflow ID |

Never terminate an existing workflow just because a start is being retried.

11. **Alert dedup is separate (Q7.20):** `external_alerts` uniqueness on the occurrence. Same occurrence → deduplicate; a new firing after recovery → a new occurrence.
12. **Consumers (Q7.49):** `processed_events (consumer_name, event_id)` in the handler's transaction (§7.6).

## 7.9 SSE timeline design

**Answers:** Q7.51, Q7.52

**Mechanism (Q7.52).** Server-Sent Events: server-to-client push over HTTP (`text/event-stream`) with native `EventSource` reconnect and `Last-Event-ID`. Why not the alternatives:
- **WebSockets / gRPC streaming:** bidirectional, which the dashboard doesn't need.
- **Polling:** remains the fallback.
- **Webhooks:** for external servers.
- **Kafka:** the group's suggestion; it is an internal transport, not a browser stream (D-12).

### Diagram D — Resume without loss

```mermaid
sequenceDiagram
    participant C as Dashboard (EventSource)
    participant S as API (SSE)
    participant PG as domain_events
    C->>S: GET /api/v1/incidents/{id}/events/stream  Last-Event-ID: 212
    S->>S: re-authenticate + re-authorize
    S->>PG: SELECT incident_sequence > 212 ORDER BY incident_sequence
    S-->>C: id: 213 ... id: 230 (backlog)
    loop until disconnect
        S->>S: wait for NOTIFY or periodic recheck
        S->>PG: SELECT incident_sequence > last_sent
        S-->>C: new events (id = incident_sequence)
        S-->>C: heartbeat comment every 15-30 s
    end
    alt cursor older than retention
        S-->>C: event resync_required (use paginated /events or snapshot)
    end
    Note over C,S: Client applies N+1 only, ignores <= N, on a gap fetches /events?after_sequence=N
```

**Stream contract:**

```
id: 213
event: diagnosis.completed
data: { …CloudEvents envelope, sanitized timeline projection… }
```

- **`id`:** the **`incident_sequence`** resume cursor, not the CloudEvents `id`.
- **Endpoint:** `GET /api/v1/incidents/{incident_id}/events/stream`. Resume uses `Last-Event-ID`, or `?after_sequence=` for fetch-based clients.

**Server rules:**
1. Re-authorize on every connect, since entitlements may have changed.
2. Use **durable cursor-driven streaming**: query the event store for `incident_sequence > cursor`, stream in order, advance the cursor, wait for LISTEN/NOTIFY or a periodic recheck, and query again. This avoids the replay-to-live race; a lost notification only adds latency, never loss.
3. Send heartbeat comments every 15–30 s, and a `retry:` hint.
4. If the cursor is older than retention, send a terminal `resync_required` event pointing to the paginated `/events` or a snapshot. Never skip ahead.
5. Revoked permission ends the stream with a terminal `permission_revoked` event.

**Client rules:**
1. Persist the last applied `incident_sequence` per incident.
2. Apply N+1 only; ignore ≤ N (also dedupe on event ID); on a gap, stop and fetch `/events?after_sequence=N`.
3. After catch-up, compare with the server's head sequence.
4. Reconnect with backoff + jitter (1 s → 30 s).
5. Treat 401/403 as non-retryable until re-auth, and 404 as lost.
6. On repeated failure, degrade to polling `/events` with ETag.
7. Show a "reconnecting / last updated" indicator.

---

## Decisions recorded while building this artifact

| ID | Conflict / question | Decision |
|---|---|---|
| D-1 | Workflow ID differs: `incident/<id>` (Q7.1), `incident-{incident_id}` (Q7.54/58/59), `investigation/{investigation_id}` (Q7.57, Q7.63). | **`investigation-{investigation_id}`**: one workflow per investigation; a new investigation gets a new ID. `request_id = event_id`. |
| D-2 | Ordering: Q7.16/Q7.47 keep incident_sequence separate from the state version; Q7.25/Q7.50/Q7.51 order by aggregate_version. | **Separate counters.** `incident_sequence` orders every event (timeline, SSE, consumers); `state_version` only for state changes and locking. |
| D-3 | Outbox shape: Q7.57 single table + workflow_start table; Q7.58 split. | **Q7.58 split**: `outbox_event` (insert-only) + `outbox_delivery` (per target). The `temporal-start` delivery row replaces the workflow_start table. |
| D-4 | Event type naming: dotted, PascalCase, reverse-DNS. | **CloudEvents `type` = `com.aisre.<aggregate>.<event>`**; dotted short name in the timeline and SSE; version in `dataschema`. |
| D-5 | API prefix `/v1/` vs `/api/v1/`. | **`/api/v1/`**. |
| D-6 | Health paths `/live`, `/livez`, `/readyz`, `/health/*`. | **`/health/live`, `/health/ready`**, plus `/metrics`, on the internal listener. **Amended by D-21.** |
| D-7 | Same key, different payload: 422 (Q7.28, Q7.60–Q7.62) vs 409 (Q7.38 catalog) vs 403 (group). | **422 `IDEMPOTENCY_KEY_PAYLOAD_MISMATCH`**; 409 kept for "same key still in progress". |
| D-8 | Idempotency key scope differs (Q7.20, Q7.28, Q7.60, Q7.61). | **Q7.61**: unique on (organization_id, principal_id, key); operation bound at first use. |
| D-9 | Answers carry tenant/organization IDs; A2-1 is single-organization. | `organization_id` on scoped tables, **one fixed value in v1**. |
| D-10 | Execution records belong to the later-phase dispatcher. | **Both modeled**: v1 `release_records` (A5 D-6 fields); execution/attempt/response tables specified and marked **[later phase]**. **Amended by D-19.** |
| D-11 | Q7.28 has a main and an "alternative" submission contract. | **Merged**: main contract, plus the alternative's rule that an ambiguous or unresolvable target is rejected (422), never guessed. |
| D-12 | Group discussion differs from final answers: Kafka for streaming (Q7.52), event timestamp for ordering (Q7.47), 403 for key conflict (Q7.62), table list without patches/executions (Q7.18). | **Final answers used** (conversation log is the primary source). |
| D-13 | Q7.6 names `conclusion_state` without listing values. | Uses the A4 FR-012 / A6 outcomes: CONCLUSIVE, LEADING_BUT_UNCERTAIN, INCONCLUSIVE, INSUFFICIENT_EVIDENCE. |
| D-14 | ID format: UUIDv7 preferred, UUIDv4 fallback (Q7.1); examples show prefixed IDs (`inc_01J…`). | UUIDv7 in storage; prefixes in examples are display only. Human reference = `incident_reference`. |
| D-15 | Verification outcome names: A6 Q6.20 vs Q7.13. | **Q7.13 names**: RECOVERED, PARTIALLY_RECOVERED, NOT_RECOVERED, REGRESSION_DETECTED, INCONCLUSIVE. A6 updated (A6 D-12). **Amended by D-20.** |
| D-16 | A6 Q6.21: bytes never in relational rows; Q7.17: small artifacts in PostgreSQL BYTEA. | **Q7.17**: small immutable artifacts in BYTEA, large in object storage, behind one adapter; threshold set at build time. |
| D-17 | Q7.61 partitions `idempotency_record` by `created_at` with a primary key that excludes `created_at`. PostgreSQL rejects that, and adding `created_at` to the key would break uniqueness. | Table **unpartitioned** in v1; expiry by a scheduled delete on `expires_at`. Revisit partitioning if volume requires it. |
| D-18 | Layer 10 adds a truncated-output outcome (Q10.20) and per-attempt usage status for uncertain spend (Q10.35). | **Amended after L10 (A10 D-3, D-9):** `ModelAttempt.validation_outcome` gains `truncated`; new `usage_status` field. BudgetReservation status unchanged. |
| D-19 | Layer 11 (A11 D-1, D-2, D-16) brings the Trusted Dispatcher into v1 and removes the human release path. | **Amended after L11:** execution tables (Q7.11, Q7.12) are **v1** for `deploy_artifact`. `ReleaseRecord` / `release_records` and the `release.recorded` event are removed. `VerificationRun.release_record_id` removed; `execution_id` links the run. Amends D-10. (Deepika, 2026-12-18) |
| D-20 | Layer 11 (A11 D-6) uses the Q11.88 verdict names. | **Amended after L11:** `VerificationRun.outcome` = **VERIFIED, FAILED, INCONCLUSIVE**. Partial recovery and regression = FAILED. Event names unchanged. Amends D-15. (Deepika, 2026-12-18) |
| D-21 | Layer 12 (A12 D-1, Q12.21) adds startup and dependency health checks. | **Amended after L12:** `/health/startup` and `/health/dependencies` (operators only) added to `/health/live`, `/health/ready`, `/metrics`. Amends D-6. (Deepika, 2026-12-18) |
| D-22 | Layer 12 (A12 D-13, Q12.48) pins referenced artifacts with a generic `artifact_references` table. | **Amended after L12:** allowed as an exception to the typed-reference rule; an artifact is protected while it has an unreleased reference; reference creation and deletion checks use transactional locking. (Deepika, 2026-12-18) |
| D-23 | Q7.39 role list (Viewer, SRE Engineer, Approver, Security Auditor) differs from A5 and A11. | **A11 D-10 applies:** A5 roles + read-only Auditor. No new decision. (Deepika, 2026-12-18) |

## Assumptions (provisional)

None added in this layer. A5-1 (the permission matrix needs validating) also covers the Q7.39 matrices.

## Unknowns (open)

None added in this layer. Exact lifecycle state sets (investigation active states, action lifecycle transitions) are Layer 8's work, as the answers themselves say.

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| Dispatcher execution records | A4 D-1, A5 D-1/D-6, A6 D-2 | D-10: release_record in v1; execution tables later phase. **Amended by D-19:** execution tables v1, release_record removed |
| Verification outcome names | A6 §6.3 (Q6.20) | D-15: Q7.13 names; A6 updated. **Amended by D-20:** VERIFIED / FAILED / INCONCLUSIVE |
| Small artifacts in PostgreSQL | A6 §6.3 (Q6.21), ADR-022 | D-16: Q7.17 |
| Diagnosis outcomes | A4 FR-012, A6 Q6.15 | D-13: consistent |
| Single organization | A2-1 | D-9: fixed organization_id |
| API never calls Temporal; outbox relay starts workflows | A6 §6.2 (Q6.35) | Consistent |
| Intake acknowledges with 202 | A6 Q6.2, A4 NFR-P1 | Consistent |
| On-behalf-of credentials, untrusted evidence | A5 D-3, A5 §5.4 | Consistent (`trust_label: untrusted`, scoped retrieval) |
| Approval validity | A4 NFR-015 | Consistent (`valid_for` may shorten, never extend) |
| Kafka deferred | A6 Q6.33 | Consistent (Q7.64 triggers) |
| Alembic, PostgreSQL, Pydantic v2 | A6 ADR-009/010/012 | Consistent |
| Human confirms closure; workflow end ≠ resolution | A1 D-3, A6 Q6.10 | Consistent (cancelling an investigation does not close the incident) |

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (64) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition. *(none added)*
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(none recorded)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
