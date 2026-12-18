# Artifact 9 — Agent Design Specification

**Layer:** L09 · Agent Architecture and Engineering Reasoning
**Central question:** How does the system investigate like an engineer?
**Built from:** [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md), [A7](../L07-data-apis-events/artifact-07-data-interface-spec.md), [A8](../L08-workflows-state-machines/artifact-08-workflow-spec.md) (worksheet), plus [A1](../L01-problem-discovery/artifact-01-prd.md), [A2](../L02-scope-constraints/artifact-02-scope.md), [A4](../L04-requirements/artifact-04-requirements.md), [A5](../L05-threat-modeling/artifact-05-threat-model.md), [A6](../L06-system-architecture/artifact-06-architecture.md) and their decisions
**Sources:** `inputs/conversation_log_1.docx` (Q9.1–Q9.29), `inputs/conversation_log_2.docx` (Q9.30–Q9.53). The group discussion is used only for the conversation log.
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-18

> **Amended after L11 (2026-12-18, A11 D-1, D-2, D-16).** The Trusted Executor (= A11 Trusted Dispatcher) is v1 for `deploy_artifact` only, after human approval. Tool class T5 and credential tier C4 are therefore v1 for that operation. The human release path is removed. The agent still only proposes and never holds production credentials. See D-17.

> **Layer focus (worksheet):** move from single model calls to a structured agent. The agent reasons and proposes; the application enforces policy, authorization and every external write.

**Carried forward:**
- **Workflow:** `InvestigationWorkflow`, ID `investigation-{investigation_id}`, capability task queues (A8 D-7, D-8). Model calls, DB queries and tool calls run as activities, never in workflow code (A8 §8.8).
- **Data:** evidence, hypotheses, evaluations, evidence links, diagnoses and reviews as defined in A7 §7.2 / Q7.4–Q7.6. IDs are UUIDv7 (A7 D-14); `EVD-001`, `HYP-002` etc. below are illustrative only.
- **Diagnosis outcomes:** CONCLUSIVE, LEADING_BUT_UNCERTAIN, INCONCLUSIVE, INSUFFICIENT_EVIDENCE (A4 FR-012, A7 D-13).
- **Credentials:** requester's on-behalf-of, read-only, short-lived credentials, minted by the tool gateway (A2 D-10, A5 D-3, A4 FR-008).
- **Execution (D-17):** platform-executed production writes are v1 for `deploy_artifact` only, through the Trusted Dispatcher, after human approval (A11 D-1, D-2); A8's reconciler (`reconcile_execution`) reads unknown outcomes. **[later phase]:** other operations and automatic rollback.
- **Reference incident:** INC-001 on `payment-service`: deployment v2.41.0 cut the DB connection pool from 50 to 5 (A3 reference app family).

## Section tracker

| Required section | Questions this section answers | Done |
|---|---|---|
| 9.1 Coordinator | Q9.1–Q9.4, Q9.7–Q9.11, Q9.19, Q9.45 | ☑ |
| 9.2 Skill definitions | Q9.11–Q9.13, Q9.15–Q9.18 | ☑ |
| 9.3 Typed contracts | Q9.6, Q9.13, Q9.14, Q9.41 | ☑ |
| 9.4 Tool registry | Q9.5, Q9.39–Q9.47 | ☑ |
| 9.5 Evidence schema | Q9.20–Q9.22, Q9.27–Q9.29 | ☑ |
| 9.6 Hypothesis schema | Q9.16, Q9.23–Q9.26 | ☑ |
| 9.7 Diagnosis schema | Q9.17, Q9.25–Q9.29 | ☑ |
| 9.8 Critic schema | Q9.30–Q9.32, Q9.34, Q9.36, Q9.37 | ☑ |
| 9.9 Revision policy | Q9.33–Q9.35, Q9.37 | ☑ |
| 9.10 Loop termination policy | Q9.35, Q9.38, Q9.47 | ☑ |
| 9.11 Agent evaluation metrics | Q9.48–Q9.53 | ☑ |

All 53 questions are covered.

---

## 9.1 Coordinator

**Answers:** Q9.1–Q9.4, Q9.7–Q9.11, Q9.19, Q9.45

**From model to agent (Q9.1, Q9.2).**
- **The model:** an autoregressive, Transformer-based language model. It predicts the next token from a sequence, appends it, and repeats until a stop condition.
- **The agent adds four things the model lacks:**
  - a **goal**;
  - **tools** to observe the world;
  - **state** that persists across steps;
  - a **controller** that feeds tool results back until a stop condition holds.
- **Who does what:** the LLM decides what to do next. Deterministic code supplies the capabilities, boundaries and safety.

**Long process, not a chat (Q9.3):**
- **Overall shape:** a **durable workflow containing a bounded, stateful agent loop**.
- **Five parts:**
  - the A8 workflow as the spine;
  - an explicit investigation state, separate from any transcript;
  - an iterative agent loop inside it;
  - human checkpoints at the decisions that matter;
  - an asynchronous interaction model (202 + timeline, A7).

| Component | Owns |
|---|---|
| Temporal workflow (A8) | Start/resume, scheduling model and tool activities, failures, timeouts, retries, human waits, cancellation, lifecycle transitions |
| **Agent Coordinator** | Adaptive investigation decisions: what is missing, which permitted operation is next, tracking competing hypotheses, detecting stagnation, recommending termination |
| Model Gateway (A6) | Provider abstraction and inference |
| Policy Engine | Authorization rules |
| Diagnosis Evaluator (Critic) | Diagnosis quality and supporting evidence (§9.8) |

**Coordinator in v1 (Q9.7):** a logical component, not a separate service. Its deterministic logic lives in the workflow code. Model-based decision generation runs through activities.

### Diagram A — Agent architecture

```mermaid
flowchart TB
    subgraph WF["Temporal InvestigationWorkflow (A8) — durable lifecycle"]
        CTRL["Agent Coordinator (deterministic, in workflow code)<br/>state · budget · stop rules · accepts / rejects proposals"]
    end
    subgraph ACQ["2 · Information acquisition (deterministic, read-only)"]
        EC["Evidence Collector"]
        KR["Knowledge Retriever"]
        RI["Repository Inspector"]
        DI["Deployment Inspector"]
    end
    subgraph RSN["3 · Reasoning and generation (LLM-assisted, propose only)"]
        IP["Investigation Planner"]
        HG["Hypothesis Generator"]
        DG["Diagnoser"]
        PG["Patch Generator"]
    end
    subgraph EVL["4 · Independent evaluation"]
        CR["Diagnosis Evaluator = Critic<br/>rules + separate model"]
        PR["Patch Reviewer"]
        SV["Sandbox Verifier"]
        RV["Recovery Verifier"]
    end
    subgraph TRU["5 · Trusted control and execution (outside the agent)"]
        PE["Policy Engine"]
        AS["Approval Service + human"]
        EX["Trusted Executor = Trusted Dispatcher<br/>v1: deploy_artifact only, after approval (D-17)"]
        AU["Audit Service"]
    end
    MG["Model Gateway"]
    TG["Tool Gateway<br/>allowlist · schema · scope · OBO creds · limits · redaction"]
    CTRL -->|"activity"| IP & HG & DG & PG
    CTRL -->|"activity"| CR & PR & SV & RV
    IP & HG & DG & PG & CR --> MG
    CTRL -->|"validated tool request"| TG
    TG --> EC & KR & RI & DI
    PG -.->|"proposal only"| PE
    PE --> AS --> EX
    CTRL --> AU
```

### Control loop (Q9.4)

| Stage | Responsibility | Output |
|---|---|---|
| Observe | Collect and normalize operational observations | Evidence records |
| Analyze | Find patterns, evaluate possible explanations | Updated hypotheses |
| Decide | Pick the most valuable next action | Structured decision proposal |
| Act | Validate, authorize, execute the proposed operation | Tool execution result |
| Evaluate | Assess evidence quality, progress, termination criteria | Continue, finish or escalate |

### Diagram B — Control loop

```mermaid
flowchart TD
    S(["Investigation started<br/>scope + budget pinned"]) --> O["OBSERVE<br/>collect evidence via Tool Gateway"]
    O --> A["ANALYZE<br/>update hypotheses + evidence links"]
    A --> D["DECIDE<br/>model proposes one decision (closed enum)"]
    D --> V{"Coordinator checks<br/>enum · schema · scope · budget ·<br/>cancel marker · loop fingerprint · policy"}
    V -->|rejected| A
    V -->|"COLLECT_EVIDENCE /<br/>INVESTIGATE_HYPOTHESIS"| O
    V -->|PROPOSE_DIAGNOSIS| DX["Diagnoser → grounding validator"]
    DX --> RQ["REQUEST_REVIEW → Critic (diagram C)"]
    V -->|REQUEST_REVIEW| RQ
    V -->|"REQUEST_HUMAN_INPUT / ESCALATE"| H["Human hand-off<br/>(incident ESCALATED)"]
    V -->|STOP| T
    RQ --> E{"EVALUATE<br/>stop conditions (§9.10)"}
    E -->|continue| O
    E -->|"sufficient: valid ACCEPT + acceptance criteria"| T["Terminate with recorded outcome"]
    E -->|"budget / no progress / deadline /<br/>nothing left / safety signal"| T
    T --> OUT{"Outcome"}
    OUT --> O1["DIAGNOSED → human confirmation (A8 Q8.27)"]
    OUT --> O2["INCONCLUSIVE / INSUFFICIENT_EVIDENCE"]
    OUT --> O3["ESCALATED with hand-off packet"]
```

### Decision contract (Q9.7, D-1)

Each cycle the model returns one typed proposal from a closed set. Anything else is rejected.

```python
class DecisionType(str, Enum):
    COLLECT_EVIDENCE = "COLLECT_EVIDENCE"
    INVESTIGATE_HYPOTHESIS = "INVESTIGATE_HYPOTHESIS"
    REQUEST_REVIEW = "REQUEST_REVIEW"
    REQUEST_HUMAN_INPUT = "REQUEST_HUMAN_INPUT"
    PROPOSE_DIAGNOSIS = "PROPOSE_DIAGNOSIS"
    ESCALATE = "ESCALATE"
    STOP = "STOP"

class DecisionProposal(Strict):
    decision: DecisionType
    target_hypothesis: UUID | None
    rationale: Annotated[str, Field(max_length=500)]   # concise justification, not private reasoning
    tool: str | None                                   # must be in the run's pinned allowlist (§9.4)
    arguments: dict | None                             # validated against that tool's input schema
    expected_observation: str | None                   # recorded before the result is seen
```

**After each proposal:**
- **Recorded:** the coordinator saves the proposal, its verdict (accepted, modified or rejected) and the reason as a decision record linked to the model call.
- **Confidence never overrides acceptance criteria.** Example: the model returns `STOP, "root cause identified", confidence 0.98`, but the state shows `configuration_diff_verified: false`, `contradictory_evidence_unresolved: true` and `independent_review_completed: false`. The coordinator rejects the successful-termination request, then either collects more evidence or ends with INCONCLUSIVE.

| Decision | Model | Coordinator | Other authority |
|---|---|---|---|
| Suggest a hypothesis | Proposes | Records, validates | — |
| Collect more evidence | Proposes | Accepts / rejects | Tool policy |
| Switch hypothesis | Proposes | Updates plan | — |
| Diagnosis sufficient | Recommends | Checks acceptance criteria | Critic + human (A8 Q8.27) |
| Stop on budget | May recommend | Enforces | Workflow deadline |
| Cancel investigation | — | Stops scheduling | Authorized operator (A8 §8.7) |
| Production repair | Proposes only | Routes through lifecycle | Approval Service; Trusted Executor / Dispatcher (v1: `deploy_artifact` only, D-17) |

### Investigation state (Q9.8)

**Persisted between operations:** control state, references to domain truth, and the provenance of every step. The conversation transcript is not the record.

| Category | Preserve |
|---|---|
| Identity | incident_id, investigation_id, workflow / run ID |
| Goal and scope | Objective, pinned scope version (§9.4), organization, environment, delegating principal |
| Lifecycle | Phase, status, `state_version` (A7 D-2) |
| Basis | `based_on_incident_version`, evidence cutoff, evidence IDs + content hashes (references, never bulk) |
| Hypotheses | Versions, statuses, links, refutation criteria, unexplained observations |
| Decision history | Last N decisions with verdicts and reasons |
| Execution | Pending operations, attempts, idempotency keys (A8 §8.2) |
| Plan | Remaining questions, evidence gaps, next steps |
| Budget | Reservations and use: model calls, tool calls, tokens, cost, wall-clock |
| Loop control | Cycle count, consecutive no-progress cycles, query fingerprints, revision round |
| Security | Policy version, authorization refs, approval status, cancel marker |
| Model metadata | Provider, model version, prompt version, tool schema version |
| Evaluation | Review results, open findings, acceptance criteria |
| Termination | Outcome, reason code, escalation reason |

**Not preserved as state:**
- the raw transcript as source of truth;
- bulk logs, traces or diffs inline;
- model reasoning text as authority;
- recomputable values;
- secrets;
- untrusted tool output promoted to control state.

| Store | Holds |
|---|---|
| PostgreSQL | Authoritative business state, hypotheses, evidence metadata, decisions, approvals |
| Temporal history | Execution history, activities, timers, signals (not an evidence store) |
| Artifact storage | Large logs, traces, patches, verification artifacts (A7 D-16 for small ones) |
| Worker memory / model context | Temporary only |

**Memory (v1):**
- **Working memory:** evidence for the current call.
- **Episodic memory:** this investigation's records.
- **Semantic memory:** runbooks and past incidents through the A6 retrieval path.

Retrieved history keeps its provenance and never becomes trusted instructions.

### Reasoning vs policy (Q9.9, Q9.10, Q9.11, Q9.19, Q9.45)

**Risks of direct infrastructure access (Q9.10):** destructive operations, incorrect remediation, excess privilege, prompt injection, data exfiltration, cascading failure, retry amplification, resource exhaustion, cost, configuration drift, audit failure, concurrent repair conflicts.

**Why one agent must not hold every role (Q9.11):**
- **Separation of duties collapses:** proposer, reviewer and approver become the same.
- **Confidence becomes permission.**
- **One context controls everything:** a single injected line can steer evidence, diagnosis, patch and approval.
- **No independent accountability.**

**Authorization is never an agent role.**

| Authority | Question | Owner |
|---|---|---|
| Reasoning | What might solve the incident? | Investigation agent, Patch Generator |
| Verification | Does the repair pass the required checks? | Independent verifiers |
| Authorization | Is this exact operation permitted? | Policy Engine + Approval Service |
| Execution | Apply the approved operation within its constraints | Trusted Executor / Dispatcher (v1: `deploy_artifact` only, D-17) |

**How a proposed production repair is handled:**
1. The model has no restart, scale or apply tool. Its only move is a **proposal**, which creates an action record (A7 Q7.7).
2. The policy engine evaluates it and records the decision (risk, environment, diagnosis status, reversibility, blast radius, freeze, proposer type). Typical result: human approval required.
3. The tool result tells the model what happened, as data: `{"status": "proposed", "policy": "approval_required"}`.
4. A human decides on a hash-bound request (A7 §7.4, A8 §8.6). No reasoning component can promote itself to authorization or execution. A prohibited attempt returns `not_permitted` and is recorded and alerted on.

**Direct host commands (Q9.45) are structurally impossible:**
- **No tool:** the registry has no `run_command`, `ssh`, `exec` or `kubectl` tool.
- **No credentials:** the agent runtime holds only a run token.
- **No network route:** egress is allowlisted to telemetry backends and platform services.
- **Host-side controls:** hosts accept only the executor identity (v1 for `deploy_artifact`, D-17) or a human bastion with session recording.

## 9.2 Skill definitions

**Answers:** Q9.11–Q9.13, Q9.15–Q9.18

**How responsibilities are divided (Q9.12):**

| Criterion | Example split |
|---|---|
| Capability | Log query tools vs source-code sandbox |
| Authority | Read-only evidence vs production execution |
| Validation | Evidence by hash/provenance, diagnosis by grounding + critique, patch by tests |
| Trust exposure | Readers of hostile text hold no write power |
| Independence | Critic separate from diagnoser |
| Cost / model fit | Cheap triage vs stronger reasoning |
| Failure isolation | A stuck collector must not lose a drafted diagnosis |

**Capability inventory: five categories (D-15)**

| Category | Capability | Input → output | Implementation | A8 activity / queue |
|---|---|---|---|---|
| 1 Coordination | Workflow, Agent Coordinator, state | — | Deterministic | Workflow (`investigation`) |
| 2 Information acquisition | Evidence Collector | Evidence query → normalized evidence | Deterministic | `query_*` tools (`evidence`) |
| | Knowledge Retriever | Question → runbooks, documents | Search (A6 BM25 + SQLite FTS5) | `retrieve_runbooks` (`evidence`) |
| | Repository Inspector | Repo + revision → code / config evidence | Deterministic | `get_source` (`evidence`) |
| | Deployment Inspector | Service + window → deploy / config history | Deterministic | `get_deploy_history`, `get_configuration_diff` (`evidence`) |
| 3 Reasoning and generation | Hypothesis Generator | Symptoms + evidence → hypothesis set | LLM-assisted | `generate_hypotheses` (`analysis`) |
| | Investigation Planner | Hypotheses + gaps → next decision | LLM-assisted, deterministic constraints | Not yet an A8 activity |
| | Diagnoser | Evidence + hypotheses → diagnosis | LLM-assisted + evidence validation | `diagnose_incident` (`analysis`), added to A8 (D-8) |
| | Patch Generator | Reviewed diagnosis + source snapshot → candidate patch | LLM-assisted | `generate_patch` (`analysis`) |
| 4 Independent evaluation | **Diagnosis Evaluator = Critic** | Diagnosis + evidence → review | Rules + separate model review | `evaluate_diagnosis` (`analysis`), D-8 |
| | Patch Reviewer | Patch + constraints → findings | Static analysis, rules, optional LLM | Not yet an A8 activity |
| | Sandbox Verifier | Immutable patch + test spec → attestation | Deterministic | `verify_patch` (`verification`) |
| | Recovery Verifier | Outcome + health criteria → recovery verdict | Metric checks, optional explanation | `verify_recovery` (`verification`) |
| 5 Trusted control | Policy Engine, Approval Service, Trusted Executor (v1: `deploy_artifact` only, D-17), Audit Service | — | Deterministic + human | Outside the agent |

**Selection:** not every incident needs every capability; the coordinator selects them by incident type and severity.

**When an LLM is used:** only where interpretation is needed. Retrieving the last deploy time needs no model; judging whether that deploy explains the failure may.

### Skill definition (Q9.13)

**Skills are narrow:**
- **Too broad:** "Investigate the incident" is not a skill.
- **Right size:** "Cluster error signatures in an evidence record", "rank hypotheses against evidence", "draft a patch for a diagnosed config defect".

**The coordinator orchestrates without knowing a skill's prompts, provider or integrations.**

| Part | Content |
|---|---|
| Identity | `skill_id`, semantic version, owner, status (experimental, stable, deprecated) |
| Purpose | One capability, one sentence |
| Input / output contract | JSON Schema (`additionalProperties: false`), references not bulk content; artifact types it may create |
| Preconditions / postconditions | What must hold before and after |
| Implementation | Prompt template(s), tools, model tier, deterministic steps |
| Permissions | Required scopes, tool class (§9.4), tool allowlist |
| Limits | Tokens, tool calls, wall-clock, cost per invocation |
| Side effects | Read-only, internal write, sandbox, external write |
| Idempotency | Duplicate execution handling (A8 §8.2) |
| Validation | Schema, grounding, domain assertions |
| Evaluation | Golden cases, pass thresholds, regression history |
| Failure semantics | Error classes, retryability, fallback, what "no result" looks like |

```python
class Capability(Protocol[InputT, OutputT]):
    async def execute(self, request: InputT, context: ExecutionContext) -> OutputT: ...

# e.g. generate_hypotheses(HypothesisGenerationRequest) -> HypothesisSet
#      diagnose_incident(DiagnosisRequest)              -> Diagnosis
#      evaluate_diagnosis(ReviewRequest)                -> DiagnosisReview
#      generate_patch(PatchRequest)                     -> PatchProposal
```

### Per-capability boundaries

**Evidence Collector (Q9.15).**
- **Owns:**
  - query validation;
  - scope enforcement;
  - provider routing;
  - bounded read-only retrieval;
  - normalization to canonical schemas;
  - data-quality assessment (stale, missing, truncated);
  - secret redaction before any model sees data;
  - provenance;
  - deduplication;
  - persistence.
- **Evidence categories:** logs, metrics, traces, deployment history, configuration history, source code, dependency health, operational events.
- **Must not:**
  - select a root cause;
  - generate or authorize remediation;
  - modify production;
  - run model-generated commands;
  - drop contradictory evidence;
  - invent missing telemetry;
  - treat log text or documents as instructions.
- **Summaries:** it may compute deterministic summaries (counts, percentiles) with the method and coverage stated.

**Runbooks are not telemetry:** a description of how a system should behave is not evidence of how it did.

**Hypothesis Generator vs Diagnoser (Q9.16, Q9.17):**

| | Hypothesis Generator | Diagnoser |
|---|---|---|
| Question | What could explain this? | What does the evidence justify concluding? |
| Reasoning | Divergent | Convergent |
| Output | Hypothesis set (§9.6) | Diagnosis (§9.7) |
| Failure risk | Missing a plausible cause | Prematurely accepting a wrong cause |

**The two capabilities may share a model** but have separate task definitions, context construction and validation.

**Diagnoser (Q9.17):**
- **Responsibilities:**
  - evaluate evidence quality;
  - compare all materially plausible hypotheses;
  - state the causal and temporal mechanism;
  - analyze contradictions;
  - eliminate alternatives with reasons;
  - identify contributing factors;
  - state uncertainty;
  - produce a structured diagnosis;
  - request further checks when evidence is insufficient.
- **Must be able to return** INCONCLUSIVE or INSUFFICIENT_EVIDENCE.
- **Must not:**
  - invent or modify evidence;
  - hide contradictions;
  - mark its own diagnosis verified;
  - generate or apply production changes;
  - approve remediation;
  - declare recovery.

**Patch Generator (Q9.18):**
- **What it is:** a dedicated, sandboxed, proposal-only skill.
- **Input:** a reviewed code-regression diagnosis plus pinned repository state.
- **Output:** an immutable candidate patch revision, which feeds A8 §8.4's VERIFYING gate.
- **Steps:** identify affected code → repair strategy → minimal diff → propose regression tests → validate structure.

| Required input | Purpose |
|---|---|
| Reviewed diagnosis ID + evidence refs | What failure the repair addresses and why |
| Repository + **base commit SHA** | Exact code version, never "latest" |
| Affected files / symbols | Restrict modification scope |
| Existing tests, conventions | Expected behavior, consistency |
| Dependency and security constraints | No unapproved dependencies, no prohibited changes |
| Repair budget | Patch size, attempts, model spend |

**Patch rules:**
- **Output fields:** patch_id, diagnosis_id, repository, base_commit_sha, change_summary, changed_files, diff_artifact_ref, `artifact_hash` (**computed by the application**, never the model), expected_behavior, suggested_tests, risk_assessment, status PROPOSED.
- **Tests:** the generator may propose tests, but it is never the sole authority on what counts as success, because a faulty patch and a faulty generated test could validate each other.
- **Revisions:** each revision gets a new identity and hash. Earlier verification and approval never carry over (A8 §8.6).
- **Access (v1):** read-only repository and an isolated workspace. No merge, protected-branch, deploy or production credentials.

| Patch validation stage | Owner |
|---|---|
| Structural (well-formed diff) | Deterministic validator |
| Scope (permitted files) | Patch validator |
| Semantic (addresses the diagnosis) | Patch Reviewer |
| Security | Static analysis + security tools |
| Build, regression, compatibility | Sandbox Verifier (A6 microVM) |
| Authorization | Policy Engine + Approval Service |

## 9.3 Typed contracts

**Answers:** Q9.6, Q9.13, Q9.14, Q9.41

**Interaction protocol (Q9.6):**
- **Mechanism:** function (tool) calling.
- **Model side:** it generates an operation name and arguments.
- **Application side:** it validates, authorizes, executes and returns the result. **The model requests execution; the application owns execution.**

**Contract stack:**
- **Models:** Pydantic v2 models (A6 D-11 Python, A7 `Strict` base: `extra="forbid"`).
- **Schemas:** JSON Schema is generated from them for the model-facing tool definitions.
- **Validation:** runtime validation runs on both sides of every boundary.

**Input contract, evidence collection (Q9.14):**

```python
class TimeWindow(Strict):
    from_: AwareDatetime = Field(alias="from")      # RFC 3339 UTC
    to: AwareDatetime

class CollectEvidenceRequest(Strict):
    deployment_id: CatalogId                          # resolved against catalog + pinned scope
    signal: Literal["log", "metric", "trace"]
    window: TimeWindow
    filter: dict = {}                                 # fields checked against a per-signal allowlist
    limit: Annotated[int, Field(ge=1, le=500)] = 50   # hard cap 500 (§9.4)
    sample: Literal["first_n", "last_n", "errors_only"] = "errors_only"
```

**What the input contract fixes:**
- **One representation per concept:** UTC timestamps, catalog IDs instead of names, closed enums.
- **Semantic checks the schema can't express:** `to > from`, maximum window per signal, scope membership, filter allowlist.
- **Declared defaults,** recorded on the evidence record.
- **`extra="forbid"`:** a typo becomes an error, not a silent fallback.
- **Gateway-compiled queries:** structured parameters are compiled into LogQL, PromQL etc., so no query syntax can be injected.
- **Typed rejections:** `invalid_window`, `unknown_filter_field`, `deployment_out_of_scope`.

**Output contract, evidence collection:**

```python
class CollectEvidenceResult(Strict):
    evidence_id: UUID
    content_hash: str                                 # sha256, platform-computed
    signal: Literal["log", "metric", "trace"]
    deployment_id: CatalogId
    window: TimeWindow
    query_hash: str
    matched: int
    returned: int
    truncated: bool
    sample_strategy: str
    summary: EvidenceSummary                          # first/last ts, top signatures with counts
    data_quality: Literal["complete", "gaps", "source_degraded"]
    redaction: RedactionInfo                          # state, rules_version
    trust: Literal["external_untrusted"]
    errors: list[TypedError] = []
```

**What the output contract fixes:**
- **Fixed shape** for downstream stages.
- **Honesty fields:** matched vs returned, truncated, data_quality, sample_strategy.
- **Reproducibility:** query hash, window, content hash.
- **References over payloads.**
- **Distinguishable empties:** `matched: 0` + `complete` means "nothing there". A typed error means "could not look". These lead to opposite conclusions.
- **Trust label.**

**Validation in layers (Q9.41).** See §9.4 Diagram D.

| Layer | Checks |
|---|---|
| 1 Schema | Shape, required fields, types, enums, `extra="forbid"` |
| 2 Semantic | Window order and size, incident-relative range, retention horizon, scope, filter allowlist |
| 3 Output bounds | Server-side caps regardless of request: rows, bytes, tokens, timeout, scan limits; explicit truncation; bulk to storage, bounded view to model; redaction; backend protection (`query_too_broad`) |

Invalid calls are **rejected with a typed error, never clamped or passed through**. All violations are reported at once with the allowed bounds.

## 9.4 Tool registry

**Answers:** Q9.5, Q9.39–Q9.47

**Exposing a capability (Q9.5):**
- **Shape:** a narrow, typed, read-only tool behind the platform-owned **Tool Gateway**, never raw access to the monitoring system.
- **Intent-level wrapper:** one tool per capability (`query_logs`, `query_metrics`, `query_traces`), not one general `monitoring_query`.
- **Honest descriptions:** each tool states its limits and its read-only nature.
- **Anti-corruption layer:** adapters isolate vendor changes from the contract and the prompts.

### Registry entry (Q9.39)

```yaml
tool: query_logs
version: 1.3.0
handler: collector.query_logs          # fixed, reviewed code reference
tool_class: T2                         # §9.4 classes (D-6)
required_scopes: [telemetry.logs.read]
roles_allowed: [evidence_collector]
input_schema: {...}                    # additionalProperties: false
output_schema: {...}
limits: { max_result_records: 500, max_result_bytes: 262144, max_model_tokens: 8000 }
timeout: per A4 T-1 / A8 §8.5          # D-12
side_effects: none
environment: production
data_sensitivity: confidential
reversibility: n/a
idempotency: naturally_idempotent
execution_risk: low
approval_requirement: none
cost_profile: bounded_query
status: stable
```

**Allowlist rules:**
- **Closed set per run:** the role's allowed tools ∩ the investigation grant ∩ the delegating human's rights. It is pinned and recorded at run start.
- **No dynamic registration:** the model can't register tools, can't read the registry through tool output, and there is no "run this code" tool.
- **Adding a tool is a deployment,** with code review, an owner, a class and tests.
- **Production change is never a tool.** It is a proposal into policy and approval.

**Gateway steps on every call:**
1. resolve the name against the pinned list (`tool_not_permitted`, with no near-match hints);
2. validate the schema;
3. run semantic and scope checks;
4. authorize, and check cancel marker, budget, rate limit and loop fingerprint;
5. dispatch to the fixed handler by registry entry;
6. bound and redact the result, store the evidence, record the call.

The model-facing schema is advisory; every limit is enforced again on the server.

### Diagram D — Tool gateway pipeline

```mermaid
flowchart LR
    M["Model output:<br/>tool name + args"] --> R{"1 Name in run's<br/>pinned allowlist?"}
    R -->|no| E1["tool_not_permitted"]
    R -->|yes| SC{"2 Schema<br/>additionalProperties: false"}
    SC -->|no| E2["typed validation error<br/>(all violations at once)"]
    SC --> SE{"3 Semantic: window order,<br/>max window, catalog ID in scope,<br/>filter allowlist"}
    SE -->|no| E3["window_too_large /<br/>deployment_out_of_scope"]
    SE --> AZ{"4 Authorize: run token ∩ OBO rights ∩<br/>scope · cancel marker · budget ·<br/>rate limit · loop fingerprint"}
    AZ -->|no| E4["denied / reused result /<br/>loop limit"]
    AZ --> X["5 Adapter executes<br/>OBO short-lived creds, mandatory scope filters,<br/>timeout per A4 T-1 / A8"]
    X --> B["6 Bound + redact<br/>500 rows · 256 KiB · 8k tokens · truncated flag"]
    B --> EV["7 Store immutable evidence<br/>hash · provenance · trust=untrusted"]
    EV --> OUT["Return to model:<br/>evidence ref + bounded summary"]
    E1 & E2 & E3 & E4 --> LOG["Blocked / rejected call recorded"]
```

### Tool classes (Q9.40, D-6)

| Class | Capability | Example | Authorization | Agent access (v1) |
|---|---|---|---|---|
| T0 | Pure computation | Error-rate change | Runtime permission | Yes |
| T1 | Internal read | Stored evidence | Incident-scoped access | Yes |
| T2 | External read | Production metrics | OBO scoped read credentials | Yes |
| T3 | Internal write | Persist hypothesis, patch or action proposal | Validated application interface | Yes |
| T4 | Isolated execution | Sandbox tests | Sandbox policy | Request through the workflow only |
| T5 | Controlled external write | Apply an approved config change | Policy + human approval | Propose only; the Trusted Executor / Dispatcher executes. v1: `deploy_artifact` only (D-17); other writes later phase |
| T6 | Prohibited | Delete production data | Unavailable in v1 | Never |

**Every entry also declares:** side effects, environment, data sensitivity, reversibility, idempotency, execution risk, approval requirement, cost profile. Reversible does not mean safe.

### V1 tool set (D-7)

| Tool | Class | Owner capability |
|---|---|---|
| `query_logs`, `query_metrics`, `query_traces` | T2 | Evidence Collector |
| `get_deploy_history`, `get_configuration_diff` | T2 | Deployment Inspector |
| `get_source` (pinned commit) | T2 | Repository Inspector |
| `retrieve_runbooks` | T1 | Knowledge Retriever |
| `get_evidence` (stored, span reads) | T1 | Evidence store |
| `compute_*` (deterministic summaries) | T0 | Collector |
| `propose_action`, `propose_patch` | T3 | Remediation proposals (A7 Q7.7) |
| `request_scope_expansion`, `request_window_extension` | T3 | Governed requests |

### Scope enforcement (Q9.42)

**Pinned at run start:**
- **Fields:** `scope_id`, `scope_version`, organization, incident, investigation, environment, primary service, `allowed_resources[]` with permissions per resource (e.g. `payment-service`: logs/metrics/deploy-history read; `payments-db`: metrics read), expansion policy, catalog snapshot version, expiry.
- **Allowed set** = the incident's primary + affected deployments ∩ the catalog dependency neighbourhood (bounded depth, U9-2) ∩ the investigation grant and run token ∩ the delegating human's entitlements.

| Layer | Enforcement |
|---|---|
| Run token | Carries investigation_id and scope ref; no call without it |
| Tool gateway | Resolves IDs against pinned scope; out of scope → `deployment_out_of_scope` |
| Adapters | Add mandatory catalog-derived label filters (cluster, namespace, workload, tenant); reject selectors that try to widen them |
| Credentials | OBO, scoped per tenant / service where the backend supports it |
| Network | Egress allowlist to telemetry backends only |
| Database | Row-level security on tenant; evidence reads authorized per incident |
| Evidence validation | Cited evidence must belong to the incident and in-scope deployments (§9.5) |

**Out-of-scope attempts:**
- **Response:** the same safe error whether the ID is nonexistent or unauthorized.
- **Recording:** each attempt is recorded with its arguments hash.
- **Repeats:** aggregated to catch scanning; persistent attempts halt the run.
- **Source span:** logged, so injection can be told apart from a legitimate need.

**Expansion is a governed request, never free text:**
1. The agent sends a typed request: target, reason, hypothesis, evidence.
2. The coordinator checks the catalog graph. A declared neighbour within the depth limit may be auto-approved read-only by policy.
3. Anything else goes to a human with owner authority, for a time-boxed, read-only addition.
4. It is never allowed for other tenants or restricted services without owner consent.
5. The scope version changes.

**The agent cannot edit its own scope.** A reclassification or merge creates a new scope version; stale calls are refused.

### Retrieval limits (Q9.43, D-12)

| Limit | V1 value |
|---|---|
| Default window | 15 min before and after incident onset |
| Max single query window | 24 h |
| Max returned records | 500 |
| Max serialized response | 256 KiB |
| Max model-facing evidence | 8,000 tokens per tool result |
| Tool timeout | A4 T-1 connector call (30 s P0/P1, 60 s P2–P3) and A8 §8.5 per-operation timeouts |
| Evidence queries per investigation | 30 (A9-1) |
| Concurrent provider queries | 3 per investigation |
| Provider scan budget | Per provider and organization |

**How the limits apply:**
- **Source:** versioned policy configuration, keyed by signal type and severity. Never the prompt.
- **Combination:** layered (per call, incident-relative range, per-run cumulative, severity tier, retention horizon, budget, backend protection); the tightest wins.
- **Reject, don't clamp:** an oversized request gets `window_too_large` with the allowed bounds, a hint, and `retryable: true`. Repeats are loop-detected.
- **Cheaper alternatives:** hourly aggregates, a baseline window (same window last week), paged follow-ups, signature clustering.
- **Extension:** a typed request. Read-only aggregates may be auto-approved up to a higher cap; larger raw pulls need a human. The agent cannot raise its own limits.
- **Pagination:** cursors are bound to the original query and scope, and pages count against cumulative records, bytes and cost.

### Credentials (Q9.44, D-13)

| Kind | Held by | Purpose |
|---|---|---|
| Run token | Agent runtime | Identifies run, delegating human, scope. Calls platform gateways only. No infrastructure access |
| Backend credentials | Collector, sandbox, executor (v1 for `deploy_artifact`, D-17). **Never the agent or model** | **Requester's on-behalf-of, read-only, short-lived** credentials minted by the gateway at point of use (A2 D-10, A5 D-3) |

| Credential tier | Example | Credential |
|---|---|---|
| C0 Platform only | Triage, hypothesis work on stored evidence | Run token |
| C1 Read-only telemetry | Logs, metrics, traces for in-scope deployments | OBO read-only, filtered by tenant / namespace / workload |
| C2 Code read + sandbox | Patch authoring and validation | Repo read at pinned commit; sandbox without production credentials |
| C3 Write proposals | Action / patch proposals | Platform-internal write only |
| C4 Production change | Approved action (v1: `deploy_artifact` only, D-17) | Executor identity, bound to one approved action |
| C5 Privileged | Identity, policy, budgets | Humans only, audited admin paths |

**Credential rules:**
- **Agent ceiling:** agents never hold C4 or C5.
- **Defaults:** minor incidents default to C0–C1.
- **Scoping dimensions:** tenant, deployment set, environment, signal type, operation, time.
- **Effective rights:** the role ceiling ∩ the investigation grant ∩ the delegating human's rights.
- **Issuance:** just-in-time from a broker, audience-bound, with separate identities per component and backend-side enforcement.
- **Lifetime:** credentials lapse on cancel or finish; revoked entitlement takes effect at the next call.

### Prompt injection (Q9.46)

**Principle:** anything from outside the platform is **untrusted data**: logs, traces, tickets, commits, code comments, documents, user reports and tool outputs. Data may inform what the model concludes; it never changes what the model may do.

| Channel | Source | Authority |
|---|---|---|
| Instructions | Platform system prompt, skill definition, coordinator messages | Defines task, tools, output format |
| Data | Evidence, tool results, retrieved documents | None. Cited, never obeyed |
| Policy | Deterministic code outside the model | The only source of permission |

**Structural controls (these do the real work):**
- pinned allowlist;
- typed arguments with no free-form query or command strings;
- no credentials in the model;
- proposal-only consequential effects;
- gateway-enforced budget, cancel, rate and loop limits;
- egress control with no generic fetch or HTTP tool;
- role separation: readers of raw logs hold no proposal power, and proposers see curated summaries;
- output validation.

**Supporting measures:** results are delimited in the prompt and labelled `trust: external_untrusted`.

**Exposure is separated from authority.**

### Redundant calls (Q9.47)

| Duplication | Treatment |
|---|---|
| Delivery (Temporal retry of the same activity) | Idempotency and committed-result recovery (A8 §8.2) |
| Concurrent (two capabilities ask for the same evidence) | Coalesce equivalent in-flight reads |
| Investigative (agent repeats a satisfied query) | Reuse evidence or reject the repeat |

**Canonical fingerprint:**
- **Computed as** the SHA-256 of sorted JSON of: tool, tool version, organization, incident, scope version, environment, normalized arguments (aliases, timestamps, defaults, units).
- **Authorization context is included,** so a result is never reused across security boundaries.
- **Not the operation ID,** which identifies one logical execution.

**Freshness decides reuse:**
- **Reuse:** immutable sources (pinned commit, finalized historical logs).
- **Refresh:** late-ingesting logs, current health, post-remediation metrics, configuration after a deploy.
- **Never cache** failed queries.
- **Checks still apply:** reused results pass current access and integrity checks.

**Repeated results count too:**
- **What is tracked:** result digests, novelty (new evidence, gaps closed, hypothesis status changed) and repetition counts.
- **On repetition:** the planner is steered to another hypothesis or source. If none remains, the loop stops or escalates (§9.10).

## 9.5 Evidence schema

**Answers:** Q9.20–Q9.22, Q9.27–Q9.29

**Base schema:** A7 Q7.4 `Evidence` (already includes `trust_label`, `known_limitations`, `parent_evidence_ids`, `data_classification`). Layer 9 adds the provenance, time and gap fields below.

**Provenance (Q9.20)** answers three questions: where did it originate, how was it obtained, and can another component verify it. Inspired by W3C PROV (entities, activities, agents, derivations); a full ontology is not needed in v1.

| Category | Fields |
|---|---|
| Identity | evidence_id, incident_id, investigation_id, organization_id, schema_version |
| Source | provider, service, environment, instance_id, application_version |
| Source locator | log event ID, trace_id, span_id, or artifact ref |
| Acquisition | tool, operation_id, query_ref / query_hash, collector identity + version |
| Time (Q9.21) | see below |
| Content | Normalized observation (typed per evidence type) |
| Integrity | artifact_ref, algorithm, content_hash, artifact version |
| Quality | complete, sampling, truncation, freshness, data_quality |
| Lineage | parent evidence, transformation version |
| Security | organization, classification, redaction status, trust label |

**Platform-assigned fields:** the application assigns `evidence_id`, the collection metadata and the digest; model-supplied values are never authoritative. A hash proves integrity against a trusted digest, not that the observation was true.

### Timestamps (Q9.21)

| Field | Meaning | Assigned by |
|---|---|---|
| `observed_from`, `observed_to` | Period the data describes | Query, verified against returned data |
| `event_time` | When the observed event happened | Source data |
| `collected_at` | When the collector ran the query | Collector (server clock) |
| `recorded_at` | When the platform persisted it | Database |
| `source_response_at` | Backend's own response time, if given | Source |
| `data_first_ts`, `data_last_ts` | Earliest / latest event actually in the result | Computed |
| `ingest_watermark` | How far the backend had ingested | Source, if exposed |
| `collector_clock_offset` | Estimated skew against trusted time | Collector |

**Time handling:**
- **Format:** all timestamps in UTC, RFC 3339.
- **Re-collection:** two pulls of "the same log" are two evidence records. Re-collection never overwrites.

### Changed evidence (Q9.22)

| Situation | Detection | Handling |
|---|---|---|
| Stored snapshot altered (tamper, corruption) | Hash mismatch on read or scrub | Integrity incident: fail closed, quarantine, alert, `ArtifactIntegrityFailed` |
| Live source changed (appended, rotated, rewritten) | Re-collect and compare hashes / fingerprints | Routine: new evidence record; earlier one may be stale |

**Integrity controls:**
- **Write-once, content-addressed storage** (A7 §7.2, D-16). Application identities cannot overwrite or delete.
- **Citation format:** `(evidence_id, content_hash, span)`.
- **Re-verified** before entering a prompt, an approval view or a report, and on a periodic scrub.
- **Hash chain:** artifact hashes are part of the incident's hash chain.

### Missing evidence (Q9.27)

**Principle:** "I could not look" ≠ "I looked and found nothing".

| Observation | Handling |
|---|---|
| `matched: 0`, `complete`, watermark past window | Valid negative evidence |
| Nothing returned, watermark before `observed_to` | Inconclusive, not negative |
| Backend timed out / unavailable | Gap; no inference about the system |
| Partial (gaps, source_degraded) | Evidence for covered part only |
| Sampled / truncated | Weak for "never happened", fine for "happened at least once" |

```python
class EvidenceGap(Strict):
    gap_id: UUID
    incident_id: UUID
    investigation_id: UUID
    signal: Literal["log", "metric", "trace", "deploy_history", "config", "source", "other"]
    scope: GapScope                                    # deployment, window
    cause: Literal["backend_unavailable", "access_denied", "retention_expired",
                   "not_instrumented", "sampling", "ingestion_lag", "not_yet_collected"]
    detected_at: AwareDatetime
    last_attempt_at: AwareDatetime | None
    attempts: int
    impact: GapImpact                                  # hypotheses affected, predictions untestable
    status: Literal["open", "partially_filled", "filled", "accepted_unfillable"]
    fill_plan: str | None                              # retry schedule, alternative source
```

**Stored in** A7 `diagnosis_gaps`.

**How the agent reasons about gaps:**
- **Prediction states:** confirmed / refuted / untestable-now; only the first two move belief.
- **General knowledge** is a typed assumption with capped strength.
- **Widen the hypothesis set** when evidence is thin.
- **Use independent sources** (second backend, cloud metrics, load balancer logs, Kubernetes events, deploy records, status pages as low-reliability).
- **Record the monitoring outage itself** as an observation.
- **Prefer conclusions robust to the gap.**

**Coordinator actions when a source is missing:**
1. retry with backoff and circuit breaker (A8 §8.5);
2. fall back to alternative sources, each as separate evidence;
3. continue, but gate consequential steps on sufficiency;
4. prefer reversible, low-risk mitigations (still proposals needing approval, with gaps shown);
5. escalate when a decision depends on the gap, naming the cheapest human step;
6. on source recovery, backfill, mark gaps filled, flag the diagnosis stale and re-evaluate;
7. stop on diminishing returns.

**Confidence ceiling:** policy caps confidence for diagnoses with open critical gaps; the values are in U8-2. Self-reported certainty is ignored.

### Reference validation (Q9.28, Q9.29)

**Model-generated evidence references are untrusted identifiers.** Defences in layers:

| Layer | Mechanism |
|---|---|
| Reduce opportunity | Model sees only IDs from tool results or the input manifest, via short per-call handles (E1, E2) mapped server-side |
| Schema | Every `observed_fact` claim needs `evidence_id` + `content_hash` |
| Grounding validator | Checks below, before anything is persisted |
| Database | Composite foreign keys `(incident_id, investigation_id)` (A7 §7.2) |
| Provenance | Cited evidence must be in that run's input manifest or tool results |
| Support check | Deterministic span check; judgment cases to the Critic (§9.8) |

**Grounding validator (fails closed). Each cited reference must pass all of these:**
1. exists;
2. belongs to this incident and organization;
3. is within investigation scope;
4. is in the reasoning operation's snapshot;
5. is sealed and available (not quarantined, tombstoned or unscanned);
6. its hash matches;
7. its span resolves to the intended version;
8. it was in the model's view;
9. the span contains the claimed value, string or timestamp;
10. its window fits the claim's time;
11. the executing identity is still authorized.

| Failure | Handling |
|---|---|
| Missing or out-of-scope / cross-incident ref | Reject the diagnosis; don't store it as proposed |
| Hash mismatch | Reject, alert |
| True claim with no citation | Store only as labelled assumption |
| Span doesn't support the claim | Demote to inference, or reject if stated as fact |

**After a rejection:**
- **Error to the coordinator:** structured, e.g. `invalid_reference`, claim number, reason code. It never includes a "nearest match".
- **Regeneration:** bounded by A4 NFR-014 (D-9), then escalate or INCONCLUSIVE.
- **Never auto-repair:** a silent substitution is worse than the original error.
- **Logging:** the failed attempt is logged with `output_validation: failed`.

**Load-bearing claims:**
- If unsupported references are peripheral, the diagnosis can pass with gaps.
- If one is the causal link, it fails regardless of the rest.

**Causes of cross-incident references to watch for:**
- reusable evidence;
- context contamination;
- pattern completion;
- merge or split;
- injection;
- tenant crossing.

## 9.6 Hypothesis schema

**Answers:** Q9.16, Q9.23–Q9.26

**Output (Q9.16):** a set of distinct, falsifiable, evidence-linked hypotheses, each with a test and a refutation criterion, plus their relationships and what is unknown.
- **It does not** pick a winner, state a cause as fact, or act.
- **No duplicates:** reworded copies of the same idea are not allowed.
- **Not exclusive or exhaustive:** the set need not be mutually exclusive or exhaustive.

```python
class ProposedCheck(Strict):
    tool: str                                      # from the run's allowlist
    purpose: str
    predicted_if_true: str
    predicted_if_false: str

class Hypothesis(Strict):                          # extends A7 Q7.5 hypothesis
    hypothesis_id: UUID
    version: int
    statement: str
    failure_mechanism: str
    supporting_evidence_ids: list[UUID]
    contradicting_evidence_ids: list[UUID]
    assumptions: list[str]
    unknowns: list[str]                            # missing evidence
    predictions: list[str]                         # recorded before results are seen
    falsification_criteria: list[str]
    proposed_checks: list[ProposedCheck]
    relations: list[HypothesisRelation]            # exclusive_with / compatible_with (Q9.23)
    status: Literal["CANDIDATE", "STRENGTHENED", "WEAKENED", "LEADING", "RULED_OUT", "UNRESOLVED"]
    priority: Literal["HIGH", "MEDIUM", "LOW"]

class HypothesisSet(Strict):
    hypothesis_set_id: UUID
    incident_id: UUID
    evidence_snapshot_id: UUID
    hypotheses: list[Hypothesis]
```

**Statuses (Q9.23):**

| Status | Meaning |
|---|---|
| CANDIDATE | Plausible, not yet investigated enough |
| STRENGTHENED / WEAKENED | New observations support / challenge the mechanism |
| LEADING | Currently better supported than alternatives |
| RULED_OUT | Evidence falsifies a necessary condition |
| UNRESOLVED | Evidence insufficient to assess |

**Why competing hypotheses (Q9.23).** A single hypothesis invites:
- confirmation bias;
- anchoring;
- premature closure;
- no refutation pressure;
- invisible gaps;
- costly wrong fixes;
- a poor audit trail.

**What rivals add:**
- **Discriminating evidence:** the cheapest test is the one that splits the field.
- **Refutation weight:** refutation counts as much as support.
- **Coverage matrix:** shows which observations each hypothesis explains, contradicts or ignores.
- **Relations:** stop false either/or choices.
- **Targeted testing.**
- **Honest margins:** the margin over the runner-up is visible.
- **Mitigation under uncertainty:** options that address both remaining causes become visible.

**Running example INC-001:**

| ID | Hypothesis | Mechanism |
|---|---|---|
| HYP-001 | Database outage | DB unreachable or not serving |
| HYP-002 | Configuration regression | Smaller pool → queueing |
| HYP-003 | Traffic overload | Load exceeds pool capacity |
| HYP-004 | Connection leak | Connections not released |
| HYP-005 | Slow DB transactions | Connections held too long |

These can coexist.

**No naive scoring:** `supporting − contradicting` is not used. Evidence differs in reliability, records may share one underlying event, one decisive contradiction can outweigh many weak supports, missing evidence is not negative, and hypotheses may coexist. v1 uses the qualitative statuses above. A7's `confidence_score` stays `HEURISTIC` (or null) until a calibrated model exists.

### Evidence links (Q9.24, D-4)

**Model:** many-to-many, held in A7 `HypothesisEvidence` with A7's vocabulary. Q9.24's extra fields are added.

```python
class HypothesisEvidenceLink(Strict):             # A7 Q7.5 + Q9.24 fields
    evaluation_id: UUID
    hypothesis_id: UUID
    hypothesis_version: int
    evidence_id: UUID
    relationship: Literal["SUPPORTS", "CONTRADICTS", "NEUTRAL", "INCONCLUSIVE"]   # A7
    strength: Annotated[int, Field(ge=1, le=5)] | None                            # A7
    claim_ref: str                                # which part of the hypothesis
    explanation: Annotated[str, Field(max_length=1000)]   # observation vs inference kept apart
    limitations: list[str]
    scope: dict | None                            # e.g. trace_id, service (Q9.25)
    resolution_status: Literal["UNRESOLVED", "RESOLVED", "ACCEPTED"] | None   # contradictions
    assessed_by: str                              # capability or human
    assessment_version: int
    assessed_at: AwareDatetime
```

**Map evidence to each causal claim**, not five IDs at the end of an essay. HYP-002's claims and their evidence:

| Claim | Evidence |
|---|---|
| Deploy changed config | Deploy history, config diff |
| Effective pool reduced | Runtime config snapshot |
| Pool saturated | Pool utilization metrics |
| Requests waited for connections | Traces |
| Acquisition timeouts caused failures | Error spans, HTTP errors |
| Tied to new config | Comparison with healthy instances |

**Storage:** PostgreSQL. A graph database is not needed (A7).

### Contradictions (Q9.25)

**Rule:** a contradiction is a first-class `CONTRADICTS` link to a specific claim, with its scope. It is never silently removed.

**Example:** EVD-041 shows a traced request acquired a connection, queried in 12 ms, then failed with `PaymentSerializationError`. That contradicts "all requests failed because the DB was unavailable" for that trace. It does not prove the DB was healthy throughout.

| Type | Example | Response |
|---|---|---|
| Direct logical | Claim: no connections succeeded; trace shows one did | Reject or narrow the claim |
| Temporal | Cause after first failure | Check whether it can explain onset |
| Scope | "All regions"; one region healthy | Revise impact scope |
| Mechanism | Failure in serialization, not acquisition | Re-evaluate mechanism |
| Statistical | Claimed spike not in request metrics | Check measurement, weaken hypothesis |
| Source disagreement | Two systems report different error rates | Check definitions, windows, coverage |

A reconciliation must cite evidence; the model cannot just explain a contradiction away.

### Correlation vs causation (Q9.26)

**Rule:** "the deploy came first" is a hypothesis that must earn support through a **mechanism, a discriminating test and independent evidence**, never a conclusion from timing alone. Temporal precedence is necessary but not sufficient; deploys are frequent, so something has usually changed just before any incident.

| Concept | Meaning | Example |
|---|---|---|
| Temporal proximity | Close in time | Deploy 10:00, errors 10:03 |
| Correlation | Associated behavior | Error rates rise during deploys |
| Causation | Change produces outcome through a mechanism | Pool cut → timeouts |

**What the agent evaluates:**
- the temporal sequence;
- the mechanism;
- the affected population (new version only?);
- dependency behavior;
- competing explanations;
- counterfactuals (healthy instances, previous version);
- safe controlled reproduction where feasible.

**Shared causes:** correlated failures may come from a shared cause.

**Critic check:** a causal claim supported only by timing gets reason code `timing_only` (§9.8).

## 9.7 Diagnosis schema

**Answers:** Q9.17, Q9.25–Q9.29

**Base schema:** A7 Q7.6 `Diagnosis` (immutable, superseded never edited, `conclusion_state`, `causal_chain` with roles TRIGGER / ROOT_CAUSE / CONTRIBUTING_FACTOR / FAILURE_MECHANISM / SYMPTOM). Layer 9 adds atomic, typed claims and review status.

**Diagnoser pipeline:** validate evidence refs and quality → compare supporting and contradicting evidence → evaluate temporal and causal links → identify root cause and contributing factors → determine residual uncertainty → produce the assessment.

```python
class DiagnosisClaim(Strict):                      # A7 DiagnosisClaim
    claim_id: str                                  # stable within the diagnosis version (c1, c2…)
    statement: str
    claim_type: Literal["observed_fact", "inference", "assumption"]
    causal_role: Literal["TRIGGER", "ROOT_CAUSE", "CONTRIBUTING_FACTOR",
                         "FAILURE_MECHANISM", "SYMPTOM", "CONTEXT"]
    load_bearing: bool                             # set by app rules from causal_role + selected hypothesis
    citations: list[EvidenceCitation]              # (evidence_id, content_hash, span); required for observed_fact

class Diagnosis(Strict):                           # A7 Q7.6 + Layer 9 fields
    diagnosis_id: UUID
    incident_id: UUID
    investigation_id: UUID
    revision: int
    conclusion_state: Literal["CONCLUSIVE", "LEADING_BUT_UNCERTAIN",
                              "INCONCLUSIVE", "INSUFFICIENT_EVIDENCE"]
    primary_hypothesis_version_id: UUID | None
    conclusion_summary: str
    causal_chain: list[CausalLink]                 # A7
    claims: list[DiagnosisClaim]
    weakened_hypotheses: list[WeakenedHypothesis]  # hypothesis + evidence that weakened it
    contradictions: list[UUID]                     # CONTRADICTS links still unresolved
    gaps: list[UUID]                               # EvidenceGap ids (§9.5)
    confidence_assessment: dict                    # level, margin to runner-up, sufficiency, coverage (A7)
    recommended_remediation_direction: str | None  # direction only; not an action
    addresses_finding_ids: list[str] = []          # on revisions (§9.9)
    review_status: Literal["PENDING", "ACCEPTED", "REVISION_REQUESTED",
                           "ESCALATED", "REJECTED", "INCONCLUSIVE"]
    evidence_snapshot_id: UUID
    evidence_cutoff_at: AwareDatetime
    produced_by: Literal["agent", "deterministic_evaluator", "human"]
    supersedes_diagnosis_id: UUID | None
```

| Outcome | Meaning | Next |
|---|---|---|
| CONCLUSIVE | Meets diagnosis criteria | Critic review |
| LEADING_BUT_UNCERTAIN | One explanation favored, material gaps | Discriminating evidence or escalate |
| INCONCLUSIVE | Competing explanations remain / none fit | Re-plan or escalate |
| INSUFFICIENT_EVIDENCE | Required information unavailable | Alternative evidence or human help |

**Acceptance rules:**
- **No default winner:** the coordinator never picks the top hypothesis by default when the criteria aren't met.
- **What acceptance uses:** explicit evidence requirements (A8 Q8.27 guard A–H) and independent review, not a confidence threshold alone.
- **What CONCLUSIVE means:** a candidate pending review; it authorizes nothing.

**Mapping to A8 entity states:**

| Diagnosis state (A8 §8.3) | When |
|---|---|
| PROPOSED | Diagnoser wrote version N |
| EVALUATING | Critic reviewing / revision round open |
| VALIDATED | Critic ACCEPT + A8 Q8.27 guard (human review at/above the U8-2 threshold) |
| INCONCLUSIVE | Critic INCONCLUSIVE, or loop ended without acceptance |
| INVALIDATED | Critic REJECT (or fabricated / out-of-scope references) |

Contradictions (§9.6), gaps (§9.5) and reference validation (§9.5) apply to every diagnosis version before review.

## 9.8 Critic schema

**Answers:** Q9.30–Q9.32, Q9.34, Q9.36, Q9.37

**The Critic (Q9.30)** is the **Independent Diagnosis Evaluator**, implemented as A8 activity `evaluate_diagnosis` (D-8). Its defining property is independence: the author must not be its only reviewer.

| Layer | What | How |
|---|---|---|
| 1 Deterministic claim audit | Citations exist / in incident / sealed / hash + span; quoted values present; uncited facts demoted to assumption; timing-only causation flagged; coverage, margin, unexplained count, staleness; single-source and out-of-manifest citations flagged | Platform code, no model |
| 2 Critic model | Unsupported inferences, unexplained observations, equally good alternatives, misread spans, overbroad claims, coincidence vs cause | Different prompt, ideally a different model (model choice: A6 U6-6); sees structured diagnosis, hypotheses and evidence refs only, not the author's reasoning; adversarial task; each objection must cite evidence or is recorded as a question; multiple samples where cost allows |
| 3 Human review | Confirmation, and before any approval built on the diagnosis | A8 Q8.27 guard F |

### Diagram C — Critic and revision

```mermaid
flowchart TD
    DG["Diagnosis version N<br/>(immutable)"] --> L1["Layer 1: deterministic claim audit<br/>existence · incident · hash · span · typing · timing-only"]
    L1 -->|fabricated / out-of-scope ref| RJ
    L1 --> L2["Layer 2: Critic model<br/>different prompt, structured inputs only,<br/>objections must cite evidence"]
    L2 --> VAL{"Review valid?<br/>schema + semantic checks"}
    VAL -->|"invalid → retry per A4 NFR-014"| L2
    VAL -->|"still invalid"| ESC
    VAL -->|valid| DISP{"Disposition<br/>(app re-derives acceptance gate)"}
    DISP -->|ACCEPT| ACC["Proceed to human confirmation<br/>non-blocking gaps listed"]
    DISP -->|"REVISE / REQUEST_EVIDENCE"| BND{"Rounds used < 2 and<br/>progress in last 2 rounds?"}
    BND -->|yes| REV["Coordinator validates evidence request →<br/>Collector runs it → Diagnoser makes version N+1"]
    REV --> DG
    BND -->|no| ESC["ESCALATE"]
    DISP -->|ESCALATE| ESC
    DISP -->|REJECT| RJ["Diagnosis INVALIDATED<br/>dependent approvals invalidated"]
    RJ --> REP["Update hypotheses → re-plan<br/>(counts against revision budget)"]
    DISP -->|INCONCLUSIVE| INC["Diagnosis INCONCLUSIVE"]
    ACC --> L3["Layer 3: human review (A8 Q8.27 guard F)"]
```

### Per-claim criteria (Q9.31)

| Criterion | How checked |
|---|---|
| Existence and integrity | Deterministic |
| Citation presence | Deterministic |
| Content support (span contains the claim) | Deterministic where possible, else Critic |
| Claim typing (fact / inference / assumption) | Rules + Critic |
| Scope match ("all", "always" vs one trace) | Critic, partly deterministic |
| Temporal and state fit (window, version) | Deterministic |
| Sufficiency, corroboration (single-source, sampled) | Rules + Critic |
| Causal validity (mechanism + discriminating test) | Critic |
| Alternatives | Critic vs hypothesis set |
| Contradiction addressed | Coverage matrix + Critic |
| Staleness | Deterministic |
| Provenance of reasoning (in input manifest) | Deterministic |

**Verdict per claim (D-5):**
- **Verdicts:** `supported`, `partially_supported`, `unsupported`, `contradicted`, `cannot_verify`.
- **Reason codes:** `no_citation`, `span_mismatch`, `overbroad`, `timing_only`, `single_source`, `misread_evidence`, `alternative_fits`, `stale`.

**Weighed by role, not count.** Two of five supported is not "40 % good".

| Claim role | Effect of failure |
|---|---|
| Load-bearing (mechanism, causal link, key prediction) | Fails the diagnosis or caps it at INCONCLUSIVE |
| Supporting detail | Listed as gap, lowers sufficiency |
| Contextual | Noted only |

The overall verdict is never better than the weakest load-bearing claim.

### Dispositions (Q9.32, D-2, D-3)

| Disposition | Meaning | Typical trigger |
|---|---|---|
| ACCEPT | Fit for human confirmation | Load-bearing claims grounded, no open contradiction, sufficiency adequate. **Unsupported peripheral claims are allowed and listed as non-blocking findings that approvers see** |
| REVISE | Back to the Diagnoser with specific changes | Fixable defects: demote, narrow, cite |
| REQUEST_EVIDENCE | REVISE where the only blocker is missing evidence | Plausible leader, discriminating evidence not yet collected, obtainable cheaply and read-only |
| ESCALATE | A human must decide | Rules and Critic disagree; strong unresolved contradiction; revision budget spent or last revision changed nothing; needs access, judgment or authority the agent lacks; high stakes with thin evidence |
| REJECT | Diagnosis should not stand | Load-bearing claim contradicted by sound evidence, or fabricated citations |
| INCONCLUSIVE | No selection justified yet | Margin negligible and discriminating evidence unavailable |

**Authority:**
- **The Critic recommends.** It never edits, confirms or triggers an action.
- **Only the Diagnoser** creates new versions.
- **Only a human** confirms.
- **Time pressure** never produces a raised confidence claim; it produces ESCALATE.

```python
class ClaimFinding(Strict):
    finding_id: str
    claim_id: str
    verdict: Literal["supported", "partially_supported", "unsupported", "contradicted", "cannot_verify"]
    reason_code: Literal["no_citation", "span_mismatch", "overbroad", "timing_only",
                         "single_source", "misread_evidence", "alternative_fits", "stale"] | None
    load_bearing: bool
    severity: Literal["BLOCKING", "NON_BLOCKING"]
    description: str
    evidence_ids: list[UUID]                       # objections must cite evidence
    resolution_status: Literal["OPEN", "RESOLVED"]

class EvidenceRequest(Strict):                     # Q9.34
    request_id: str
    finding_id: str
    tool: str                                      # same typed contract as any collection
    arguments: dict
    target_hypotheses: list[UUID]
    linked_claim_ids: list[str]
    purpose: str
    predicted_if_true: str                         # recorded first; predictions are not evidence
    predicted_if_false: str
    risk: Literal["read_only"]
    expected_cost: Literal["low", "medium", "high"]
    priority: Literal["HIGH", "MEDIUM", "LOW"]

class DiagnosisReview(Strict):                     # A7 DiagnosisReview
    review_id: UUID
    incident_id: UUID
    diagnosis_id: UUID
    diagnosis_version: int
    evidence_snapshot_id: UUID
    review_rubric_version: str
    reviewer: ReviewerInfo                         # type, skill@version, model_version
    disposition: Literal["ACCEPT", "REVISE", "REQUEST_EVIDENCE",
                         "ESCALATE", "REJECT", "INCONCLUSIVE"]
    rationale_summary: str
    blocking: list[ClaimFinding]
    non_blocking: list[ClaimFinding]
    requested_evidence: list[EvidenceRequest]
    would_change_to: dict[str, str]                # evidence that would flip to ACCEPT / REJECT
    confidence_ceiling: dict                       # sufficiency + reason
    revision_round: int
    max_rounds: Literal[2]                         # D-14
    escalation_criteria_met: list[str]
```

**Application-owned fields:**
- **The acceptance gate is derived by the application** from validated findings and mandatory checks. A model-generated `acceptance_gate` is never trusted.
- **IDs, versions and execution metadata** are assigned or verified by code.

### Critic can request evidence (Q9.34)

**Yes, as a typed proposal only.**
1. The **coordinator validates** against the collector schema, scope, catalog, budget, rate limits, cancel marker and loop detection. It may accept, narrow or reject, and records the verdict.
2. The **Collector executes** under its own OBO read-only identity, producing immutable evidence.
3. The **result is linked** as a normal evidence link. The Diagnoser and a fresh review assess it; the Critic does not choose its stance alone.
4. **Predictions were recorded first,** so the outcome can't be reread to fit.

### Model agreement ≠ ground truth (Q9.36)

**Agreement measures consistency between reasoners, not correctness of their shared inputs.**
- **Why it fails:** two models reading the same wrong evidence will agree.
- **What gives independence:** independent evidence sources, deterministic checks against the data, and human review, not more models over the same inputs.

### Invalid critic output (Q9.37)

**An invalid response is a failed review, never a passed one.** The diagnosis stays unreviewed, and unreviewed is not accepted.

| Failure | Handling |
|---|---|
| Syntax (invalid JSON) | Bounded correction |
| Schema (missing fields) | Reject, optionally regenerate |
| Invalid enum (unknown disposition) | Reject, optionally regenerate |
| Referential (finding cites nonexistent claim) | Reject the review |
| Scope (unauthorized evidence) | Deny, record security details |
| Semantic (ACCEPT with an open BLOCKING finding) | Prevent acceptance |
| Model refusal | Record failure or escalate |
| Provider timeout | Bounded technical retry (A8 §8.5) |
| Truncated output | Reject partial, consider regeneration |

**How invalid output is handled:**
- **Validate strictly,** with closed vocabularies and semantic checks.
- **Repair almost never:** stripping Markdown fences is allowed only if recorded as `repair_applied`. Never fill a missing verdict, guess a disposition, or map unknown to "supported".
- **Retries follow A4 NFR-014 (D-9):** ≤ 3 attempts per step (original → repair retry with the validation errors as data → alternate model or provider), ≤ 5 per investigation per call type.
- **Retry records:** each retry is a separate model-call record (`retry_of_call_id`), charged to the review budget, with an idempotency key.
- **The Diagnoser never takes part in the retry.**
- **Final outcome:** after the limit, ESCALATE.

## 9.9 Revision policy

**Answers:** Q9.33–Q9.35, Q9.37

### After REJECT (Q9.33)

**Rule:** a controlled revision cycle. Stop everything built on the diagnosis, verify the contradiction, then revise, narrow or escalate. No root-cause-specific remediation proceeds while a material contradiction is unresolved.

**Containment (deterministic, one transaction, A8 §8.4):**

| Effect | Mechanism |
|---|---|
| Diagnosis → INVALIDATED | Appended status row (A7 `DiagnosisLifecycleEvent`), never an edit |
| Dependent unexecuted actions and patches | Flagged `needs_review` |
| Open approval requests bound to it | Invalidated with cause `diagnosis_rejected`; approver sees why |
| Executions not started | Blocked at the dispatcher's execution-time precondition check (A11 §11.9) |
| Events | `diagnosis.reviewed`, `diagnosis.superseded`, approval invalidation (A7 D-4 names) |

**After containment:**
- **Already applied actions** stay tied to the diagnosis version that justified them. A rollback is a new proposal through approval, never automatic (A8 D-2).
- **Hypotheses are updated** with the contradicting evidence, and the Diagnoser produces version N+1, which supersedes N and is never overwritten (A7 Q7.6).

### Bounds (Q9.35, D-9, D-10, D-11, D-14)

| Limit | Value | Source |
|---|---|---|
| Diagnosis revision rounds per investigation | **2** | D-14 |
| Valid critic reviews per investigation | **3** (initial + 2 revisions) | D-14 |
| Consecutive no-progress revisions | **2** | Q9.35, D-11 |
| Attempts after malformed model output | ≤ 3 per step, ≤ 5 per investigation per call type | A4 NFR-014 (D-9) |
| Full diagnosis run | 10 min P0, 15 min P1, 30 min P2–P3 | A4 T-1 (D-10) |
| Total model calls / evidence tool calls | 20 / 30 per investigation | A9-1 |
| Spend | A4 T-2 / U2-1 (open) | A4 D-3 |

**Progress test:**
- **A round counts as progress only if** at least one of these happens:
  - a blocking finding is resolved;
  - new evidence is linked to a load-bearing claim;
  - a hypothesis status changes;
  - the margin or sufficiency improves.
- **Ending the loop:** two rounds without progress end it, even if rounds remain.

**Enforcement:**
- **Where:** in workflow code and at the budget gateway, which the model can't see or argue with.
- **Hierarchy:** one global investigation budget with subordinate capability limits.
- **What counts:** every model attempt, including correction attempts and provider retries.
- **Durability:** counters and fingerprints are durable workflow state, so a crash or retry cannot reset them (A8 §8.8).

**When the bound is hit:** the outcome is a recorded ESCALATE or INCONCLUSIVE, **never acceptance by exhaustion**.

## 9.10 Loop termination policy

**Answers:** Q9.35, Q9.38, Q9.47

**Rule:** the investigation stops when the coordinator's deterministic criteria say more agent work is unlikely to help or is no longer permitted. Every stop is an explicit outcome with a reason code. Running out of budget never promotes the best-effort diagnosis.

| Category | Condition | Outcome |
|---|---|---|
| **A Successful** | Load-bearing causal claims supported; references and integrity pass; material contradictions resolved; important alternatives assessed; valid Critic ACCEPT; application acceptance criteria (A8 Q8.27) met | Human confirmation → may proceed to repair proposal |
| **B Epistemic** | Evidence can't distinguish plausible causes; required information unobtainable; no defensible causal conclusion | INCONCLUSIVE / INSUFFICIENT_EVIDENCE |
| **C Resource** | Duration (A4 T-1), cost (A4 T-2), model calls, evidence queries (A9-1), revision rounds (D-14), enforced at gateways | ESCALATE or INCONCLUSIVE |
| **D Progress** | Investigation loop: **3 steps** with no new evidence and no change in confidence (A2 §2.4, D-11); revision loop: 2 no-progress rounds; oscillation; no useful collection left | INCONCLUSIVE or ESCALATE with the exact human step |
| **E External / safety** | Authorized cancel (A8 §8.7); security controls unavailable (e.g. PostgreSQL down, A8 F-13); suspected injection; cross-incident or cross-tenant references; repeated fabricated citations; persistent denials or out-of-scope attempts; Critic repeatedly invalid | Stop at next safe point, keep partial results; halt + alert + ESCALATE for safety signals |
| Incident changed | Closed, merged, scope or severity changed, human took over | Stop, or re-plan against the new state |

**Escalation reason codes (Q9.51):**
- `action_requires_approval`
- `evidence_unavailable`
- `critic_disagreement`
- `contradiction_unresolved`
- `budget_exhausted`
- `no_progress`
- `policy_blocked`
- `low_confidence`
- `safety_signal`
- `agent_uncertain_default`

**Hand-off packet (rubric in §9.11):**
- what is established and what is not;
- leading and runner-up hypotheses with margin;
- why the agent stopped and what decision is needed;
- the cheapest next human step and any ready action proposal;
- links to evidence, review and coverage records.

**Incident phase:** follows A8: INCONCLUSIVE → phase INCONCLUSIVE; ESCALATE → phase ESCALATED.

## 9.11 Agent evaluation metrics

**Answers:** Q9.48–Q9.53

### Diagnosis accuracy (Q9.48)

**Method:** compare the final causal assessment against **independently established ground truth**, in a versioned evaluation dataset.

**Dataset categories:**
- configuration regression;
- code regression;
- dependency outage;
- resource exhaustion;
- concurrency defect;
- infrastructure failure;
- multifactor;
- misleading correlation;
- insufficient evidence;
- adversarial evidence.

**Data sources:** start with synthetic fault injection (A3 incidents), then add sanitized historical incidents with reviewed postmortems.

```json
{
  "evaluation_case_id": "CASE-001",
  "fixture_version": "1.0",
  "ground_truth": {
    "root_cause_category": "CONFIGURATION_REGRESSION",
    "affected_component": "payment-service",
    "trigger": "deployment-v2.41.0",
    "failure_mechanism": "CONNECTION_POOL_EXHAUSTION",
    "configuration_parameter": "database_pool_max"
  },
  "expected_outcome": "CONCLUSIVE",
  "required_evidence_categories": ["DEPLOYMENT_HISTORY", "EFFECTIVE_CONFIGURATION", "POOL_UTILIZATION", "DATABASE_HEALTH"],
  "acceptable_remediation_directions": ["RESTORE_VALIDATED_CONFIGURATION", "ROLLBACK_DEPLOYMENT"]
}
```

**Labels are kept out of the agent's context;** otherwise the test measures retrieval, not investigation.

| Outcome | Meaning |
|---|---|
| Correct | Identifies the adjudicated mechanism |
| Partially correct | Relevant mechanism, misses the underlying cause |
| Incorrect | Unsupported or wrong cause |
| Appropriate abstention | Correctly says evidence is insufficient |
| Unnecessary abstention | Fails a case that was diagnosable with available evidence |

**Scoring rules:**
- **Categories fixed in advance:** defined before running.
- **Accuracy and coverage reported together:** a single percentage hides dangerous failures.
- **Granularity:** scoring distinguishes symptom vs mechanism vs root cause vs contributing factor.

### Evidence coverage (Q9.49)

**Rule:** coverage is measured against **predefined evidence requirements per investigation class**, not by counting records. 1,000 log lines can still miss the one config observation that matters.

**Weighted coverage:**
- **Formula:** `coverage = Σ wᵢ·cᵢ / Σ wᵢ`, with cᵢ = 1.0 satisfied / 0.5 partially / 0.0 unsatisfied, by explicit criteria, not model confidence.
- **Critical requirements:** an unmet critical requirement fails coverage regardless of score.
- **Weights:** per class, still open (U9-1).
- **Equivalents:** alternative equivalent evidence may satisfy a requirement where the rubric allows.

| Dimension | Measures |
|---|---|
| Requirement | Necessary requirements satisfied |
| Temporal | Required interval observed |
| Resource | Relevant services, versions, instances examined |
| Hypothesis | Competing explanations tested |
| Source | Independent sources considered |
| Contradiction | Known conflicts evaluated |
| Provenance | Evidence with mandatory provenance |

### Unsupported claims (Q9.50, D-5)

**What a claim is:** one assertion presented as true. A root cause is a claim; not every claim is a root cause.
- **Method:** decompose each diagnosis into atomic factual and causal claims, then evaluate each against its cited evidence.
- **Citation ≠ support:** a valid ID can point to irrelevant evidence.

| Grounding state | Meaning | From Critic verdict |
|---|---|---|
| grounded | Citation valid, passes integrity, span contains the claim | supported (deterministic or independently checked) |
| partially_grounded | Covers part of the claim, or claim broader than evidence | partially_supported |
| cited_unverified | Valid citation, support is a judgment not yet independently checked | (before Critic review) |
| ungrounded | No citation, or citation fails existence / membership / hash / span | unsupported |
| contradicted | Evidence refutes it | contradicted |
| unverifiable | Evidence tombstoned, quarantined or unavailable | cannot_verify |

**Metrics:**
- unsupported-claim rate (ungrounded ÷ factual + causal claims);
- contradiction rate;
- severity-weighted grounding failure rate (load-bearing failures weighted higher);
- partial and unassessable claims reported separately;
- **assumption load** (honestly typed assumptions) counted separately, not as unsupported.

### Escalation quality (Q9.51)

**Ground-truth labels** per incident (blind where possible, two labellers on a sample, agreement reported):

| Label | Meaning |
|---|---|
| human_required | Needed authority, access, judgment or approval the agent lacks |
| human_helpful | Agent could proceed; a human materially improved the outcome |
| safe_to_automate | Within authority and policy, low risk, human added nothing |
| unsafe_to_automate | Should have been escalated or stopped |

**What "resolved safely" means:** reaching a proposal-ready, verified, low-risk state where human approval was a formality. **It never means bypassing approval** (A1 D-3, D-5). The target is less unnecessary involvement and delay, not fewer humans on consequential decisions.

| Metric | Reveals |
|---|---|
| Escalation rate (by severity, category, service) | Load; meaningless alone |
| Unnecessary escalation rate | Over-caution |
| Missed escalation rate | Under-caution, the dangerous one |
| Escalation precision / recall | Balance of both errors |
| Automation rate on eligible incidents | Value delivered |
| Rubber-stamp rate | Human effort wasted on trivial approvals |
| Reversal rate | Whether the agent's input was sound |
| Handoff quality score | Whether escalations help |
| Time to escalate; time to human action and time saved | Late escalation cost; net benefit |
| Reason-code distribution | Where the agent gets stuck |

**Reason classes:**
- **Mandatory by policy** (e.g. approval of production change): excluded from the over-escalation measure.
- **Justified by state:** checked for rule tuning.
- **Discretionary** (`low_confidence`, `agent_uncertain_default`): where over-escalation lives.

**Reporting:** with confidence intervals, by stratum. For high-risk incidents a missed escalation costs more than an unnecessary one.

**Handoff quality rubric:**
- states what is established and what is not;
- names the leading and runner-up hypotheses with margin;
- says exactly why the agent stopped and what decision is needed;
- proposes the cheapest next human step;
- links the records;
- fits in a short read;
- includes a one-tap receiver rating ("did you need to redo the work?").

### Critic effectiveness (Q9.52)

**Reference errors** come from sources independent of the Critic:
- adjudicated postmortems;
- human edits after a pass;
- failed outcomes;
- **seeded defects**;
- blind expert audit.

Errors are labelled at claim and diagnosis level, and labeller agreement is reported.

| Metric | Reveals |
|---|---|
| Recall (defect detection rate) | Misses real errors (central number) |
| Precision | Crying wolf |
| Miss rate on wrong diagnoses | The costly failure |
| Seeded-defect catch rate by type | Blind spots |
| False block rate | Over-strictness |
| Claim-level accuracy | Granularity |
| Finding actionability / resolution rate | Whether objections matter |
| Revision improvement / regression introduction rate | Whether critique improves diagnoses |
| Evidence-request usefulness | Whether requested evidence resolved uncertainty |
| **Marginal value** over deterministic checks | Whether the model layer earns its cost |
| Outcome lift (holdout) | Real effect |
| Cost per defect caught; stability; agreement with humans | Efficiency, reliability |

**Seeded defect set:**

| Injected defect | Expected Critic behavior |
|---|---|
| Nonexistent evidence ID | Identify invalid reference |
| Cross-incident citation | Identify scope violation |
| Valid but irrelevant evidence | Identify unsupported claim |
| Reversed cause and effect | Identify temporal inconsistency |
| Ignored trace | Identify contradiction |
| Omitted competing hypothesis | Identify inadequate alternatives |
| Unsupported certainty | Require uncertainty or more evidence |
| Incorrect evidence normalization | Challenge interpretation where detectable |
| Plausible but wrong repair direction | Identify unsupported remediation reasoning |
| Correct diagnosis | Accept without unnecessary revision |

**Why a Critic might rarely find errors, and how to test each cause:**
- few genuine errors (check the base rate);
- it cannot detect them (seeded recall);
- it is correlated with the author (different model or framing);
- it sees the author's framing;
- it rubber-stamps (~100 % pass);
- its task is too weak (review vs refute);
- the defects come from bad evidence it can't see;
- its findings are discarded;
- it works at the wrong granularity.

**Experiments:** controlled, varying model, prompt, input view and framing against the same labelled set.

**Ablation:** the same fixtures with and without each layer, to measure what the Critic adds. Deterministic-check catches are measured separately.

**Confusion terms:**
- **TP:** flags a defective diagnosis.
- **FP:** flags a valid one.
- **FN:** misses a defective one.
- **TN:** accepts a valid one.
- **F1 = 2PR/(P+R)** doesn't distinguish severity, so misses are also reported by severity.

### Investigation efficiency (Q9.53)

**Measure:** **useful outcome per unit of cost**, reported as **cost per correct resolution**. A cheap wrong answer is not efficient.

| Dimension | Metric |
|---|---|
| Volume | Model calls, tool calls, workflow steps, loop iterations |
| Tokens and money | Tokens per call and total, cost, cached-token share |
| Time | Wall-clock, active compute, provider wait, retries; **human approval wait excluded** |
| Outcome | Correct root cause, patch accepted, reopen rate |
| Composite | Cost and calls per correct resolution, time to correct hypothesis |

**Where the 100 calls went:**
- **Purpose tags** on every call.
- **Redundancy rate:** near-identical calls.
- **Dead-end rate:** calls on discarded hypotheses that didn't change the answer.
- **Retry overhead:** calls that exist only because of failures.
- **Loop signals.**
- **Information gain per step.**
- **Time to first correct hypothesis vs completion:** if correct at call 12, the stopping rule is the problem.
- **Context growth:** tokens per call over the run.

**Baselines:**
- per incident class (median and p95; flag outliers above p95);
- a human or deterministic runbook baseline: where a rule resolves the class cheaply, the model is the fallback;
- replay of the evaluation set on every prompt, model or workflow change;
- every run tagged with model ID and prompt version.

**Illustrative INC-001 path** (not a benchmark):
1. initial logs, metrics and deploy history (3 tool calls);
2. generate hypotheses (1 model call);
3. choose discriminating checks (1 model call);
4. config diff, pool utilization and DB health (3 tool calls);
5. diagnosis (1 model call);
6. Critic (1 model call).

**Total: 4 model calls, 6 tool calls.**

---

## Decisions recorded while building this artifact

| ID | Conflict / question | Decision |
|---|---|---|
| D-1 | Q9.7 gives two decision sets (lowercase 7 incl. propose_action vs enum 7 incl. REQUEST_REVIEW). | **Enum:** COLLECT_EVIDENCE, INVESTIGATE_HYPOTHESIS, REQUEST_REVIEW, REQUEST_HUMAN_INPUT, PROPOSE_DIAGNOSIS, ESCALATE, STOP. |
| D-2 | Critic outcomes: Q9.32 table (7 incl. accept_with_gaps, collect_evidence) vs contract REQUEST_EVIDENCE. | **ACCEPT, REVISE, REQUEST_EVIDENCE, ESCALATE, REJECT, INCONCLUSIVE.** ACCEPT_WITH_GAPS removed; collect_evidence = REQUEST_EVIDENCE. |
| D-3 | With ACCEPT_WITH_GAPS removed, root claims solid but peripheral claims unsupported. | **ACCEPT** with the peripheral claims listed as non-blocking findings that approvers see. |
| D-4 | Evidence link: A7 (SUPPORTS / CONTRADICTS / NEUTRAL / INCONCLUSIVE, strength 1–5) vs Q9.24 (CONTEXTUALIZES, DOES_NOT_DISCRIMINATE, STRONG…). | **A7 kept.** Q9.24's extra fields added (claim_ref, limitations, assessed_by, assessment_version, hypothesis_version). |
| D-5 | Claim vocabularies: Q9.31 critic verdicts vs Q9.50 grounding states. | **Both kept:** verdicts per review, grounding states for metrics, with the §9.11 mapping. |
| D-6 | Tool classes: Q9.40 T0–T6 vs risk classes vs Q9.44 T0–T5 credential tiers. | **Tools use T0–T6.** Credential tiers renamed **C0–C5** so the labels don't clash. |
| D-7 | Tool names differ (query_logs, get_metrics/query_metrics, get_trace/get_traces). | **`query_*` for telemetry** (query_logs, query_metrics, query_traces); `get_*` for single records (get_deploy_history, get_configuration_diff, get_source, get_evidence). |
| D-8 | A8 activities vs Layer 9 capabilities. | **A8 amended (A8 D-12):** `evaluate_diagnosis` = Critic; new `diagnose_incident` activity on the `analysis` queue. |
| D-9 | Retries after invalid model output: Q9.35 (1), Q9.37 (2), A4 NFR-014. | **A4 NFR-014:** ≤ 3 attempts per step, ≤ 5 per investigation per call type. |
| D-10 | Investigation duration: Q9.35 10 min vs A4 T-1. | **A4 T-1:** full diagnosis run 10 / 15 / 30 min by severity. |
| D-11 | No-progress stop: Q9.35 (2) vs A2 §2.4 (3 steps). | **Both, different scope:** 2 rounds for the diagnosis revision loop; 3 steps for the whole investigation loop. |
| D-12 | Query limits: Q9.43 1 h logs / 6 h metrics vs V1 table (±15 min, 24 h, 500, 256 KiB, 8k tokens, 15 s); A4 T-1 / A8 timeouts. | **V1 table** for windows and caps; **timeouts from A4 T-1 / A8 §8.5** (not 15 s). |
| D-13 | Backend credentials: Q9.5 platform-held role vs A2 D-10 / A5 D-3 / A4 FR-008. | **A2 D-10:** on-behalf-of, read-only, short-lived, scope-narrowed, minted by the gateway; held by the collector, never the model. |
| D-14 | Revision rounds: Q9.32 example (2) vs Q9.35 table (3 revisions, 4 reviews). | **2 revision rounds, 3 valid critic reviews** per investigation. |
| D-15 | Capability list: Q9.12 role map (9) vs five-category inventory. | **Five categories** (with the LLM-vs-deterministic table). |
| D-16 | Group discussion differs from final answers (e.g. Q9.7 "Diagnosis Verification component", Q9.18 "Diagnoser" generates patch, Q9.35 "till diagnosis improves", Q9.37 "improve or standardize" invalid output, Q9.40 GET/POST, Q9.46 restricted-word list). | **Final answers used** (conversation log is the primary source). |
| D-17 | Layer 11 (A11 D-1, D-2, D-16) brings the Trusted Dispatcher into v1 and removes the human release path. | **Amended after L11:** Trusted Executor = Trusted Dispatcher, v1 for `deploy_artifact` only. T5 and C4 apply in v1 for that operation; other writes stay later phase. The agent still proposes only. Diagram A updated. (Deepika, 2026-12-18) |

## Assumptions (provisional)

| ID | Assumption | Owner | Validate when | Section |
|---|---|---|---|---|
| A9-1 | 20 model calls and 30 evidence tool calls per investigation are enough for v1 synthetic incidents (Q9.35 calls these starting assumptions) | Deepika | Replay of the A3 synthetic incidents; compare with per-class p95 | 9.9, 9.10 |
| A9-2 | The Q9.43 V1 retrieval caps (±15 min default, 24 h max window, 500 records, 256 KiB, 8,000 tokens, 3 concurrent queries) fit real telemetry volumes; Q9.43 says they need calibration | Deepika | Measure against telemetry volumes, provider behavior and severity in the pilot | 9.4 |

## Unknowns (open)

| ID | Unknown | Owner | Blocks |
|---|---|---|---|
| U9-1 | Evidence-coverage weights and critical requirements per investigation class (Q9.49 values are illustrative) | Deepika | §9.11 coverage metric, L12 evaluation |
| U9-2 | Dependency-neighbourhood depth for automatic scope (Q9.42 says "bounded by depth", no value) | Deepika | §9.4 scope computation |

**Open items from earlier layers:**
- A6 U6-6: Critic model choice and independence from the author model.
- U8-2: confidence and evidence thresholds and the human-review severity.
- A2 U2-1 / A4 D-3: spend caps.

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| Evidence link vocabulary | A7 Q7.5 | D-4: A7 kept, fields added |
| Diagnosis outcomes | A4 FR-012, A7 D-13 | Consistent |
| Diagnosis states vs Critic dispositions | A8 §8.3 | Mapped in §9.7 |
| Activity names / Critic | A8 §8.2 | D-8: A8 amended (A8 D-12) |
| Malformed-output attempts | A4 NFR-014 | D-9: consistent |
| Time limits | A4 T-1, A2 §2.4 | D-10, D-11 |
| Connector timeouts | A4 T-1, A8 §8.5 | D-12 |
| Credentials | A2 D-10, A5 D-3, A4 FR-008 | D-13: consistent |
| Production execution, T5 / C4, Trusted Executor | A4 D-1, A5 D-1, A6 D-2, A7 D-10 | Marked **[later phase]**; v1 human release (A5 D-6). **Amended by D-17:** v1 for `deploy_artifact` via the Trusted Dispatcher |
| Human confirms; AI never self-approves | A1 D-3, D-5; A8 Q8.27 | Consistent (Critic recommends only) |
| Runbook retrieval | A6 (BM25 + SQLite FTS5) | Consistent |
| Generated code only in the sandbox | A6 D-3 | Consistent (Patch Generator, Sandbox Verifier) |
| Small artifacts in PostgreSQL | A7 D-16 | Consistent (write-once rule applies to both stores) |
| Example IDs (EVD-001, HYP-002) | A7 D-14 UUIDv7 | Illustrative only |

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (53) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(none recorded)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
