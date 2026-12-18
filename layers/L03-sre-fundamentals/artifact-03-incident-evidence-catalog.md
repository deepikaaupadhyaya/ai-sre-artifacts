# Artifact 3 — Incident and Evidence Catalog

**Layer:** L03 · SRE Fundamentals
**Central question:** How does an incident actually happen?
**Built from:** [A1 — Product Requirements Document](../L01-problem-discovery/artifact-01-prd.md), [A2 — Scope and Constraints](../L02-scope-constraints/artifact-02-scope.md)
**Sources:** `inputs/conversation_log.docx` (final answers, Q3.1–Q3.37), `inputs/group_discussion.docx` (raw team thinking)
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-17

> **Layer rule (worksheet):** understand the domain before designing the automation. This catalog describes how software fails and how engineers investigate it. It does not design the platform. Every section below is completed for each of the three incidents (A, B, C).

## Section tracker

| Required section | Questions answered | Done |
|---|---|---|
| 3.1 Initial alert | Q3.9, Q3.10, Q3.11, Q3.22 | ☑ |
| 3.2 Service context | Q3.1, Q3.2, Q3.3, Q3.4, Q3.5, Q3.6, Q3.15, Q3.16, Q3.32 | ☑ |
| 3.3 Logs | Q3.17, Q3.20, Q3.31 | ☑ |
| 3.4 Metrics | Q3.18, Q3.21, Q3.22, Q3.23, Q3.24, Q3.25, Q3.28, Q3.29 | ☑ |
| 3.5 Traces | Q3.19, Q3.30 | ☑ |
| 3.6 Deployment changes | Q3.6, Q3.7, Q3.8, Q3.14, Q3.26 | ☑ |
| 3.7 Expected root cause | Q3.8, Q3.12, Q3.33 | ☑ |
| 3.8 Supporting evidence | Q3.33, Q3.34 | ☑ |
| 3.9 Contradicting evidence | Q3.27, Q3.35 | ☑ |
| 3.10 Expected escalation behavior | Q3.13, Q3.14, Q3.16, Q3.36, Q3.37 | ☑ |

All 37 questions map to at least one section.

---

## The three incidents

| ID | Name | Worksheet definition | Catalog example (from final answers) |
|---|---|---|---|
| **A** | Configuration regression | A deployment changes a configuration value and the application begins returning HTTP 500 errors. | **INC-001** · order-service v2.40.0 → v2.41.0 · `DB_POOL_MAX` 50 → 10 → pool exhaustion → acquisition timeouts → HTTP 500 |
| **B** | Code regression | A deployment introduces a defect in application code that causes previously working functionality to fail. | order-service v1.4.2 → v1.5.0 (discount feature) · payment call sends `total_amount` instead of `amount` → payment rejected → `POST /api/orders` HTTP 500 |
| **C** | Insufficient evidence | The application fails, but the available telemetry is incomplete and does not identify a cause. | Gateway reports 35% HTTP 5xx · latency up at 10:05 · logs, traces and deploy history missing or incomplete |

## Diagram A — Incident A causal chain and the alternative explanation (Q3.33, Q3.35)

```mermaid
flowchart TD
    D["Deploy v2.41.0<br/>DB_POOL_MAX 50 → 10"] --> P["Connection pool saturates<br/>pool utilization 100%"]
    P --> W["Requests wait for a connection<br/>acquisition wait rises"]
    W --> T["Acquisition timeouts"]
    T --> E["HTTP 500 responses increase"]
    E --> AL(["Monitoring alert"])

    X["Independent DB failure<br/>failover · restart · network"] -. "rival hypothesis H2" .-> E

    Q{"Which signal moved first,<br/>and on which instances?"}
    E --> Q
    Q -->|"new-version instances only,<br/>after config became effective"| H1["Supports H1:<br/>deployment / config regression"]
    Q -->|"old + new fail alike, other services fail,<br/>DB error predates deploy"| H2["Supports H2:<br/>independent database incident"]
```

## Diagram B — How each incident is investigated (Q3.12, Q3.33, Q3.37)

```mermaid
flowchart TD
    ALERT(["Alert"]) --> COMMON["Common evidence package<br/>impact · timeline · logs · metrics · traces ·<br/>deploy + config history · dependency health ·<br/>telemetry quality"]
    COMMON --> A["Incident A<br/>config diff · when each instance loaded it ·<br/>pool metrics · old vs new config instances"]
    COMMON --> B["Incident B<br/>source diff · stack traces · failing endpoint ·<br/>old vs new version · reproduce"]
    COMMON --> C["Incident C<br/>external checks · telemetry coverage ·<br/>monitoring health · safe read-only diagnostics"]
    A --> HA["Hypothesis: config caused 500s"]
    B --> HB["Hypothesis: code change broke payment call"]
    C --> HC["No hypothesis survives<br/>root cause not established"]
    HA --> V{"Supported by mechanism,<br/>scope and intervention?"}
    HB --> V
    V -->|yes| R["Recommend revert / rollback / fix forward<br/>human approval · verify recovery"]
    V -->|no| ESC
    HC --> ESC(["Stop and escalate<br/>with complete brief"])
```

---

## 3.1 Initial alert

**Answers:** Q3.9, Q3.10, Q3.11, Q3.22

**When a situation is declared an incident (Q3.9).** Any of these is enough:
1. Significant user impact.
2. Business operations are affected.
3. A critical component is unavailable.
4. Normal operating limits (SLOs) are exceeded. A serious failure can be declared before the SLO is breached.
5. Data integrity or security is at risk.
6. A coordinated response across teams is needed.

**Example SLOs (illustrative):**

| SLI | Example SLO |
|---|---|
| Application availability | 99.9% |
| API request success rate | 99.5% |
| API response latency | 95% of requests under 300 ms |
| Order creation success rate | 99.9% |

**Classifying the alert (Q3.10, Q3.11)**

| Class | Signal |
|---|---|
| Complete outage | Almost no successful requests, or critical functionality unavailable |
| Partial outage | Some requests or functionality work, but significant failures exist. Example: 40% of requests failing |
| Latency degradation | Requests succeed but slowly. Example: 100 ms → 8 s |

- A partial outage can be as serious as a complete one.
- An 8 s response can count as *unavailable* under a latency SLO, or once the client times out.
- HTTP 200 does not mean healthy.

**Severity is judged on five dimensions (Q3.22)**
- **Magnitude:** error rate plus the absolute number of failures.
- **Reach:** broken down by route, region, version, instance and segment.
- **Criticality:** checkout, login and payment matter more than other routes.
- **Duration and trend:** the 1 min, 5 min and 1 h windows.
- **Error-budget burn rate:** example: 30% errors against a 99.9% SLO is a 300× burn, which empties a 30-day budget in about 2.4 h.

**Severity labels:** this catalog uses **P0–P3**, as in A2 §2.4 (Decision D-4).

| Incident | What the alert shows | Classification | Severity |
|---|---|---|---|
| **A** | order-service HTTP 500 errors increase after v2.41.0. The error tracker shows `DatabaseTimeoutError` first seen 10:05, release v2.41.0 | Partial or complete outage, depending on error share (not stated) | Not stated in answers |
| **B** | **Order API error rate 35%** (baseline 0.1%). Recent deployment v1.5.0. Affected: order creation and payment processing. Marked *Critical* | Partial outage of a critical function. Product browsing still works | **P0 – Critical** |
| **C** | Gateway reports **35% HTTP 5xx**. Application latency up at 10:05. External health checks fail | Partial outage, confirmed externally | Not stated in answers |

## 3.2 Service context

**Answers:** Q3.1, Q3.2, Q3.3, Q3.4, Q3.5, Q3.6, Q3.15, Q3.16, Q3.32

**Reference application: `order-service`** (Decision D-1). A Python e-commerce web application.

| Component | Role |
|---|---|
| Edge layer (reverse proxy / load balancer, optional API gateway, WAF, CDN) | Owns the public interface: TLS, routing to healthy instances, health checks, coarse rate limits, connection draining, access logs (Q3.4) |
| order-service application | Business API: `POST /api/orders`, `GET /api/products`. Runs business logic, validation, authorization and error handling (Q3.3, Q3.4) |
| `orders-db` (relational database, e.g. PostgreSQL / MySQL) | Persistent customer and order data, transactions, backups and recovery (Q3.5) |
| Payment service | External dependency called during order creation (Q3.8) |
| Other dependencies | Cache, queues and background jobs, the identity provider, inventory-service (Q3.2, Q3.35) |

**How a request travels (Q3.1, Q3.3)**
- The path is: client → DNS → network/TLS → CDN or load balancer → web server → application → database and dependencies → response.
- The same symptom can come from any layer. **Trace to the first component that failed.**
- Inside the application, each stage can raise its own errors:
  1. accept the connection,
  2. edge policy,
  3. routing,
  4. middleware,
  5. authentication,
  6. authorization,
  7. validation,
  8. business logic,
  9. dependency calls,
  10. error handling,
  11. the response path,
  12. client handling.
- Reading an error:
  - Is it 4xx or 5xx?
  - Which component returned it?
  - How long did it take? An error that arrives exactly at the timeout value points to a hung dependency.
  - Is it consistent across requests?
  - What is the correlation ID?

**Under load (Q3.2)**
- Each component has its own job, and each shows overload differently:
  - edge,
  - app servers,
  - authentication,
  - business logic,
  - caching,
  - data layer,
  - asynchronous work,
  - elasticity,
  - observability.
- The usual mechanism is **saturation**: one limited resource fills up, latency rises, callers retry, and the extra load makes things worse.
- Rising latency is the early warning.
- The component raising the alert is rarely the bottleneck itself.

**Deployment pipeline (Q3.6)**
1. commit
2. review and CI
3. immutable artifact
4. promotion with config injected at deploy time
5. release approval and change record
6. expand-then-contract migrations
7. gradual rollout (rolling, canary or blue-green)
8. startup and readiness checks
9. traffic shift and connection draining
10. verification
11. completion or rollback
12. post-deploy follow-through

**Incident lifecycle (Q3.15):** Detected → Acknowledged/Triaged → Investigating → Mitigating → Monitoring/Verifying (agreed window, e.g. 15 min) → Resolved → Postmortem → Closed.
- Mitigation can run in parallel with investigation.
- Moving back a stage is allowed, with a reason.
- "Resolved" means recovery has been verified.
- Metrics: MTTD, MTTA, MTTM, MTTR, reopen rate and escalation rate.

**Ownership and handoff (Q3.16)**
- At any moment, exactly one named owner.
- A handoff is complete only when the receiver acknowledges it.
- Escalate with evidence.
- Keep one incident record and one channel.
- The handoff brief covers:
  - what is happening,
  - the timeline,
  - the evidence,
  - what has been ruled out,
  - what is in flight,
  - the ask,
  - risks.

**How engineers reach the tools (Q3.32)**
- An integration layer with capability contracts: `QueryMetrics`, `SearchLogs`, `GetTrace`, `GetChanges`, `GetErrors`.
- It includes:
  - provider adapters,
  - a service registry (canonical identities),
  - an evidence normalizer,
  - policy enforcement,
  - event ingestion,
  - audit and replay.
- It sits over Prometheus, Loki, Tempo, Sentry, GitHub and incident tools.
- If a source is unavailable, record that it is unavailable. Never treat it as "no data".

| Incident | Service context specific to the incident |
|---|---|
| **A** | order-service talking to `orders-db` through a connection pool. Region `ap-south-1`, production, canary/rolling rollout |
| **B** | `POST /api/orders` → cart validation → discount calculation → payment service call → order creation. `GET /api/products` unaffected |
| **C** | Same order-service. The failure is visible at the gateway, but the application telemetry path is incomplete |

## 3.3 Logs

**Answers:** Q3.17, Q3.20, Q3.31

**Every event records (Q3.17):**
- **When:** UTC timestamp, at millisecond precision or better.
- **Where:** service, version, environment, host or pod, region.
- **How bad:** severity.
- **What:** a stable event code plus a message.
- **Which request:** trace, span and correlation IDs.
- **Context:** endpoint and entity IDs, with user IDs hashed.
- **Outcome:** result, duration, status.

**Errors also record:**
- type, message and stack trace,
- the cause chain,
- which dependency was involved, and the limit it hit,
- retry information,
- the state at the moment of failure (pool size, active connections, config version),
- whether the error was handled.

**Never logged:** secrets, card or ID numbers, full request or response bodies by default. Repeated identical noise is rate-limited.

**Why logs alone are not enough (Q3.20)**
- Coverage is incomplete, and logs are lossy under load.
- They are often sampled.
- One failure can produce many lines.
- Wording is inconsistent, so searches miss or double count.
- There is **no denominator**, so you can't compute a failure rate.
- They are expensive to aggregate and limited by retention.
- Clocks skew between hosts.
- A crashed instance may never ship its last lines, and shipping retries can create duplicates.
- **Logs explain *why*. Metrics count *how many*.**

**Error-tracker evidence (Q3.31)**
- Keep:
  - provenance (source, query, fetch time, link),
  - freshness,
  - the fingerprint group, treated as a hypothesis,
  - deduplication against related alerts.
- If the tracker is down, keep investigating with other sources.
- Treat the text of error messages as **untrusted data**.

| Incident | Logs expected |
|---|---|
| **A** | `DatabaseTimeoutError` in order-service. Error tracker: `ISSUE-1042`, first seen 2026-11-23 10:05Z, last seen 10:15Z, 2,400 occurrences, release v2.41.0, `trace-7821`. Pool acquisition timeouts |
| **B** | `10:32:01 Received POST /api/orders` → `Validating cart` → `Calculating discount` → `10:32:02 Calling payment service` → `ERROR Payment request rejected` → `ERROR Missing required field: amount` → `ERROR Order creation failed` |
| **C** | **Application logs missing for the affected period** |

## 3.4 Metrics

**Answers:** Q3.18, Q3.21, Q3.22, Q3.23, Q3.24, Q3.25, Q3.28, Q3.29

**Core measurements (Q3.18, Q3.21)**
- `requests_total` (counter, labelled by service, route, method, status class and outcome).
- `request_duration_seconds` (histogram, giving p50, p95 and p99). Buckets sit around the SLO.
- `requests_in_flight`.
- `errors_total` by stable error code.
- `dependency_requests_total` / `dependency_duration_seconds`.
- `retries_total` / `timeouts_total`.
- Saturation gauges: pool in use, pool max, pool waiters, queue depth, CPU, memory.
- `build_info` (version and config version).
- Business counters: `checkouts_started_total` / `checkouts_completed_total`.

**Definitions**
- **Failed** = 5xx, timeouts, and errors raised before any response was sent.
- Client 4xx errors and declined cards are counted separately.
- Failures in the last hour = the increase in the counter over 1 h.

**Resource saturation (Q3.23–Q3.25)**
- **CPU:** look for *waiting*, not just *using*:
  - run-queue length per core,
  - pressure-stall information (PSI),
  - container throttling,
  - steal time,
  - p99 latency,
  - requests in flight.
- **Memory growth:** usage trend, garbage collection and out-of-memory kills.
- **Job backlog:**
  - queue depth and oldest job age,
  - consumer lag,
  - processing rate,
  - background system health.

**Collection and dashboards (Q3.28, Q3.29)**
- The metrics system calculates error and success rates, builds histograms, shows correlations and links each measurement to its service.
- Dashboards show:
  - service load and failure rate,
  - spikes,
  - response time and latency,
  - CPU and resource allocation.

| Incident | Metrics expected |
|---|---|
| **A** | Pool utilization at **100%** (normal ≈ 40%). Acquisition wait rising. Timeouts rising. HTTP 500 rising. Instances on the old config stay healthy under comparable load. Recovery targets: pool ≈ 40%, **p99 < 800 ms**, 5xx under SLO |
| **B** | Order API error rate **35%** (baseline 0.1%). Error rate and latency broken down by endpoint and by version: only v1.5.0 fails |
| **C** | Gateway 5xx 35%. Application latency up at 10:05. Error rates and resource health only where available |

## 3.5 Traces

**Answers:** Q3.19, Q3.30

**Rebuilding a request's journey (Q3.19)**
1. Assign a trace ID at the edge and return it to the client.
2. Propagate context on every hop, including across async boundaries.
3. Record structured spans.
4. Find the trace from an ID, a log line or a failed span.
5. Read the tree: order, durations, the first failing span, and gaps between spans.
6. Pivot to logs using the trace ID.
7. **Find where the failure started, not just the service that reported it.**
8. Compare against healthy traces.

**What breaks reconstruction**
- dropped headers,
- sampling that throws away errors,
- async hops,
- clock skew,
- uninstrumented hops,
- hidden retries,
- short retention.

**Standards (Q3.30):** OpenTelemetry-style trace context propagation. The group also mentioned a dashboard.

| Incident | Traces expected |
|---|---|
| **A** | Requests spend their time **waiting for a database connection**, not in the query itself |
| **B** | `POST /api/orders`: Order API ✓ → Cart validation ✓ → Discount calculation ✓ → **Payment service request ✗** (amount missing) → Order creation ✗ |
| **C** | **Distributed traces unavailable** |

## 3.6 Deployment changes

**Answers:** Q3.6, Q3.7, Q3.8, Q3.14, Q3.26

**Deployment metadata to record (Q3.26):**
- deployment ID, service, previous and new version,
- commit hash and artifact digest,
- start and end times,
- environment, region or cluster,
- rollout strategy,
- who or what deployed it,
- **configuration changes**,
- database migrations,
- status,
- rollback reference.

**Record every change,** not only code: config, flags, infrastructure, dependencies, schema and data. Keep them all on one UTC clock.

**Configuration vs code (Q3.7)**
- Compare commit **and** artifact digest, plus the effective config values and when each instance loaded them.
- Use controlled comparisons:

| Test | Code | Config |
|---|---|---|
| 1 | Same artifact | Old config |
| 2 | Same artifact | New config |
| 3 | Previous artifact | New config |
| 4 | Previous artifact | Old config |

- Run these in staging, not production.
- Compare secrets by version or fingerprint, never by value.

**Isolating a regression (Q3.8)**
1. Identify what stopped working.
2. Find the last known-good deployment.
3. Compare the code and configuration changes.
4. Inspect logs, metrics and traces.
5. Diff the code (`git diff`, `git bisect`).
6. Reproduce and confirm.
7. Roll back or fix forward.
8. Verify recovery.

**Going back to a working version (Q3.14)**
- **Methods:**
  - redeploy the previous artifact,
  - platform-native rollback,
  - switch traffic back (blue/green),
  - abort the canary,
  - turn the feature flag off,
  - git revert and redeploy,
  - revert only the config.
- Prefer an artifact that has already been built.
- **Check rollback safety first:** migrations, data formats, queue messages, API contracts, and config that must revert together.
- A human approves the rollback.

| Incident | Deployment changes |
|---|---|
| **A** | `deploy-1042` · order-service · **v2.40.0 → v2.41.0** · commit `a3f9b21` · 10:00–10:05 · production · `ap-south-1` · canary/rolling · CI/CD workflow · **`DB_POOL_MAX: 50 → 10`** · rollback reference v2.40.0 |
| **B** | **v1.4.2 → v1.5.0** · commit `a81f2c` → `b93d71` · image `ecommerce:v1.4.2` → `ecommerce:v1.5.0` · 9:00 AM → 10:30 AM · main change: discount feature added. Also check config, schema, third-party API versions, libraries, flags and infrastructure |
| **C** | **Deployment history incomplete** |

## 3.7 Expected root cause

**Answers:** Q3.8, Q3.12, Q3.33

**How to investigate (Q3.12)**
1. Define the failure.
2. Build one timeline.
3. Correlate logs, traces, metrics and changes.
4. Localize to the **earliest supported failure**.
5. Generate hypotheses that can be tested and disproved.
6. Test them.
7. Establish the causal chain.
8. Mitigate and verify.
9. Document.

Keep apart the root cause, the immediate technical failure, the effect that spreads, and the symptom users see. Keep *observed facts*, *hypotheses*, *confirmed findings* and *recommended actions* separate.

| Incident | Expected root cause | Causal chain |
|---|---|---|
| **A** | The connection-pool limit was reduced from 50 to 10 by deployment v2.41.0 | Deploy → pool misconfigured → pool saturated → connection waits → acquisition timeouts → HTTP 500 |
| **B** | While adding the discount feature, the payment call's field was changed from `amount` to `total_amount`, which no longer matches the payment-service contract | v1.5.0 → wrong payment payload → payment rejected ("missing required field: amount") → order creation fails → `POST /api/orders` HTTP 500 |
| **C** | **Undetermined.** The incident is confirmed, but the root cause is not established | — |

A diagnosis stays a **hypothesis** until it is reproduced or an intervention confirms it, and recovery is verified (Q3.8, Q3.33).

## 3.8 Supporting evidence

**Answers:** Q3.33, Q3.34

**Common evidence package for all incidents (Q3.33):**
- incident context and user impact,
- timeline,
- application logs and metrics,
- traces,
- deployment and configuration history,
- dependency health,
- **telemetry quality**.

Every item keeps its source, timestamp, service identity and collection status.

**What strengthens a deployment hypothesis (Q3.34)**

| Evidence | Observation |
|---|---|
| Temporal precedence | Errors start after the new instances receive traffic |
| Scope alignment | New-version instances fail. Comparable old ones stay healthy |
| Failure signature | Errors occur in code paths the release changed |
| Mechanism | The diff explains the intermediate telemetry |
| Rollout exposure | Failure rate rises as traffic moves to the new version |
| Controlled comparison | The same requests succeed on the old version and fail on the new |
| Intervention | A safe revert or rollback restores behavior |
| Reproduction | The failure appears with the change and disappears without it |
| Alternative checks | No dependency outage or unrelated change explains the symptoms |

| Incident | Supporting evidence |
|---|---|
| **A** | The config diff shows `DB_POOL_MAX` 50 → 10. The new value was **actually applied** before the saturation began. Pool at 100% and acquisition wait rising, followed by timeouts and then 500s. Old-config instances stay healthy. A config diff **alone is not enough**. Confidence rises if an approved revert restores service |
| **B** | Previous version v1.4.2 processed orders. Errors rose immediately after v1.5.0. The payment provider rejects requests for a missing `amount`. The diff shows `amount` → `total_amount`. v1.4.2 sends `amount=500` and succeeds. v1.5.0 sends `total_amount=450` and fails. Reproduced in staging. Errors occur only on v1.5.0 instances |
| **C** | Confirmed: gateway 35% 5xx, latency up at 10:05, external checks failing. Evidence gaps: application logs, traces, deployment history. Distinguish **"no errors observed"**, **"no data available"** and **"incomplete evidence"** |

## 3.9 Contradicting evidence

**Answers:** Q3.27, Q3.35

**Why timing alone proves nothing (Q3.27).** The error increase could come from another cause, such as repeated service calls or higher server load. Coincident timing is a lead, not proof.

**Observations that contradict a deployment hypothesis (Q3.35)**

| # | Observation | Strength |
|---|---|---|
| 1 | Old-version instances fail just as much | Very strong |
| 2 | Other services that didn't deploy fail the same way | Very strong |
| 3 | The database failure started before the deploy | Very strong |
| 4 | Database-side evidence of an independent trigger (failover, node loss, credential rotation, connection cap) | Strong |
| 5 | Reverting doesn't help | Very strong |
| 6 | Onset doesn't match the rollout stage | Strong |
| 7 | Error rate doesn't scale with exposure to the new version | Strong |
| 8 | Nothing in the diff explains the failure | Moderate to strong |
| 9 | The failure signature is unrelated to the change | Moderate |
| 10 | Intermediate signals move in the wrong order | Strong |
| 11 | The failure has happened before without a deploy | Moderate |
| 12 | A rival explanation covers all the evidence | Strong |
| 13 | It recovered with no change applied | Strong |

**Observations that look contradictory but aren't**
- DB errors only on new-version instances.
- "Too many clients" warnings that appear after the pool saturates.
- A database warning that was already there and didn't change.
- A DB weakness that the deploy exposed: here the deploy is the trigger and the database a contributing factor.

**Deciding question:** *which signal moved first, and on which instances?*

**Possible outcomes:**
- the deploy is the cause,
- the database is the cause,
- the deploy is the trigger, with a database-side weakness contributing.

In every case, state what remains unexplained.

| Incident | Contradicting evidence to look for |
|---|---|
| **A** | The H1-vs-H2 test in Diagram A: DB errors that began before 10:00, old and new instances failing alike, inventory-service also failing, a DB failover at the same time, recovery that tracks DB recovery rather than the revert. Q3.35's worked example (DB errors 10:00, failover 10:02, deploy 10:03, both versions recover at 10:12) favors an **independent DB incident** |
| **B** | Old v1.4.2 instances fail the same way. Payment provider outage. A failure not limited to the payment path. A rollback to v1.4.2 that doesn't restore orders |
| **C** | Not applicable: no leading hypothesis to contradict. Every candidate stays open |

## 3.10 Expected escalation behavior

**Answers:** Q3.13, Q3.14, Q3.16, Q3.36, Q3.37

**Ways to restore service (Q3.13)**
- **Options:**
  - roll back,
  - revert only the config,
  - turn off a feature flag,
  - roll forward with a hotfix,
  - scale,
  - restart,
  - shift or shed traffic,
  - fail over,
  - fix data or state,
  - a temporary workaround.
- Prefer the fastest action that removes the cause and is easiest to reverse.
- Sequence:
  1. choose,
  2. check preconditions,
  3. **get approval (on-call engineer + incident commander, nothing automatic)**,
  4. apply gradually,
  5. verify on the same signals,
  6. watch for **15 min or more**,
  7. communicate,
  8. close out.

**If the monitoring provider is down during the investigation (Q3.36)**
- **Unavailable is not zero.**
- Declare the gap, and freeze what was already learned, labelled with its age.
- Check whether the monitoring outage is itself part of the incident.
- Switch to independent sources.
- Narrow the claims and lower confidence explicitly.
- Prefer reversible, narrow actions, and verify recovery on a signal that still works.
- Escalate the monitoring outage to its own owner.
- Time-box the wait.
- When the source returns, recover carefully.
- Record it for the postmortem.

**When to stop and escalate (Q3.37)**
- Any one of these is enough on its own:
  - impact is severe or growing with no mitigation available,
  - the next step needs human authority,
  - it needs another team's expertise or access,
  - there is a possible security or data-integrity risk,
  - mitigation didn't move the signals.
- These usually combine:
  - no hypothesis survives,
  - the remaining hypotheses can't be tested,
  - the time-box has expired,
  - the investigation is repeating itself without progress,
  - evidence quality blocks any claim.
- **The escalation brief contains:**
  - state,
  - timeline,
  - hypotheses with evidence for and against,
  - evidence coverage,
  - gaps,
  - candidate next steps with their risk and the approver needed,
  - the ask and a deadline.
- **Rules:**
  - stop collecting but keep owning the incident,
  - escalate once, with a complete brief,
  - **never fill the gap with a guess**,
  - keep the incident open,
  - offer actions that need approval. Don't take them.

**Where escalations go (Q3.16, Q3.37)**

| Situation | Escalate to |
|---|---|
| Expertise gap | The owning team's on-call |
| Authority gap | Incident commander, then management |
| High or rising severity | Incident commander |
| Vendor problem | Vendor plus the internal owner |
| Telemetry problem | Platform/SRE |
| Security or data problem | Security on-call |
| No response | Secondary on-call, then manager. Log every attempt. No-ack window: e.g. 5 min |

| Incident | Expected escalation behavior |
|---|---|
| **A** | Recommend **reverting `DB_POOL_MAX` to 50** or **rolling back to v2.40.x**. Check that the DB can take the extra connections. Approval from on-call + incident commander. Canary on one instance. Verify pool ≈ 40%, p99 < 800 ms, 5xx under SLO and the alert cleared. Watch ≥ 15 min for retry storms or a thundering herd on `orders-db`. **Don't scale out**: more instances means more DB connections. Escalate to the DB team if the evidence favors H2 |
| **B** | Recommend **rolling back to v1.4.2** (check DB, migration and config compatibility first) or **fixing forward** (restore `amount`, add a regression test, canary). Get approval. Verify order and payment success, 500s back to baseline, and **no duplicate or partial orders** (idempotency). The diagnosis stays a hypothesis until recovery is verified |
| **C** | **Stop and escalate.** Report confirmed observations, evidence gaps and "root cause not established". Escalate the telemetry gap to Platform/SRE and the incident to the owner or incident commander. Safe, approved mitigation can continue. Keep the incident open |

---

## Decisions recorded while building this artifact

All confirmed by Deepika, 2026-12-17.

| ID | Conflict found in the sources | Decision |
|---|---|---|
| D-1 | The worksheet says "Python web application". The final answers use an e-commerce order-service. A1 and A2 don't name the app. | **order-service** (with `orders-db` and the payment service) is the reference application. |
| D-2 | Incident A: the final answers use `DB_POOL_MAX` 50 → 10 (INC-001). A2 §2.1 (Q2.6) uses a missing `PAYMENT_TIMEOUT` value. | Incident A = **`DB_POOL_MAX` 50 → 10**. A2's example stays as it is, as a separate illustration. |
| D-3 | Incident B: Q3.8 uses the payment field rename (v1.4.2 → v1.5.0). Q3.33 uses `calculate_discount(None)` (v2.41.0, which clashes with Incident A's version). | Incident B = **payment field `amount` → `total_amount`, v1.4.2 → v1.5.0**, versions kept as written. |
| D-4 | The Layer 3 answers use SEV-1 to SEV-4. A2 uses P0–P3. | The catalog uses **P0–P3** (A2). |
| D-5 | The Layer 3 answers name tools (Prometheus, Loki, Tempo, Sentry, GitHub, OpenTelemetry, kubectl). In A2 tool names were replaced by roles. | **Tool names kept** in Layer 3. |

## Assumptions (provisional)

Only values that the final answers themselves mark as illustrative. All four confirmed by Deepika, 2026-12-17.

| ID | Assumption | Owner | Validate when / how | Affects |
|---|---|---|---|---|
| A3-1 | Example SLOs (99.9% availability, 99.5% success, 95% < 300 ms, 99.9% order success) | Deepika | The organization's incident policy | 3.1 |
| A3-2 | Incident A's normal pool utilization ≈ 40% and recovery target p99 < 800 ms | Deepika | Baseline metrics for order-service | 3.4, 3.10 |
| A3-3 | Watch window of 15 min after mitigation (minimum; length by priority set by A11 D-11: 15-min floor + Q11.86 failure-type windows, closing A4 U4-4), no-ack window of 5 min | Deepika | Incident policy | 3.2, 3.10 |
| A3-4 | All timestamps, versions, commits and counts in the incident examples are illustrative fixtures | Deepika | Synthetic fixtures (A2 §2.2) | 3.1–3.10 |

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| Severity labels SEV-n vs P0–P3 | A2 §2.4 | D-4: P0–P3 |
| Incident A config example differs from A2's Q2.6 example | A2 §2.1 | D-2: both kept, as separate examples |
| A2 D-1 leaves the platform's supported language open. The reference app here is Python (worksheet) | A2 §2.2 | No change. The reference app being Python doesn't decide which languages the platform supports |
| A1 D-2 demo = config change → HTTP 500 → config revert | A1 §1.6 | Consistent with Incident A |

## Acceptance checks before submission

- [x] Every required section above is present and complete for incidents A, B and C.
- [x] Every section lists the questions it answers, and every question in this layer (37) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(left empty by team decision)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
