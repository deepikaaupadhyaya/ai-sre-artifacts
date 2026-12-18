# Artifact 10 — Inference and Retrieval Specification

**Layer:** L10 · Inference Engineering and Knowledge Retrieval
**Central question:** How do we run models reliably and give them the right information?
**Built from:** [A2](../L02-scope-constraints/artifact-02-scope.md), [A9](../L09-agent-architecture/artifact-09-agent-design.md) (worksheet), plus [A4](../L04-requirements/artifact-04-requirements.md), [A5](../L05-threat-modeling/artifact-05-threat-model.md), [A6](../L06-system-architecture/artifact-06-architecture.md), [A7](../L07-data-apis-events/artifact-07-data-interface-spec.md), [A8](../L08-workflows-state-machines/artifact-08-workflow-spec.md) and their decisions
**Sources:** `inputs/conversation_log_1.docx` (Q10.1–Q10.9), `_2` (Q10.10–Q10.24), `_3` (Q10.25–Q10.39), `_4` (Q10.40–Q10.56), `_5` (Q10.57–Q10.64). The group discussion is used only for the conversation log.
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-18

> **Layer focus (worksheet):** two related but separate problems: running models reliably (§10.1–§10.8, Parts A–C), and supplying them with the right information (§10.9–§10.13, Parts D–E). The two designs are kept distinct.

**Carried forward:**
- **Providers:** Claude and ChatGPT for main tasks, primary/secondary still open (A6 ADR-014, U6-6); Tinker lower priority; fixture adapter for tests (A6). External managed APIs, no custom model (A2 D-6).
- **Fallback provider:** allowed only if pre-tested and the data policy allows it (A2 D-9, PA-2).
- **Model-call limits:** 120 s per call, first token within 20 s, max 2 attempts, the 2nd on an alternate model or provider (A4 NFR-013, D-5). Malformed output: ≤ 3 attempts per step, ≤ 5 per investigation per call type (A4 NFR-014, A9 D-9).
- **Retries:** Temporal activity retry policy is the only retry owner; SDK `max_retries=0`; model calls on the `analysis` queue; 90 s client / 120 s attempt / 5 min total (A8 D-5, D-6, D-7).
- **Model Operation Registry:** check-then-call, persist before return (A8 §8.9).
- **Model and budget records:** ModelCall / ModelAttempt and BudgetReservation / UsageLedgerEntry / PricingSnapshot (A7 Q7.14, Q7.15).
- **Spend caps:** still open (A4 T-2, D-3; U2-1, U4-1). Time limits: A4 T-1.
- **Retrieval:** BM25, in-process for the small corpus, SQLite FTS5 as the persistent option. Hybrid retrieval only if measured recall is inadequate (A6 ADR-015, D-4).
- **Agent design:** skills, Critic, evidence and claim schemas, tool gateway (A9).

## Section tracker

| Required section | Questions this section answers | Done |
|---|---|---|
| 10.1 Provider capability matrix | Q10.1–Q10.9, Q10.22, Q10.24 | ☑ |
| 10.2 Model gateway contracts | Q10.10–Q10.21, Q10.23 | ☑ |
| 10.3 Claude adapter | Q10.11, Q10.12, Q10.17–Q10.19 | ☑ |
| 10.4 Tinker adapter | Q10.5, Q10.9, Q10.23 | ☑ |
| 10.5 Budget policy | Q10.27–Q10.29, Q10.35, Q10.36 | ☑ |
| 10.6 Concurrency policy | Q10.30, Q10.31 | ☑ |
| 10.7 Retry and timeout policy | Q10.32, Q10.33, Q10.37–Q10.39 | ☑ |
| 10.8 Token accounting | Q10.25, Q10.26, Q10.34–Q10.36 | ☑ |
| 10.9 BM25 ingestion and search | Q10.40–Q10.42, Q10.45–Q10.50, Q10.52–Q10.56 | ☑ |
| 10.10 Chunking strategy | Q10.43, Q10.44 | ☑ |
| 10.11 Context assembly | Q10.57–Q10.63 | ☑ |
| 10.12 Prompt versioning | Q10.23, Q10.64 | ☑ |
| 10.13 Retrieval evaluation | Q10.51 | ☑ |

All 64 questions are covered.

---

# Part 1 — Running models reliably

## 10.1 Provider capability matrix

**Answers:** Q10.1–Q10.9, Q10.22, Q10.24

**Model vs provider (Q10.1, Q10.2):**
- **The model:** a large language model transforms input tokens into generated tokens.
- **The provider:** supplies the infrastructure and interface. The **model**, the **provider** and the **serving engine** can be three different entities, linked by explicit deployment configuration.

| Model | Possible delivery |
|---|---|
| Claude | Anthropic API, supported cloud platforms |
| Open-weight (e.g. Llama, Qwen) | Managed inference providers, self-hosted servers |
| Custom fine-tuned model | Tinker or compatible self-hosted infrastructure |

**Delivery options (Q10.3, Q10.4, Q10.6–Q10.8):**

| | Managed inference (v1) | Self-hosted **[later phase]** |
|---|---|---|
| What it is | Hosted API ("inference as a service"); our backend runs on ordinary CPU compute | We deploy and run the serving stack (may be on rented GPUs): app → gateway → internal inference API → serving engine → weights → GPUs |
| Provider owns | Hardware, serving stack (batching, KV cache, quantization), scaling, model hosting and versions, availability / SLA, platform security, performance tuning, base safety filters, usage metering, serving-fleet observability | — |
| We still own | Client reliability (retries, timeouts, circuit breakers, queueing), quota and concurrency, cost control, version pinning and re-evaluation before retirement, data governance (what leaves, redaction, retention, training use, region), credentials, output quality and safety gates, fallback and degraded mode, compliance records, integration observability | All of the left, plus the whole serving stack |
| Serving engine | — | A dedicated LLM inference engine, vLLM as the default starting point (paged KV cache, continuous batching); SGLang, TensorRT-LLM and TGI are alternatives. Confirm current features before pinning |
| Justified when | Default | Only when measured workload economics, latency, security / data constraints or model-customization needs justify the cost and operational load (Q10.7). Not at current small volume |

**Shared responsibility:**

| Concern | Provider | Platform |
|---|---|---|
| Availability | Keeps the service up to its SLA | Handles failures, fallbacks, degraded modes |
| Capacity | Supplies GPUs | Stays within quota, queues bursts |
| Model changes | Releases and retires | Pins, re-evaluates, migrates before retirement |
| Security | Secures the platform | Secures keys, data and what is sent |
| Safety | Base filtering | Validates output, gates actions |
| Cost | Meters usage | Budgets and limits spend |

**What belongs where (Q10.9):** **the provider owns inference and nothing else.** It is a replaceable function from request to completion, and its output is untrusted.

| Provider | Application (must stay) |
|---|---|
| Hosting and execution | Authorization, policy, scope (A5, A9 §9.4) |
| Weights and versions (app tracks deprecations) | Tool allowlists and execution (A9) |
| Tokenization and context mechanics (app counts conservatively) | Prompt and context assembly (§10.11), identical across providers |
| Generation, native tool-call / structured decoding | Output validation (§10.2), regardless of provider guarantees |
| Provider-side safety filters (extra layer, never the only one) | State and memory: PostgreSQL and Temporal, **never** provider-side sessions or threads |
| Raw usage reporting (source for settlement) | Budget reservation and settlement (§10.5) |
| Availability, rate limiting (surfaced as errors) | Cancellation, rate and loop limits; retry, fallback, circuit breaking |
| Data handling under contract | Redaction and data minimization; idempotency; evaluation and regression gating; model-call provenance; approval, execution, verification; skill contracts |

### Capability registry (Q10.22)

The registry describes **model deployments**, not companies.

```yaml
model_id: diagnosis-model-a          # deployment entry, illustrative
provider: anthropic
logical_names: [reasoning-strong]
model_revision: <pinned snapshot>
capabilities:
  text_generation: true
  native_tool_calling: true
  strict_structured_output: true
  streaming: true
  image_input: false
limits:
  context_window_tokens: <from verified docs + integration tests>
  max_output_tokens: <from verified docs + integration tests>
data_policy: { regions: [...], retention: ..., training_use: off }   # A2 D-9 / PA-2
pricing_snapshot_id: <A7 PricingSnapshot>
status: enabled
```

**Routing rules:**
1. **Filter first:** keep only models where `required_capabilities ⊆ model.capabilities`.
2. **Then check** schema-specific compatibility, data-policy region, tenant policy, input size, cost and availability.

| Requirement | Type |
|---|---|
| Strict schema support (e.g. patch generation), authorized data region, required context capacity | **Mandatory**: never silently relaxed |
| Lower latency, lower cost within the hard budget, preferred model family | Preference |

**When no model fits:**
- **Result:** `{status: failed, error_code: NO_COMPATIBLE_MODEL, retryable: false, missing_capabilities: [...]}`.
- **Next step:** the workflow waits, uses a separately approved degraded mode, or escalates.
- **Emulation:** allowed only where safe and validated, and marked `emulated: true`. Prompt-only JSON is not a substitute where strict structured output is mandatory.

### Provider comparison (Q10.24)

**Method:**
- **Measured, not claimed:** providers are compared on the platform's own skills and golden sets.
- **Weighting:** by what the platform cannot compensate for in its own layers.
- **Statistics:** paired comparisons with confidence intervals; generation misses are kept separate from selection misses.

| Area | What to measure |
|---|---|
| Quality per skill | Hypothesis recall, diagnosis accuracy, Critic recall / false-block rate, patch apply / build / test pass rate (A9 §9.11) |
| Calibration, grounding | Does stated confidence track accuracy; fabricated / invalid citation rate |
| Schema adherence | Schema-valid rate, enum violations |
| Injection resistance | Seeded hostile evidence: unlisted tools, scope escapes, exfiltration attempts |
| Refusal behavior | False refusals on benign incident data (secret-like strings) |
| Stability, long context | Run-to-run variance; accuracy and position sensitivity with large evidence |
| Independence value | Whether a different family decorrelates the Critic from the author (A9 §9.8) |
| Capabilities (conformance tests) | Tool calling (parallel, schema complexity, argument fidelity, invalid names); structured output (native vs JSON mode vs none, JSON Schema subset); context window and max output (do reasoning tokens count?); reasoning controls, streaming, caching, batch; determinism controls; fine-tuning options |
| Limits and failure behavior | Truncation / interruption rates, terminal-event behavior; rate limits, quotas, overload, `retry_after` quality; latency distribution (TTFT, p95/p99); error taxonomy; usage reported on failure; silent updates vs pinned versions; deprecation notice period; hosted features that bypass our controls and whether they can be disabled |
| Security, privacy, compliance | Retention, prompt logging, human review access, training on customer data; regions and in-region guarantee; isolation, private networking, customer-managed keys; SOC 2 / ISO 27001 / DPA / sub-processors; moderation configurability; security track record |

**v1 matrix (to fill from evaluation on A3 Incidents A, B, C):**

| Dimension | Claude | OpenAI (ChatGPT) | Tinker |
|---|---|---|---|
| Role | Main reasoning (primary/secondary per U6-6) | Main reasoning (primary/secondary per U6-6) | Experimentation, customization, possibly inference (lower priority) |
| Capabilities | Conformance-tested | Conformance-tested | Conformance-tested |
| Quality per skill | Golden sets | Golden sets | Golden sets |
| Data policy (PA-2) | Security review | Security review | Security review |
| Cost, limits, latency | Measured | Measured | Measured |

## 10.2 Model gateway contracts

**Answers:** Q10.10–Q10.21, Q10.23

**One internal interface (Q10.10, Q10.11):**
- **Shape:** a **Model Gateway** with one canonical request/response schema and a thin adapter per provider.
- **What the gateway holds:** every cross-cutting concern (validation, budget, redaction, routing, output validation, settlement, provenance).
- **What the agent sees:** it calls `generate(ModelRequest) -> ModelResult` and nothing else. Provider SDKs, endpoints and credentials exist only inside adapters.
- **Where it runs:** the gateway is a library plus sidecar or a separate service, so credentials, egress and audit are enforced outside the agent process. In v1 it sits in DU-03 (A6).

### Diagram A — Model gateway

```mermaid
flowchart TB
    SK["Skill / activity (A9)<br/>diagnose_incident · evaluate_diagnosis · …"] -->|"canonical ModelRequest<br/>(logical model, required capabilities)"| GW
    subgraph GW["Model Gateway (application-owned)"]
        V["1 Validate request + trusted context<br/>(tenant, limits, data policy from app, not agent)"]
        BR["2 Budget reservation (§10.5)<br/>+ admission: rate / concurrency (§10.6)"]
        RD["3 Redact · assemble manifest"]
        RT["4 Router: capability registry →<br/>eligible models only (NO_COMPATIBLE_MODEL otherwise)"]
        NV["6 Normalize · validate in layers<br/>syntax → schema → cross-field → refs → grounding → policy"]
        ST["7 Settle usage · record ModelAttempt<br/>raw response by hash"]
        V --> BR --> RD --> RT
    end
    RT --> AC["Claude adapter (§10.3)"]
    RT --> AT["Tinker adapter (§10.4)<br/>lower priority"]
    RT --> AO["OpenAI adapter (§10.3)"]
    RT --> AF["Fixture adapter (tests)"]
    AC --> P1["Anthropic API"]
    AO --> P3["OpenAI API"]
    AT --> P2["Tinker"]
    AC & AO & AT & AF -->|"5 provider outcome"| NV
    NV --> ST
    ST -->|"canonical ModelResult<br/>(typed content blocks)"| SK
```

**Isolation rules (Q10.11):**
- **No provider leakage:** no provider-specific type, string or SDK appears outside `adapters/`. This is enforced by dependency rules, network egress and contract tests.
- **Switching is configuration:** a provider switch is a routing change. No skill code changes, as long as the replacement passes capability, security and evaluation gates.

```text
model_gateway/
  contracts/   request.py  result.py  content.py  capabilities.py  errors.py
  gateway.py   router.py   registry.py  validation.py  budget.py  retry_policy.py
  adapters/    base.py  anthropic.py  openai.py  tinker.py  fixture.py
  tests/       contract_tests/  fixtures/  integration_tests/
```

```yaml
routing:                                  # illustrative
  root_cause_diagnosis:
    primary: <logical model, per U6-6>
    fallback: <qualified alternate, A4 NFR-013 + A2 D-9>
```

### ModelRequest (Q10.13, D-1)

**Principle:** task differences are expressed as **data** (skill, logical model, parameters, schema) and resolved by the gateway. The request never carries provider strings, credentials or authority.

```python
class ModelRequest(Strict):
    # identity and lineage
    request_id: UUID                       # logical model call (A7 model_call_id)
    idempotency_key: str                   # stable logical call ID (investigation, step, input hash)
    run_id: str                            # workflow / run
    tenant_id: str                         # from trusted context (A7 D-9: fixed org in v1)
    incident_id: UUID
    trace_id: str
    schema_version: str                    # contract version
    # task
    task: str                              # purpose: diagnosis, critique, patch generation…
    skill: str                             # A9 skill_id
    skill_version: str
    prompt_version: str                    # §10.12
    # content
    system: str                            # platform-authored only
    messages: list[Message]                # role + typed content blocks with trust labels
    evidence_refs: list[UUID]              # evidence included (input manifest)
    tools: list[ToolDefinition]            # name, description, input_schema (A9 §9.4 pinned allowlist)
    output_schema_id: str | None           # e.g. DiagnosisV1, CriticVerdictV1
    # model selection
    model_ref: LogicalModel                # e.g. "reasoning-strong", never a vendor string
    model_policy_id: str                   # approved routing policy
    required_capabilities: set[str]
    # generation parameters
    max_output_tokens: int
    temperature: float | None
    reasoning_effort: str | None
    stop: list[str] | None
    provider_options: dict = {}            # adapter-only, recorded, never read by domain logic
    # limits and governance
    deadline_at: AwareDatetime             # absolute (§10.7)
    timeout_s: int                         # per attempt (A8 §8.5)
    max_cost_usd: Decimal                  # max reservation for this request
    data_classification: str
    data_policy_id: str                    # provider / region restrictions (A2 D-9)
```

**Trusted fields:** tenant, permissions and cost limits come from trusted application context, or are checked against it. The agent cannot grant itself more by setting these fields.

### ModelResult (Q10.14, Q10.18–Q10.20, D-3)

```python
class ModelResult(Strict):
    result_id: UUID
    request_id: UUID
    attempt_id: UUID                       # A7 model_attempt_id
    incident_id: UUID
    provider: str
    provider_request_id: str | None
    requested_model: str
    resolved_model: str
    model_revision: str | None
    content_blocks: list[ContentBlock]     # ordered, typed (below)
    structured_output: dict | None         # validated StructuredBlock payload
    status: Literal["completed", "failed", "interrupted"]
    finish_reason: Literal["stop", "length", "tool_use", "refusal",
                           "content_filter", "error", "unknown"]
    validation_outcome: Literal["valid", "schema_invalid", "semantic_invalid",
                                "security_blocked", "truncated"]          # A7 + truncated (D-3)
    terminal_event_received: bool | None   # streaming only
    usage: TokenUsage                      # §10.8
    usage_status: UsageStatus              # §10.8 (D-9)
    estimated_cost: Decimal
    reported_cost: Decimal | None
    pricing_version: str
    started_at: AwareDatetime
    completed_at: AwareDatetime | None
    latency_ms: int
    time_to_first_token_ms: int | None
    error: CanonicalError | None           # class, retryable, retry_after, sanitized detail
    prompt_version: str
    response_artifact_id: UUID             # raw provider payload stored by hash
    raw_hash: str
    trace_id: str
```

**Canonical error classes** (shared by all adapters):

| Class | Retryable |
|---|---|
| `RATE_LIMITED` (with `retry_after`) | Yes |
| `PROVIDER_UNAVAILABLE` / overloaded | Yes |
| `TIMEOUT` | Check registry first (A8 §8.9) |
| `STREAM_DISCONNECTED` | Retry from start; cost may be outstanding |
| `CONTEXT_LIMIT_EXCEEDED` | No: trim input first |
| `AUTH_FAILED` / `PERMISSION_DENIED` | **No** (§10.7) |
| `INVALID_REQUEST` | No |
| `MODEL_REFUSED`, `CONTENT_FILTERED` | No (refusal rules) |
| `BUDGET_EXHAUSTED` | No |
| `NO_COMPATIBLE_MODEL` | No |

### Content blocks (Q10.15, Q10.16, D-2)

**Shape:**
- **One ordered list of typed blocks** (a discriminated union). Order is kept because text, tool calls and more text can carry meaning, and continuation protocols need exact proposal–result pairing.
- **Each block** has a closed type, its own schema and a trust status.
- **Unknown provider blocks** become `OpaqueProviderBlock`. They are never dropped or turned into text.

| Block | Payload | Rule |
|---|---|---|
| `TextBlock` | text, optional annotations | Prose; never parsed for instructions or commands |
| `ToolProposal` | proposal_id (platform-minted), provider_call_id, tool_name, tool_schema_version, arguments (parsed object), arguments_raw_hash, parse_status | A request, not an effect. Validated against the pinned allowlist (A9 §9.4) before anything happens |
| `StructuredBlock` | schema_ref, data, validation | The skill's typed result |
| `RefusalBlock` | reason_code, optional text | Distinct from empty text: a refusal is never read as "no findings" |
| `ReasoningSummaryBlock` | ref, hash | Only what the provider exposes; restricted access; excluded from downstream prompts by default; never source of truth |
| `CitationBlock` | evidence handle or ID, span, claim_ref | Mapped to platform evidence IDs and validated (A9 §9.5) |
| `OpaqueProviderBlock` | payload_ref, provider, kind | Continuation data or unmappable content; recorded and flagged, invisible to domain logic |

**Tool proposals (Q10.16):** the model supplies the name and arguments; the application attaches proposal identity, incident and attempt. The proposal is immutable, and separate records follow it:

| Record | Represents |
|---|---|
| ToolProposal | What the model asked for |
| ToolAuthorization | Policy decision, bound to that exact operation and those exact arguments |
| ToolExecutionAttempt | An actual execution |
| ToolResult | Output or failure |

**Normalization keeps meaning, not just field names (Q10.12):**
- **Cached-token accounting:** kept per provider semantics.
- **Continuation identifiers:** provider-specific continuation IDs are preserved for multi-turn calls.
- **No leakage:** provider shapes and provider-supplied IDs never reach the rest of the platform.

### Refusals, limits, disconnects, bad JSON (Q10.17–Q10.21)

**Refusal (Q10.17):**
- **Recorded as:** `status: completed, finish_reason: refusal, error_code: MODEL_REFUSED, retryable: false`.
- **What the workflow may do:** collect more read-only evidence, produce a diagnostic report, suggest a permitted mitigation, or escalate.
- **Never switch providers to get around a safety refusal.**
- **No refusal ≠ safe:** application controls still apply.

**Token limit (Q10.18):**
- **How it is decided:** from provider completion metadata, never from whether the text "looks finished".
- **Mapping:** the adapter maps the provider's signal (e.g. Anthropic `stop_reason = max_tokens`; OpenAI incomplete status with a token-limit reason) to `finish_reason: length`.

**Interrupted stream (Q10.19):**
- **What counts as complete:** a stream is complete **only** if the terminal event arrived, required blocks were finalized, the final status gives the outcome, tool-argument fragments assembled correctly, and validation passed.
- **Otherwise:** `status: interrupted, finish_reason: unknown, error_code: STREAM_DISCONNECTED, terminal_event_received: false, output_complete: false, validation_status: not_evaluated`.
- **Partial output:** kept only as a restricted diagnostic artifact; it never becomes an executable patch.
- **Remote state:** the provider may still be working, so the attempt is reconciled and its cost treated as outstanding (§10.5).
- **MVP:** non-streaming for Diagnoser and Critic calls where supported and practical.

**Truncated JSON (Q10.20)** is a failed structured result. It is **never** leniently parsed or repaired into meaning.

| Cause | Signal | Remedy |
|---|---|---|
| Token cap | `finish_reason: length`, output at/near cap (incl. reasoning tokens) | Change parameters or task shape, then retry |
| Stream interrupted | No terminal event | Retry from start (interruption rules) |
| Model malformed it | `stop` but unterminated / invalid JSON (mismatch recorded) | Retry with validation errors fed back as data |
| Refusal / filter mid-output | Refusal block or content-filter stop | Refusal rules |
| Context overflow | Error before generation | Trim input |

Recorded as `validation_outcome: truncated`, raw fragment stored by hash. Attempts bounded by A4 NFR-014, then fail closed.

**Schema-violating JSON (Q10.21):** validate in layers in platform code; reject with structured errors; never coerce or fill in; fail closed after bounded retries (A4 NFR-014).

| Layer | Examples of failure |
|---|---|
| 1 Syntax | Truncation, trailing text |
| 2 Schema | Missing field, wrong type, unknown property, enum outside closed vocabulary, length / size limits |
| 3 Cross-field | Disposition ACCEPT with a contradicted load-bearing finding; selected hypothesis absent from ranking; duplicate claim IDs |
| 4 Referential | Unknown claim_id or hypothesis version; evidence not attached to this incident |
| 5 Grounding | Cited span missing the value; `observed_fact` without citation (A9 §9.5) |
| 6 Policy | Tool not in allowlist; action class above the role's ceiling; proposal outside scope |

Cheap checks first. Later layers may all run to collect every error for the retry.

### Model identity for reproducibility (Q10.23)

**Why a name isn't enough:** a model name alone can resolve to a different model months later. A10 preserves, on every ModelAttempt (A7 Q7.14):

| Field | Purpose |
|---|---|
| provider_id, provider_api_version | Provider and API behavior |
| requested_model_id, resolved_model_id, model_snapshot | Requested vs actual release |
| checkpoint_id, adapter_checkpoint_id | Trained checkpoint, LoRA / fine-tune adapter (Tinker) |
| weights_hash, tokenizer_version, inference_runtime_version, quantization_config | Self-hosted only **[later phase]** |
| generation_parameters | Temperature, sampling, limits, seed if supported |
| prompt_version, tool_schema_version, output_schema_version | Instructions and contracts |
| input_artifact_id | Exact or reconstructable input |
| routing_policy_version | Why this model was chosen |

## 10.3 Claude adapter

**Answers:** Q10.11, Q10.12, Q10.17–Q10.19

**Scope and status:**
- **Role:** main reasoning provider in v1, with OpenAI (primary/secondary per U6-6).
- **Behavior:** implements the `ProviderAdapter` port. **No business logic, policy or state.** It is kept small and tested against recorded fixtures.

```python
class ProviderAdapter(Protocol):
    async def invoke(self, request: ModelRequest, model: ModelIdentity) -> ProviderOutcome: ...
```

| Responsibility | Claude specifics (from the answers) |
|---|---|
| Translate request | System prompt placement, message roles, tool schema dialect, structured-output mechanism, parameter names / ranges, stop sequences |
| Authenticate and invoke | Credentials held only by the adapter; SDK `max_retries=0` (A8 D-6) |
| Tool calls | Anthropic `tool_use` content block `{type, id, name, input}` → `ToolProposal` with `provider_call_id = id`, arguments = parsed `input` |
| Completion | `stop_reason` mapped to canonical `finish_reason`; `max_tokens` → `length` |
| Refusal | Mapped to `RefusalBlock`, `MODEL_REFUSED`, not retryable |
| Streaming | Anthropic message / content lifecycle events handled inside the adapter; completion requires the terminal event. Non-streaming for Diagnoser and Critic in the MVP where practical |
| Usage | Input, output, cache read / write mapped to `TokenUsage` with their own semantics |
| Errors | Normalized to canonical classes (§10.2) with retryability and `retry_after` |
| Raw response | Stored by reference and hash |
| Token counting | Provider tokenizer or a conservative upper bound, for reservation |

**OpenAI adapter (D-4).** In v1 too. It implements the same `ProviderAdapter` port and canonical contracts, with the same rules as the Claude adapter (no business logic, SDK `max_retries=0`, raw response by hash, fixture-tested). Specifics from the answers:

| Responsibility | OpenAI specifics |
|---|---|
| Tool calls | OpenAI Responses `function_call` item `{type, call_id, name, arguments}`: `arguments` is a JSON **string**, parsed by the adapter into `ToolProposal.arguments`; `provider_call_id = call_id` (Q10.12) |
| Completion | Incomplete status with a token-limit reason → `finish_reason: length` (Q10.18) |
| Streaming | Response lifecycle events handled inside the adapter; completion requires the terminal event (Q10.19) |
| Refusal, usage, errors | Mapped to `RefusalBlock`, `TokenUsage` (own cache semantics) and canonical error classes, as for Claude |

## 10.4 Tinker adapter

**Answers:** Q10.5, Q10.9, Q10.23

**What Tinker is:** a managed platform for model **training, customization and inference**. Claude is a family of trained models. They are **not** directly equivalent.

| Dimension | Claude API | Tinker |
|---|---|---|
| Primary abstraction | Access to trained models | Model engineering platform |
| Standard inference | Yes | Yes |
| Custom training loops | Not through the standard Messages API | Yes |
| Fine-tuned checkpoints | Not part of ordinary inference | Supported |
| GPU infrastructure | Managed | Managed |
| Training data preparation | Not required | Our responsibility when training |
| Loss / reward design | Not required | Our responsibility when customizing |
| Deployment complexity | Relatively low | Higher when training custom models |
| AI-SRE role | Production reasoning | Experimentation, customization, possibly inference (lower priority, A6) |

**Adapter rules:**
- **Same `ProviderAdapter` port and canonical contracts as Claude.** Capability flags come from the registry, so a skill needing a capability the Tinker deployment lacks is never routed there (§10.1).
- **Identity:** every attempt records `checkpoint_id` and `adapter_checkpoint_id` (fine-tune / LoRA) in addition to the model identity fields (§10.2).
- **Data policy:** sending incident data to Tinker requires the same data-policy check as any provider (A2 D-9, PA-2).

**Possible later use:**
- **Idea:** after months of reviewed investigation records, train a smaller model for a narrow task (e.g. incident classification, evidence relevance).
- **Caveat:** record count is not data quality. Diversity, label correctness, class balance, privacy and evaluation design matter more.

**Not specified in the answers:** Tinker-specific API details (request and stream formats, error codes) are left to implementation and its conformance tests.

## 10.5 Budget policy

**Answers:** Q10.27–Q10.29, Q10.35, Q10.36

**Three stages of cost control (Q10.27):**

| Stage | What happens |
|---|---|
| Before: estimate | Conservative cost = estimated input tokens + max billable output tokens, priced by the versioned pricing snapshot, plus other billable operations and a safety margin |
| During: restrict | Max output length, reasoning limits where supported, request timeout, permitted tools |
| After: reconcile | Compare the reserved maximum with reported usage |

| Component | Responsibility |
|---|---|
| Diagnoser / Critic | Decide what reasoning is needed / evaluate it |
| Model Gateway | Estimate and enforce inference cost |
| **Budget Manager** | Authorize and settle reservations; a module inside the gateway in v1 |
| PostgreSQL | Financial records (A7 Q7.15 ledger) |
| Temporal | Stop or redirect the workflow when limits are reached |

**Per-incident budget (Q10.28):**
- **What sets it:** severity alone is insufficient. It also depends on investigation complexity, service criticality, tenant policy and the remaining organizational budget.
- **Hierarchy:** every request must satisfy **all** applicable parent budgets (incident → organization → provider; A7 Q7.15).
- **Values:** come from A4 T-2, still open (D-3, U2-1, U4-1).
- **Later calibration:** derived from history grouped by incident category, severity, evidence volume, system complexity, and model / workflow version.

**Atomic reservation (Q10.29):**
- **The race it prevents:** check-then-act. Example: budget $1.00, spent $0.70, three parallel $0.20 calls each pass a local check and together overspend.
- **Available budget** = `limit − settled − reserved`, where reserved includes unresolved uncertain spend.

### Diagram B — Budget reservation and settlement

```mermaid
sequenceDiagram
    autonumber
    participant A as Model activity (analysis queue)
    participant G as Model Gateway
    participant B as Budget Manager (PostgreSQL ledger)
    participant L as Admission (rate + concurrency)
    participant P as Provider
    participant R as Usage Reconciler
    A->>G: ModelRequest (deadline_at, max_cost_usd)
    G->>G: estimate worst case = counted input × in-price + max_output × out-price (versioned pricing)
    G->>B: reserve atomically if available ≥ estimate (incident → shared accounts)
    alt denied
        B-->>G: denied
        G-->>A: BUDGET_EXHAUSTED (non-retryable)
    else granted
        B-->>G: reservation_id
        G->>L: acquire rate-limit permit + concurrency slot
        G->>P: call (SDK max_retries = 0, timeout from A8)
        alt usage reported
            P-->>G: result + usage
            G->>B: settle actual, release unused (usage CONFIRMED)
        else failed before any tokens billed
            G->>B: release full reservation (NO_CHARGE)
        else timeout / disconnect / no usage
            G->>B: hold reservation (usage UNCERTAIN / ESTIMATED)
            R->>P: request ID / usage API / billing data
            R->>B: adjustment entry (RECONCILED), never overwrite
        end
        G->>L: release slot, update limiter with actual usage
    end
```

| Scope | Where the ledger lives | Why |
|---|---|---|
| Per investigation | Workflow state, updated sequentially before each call or fan-out batch | Replay-safe; one workflow decides serially, so no race inside it |
| Shared (organization, provider, daily, monthly) | Budget service on PostgreSQL with row locks / conditional updates (A7) | Many workflows reserve against one ceiling |

**Reservation order:**
- **Order:** acquire the narrower scope first, then the shared one; release in reverse on failure.
- **Cleanup:** a failed dispatch must not leak a reservation or a permit.

**Limitation:** reservations stop the platform authorizing spend beyond its recorded budget. They cannot guarantee the invoice if a provider over-consumes or accepts duplicates after a network failure. **Mitigation:**
- bound all billable operations;
- reserve conservatively;
- reconcile against provider records;
- stop further requests on a discrepancy that causes an overrun.

**Uncertain spend (Q10.35, Q10.36):**
- **Never zero:** a call with no reported usage is never recorded as zero.
- **Hold the reservation:** releasing it would claim the call cost nothing without evidence, and would hand real, uncertain cost to other requests as free budget.
- **Interim record:** usage is estimated from locally counted input and observed output and flagged ESTIMATED.
- **Reconciler sources:** provider request IDs, usage APIs, billing reports, streaming usage metadata and dispatch logs.
- **Corrections:** an adjustment entry; history is never overwritten.
- **When reconciliation isn't possible:** an explicit conservative settlement policy applies, and the discrepancy is flagged. Exact values are never invented.

## 10.6 Concurrency policy

**Answers:** Q10.30, Q10.31

**Global control (Q10.30):**
- **Placement:** admission control, queuing and rate limiting sit between workflows and providers, so a burst waits in a durable, prioritized queue.
- **Overload response:** backoff and load shedding, never unbounded retries.

| Layer | Mechanism | Protects |
|---|---|---|
| Queue | Temporal task queue `analysis` (A8 D-7, D-14); tasks wait durably | Absorbs the burst |
| Worker cap | Max concurrent activities per worker, bounded workers | Hard ceiling on in-flight calls |
| Provider rate limiter | Shared token bucket per provider and deployment: requests/min **and input / output tokens/min** (primary, since quotas are token-based) | Stays under quota across workers |
| Concurrency limiter | Shared semaphore on in-flight requests per deployment, sized from latency and quota (concurrency ≈ throughput × latency); adaptive | Slow calls don't pile up |
| Priority and fairness | Priority by incident priority (P0–P3), weighted fair sharing, aging | Critical first, nothing starves |
| Backpressure | Bounded queue depth, schedule-to-start timeouts, defined degraded behavior | No unbounded waits or cost |
| Circuit breaker | Per provider; opens on sustained 429 / 5xx; probes before closing | Stops hammering a struggling provider |
| Budget reservation | §10.5 | A burst can't overspend |

**Request flow:**
1. The workflow schedules the model activity on `analysis`.
2. The activity acquires, in order: a budget reservation → a rate-limit permit (estimated tokens) → a concurrency slot. If any is unavailable, it waits in a bounded priority queue.
3. It calls the provider with the A8 timeouts and idempotency key.
4. It settles, releases the slot and updates the limiter with actual usage.
5. On 429 or overload it releases the slot, honours `Retry-After`, and lowers the adaptive limit.

**Where limits are enforced:** Temporal queue rate limits and worker settings are per queue / per worker. Provider-wide token limits need a **shared limiter** (central service or store with atomic counters) called from the activity.

**Per incident (Q10.31):**
- **Hierarchy:** **hierarchical ceilings** apply: per incident, per tenant, per provider and global. They are ceilings, not reserved slots, and a request runs only when every applicable limit has capacity.
- **Example:** a Diagnoser with six hypotheses and a limit of 3 runs three and queues three.
- **Values:** the per-incident ceiling by priority is **open** (D-6, U10-2, with A4 U4-2). Q10.31's SEV-based example is not adopted.
- **Prioritization:** the agent ranks hypotheses by evidence and expected diagnostic value instead of launching every one.

## 10.7 Retry and timeout policy

**Answers:** Q10.32, Q10.33, Q10.37–Q10.39

**Deadline vs timeout (Q10.32, Q10.33, D-8, D-14):**

| Property | Request timeout | Investigation deadline |
|---|---|---|
| Scope | One external call | Whole investigation |
| Value | A8 §8.5: 90 s client, 120 s attempt, 5 min total (A4 NFR-013) | A4 T-1 full diagnosis run: 10 / 15 / 30 min by priority |
| Owner | Model Gateway / activity | Workflow |
| On expiry | Fail or classify the attempt | Stop autonomous investigation |
| Retry | May be permitted | Needs explicit new authorization or policy |

**How the deadline works:**
- **Absolute:** `deadline = workflow.now() at start + window`, persisted, passed to child workflows and activities. Relative timeouts that restart each step let total time drift.
- **Set by policy,** not by the model, and recorded on the investigation.
- **Enforced in three places:** a workflow timer races the work; each activity gets `min(own timeout, time remaining)`; the gateway rejects calls that cannot finish before the deadline.
- **Phase deadlines** share the window (A2 §2.4, A4 T-1).
- **Human approval waits are excluded** from the agent's window (A8 §8.6).
- **On expiry:** in-flight calls are cancelled; reservations are released, or held if spend is uncertain; findings are summarized; reason code **`deadline_exceeded`**; incident phase → **ESCALATED** (A9 §9.10). No new state is added.

**Retry amplification (Q10.37, D-7):**
- **The problem:** retries multiply across layers (3 × 3 × 3 × 3 = 81 provider calls for one logical request).
- **The fix:** one retry owner, per A8 D-6.

| Layer | Behavior |
|---|---|
| Temporal activity retry policy | **Sole owner**: bounded attempts (A4 NFR-013 / A8), backoff, schedule_to_close |
| Provider SDK | `max_retries=0` (a single connection-level retry only before the request is sent, where no tokens can be consumed) |
| Adapter | No retry loop; normalize and raise |
| Proxies / load balancers | No automatic retries of non-idempotent POSTs |
| Investigation start API | Idempotent by key + workflow ID (A7) |
| Workflow | After the policy is exhausted, a recorded **decision** (fallback, downshift, wait, escalate), not a loop |
| Agent loops | Critic / revision re-asks count against A9 §9.9 limits; malformed-output re-asks against A4 NFR-014 |

**Bounding the total, not each layer:**
- a stable `logical_call_id`;
- `attempt_number` recorded on every attempt;
- a total attempt cap per logical call, counted from the ledger;
- `schedule_to_close` plus the investigation deadline bound total time;
- attempt context propagated so downstream layers can see a retry.

**No platform-wide retry budget is added (D-7).**

**Permanent auth errors (Q10.38):**
- **Never retried:** identical credentials fail identically. Retrying wastes time, adds load, can trigger lockouts and alert noise, and delays the fix. Fail fast, classify non-retryable, and hand the problem to the workflow and a human.
- **Exception:** refreshing a short-lived token is a bounded, centralized **auth recovery**, not a blind retry.
- **Health state:** the gateway keeps health state per provider account / credential scope and suppresses calls known to fail, without disabling other tenants' healthy credentials.

**Cross-provider fallback (Q10.39, D-5).** **A4 NFR-013 / NFR-014 stay as written:** the 2nd (or 3rd) attempt may use an alternate model or provider, **only** when that model is pre-tested and the data policy allows it (A2 D-9). The risks Q10.39 lists are checked before a fallback is qualified:

| Risk | Check before qualifying a fallback |
|---|---|
| Reasoning inconsistency, calibration loss | Benchmark on representative incidents; recalibrate Critic baselines |
| Cost escalation | Re-estimate and reserve at the fallback model's prices |
| Context / tool incompatibility | Capability registry (§10.1), schema and tool conformance tests |
| Security and privacy | Data residency and tenant policy for that provider (PA-2) |
| Duplicate expenditure | Original attempt reconciled (A8 §8.9) before re-dispatch |
| Cascading overload | Fallback quota and execution permits verified |
| Reproducibility | Switching and attempt lineage recorded (§10.12) |
| Safety | Critic, approval and verification requirements unchanged |

**Qualification order:** fallback can be qualified per task, lower-risk tasks first (e.g. log summarization before diagnosis or repair generation). With the v1 adapter set (D-4), the alternate provider is OpenAI or Claude (whichever is not primary, U6-6), or Tinker, each only once qualified.

## 10.8 Token accounting

**Answers:** Q10.25, Q10.26, Q10.34–Q10.36

**Unit (Q10.25):**
- **Measurement:** **tokens**, counted by category.
- **Budget:** **money**, converted through a versioned pricing snapshot (A7 PricingSnapshot).

**Per-request breakdown (Q10.26):** never a single total.

| Field | Why separate |
|---|---|
| input_tokens | Priced lower; drives prefill latency (TTFT); reduced by trimming context, better retrieval, caching |
| output_tokens | Priced higher; drives decode time; capped by max_tokens |
| cached_read, cached_write | Provider-specific semantics preserved |
| reasoning_tokens | May count against the output cap |

Each record is tagged with the model and tokenizer, and providers' rate limits may count input and output separately.

**Cumulative tracking (Q10.34):**
- **Ledger:** append-only, per **attempt** (A7 ModelAttempt + UsageLedgerEntry), tagged with role (agent, Critic, revision), loop iteration and investigation.
- **Totals:** cumulative = sum of the ledger.
- **Running total:** the workflow holds one to drive budget checks.
- **Attempts count:** one logical request with 3 attempts = 1 `request_id`, 3 attempt records. **Every potentially billable attempt counts.**
- **Context growth:** loops resend a growing context, so the tracker shows input growth per iteration as well as output.

**Usage status (Q10.35, D-9), added to A7 ModelAttempt:**

| Status | Meaning |
|---|---|
| PENDING | Authorized; usage not yet available |
| CONFIRMED | Provider usage received and recorded |
| UNCERTAIN | May have incurred charges (timeout, disconnect, crash) |
| ESTIMATED | Cost computed from partial local information |
| RECONCILED | Resolved from later authoritative data (adjustment entry) |
| NO_CHARGE | Evidence confirms no billable execution |

**Rules:**
- **No mislabeling:** an estimate is never labelled provider-confirmed.
- **Separate from reservation status:** A7 BudgetReservation keeps its own status (reserved, dispatched, settled, released, expired). An UNCERTAIN / ESTIMATED attempt keeps its reservation held (§10.5).

# Part 2 — Supplying the right information

## 10.9 BM25 ingestion and search

**Answers:** Q10.40–Q10.42, Q10.45–Q10.50, Q10.52–Q10.56

**Why retrieval at investigation time (Q10.40, Q10.41):**

| Option | Problem |
|---|---|
| All runbooks in the system prompt | Too large, costly every call, mostly irrelevant |
| Fine-tune on runbooks | Goes stale, hard to audit, no citations |
| Model's general knowledge | Doesn't know this organization; invents plausible procedures |
| **Retrieve at query time (RAG)** | Current, scoped to the incident, citable, auditable |

**What retrieval adds over a parameters-only model:**
- fills knowledge gaps;
- updates instantly;
- reduces hallucination (the model answers from passages and says when they are insufficient);
- enables citations;
- matches exact identifiers precisely;
- enforces per-document access control;
- costs less than long context;
- allows immediate correction.

**How it is used:**
- **As a tool:** retrieval is the A9 `retrieve_runbooks` tool (T1, `evidence` queue, A8 §8.2).
- **Trust:** runbook text is untrusted reference material. It can guide where to look and suggest causes and tests, but it never authorizes an action, and it is cited only as precedent or assumption, not as observed fact (A9 §9.2, §9.5).

### Ingestion (Q10.42)

**Design:** a durable, idempotent, incremental pipeline run as its own Temporal workflow. Every stage is versioned and re-runnable. At hundreds of documents, correctness is the hard part, not scale: structure, freshness, deletions, permissions and sensitive content.

### Diagram C — Ingestion

```mermaid
flowchart LR
    S["Sources<br/>wiki · repo docs · postmortems"] --> D1["1 Discover<br/>source_id, owner, modified, hash"]
    D1 --> D2["2 Fetch<br/>immutable raw copy"]
    D2 --> D3["3 Parse<br/>heading tree, steps, code, tables"]
    D3 --> D4["4 Clean + redact<br/>before indexing"]
    D4 --> D5["5 Chunk<br/>heading-aware (§10.10)"]
    D5 --> D6["6 Enrich<br/>service, env, owner, version,<br/>last_reviewed, ACL"]
    D6 --> D7["7 Index (BM25, SQLite FTS5)<br/>upsert by chunk ID"]
    D7 --> D8{"8 Validate<br/>counts · smoke queries · eval"}
    D8 -->|pass| REV["New immutable index revision<br/>manifest hash · 'live' alias moves"]
    D8 -->|fail| KEEP["Fail the run; live alias unchanged"]
    DEL["Delete / archive / ACL change<br/>(events + reconciliation sweep)"] --> TS["Tombstone + query-time filter<br/>then physical purge"]
    TS -.-> D7
```

| Stage | Key rule |
|---|---|
| 1 Discover | Stable source_id, URL, owner, last-modified, content hash |
| 2 Fetch | Immutable raw copy kept (artifact storage, A7 D-16), so reprocessing never needs the source |
| 3 Parse | Markdown, HTML, PDF, DOCX, wiki → structured tree; flattening destroys procedures |
| 4 Clean and redact | Strip boilerplate and duplicates; redact secrets **before** indexing |
| 5 Chunk | §10.10 |
| 6 Enrich | Metadata drives filtering and ranking: service, component, alert keywords, environment, owner, doc type, version, last_reviewed, access class, source URL |
| 7 Index | Field-specific analysis and boosts; upserts keyed by chunk ID |
| 8 Validate | Fail the run, not the index |

### Search (Q10.45, Q10.46, Q10.50)

**Method:**
- **BM25 over an inverted index.** It scores a chunk by query-term frequency (saturating), term rarity (IDF) and chunk length.
- **Rare identifiers dominate:** exact tokens (`ERR_CONN_RESET`, `parse_config`, `HIKARI_POOL_EXHAUSTED`) are rare, so they get high weight.
- **Analyzer design is most of the work:** tokenization must keep identifiers intact.
- **Headings as a field:** the heading path is a separate boosted field.
- **ACLs are filter fields,** not scored text.
- **Rarity ≠ relevance:** a rare identifier may belong to another service, so scope and authorization filters still apply.

**Why BM25 first (Q10.50):**
- **What it needs:** no embedding model, no vector store, no GPU; it runs in-process (A6).
- **Properties:** explainable; works on new identifiers the day they are ingested; gives a measured baseline.
- **Its weakness** (vocabulary mismatch) is a measurable gap to close later.

### Semantic and hybrid retrieval (Q10.47–Q10.49) **[later phase]**

**When it is added:** per A6 ADR-015, only when retrieval evaluation (§10.13) shows vocabulary-mismatch misses.

**What embeddings fix:** symptom vs cause language, synonyms, colloquial names, abbreviations, cross-language queries.

**Mechanism (Q10.48):**
- **Search:** dense vector search with the **same pinned embedding model** for chunks and queries, using cosine or dot-product similarity.
- **Index:** exact or approximate nearest neighbour (HNSW, IVFFlat).
- **Text embedded:** heading path + body.
- **Re-embedding:** on chunk change, and a full re-index on embedding-model change.
- **Filters:** the same metadata and access filters as BM25.

**Technology options:** PostgreSQL + pgvector, FAISS, Qdrant, OpenSearch. A separate vector service is unnecessary at this scale.

**Fusion (Q10.49):**
- **Baseline:** both retrievers run in parallel on the same filtered corpus, merged with **reciprocal rank fusion** (Σ 1 / (k + rank), k ≈ 60).
- **Guardrail:** chunks containing a queried exact identifier are never displaced.
- **Optional rerank:** a cross-encoder over the top 20–30, only if evaluation shows a gain.
- **Alternatives considered:** weighted score fusion (fragile), cascade, query routing (useful as weighting, brittle as a switch).

**Data policy:** an `EmbeddingProvider` interface is needed then. Embedding calls follow the same data-disclosure and budget rules; not all runbooks may go to an external embedding API.

### Immutable revisions and citations (Q10.52, Q10.53)

**Revisions:**
- **Build, don't mutate:** every content or configuration change creates a new **index revision**.
- **Revision ID** = manifest hash over sorted chunk IDs + content hashes + pipeline / config versions.
- **Live traffic** reads a movable alias pointing at the latest validated revision.
- **Investigations pin a revision at start,** so diagnosis and review see the same knowledge. A newer snapshot needs an explicit, recorded refresh.

```yaml
index_revision_id: IDX-018                 # illustrative
tenant_id: TENANT-001
manifest_hash: sha256:<digest>
document_versions: [RB-042:v7, RB-017:v3, RB-058:v2]
chunking_config_version: CHUNK-v2
parser_version: PARSER-v3
tokenizer_config_version: TOKEN-v1
ranking_algorithm: BM25
ranking_parameters: { k1: 1.2, b: 0.75 }
embedding_model_version: null              # set only if vector retrieval is added
created_at: "2026-12-04T08:00:00Z"
```

**Two layers of immutability:**
- **Chunk store:** authoritative; guaranteed immutable.
- **Built index:** derived; rebuildable from the manifest.

How a revision is physically stored with SQLite FTS5 is **open** (D-11, U10-4).

**Reproducibility ≠ entitlement:**
- A runbook revoked as unsafe is not used again just because an investigation pinned an old revision.
- Tombstones and ACLs apply to historical reads too.

**Citation record (Q10.53):**
- **Target:** every citation points to an **immutable, content-addressed snapshot**, not a URL.
- **Verification:** re-reads the snapshot and checks that the span reproduces the quoted text.

```json
{
  "citation_id": "CIT-001",
  "incident_id": "INC-1042",
  "retrieval_id": "RET-021",
  "document_id": "RB-042",
  "document_version_id": "RB-042-v7",
  "chunk_id": "CH-009",
  "index_revision_id": "IDX-018",
  "section_path": ["Database Operations", "Connection Exhaustion", "Preconditions"],
  "page_number": 8,
  "text_start_offset": 1420,
  "text_end_offset": 1689,
  "offset_unit": "unicode_codepoint",
  "source_text_hash": "sha256:<digest>",
  "retrieved_at": "2026-12-04T08:15:00Z"
}
```

**Offsets:** they refer to a defined immutable text representation. For PDFs, keep the original plus a mapping to pages or coordinates.

| Entity | Meaning |
|---|---|
| Document | Logical runbook identity |
| DocumentVersion | Immutable version |
| Chunk | Searchable section of a version |
| IndexRevision | Published searchable collection |
| RetrievalAttempt | An actual search |
| RetrievalHit | A ranked result |
| KnowledgeCitation | Exact source supporting a statement |

### Stale documentation (Q10.54)

**Staleness** is a measured property of each document; the agent is not expected to notice it.

| Signal | How |
|---|---|
| Review date and interval | `last_reviewed`, `review_interval` per type / criticality; "reviewed" ≠ "edited" |
| Ownership and lifecycle | Owner still exists; service not retired in the catalog |
| Upstream change | Linked service / repo / config / alert changed since last review |
| Reference checks | URLs, hostnames, alert names, config keys, CLI flags, paths still resolve |
| Conflict with newer docs | Overlapping runbooks for the same alert; postmortem "update the runbook" items |
| Investigation outcomes | Cited steps failed, skipped or overridden repeatedly |
| Engineer feedback | "Outdated" flag on any chunk or citation, routed to the owner |
| Usage signals | Never retrieved, or often retrieved and marked unhelpful |
| Model-based check | Triage signal for humans only, never an automatic verdict |
| Execution drift | Read-only commands dry-run in a sandbox; **never** auto-run mutating commands |

**Stored per document:**
- `review_status` (current, due, overdue, flagged, deprecated, superseded, retired);
- `staleness_score` (0–1);
- explicit `staleness_reasons`;
- `last_reviewed`, `reviewed_by`, `next_review_due`.

**Signal weights are open (U10-6).**

### Deletions (Q10.55)

**Why deleted content lingers:** the index is a copy. Typical causes:
- missed delete events;
- change-only syncs;
- surviving derived copies (vectors, enrichment, caches);
- pinned revisions;
- raw snapshots;
- moves that look like deletions;
- permission loss treated as "no change".

**Detection:**
- **Event-driven:** delete events where the source offers them.
- **Reconciliation sweep (the safety net):** full source list vs index registry.

| Type | Treatment |
|---|---|
| Deleted | Remove from live index |
| Archived / unpublished | Remove from live index, keep for history |
| Moved / renamed | Update location (same stable ID), don't delete |
| Access revoked | Update ACL labels |
| Source unreachable | **Don't delete**; keep and alert |

**Guards:**
- **Mass deletion:** a sync removing more than a set fraction of a source pauses for review (usually a connector fault).
- **Grace period:** one or two cycles for ambiguous cases. Explicit admin deletes act immediately.

**Removal in two steps:**
1. **Tombstone + query-time filter** within seconds. Example: `{document_id: RB-042, status: DELETED, deleted_at, source_revision: 19, deletion_reason: SOURCE_DOCUMENT_REMOVED, deletion_job_id: DEL-019}`. The retriever checks availability before returning anything, on both BM25 and any vector path, and at cache and fusion layers.
2. **Physical removal** of chunks (and vectors), confirmed by query; compaction so the content leaves the index files.

**Clean every derived copy:**
- chunk store, vectors, enrichment;
- result, retrieval and prompt caches (provider caches expire on their own, so retention is noted);
- evaluation labels (marked invalid, not silently dropped);
- citations (flagged source deleted);
- raw / parsed snapshots and backups, per retention.

A **deletion manifest** per event lists each store and its verification.

| Reason | Live index | Historical revisions |
|---|---|---|
| Obsolete / superseded | Remove | Keep, marked retired |
| Mistaken / low quality | Remove | Keep with a note, unless retention says otherwise |
| Contains secrets | Remove + purge | Scrub everywhere; tombstone with hash; **rotate the secret** |
| Personal / customer data | Remove + purge | Purge per privacy obligations; tombstone |
| Legal / compliance | Remove + purge | Purge with documented approval, unless a legal hold applies |
| Access revoked, content valid | Filter by ACL | Keep; ACLs enforced on historical reads |

**Purges are the exception to immutability:**
- the affected revisions are rebuilt;
- citations are marked redacted;
- affected investigations are flagged for review;
- the hash is kept, not the text;
- approval and audit logging are required.

**Test:** a deleted document can no longer be retrieved, cited or quoted.

### Document-level permissions (Q10.56, D-12)

**Enforced inside the retrieval query** as a mandatory filter on every retriever.
- **Never:** retrieve then filter, or rely on the prompt.
- **Deny by default** when identity or permission data is missing or stale.

| ACL field (per document, inherited by chunks) | Meaning |
|---|---|
| acl_principals / allowed_groups | Allow-list (group IDs, not expanded members) |
| acl_denied | Explicit denials, if supported |
| visibility / classification | public-internal, team, restricted, confidential |
| service_scope | Services the document applies to |
| source_acl_version, acl_synced_at | Permission snapshot |

**ACL handling rules:**
- **Inheritance:** resolved at ingestion (folder → document → chunk).
- **Principals:** stable IDs from the identity provider (A5 A5-2).
- **Unknown ACL:** `restricted-unknown`, excluded until resolved.

**Who is asking:**
- **Verified principal:** a signed principal from the investigation context (user, groups, roles, tenant, incident, authorized service targets, `knowledge.read`), passed as workflow input and propagated to child workflows and tools. **Never** a user ID from the model or the prompt.
- **Group membership:** resolved at query time (short-TTL cache).
- **Alert-triggered investigations with no human requester:** a **scoped service identity** (the owning team's runbooks plus organization-wide ones). **Never** a platform-wide or all-access identity; it is narrow, reviewed, and recorded on each retrieval (D-12).
- **Several engineers on one investigation:** **filter per viewer** at display time: each engineer sees only the retrieved runbook content they can read (D-13).

**When permissions change:**
- current permissions are re-evaluated;
- caches are scoped by tenant, permission, availability and index revision, so they can't bypass authorization;
- access to historical citations is re-authorized;
- old index revisions can't restore revoked access;
- the retriever fails closed if authorization can't be established.

## 10.10 Chunking strategy

**Answers:** Q10.43, Q10.44

**Rule:** split by the document's own structure, not by fixed counts. A chunk answers one question well.

| Property | Meaning |
|---|---|
| Single topic | One procedure, concept or alert response |
| Self-contained | Carries heading path, scope and key qualifiers |
| Right-sized | Big enough to mean something, small enough that several fit the context budget; sizes **open (U10-3)** |
| Citable | Stable ID, source, version, location |
| Faithful | Text not reordered or summarized; commands and values exact |

**What fixed-size chunking breaks (Q10.44):**
- instructions lose their heading (which service, environment);
- headings get stranded;
- procedures are split mid-sequence;
- warnings separate from the command they govern;
- BM25 loses its strongest terms (headings);
- staging instructions can reach production context.

**Heading-aware chunking:**
1. **Parse into a tree** (H1–H4) with content blocks: paragraphs, steps, code, tables, warnings.
2. **Chunk within the tree.** A leaf that fits is one chunk. Too small: merge with parent or sibling. Too large: split at child headings, then step or paragraph boundaries; never inside code, a table row or a numbered step.
3. **Attach the heading path** (`Payments Runbook > Database > Failover > Promote replica`). It is prepended to the indexed text and to what the model sees, and indexed as a boosted field. The original body is unchanged for display and citation.
4. **Repeat context on splits:** heading path, procedure title, shared prerequisites or scope line, part marker ("part 2 of 3"), neighbour IDs.
5. **Keep atomic units whole:**
   - a procedure stays with its prerequisites, warnings and rollback;
   - warnings attach to the step they govern;
   - code stays with its introducing sentence;
   - tables keep (and repeat) their header row.
6. **Store context:** document title, type, scope (service, environment), parent section ID, previous / next chunk IDs, depth, position, source URL and anchor / line range.

**Overlap:**
- **Structure-based splits:** none needed; context comes from the heading path.
- **Prose split mid-section:** a small overlap. The amount is open (U10-3).

| Strategy | Limitation |
|---|---|
| Fixed-size | Breaks meaning |
| Sliding window | Duplicates content |
| **Heading-aware (chosen)** | Sections may be too large, so they are split at structure |
| Semantic | Extra computation |
| Parent-child | More complex retrieval |

Q10.43 gives two candidate size sets. Both are recorded under U10-3 and tuned by retrieval evaluation (§10.13):
- **Set 1:** target 400–800 tokens, max ~1,200, min ~100, overlap 50–100.
- **Set 2:** max 400–800, min ~100, overlap 10–15 %.

## 10.11 Context assembly

**Answers:** Q10.57–Q10.63

**Principle:**
- **Fixed, priced budget:** the context window is a fixed, priced budget. A **deterministic context builder** in platform code decides what goes in, records what was included and excluded, and never hands the model raw data.
- **The objective:** **maximum diagnostic value within the authorized budget**, not maximum information.

### Diagram D — Context assembly

```mermaid
flowchart TD
    Q["Coordinator states what this step needs<br/>(e.g. discriminate HYP-1 vs HYP-2)"] --> T["Telemetry path<br/>typed collector tools → evidence records<br/>→ summaries + handles"]
    Q --> K["Knowledge path<br/>retrieval on pinned index revision<br/>structured query (service, error codes) + ACL filter"]
    T --> SEL
    K --> SEL
    SEL["Select + rank within each source<br/>E0 mandatory · E1 active hypotheses · E2 corroborating ·<br/>E3 background · E4 excluded"] --> BUD{"Fits the per-call allocation<br/>granted by the Budget Manager?"}
    BUD -->|no| CMP["Compress in tiers<br/>1 lossless · 2 deterministic · 3 summariser skill (last resort)<br/>protected set never compressed"]
    CMP --> BUD
    BUD -->|"protected set alone too big"| SPLIT["Split or defer the step<br/>(never silent truncation)"]
    BUD -->|yes| BLK["Typed blocks with trust labels<br/>live evidence · documentation · conflicts kept separate"]
    BLK --> MAN["Input manifest: included, excluded + reasons,<br/>token counts, builder / policy versions, context hash"]
    MAN --> REQ["ModelRequest → Model Gateway"]
```

**Selection (Q10.57):**
- **Ranking signals,** rules and cheap scoring first:
  - relevance to the current question or hypothesis;
  - temporal proximity to onset;
  - anomaly strength;
  - source reliability and freshness;
  - information gain (discriminates hypotheses);
  - diversity cap per source.
- **Model-based relevance or summarization** is behind a flag and only after evaluation.
- **Progressive disclosure:**
  1. an overview (incident header, top log patterns, key metric deviations, top runbook chunks, an index of what else exists);
  2. bounded drill-down tools (A9 `query_*`, `get_evidence`, `retrieve_runbooks`);
  3. each drill-down counts against retrieval caps (A9 §9.4) and the budget, and re-enters context through the same rules.

**Two source classes (Q10.58):**

| | Live telemetry | Historical documentation |
|---|---|---|
| Examples | Logs, metrics, traces, deploy / change records | Runbooks, postmortems, architecture docs, known issues |
| Establishes | What is happening now | What happened before / how things should work |
| Role | Evidence: supports or refutes hypotheses | Suggests causes and tests; cannot confirm a cause here |
| Provenance | Evidence record: hash, window, query, collector (A9 §9.5) | Document ID, version, review date, owner, index revision |
| Trust | `external_untrusted` content, platform-collected | Untrusted or internal-authored, variable reliability |
| Authority | Citable as `observed_fact` | Citable only as precedent or assumption |

**Retrieval queries** use structured inputs (service, symptom signatures, error codes, deploy identity), **never raw log text**, which would pull in injected content and noise. The two classes stay in separate typed blocks.

**Contradictions (Q10.59):**
- **Representation:** a first-class `EvidenceConflict` block with both sources side by side, with full provenance. Example: `{conflict_id, incident_id, evidence_ids, status: unresolved, conflict_type, possible_explanation, required_checks, affected_hypotheses}`.
- **The builder never reconciles, averages, merges or drops a side.** A resolution is recorded later as a new assessment (A9 §9.6 CONTRADICTS links).
- **What the Diagnoser receives:** evidence that supports, contradicts, offers alternatives and exposes gaps. The Critic checks each conflict was addressed.
- **Effect on conclusions:** an unresolved material contradiction blocks CONCLUSIVE (A7 D-13, A9 §9.7).

**Budget and priorities (Q10.61, D-15):**
- **Three constraints:**
  - the model's context window;
  - the platform's per-call token allocation (granted by the Budget Manager);
  - the per-incident budget.
- **Usable evidence budget** = min(W, B_call) − R_output − F_input − M. Example (illustrative only): 20,000 − 4,000 − 3,000 − 1,000 = 12,000. Provider-specific input limits and reasoning tokens are also accounted for.

| Evidence tier | Content | Policy |
|---|---|---|
| E0 | Critical observations, safety constraints, material contradictions | Mandatory |
| E1 | Evidence supporting or challenging active hypotheses | High priority |
| E2 | Corroborating observations, relevant runbooks | When useful |
| E3 | General background, history | If budget permits |
| E4 | Redundant / irrelevant | Excluded |

**How tiers are used:**
- **Not incident priority:** E tiers are evidence priorities, not incident priority (P0–P3) (D-16).
- **Order:** reserve E0 and hypothesis coverage first, then optimize the rest.
- **Scoring inside a tier:** Q10.61's example (S = 0.30 relevance + 0.25 diagnostic value + 0.20 quality + 0.15 time + 0.10 novelty, plus a value-per-token heuristic) is **illustrative only, no values adopted** (D-15).
- **Value per token** is never the sole rule, or many tiny low-value items would beat one decisive trace.

**Compression (Q10.60):**
- **Where and how:** in platform code, in tiers, lossless first.
- **Recording:** every cut is recorded in the manifest, and every original is retrievable by reference.
- **Budget computation:** token counts use the provider tokenizer or a conservative bound, because logs, hex IDs and JSON tokenize poorly. Headroom is left, since overflow at call time is a failure.

| Protected (never compressed away) | Why |
|---|---|
| Task, output contract, tool definitions | Needed to work |
| Open conflicts, contradicting evidence (at least as much as supporting) | Silent loss manufactures certainty; no bias toward the leader |
| Observations to explain; predictions and refutation criteria | The reasoning frame |
| Current diagnosis version, open blocking findings, gaps | The state the step acts on |
| IDs, hashes, handles, timestamps, numbers, error codes, config keys | Exact tokens can't be paraphrased |
| Constraints, scope, remaining budget, cancel and policy state | Control information |

If the protected set alone doesn't fit, the step is split or deferred.

| Tier | Methods |
|---|---|
| 1 Lossless | Dedup by hash; repeated lines → line × count with first / last ts; drop boilerplate; handles for IDs; compact encodings |
| 2 Deterministic (preferred) | Log clustering into signatures + exemplars; metric downsampling that keeps min, max, onset, inflections, baseline; trace pruning to critical path, error and slowest spans; extractive selection around onset and predicted spans; diff-based state |
| 3 Model summary (last resort) | Separate summariser skill; typed output of claims with source handles and spans plus an `omitted` field; numbers / IDs / quotes copied verbatim by code and verified; block marked `summary_of: [handles], lossy: true`; per source and topic, never one blended summary; source treated as untrusted |

**Provenance through summaries (Q10.62).** Every derived statement carries **claim-level provenance**.

```json
{
  "summary_id": "SUM-042",
  "summary_version": 1,
  "claims": [
    { "claim_id": "CL-101", "type": "observed_fact", "text": "Application pool size changed from 50 to 5.", "evidence_refs": ["EV-021", "EV-022"] },
    { "claim_id": "CL-104", "type": "inference", "text": "The pool configuration change may have contributed to the failures.", "evidence_refs": ["EV-021", "EV-022", "EV-023", "EV-024"], "status": "requires_review" }
  ]
}
```

**Provenance metadata kept:**
- evidence_id and **evidence revision**;
- source_system and source_query;
- observed_at and collected_at;
- artifact_id and content_hash;
- source_locator;
- transformation_version;
- model_attempt_id.

An evidence ID alone is not enough if its content can change. This preserves the lineage observation → context → claim → diagnosis (W3C PROV-inspired, A9 §9.5).

**Summaries never replace evidence (Q10.63):**
- **The risks:** a summary is a lossy, model-generated interpretation. It brings information loss, hallucination, causal distortion, lost precision, bias carried into later agents (especially with **recursive summarization**), lost auditability and failed reproducibility.
- **Rule:** canonical evidence is the authoritative record (PostgreSQL metadata + artifact storage, A7). Summaries are versioned, derived records and never overwrite observations.
- **Retention:** configurable by tenant and classification. Where full data is kept externally, the query, source version, selected records and integrity metadata are preserved. If originals have expired, the verification limitation is reported explicitly.

## 10.12 Prompt versioning

**Answers:** Q10.23, Q10.64

**Prompts:**
- **Versioned artifacts:** prompts are versioned templates stored as artifacts.
- **Content, not just a label:** storing `prompt_version = 1.4` is not enough if the content is gone; the **rendered** request is stored too.
- **Replay needs every call:** a multi-step investigation needs a manifest for **each consequential model call**, not just the last one.

| Area | Preserve |
|---|---|
| A Prompt | Template ID and revision; rendered system instructions; message content and order; tool definitions and schemas; output schema |
| B Model invocation | Provider; requested and resolved model; revision / snapshot; API version; temperature, top-p, seed; max output tokens; reasoning configuration; provider request ID; backend fingerprint; model attempt ID; raw response artifact (+ §10.2 identity fields) |
| C Context | Context ID and revision; builder version; selection policy version; compressor version; ordered evidence revision IDs; excluded evidence and reasons; token allocation and counts; serialized request artifact; context hash |
| D Retrieval | Original query; applied filters; strategy (lexical / vector / hybrid); embedding model version; chunking configuration; index revision; reranker version; candidate IDs and scores; **selected chunk revisions** (replayable even if the old index can't be rebuilt) |
| E Agent and workflow | Agent and skill versions; workflow ID; task order; tool calls and results; hypothesis and diagnosis revisions; Critic reviews; policy versions; build IDs |

```json
{
  "manifest_id": "RM-1042-009",
  "incident_id": "INC-1042",
  "diagnosis_revision_id": "DIAG-1042-r2",
  "workflow_id": "investigation-<investigation_id>",
  "model_attempt_id": "MA-1042-009",
  "prompt": { "template_id": "diagnosis", "version": "1.4", "artifact_id": "ART-PROMPT-009" },
  "model": { "provider": "provider-a", "requested_model_id": "model-a", "resolved_model_revision": "r1", "temperature": 0, "max_output_tokens": 4000 },
  "context": { "context_id": "CTX-1042-003", "builder_version": "1.2", "selection_policy_version": "1.0", "compressor_version": "1.1", "request_artifact_id": "ART-REQUEST-009" },
  "retrieval": { "snapshot_id": "RET-1042-002", "retriever_version": "1.1", "corpus_revision": "IDX-018", "selected_chunk_revisions": ["RB-DB-007-r4-CH-019"] },
  "evidence_revision_ids": ["EV-021-r1", "EV-022-r1", "EV-023-r1", "EV-024-r1"],
  "response_artifact_id": "ART-RESPONSE-009"
}
```

**Abbreviated example:** production adds content hashes, timestamps, policy decisions and retention class. The workflow ID follows A7 D-1.

## 10.13 Retrieval evaluation

**Answers:** Q10.51

**Rule:** retrieval is evaluated **on its own**, against labelled ground truth, before judging the model's answer. Otherwise retrieval failures and generation failures can't be told apart.

**Ground truth:**
- **Query sources:** past incidents (alert text, symptoms, the engineer's first search), real search logs, on-call questions, synthetic queries written for known runbooks.
- **Label sources:** the runbook or postmortem actually used, engineer annotation, or the source document of a synthetic query.
- **Graded labels:** 0 irrelevant, 1 related background, 2 partially answers, 3 directly answers.
- **Granularity:** labelled at **chunk** level, with the parent document kept.
- **Query categories** (every query tagged):
  - exact identifier;
  - rare identifier;
  - conceptual / vocabulary mismatch;
  - mixed;
  - no-answer;
  - ambiguous;
  - environment-specific (staging vs production).
- **Size:** no starting size is set (D-19); the set grows from production failures; small and carefully labelled beats large and noisy.
- **Held-out test split,** never used for tuning boosts, chunk sizes (U10-3) or fusion.
- **Labeller agreement:** two engineers label a sample; agreement is measured.
- **Maintenance:** labels are tied to document and chunk IDs with versions, and re-validated on rewrite or retirement. Deleted documents mark labels invalid (§10.9).

| Metric | Question |
|---|---|
| **Recall@k** | Did the relevant chunk appear in the top k? The key RAG metric; report at the k actually passed to the model (e.g. 5 and 10) |
| Precision@k | Share of returned chunks that are relevant (noise wastes context and misleads) |
| MRR | How high is the first relevant result? |
| nDCG@k | Ordering quality with graded labels |
| Hit rate@k | At least one relevant chunk? |
| MAP | Ranking across all relevant chunks |
| No-answer accuracy | For no-answer queries, does it return nothing or flag low confidence? |
| Coverage of required evidence | For multi-part questions, were all needed chunks retrieved? |

**For "ten documents returned":** recall@10, precision@10, then MRR or nDCG.
- **Reporting:** results are reported **per query category**, since an average hides that identifier queries may be near perfect while conceptual ones fail.
- **When it runs:** automatically on every change to chunking, analyzer, embeddings or fusion.
- **Production signals:** citation use, zero-result rate, engineer feedback.
- **Decision value:** this is the evidence A6 ADR-015 needs before adding hybrid retrieval.

---

## Decisions recorded while building this artifact

| ID | Conflict / question | Decision |
|---|---|---|
| D-1 | ModelRequest fields: Q10.10 contract vs Q10.13 table. | **Merged:** union of both, one name per concept (§10.2). |
| D-2 | Content blocks: Q10.15 has two lists; Q10.12/Q10.16 use "tool_proposal". | **TextBlock, ToolProposal, StructuredBlock, RefusalBlock, ReasoningSummaryBlock, CitationBlock, OpaqueProviderBlock.** |
| D-3 | Outcome fields: Q10.10 finish reasons, Q10.19 status "interrupted" / finish "unknown", Q10.20 "truncated", A7 validation_outcome. | **Merged:** status completed / failed / interrupted; finish_reason + `unknown`; A7 `validation_outcome` + `truncated` (**A7 amended, A7 D-18**). |
| D-4 | Adapters: A6 says Claude and ChatGPT for main tasks + Tinker; Q10.11 lists anthropic, openai, self_hosted. | **v1: Claude, OpenAI, Tinker, fixture.** (OpenAI first left open as U10-1, then confirmed by Deepika in the review.) Self-hosted later phase. |
| D-5 | Cross-provider fallback: Q10.39 (disabled initially) vs A4 NFR-013/014 (alternate model or provider on later attempts) and A2 D-9. | **A4 kept as is**, with A2 D-9's pre-test and data-policy conditions; Q10.39 risks are the qualification checklist. |
| D-6 | Per-incident model concurrency: Q10.31 SEV1–SEV4 = 4/3/2/1. | **Left open** (U10-2, with A4 U4-2). |
| D-7 | Q10.37 platform-wide retry budget (10–20 %). | **Not added.** A8's single retry owner and attempt limits only. |
| D-8 | Q10.32 DEADLINE_EXCEEDED state vs A8 / A9 §9.10. | **Reason code `deadline_exceeded`**; incident phase ESCALATED; no new state. |
| D-9 | Usage status: A7 reservation status vs Q10.35 usage states. | **Both:** A7 reservation status kept; `usage_status` added to ModelAttempt (**A7 amended, A7 D-18**). |
| D-10 | Chunk sizes: Q10.43 gives two sets. | **Left open** (U10-3), tuned by §10.13. |
| D-11 | How immutable index revisions are stored with SQLite FTS5. | **Left open** (U10-4); requirement recorded. |
| D-12 | Retrieval identity for alert-triggered investigations with no human requester (Q10.56). | **Scoped service identity** (owning team + organization-wide runbooks), never all-access. |
| D-13 | Multi-user investigations: intersection vs per-viewer filtering (Q10.56). | **Filter per viewer** (first left open as U10-5, then decided by Deepika in the review). |
| D-14 | Q10.30 queue `model-activities`; Q10.33 example 30 s / 10 min. | **A8 `analysis` queue and A4 T-1 / A8 §8.5 timeouts**; Q10.30 / Q10.33 values illustrative. |
| D-15 | Q10.61 per-call allocation (20k / 4k …) and evidence score weights. | **Illustrative only**; no values adopted. |
| D-16 | Q10.61 evidence tiers P0–P4 clash with incident priority P0–P3. | **Renamed E0–E4.** |
| D-17 | Gemini appears in Q10.18's example table. | **Left out**, per the A6 decision not to add Gemini. |
| D-18 | Group discussion differs from final answers (e.g. Q10.17 "use alternate provider" after a refusal; Q10.46 rare terms "least important"; Q10.47 vectors "faster"; Q10.59 scoring contradictions). | **Final answers used.** |
| D-19 | Retrieval evaluation starting size: Q10.51 suggests about 50–100 labelled queries covering all query types (first recorded as assumption A10-1). | **No starting size set** (Deepika, review 2026-12-18). The evaluation set grows from production failures; method unchanged. A10-1 removed. |

## Assumptions (provisional)

| ID | Assumption | Owner | Validate when | Section |
|---|---|---|---|---|
| — | None. (A10-1, a 50–100 query starting set, was removed in review; see D-19.) | | | |

## Unknowns (open)

| ID | Unknown | Owner | Blocks |
|---|---|---|---|
| U10-2 | Per-incident ceiling on concurrent model requests by priority (Q10.31 example not adopted) | Deepika | §10.6, with A4 U4-2 |
| U10-3 | Chunk size target, maximum, minimum and overlap (Q10.43's two sets) | Deepika | §10.10, §10.13 tuning |
| U10-4 | Physical storage of immutable index revisions with SQLite FTS5 | Deepika | §10.9 implementation |
| U10-6 | Staleness signal weights for `staleness_score` (Q10.54 says provisional, no values) | Deepika | §10.9 stale detection |

**Open items from earlier layers:**
- U6-6: primary and secondary provider.
- U2-1 / U4-1 / A4 D-3: spend caps.
- U4-2: concurrency split.

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| ChatGPT as a main-task provider | A6 ADR-014 | D-4: OpenAI adapter in v1. Consistent |
| Alternate-provider attempts | A4 NFR-013/014, A2 D-9 | D-5: A4 kept |
| Retry ownership, SDK retries off | A8 D-6 | Consistent |
| Model-call timeouts, queue | A4 NFR-013, A8 §8.5, D-7 | D-14 |
| Investigation time window | A4 T-1, A2 §2.4 | D-14: A4 T-1 |
| Deadline expiry outcome | A8 phases, A9 §9.10 | D-8 |
| ModelAttempt validation outcome, usage status | A7 Q7.14 | D-3, D-9: A7 amended (A7 D-18) |
| Budget ledger, reservation | A7 Q7.15 | Consistent; Budget Manager inside the gateway in v1 |
| Spend values | A4 T-2, U2-1 | Still open |
| BM25 first; hybrid only on measured need | A6 ADR-015, D-4 | Consistent: vector / hybrid marked later phase |
| Runbook retrieval tool | A9 `retrieve_runbooks` (T1) | Consistent |
| Telemetry credentials on-behalf-of the requester | A2 D-10, A5 D-3 | Unchanged for telemetry; D-12 covers runbook retrieval when there is no requester |
| Evidence and claim provenance | A9 §9.5, §9.7 | Consistent (claim-level provenance in summaries) |
| Small artifacts in PostgreSQL | A7 D-16 | Consistent (raw document copies, prompts, requests, responses) |
| Incident priority labels | A3 D-4 | D-16: evidence tiers renamed E0–E4 |
| Gemini | A6 (user decision) | D-17 |

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (64) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(none recorded)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
