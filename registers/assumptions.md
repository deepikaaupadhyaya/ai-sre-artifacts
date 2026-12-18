# Assumptions Register

Every assumption is provisional until validated. Collected from the Assumptions section of each layer's artifact; the artifact stays the source. Layer L7 has no assumptions of its own (A5-1 also covers the Q7.39 matrices).

| ID | Layer | Assumption | Owner | Validate when / how | Status | Invalidates if wrong |
|---|---|---|---|---|---|---|
| A1-1 | L1 | Engineers spend more time diagnosing than fixing | Deepika | Baseline of 4–8 weeks of incident data (1.6) | Provisional | Affects: Problem statement, MVP focus |
| A1-2 | L1 | Service ownership metadata exists and is mostly accurate | Deepika | Audit of the ownership registry during L2 scoping | Provisional | Affects: UC-7 routing |
| A1-3 | L1 | The evidence sources (logs, metrics, traces, deploy/config history) can be reached read-only | Deepika | L2 Q2.5–Q2.6 integration review | Provisional | Affects: UC-3, UC-4 |
| A1-4 | L1 | Monitoring raises the alert. Humans don't have to spot it. | Deepika | Reference scenario. Confirm in L3. | Provisional | Affects: UC-1 |
| A1-6 | L1 | An on-call rota and escalation policy exist for each service | Deepika | L2 environment review | Provisional | Affects: Target users, routing |
| A1-7 | L1 | The config change in the reference scenario can be reverted safely | Deepika | L3 Incident A catalog | Provisional | Affects: Demo, conditional rollback |
| A2-1 | L2 | The first customer is a single organization | Deepika | Stakeholder confirmation | Provisional | Affects: Tenancy (2.1) |
| A2-2 | L2 | The pilot org's critical services are mostly Python | Deepika | Service inventory by language, criticality and incident frequency | Provisional | Affects: 2.2 |
| A2-3 | L2 | Concurrency of 3–5 normal, up to 30 burst | Deepika | Load test with burst alerts | Provisional | Affects: 2.4 |
| A2-4 | L2 | Investigation time budgets (P0 2–5 min … P3 15–20 min) | Deepika | Run on synthetic and historical incidents. Tune by P95 | Provisional | Affects: 2.4 |
| A2-5 | L2 | Per-severity model cost caps | Deepika | Pilot token and cost tracking against cost per successful investigation | Provisional | Affects: 2.4 |
| A2-6 | L2 | An external managed model is good enough (PA-1) | Deepika | Benchmark on incident fixtures | Provisional | Affects: 2.5 |
| A2-7 | L2 | Incident data may go to an external provider (PA-2) | Deepika | Security and compliance review | Provisional | Affects: 2.5, D-9 |
| A2-8 | L2 | Existing tools expose read APIs for logs, metrics, traces, deploys and source | Deepika | Integration proof of concept | Provisional | Affects: 2.1 |
| A2-9 | L2 | One PostgreSQL instance handles v1 data volume | Deepika | Storage estimate + load test | Provisional | Affects: 2.7 |
| A2-10 | L2 | VM or managed containers are enough without Kubernetes | Deepika | Deploy and monitor utilization and operational effort | Provisional | Affects: 2.3 |
| A3-1 | L3 | Example SLOs (99.9% availability, 99.5% success, 95% < 300 ms, 99.9% order success) | Deepika | The organization's incident policy | Provisional | Affects: 3.1 |
| A3-2 | L3 | Incident A's normal pool utilization ≈ 40% and recovery target p99 < 800 ms | Deepika | Baseline metrics for order-service | Provisional | Affects: 3.4, 3.10 |
| A3-3 | L3 | Watch window of 15 min after mitigation (minimum; length by priority set by A11 D-11: 15-min floor + Q11.86 failure-type windows), no-ack window of 5 min | Deepika | Incident policy | Provisional | Affects: 3.2, 3.10 |
| A3-4 | L3 | All timestamps, versions, commits and counts in the incident examples are illustrative fixtures | Deepika | Synthetic fixtures (A2 §2.2) | Provisional | Affects: 3.1–3.10 |
| A4-1 | L4 | Durable write p95 100–250 ms, client RTT 100–300 ms | Deepika | Benchmark chosen datastore, measure real submitters (Q4.28) | Provisional | Affects: NFR-P1 |
| A4-2 | L4 | Relay / CDC lag 100–500 ms | Deepika | Benchmark relay mechanism (Q4.29) | Provisional | Affects: NFR-P2–P5 |
| A4-3 | L4 | Model first-token p95 2–8 s | Deepika | Provider baseline (Q4.30) | Provisional | Affects: NFR-013 |
| A4-4 | L4 | Most malformed outputs recover on the first repair retry | Deepika | Baseline (Q4.31) | Provisional | Affects: NFR-014 |
| A4-5 | L4 | Approval staleness window of hours, not days | Deepika | Deploy and change frequency (Q4.32) | Provisional | Affects: NFR-015 |
| A5-1 | L5 | The Q5.22 permission matrix (Viewer, Engineer, On-call SRE, Service owner, Production approver, Platform administrator) matches the pilot organization's roles. The answer itself says it must be validated | Deepika | Pilot organization reviews role definitions and approval policy | Provisional | Affects: 5.6 (SC-3) |
| A5-2 | L5 | The pilot organization has a corporate identity provider that supports SSO and MFA, and an authoritative service registry with ownership | Deepika | Integration proof of concept (with A2-8) | Provisional | Affects: 5.6 (SC-1, SC-3, SC-4) |
| A6-1 | L6 | The hosting environment offers hardware virtualization (bare metal or nested) for microVMs; otherwise the gated managed sandbox applies (Q6.30 asks to verify at selection) | Deepika | Hosting selection | Provisional | Affects: 6.4 (ADR-016) |
| A6-2 | L6 | Temporal meets the workflow needs (Q6.26 "subject to proof of concept") | Deepika | Temporal proof of concept | Provisional | Affects: 6.4 (ADR-013) |
| A6-3 | L6 | A common codebase with coordinated schema evolution is acceptable, and runtime roles can be configured independently (stated as provisional in Q6.8) | Deepika | First multi-entrypoint deployment | Provisional | Affects: 6.2 |
| A8-2 | L8 | The Q8.18 timeout values are a workable starting point; Q8.18 says they are illustrative and should come from measured p99 latency | Deepika | Latency measurement in the pilot | Provisional | Affects: 8.5 |
| A9-1 | L9 | 20 model calls and 30 evidence tool calls per investigation are enough for v1 synthetic incidents (Q9.35 calls these starting assumptions) | Deepika | Replay of the A3 synthetic incidents; compare with per-class p95 | Provisional | Affects: 9.9, 9.10 |
| A9-2 | L9 | The Q9.43 V1 retrieval caps (±15 min default, 24 h max window, 500 records, 256 KiB, 8,000 tokens, 3 concurrent queries) fit real telemetry volumes; Q9.43 says they need calibration | Deepika | Measure against telemetry volumes, provider behavior and severity in the pilot | Provisional | Affects: 9.4 |
| A11-1 | L11 | The Q11.11 repair caps (3 candidates, 2 revisions each, 6 total, 2 concurrent sandboxes, 5 files, 200 lines, 120 s per revision, 10 min repair stage, $2) are workable; Q11.11 calls them starting values to calibrate | Deepika | Replay Incidents A, B, C (A3) in the sandbox; compare with workload measurements and service risk | Provisional | Affects: §11.1 caps, A8 §8.5 sandbox row, A4 T-1 patch row |
| A11-2 | L11 | A 15-minute floor plus Q11.86's failure-type windows (after a stabilization period) is long enough to establish recovery | Deepika | Pilot: compare verdicts with later reopen / recurrence data | Provisional | Affects: §11.12 observation window, A8 VERIFYING_RECOVERY |
| A12-1 | L12 | New Layer 12 numbers marked (start) are workable starting values: health cadence 30–60 s; queue job 10–30 s; 2σ model drift; 3× p90 cost outlier; 10% unknown-outcome alert; telemetry buffer 10,000 spans / 500 MB, 5 s export timeout, 10 min degrade; 20 concurrent model requests; 20% reserved critical capacity; queue alerts 70 / 90%; 2–5 min drain; 30 s Retry-After; canary 5 / 10 / 25 / 50%; p95 ≤ +10% | Deepika | Load tests and the pilot | Provisional | Affects: A12 §12.1–§12.4, §12.11 |
| A12-2 | L12 | The Q12.47 retention durations are acceptable defaults | Deepika | Review against client agreements, privacy obligations, security requirements and storage budget | Provisional | Affects: A12 §12.7 |

## Provider assumptions (A2 §2.5)

A2 lists these without an owner or validation condition. PA-1 and PA-2 are tracked as A2-6 and A2-7.

| ID | Layer | Assumption | Owner | Validate when / how | Status | Invalidates if wrong |
|---|---|---|---|---|---|---|
| PA-1 | L2 | An external managed model can do the root-cause reasoning on our incident evidence | Deepika | See A2-6 | Provisional | Fallback: Retrieval → fine-tuning → custom model (Q2.11 path) |
| PA-2 | L2 | Incident data may be sent to an external model provider | Deepika | See A2-7 | Provisional | Fallback: Masking, private model hosting, or a different deployment |
| PA-3 | L2 | The provider supports tool calling, structured output and enough context | Deepika | Not stated in A2 | Provisional | Fallback: A different model or provider. Redesign the workflow |
| PA-4 | L2 | Provider pricing keeps the per-incident budget sustainable | Deepika | Not stated in A2 | Provisional | Fallback: Model routing, caching, self-hosting evaluation |
| PA-5 | L2 | The provider is available enough, and failure falls back to degraded mode | Deepika | Not stated in A2 | Provisional | Fallback: Gateway + tested fallback provider |
