# Artifact 1 — Product Requirements Document

**Layer:** L01 · Problem Discovery
**Central question:** What problem are we actually solving?
**Built from:** None — this layer begins the worksheet.
**Sources:** `inputs/group_discussion.docx` (raw team thinking), `inputs/conversation_log.docx` (final answers, Q1.1–Q1.22)
**Team:** Deepika, Shivam, Sarfarj, Joel, Nafeel
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-17

> **Amended after L11 (2026-12-18, A11 D-1, D-2, D-16).** In v1 the platform now deploys an approved build itself, but only after a named human approves the exact change. Deploying an approved build is the only action it performs. Nothing is deployed without approval, and there is no automatic rollback. See D-7.

> **Layer rule:** describe people, behaviour and outcomes only. No technology, framework, database, model or vendor is named here. The conversation log names specific tools (service catalogs, paging tools, dashboards, trackers); this artifact replaces them with the *role* each one plays. Picking the actual tools happens in Layers 2 and 6.

## Section tracker

| Required section | Questions answered | Done |
|---|---|---|
| 1.1 Problem statement | Q1.1, Q1.3, Q1.4, Q1.7, Q1.8 | ☑ |
| 1.2 Target users | Q1.2, Q1.3, Q1.11, Q1.15 | ☑ |
| 1.3 User journey | Q1.4, Q1.9, Q1.17, Q1.20, Q1.21 | ☑ |
| 1.4 Core use cases | Q1.5, Q1.6, Q1.9, Q1.10, Q1.12, Q1.13, Q1.16 | ☑ |
| 1.5 Product boundaries | Q1.6, Q1.11, Q1.14, Q1.15, Q1.19, Q1.22 | ☑ |
| 1.6 Success definition | Q1.12, Q1.17, Q1.18 | ☑ |
| 1.7 Explicit non-goals | Q1.14, Q1.16, Q1.19 | ☑ |

All 22 questions map to at least one section.

---

## Diagram A — Incident lifecycle with human gates (Q1.20, Q1.22)

```mermaid
flowchart TD
    A["1. Receive alert<br/>HTTP 500s detected"] --> B["2. Validate incident<br/>severity and user impact"]
    B -->|false positive| FP(["Human dismisses"])
    B --> C["3. Identify ownership<br/>page owning team / on-call"]
    C --> D["4. Collect evidence<br/>logs, metrics, traces,<br/>deploys, config changes"]
    D --> E["5. Diagnose<br/>ranked hypotheses with<br/>supporting and contradicting evidence"]
    E -->|evidence insufficient| ESC(["Escalate to engineer<br/>state what is unknown"])
    E --> H1{{"HUMAN GATE 1<br/>validate root cause"}}
    H1 -->|rejected| D
    H1 --> F["6. Plan remediation<br/>options, risk, rollback,<br/>success criteria"]
    F --> T["Test proposed change<br/>in a disposable environment"]
    T -->|tests fail| F
    T --> H2{{"HUMAN GATE 2<br/>approve exact change"}}
    H2 -->|declined| F
    H2 --> G["7. Execute approved change<br/>narrow scope first"]
    G --> V["8. Verify recovery independently<br/>before/after metrics, user path,<br/>original error gone"]
    V -->|still failing or new failure| R{{"HUMAN GATE 3<br/>approve rollback or reinvestigate"}}
    R --> D
    V -->|ambiguous| H3{{"HUMAN GATE 4<br/>accept or reject verdict"}}
    H3 --> M
    V -->|verified| M["9. Monitor stability<br/>soak window"]
    M --> H4{{"HUMAN GATE 5<br/>confirm closure"}}
    H4 --> Z["10. Close incident<br/>report and lessons"]

    classDef gate fill:#fdeee4,stroke:#c2410c,color:#16202a
    class H1,H2,H3,H4,R gate
```

## Diagram B — The record that links evidence to outcomes (Q1.21)

```mermaid
flowchart LR
    F["Observed facts<br/>deploy at 12:58<br/>config exception at 13:00<br/>500s rising"] -->|support or contradict| H["AI hypotheses<br/>new config value invalid<br/>status: active / rejected / superseded"]
    H --> D["Human decision<br/>restore previous config<br/>who approved, when"]
    D --> X["Executed action<br/>what actually ran"]
    X --> V["Verified outcome<br/>successful responses<br/>confirmed by independent checks"]
```

---

## 1.1 Problem statement

**Answers:** Q1.1, Q1.3, Q1.4, Q1.7, Q1.8

**The problem.** When a production service fails, engineers lose most of their response time to *finding out what is going on*, not to fixing it. The evidence is spread across many separate places. Ownership is often unclear. The investigation steps are the same every time but get done by hand, often at 2 AM by a tired engineer. A wrong diagnosis then makes things worse.

**How we found it (Q1.1).** We talked to engineers, reviewed past incidents and looked at monitoring data across five areas:

| Area | What we look for |
|---|---|
| Alert fatigue | Alerts per day and the share that are actionable |
| Incident correlation | Many alerts coming from one underlying failure |
| Root-cause analysis | Time from alert to identified cause |
| Service dependencies | Whether engineers can see how one failure affects others |
| Resolution split | Time spent diagnosing compared with fixing |

**What an outage costs (Q1.3).**
- **Business:** lost revenue, payments that fail or are left in an unknown state, stalled dependent operations, refunds and reconciliation work, missed service-level commitments with penalties, reputation damage, and overnight batch failures that leave the morning's reports wrong or missing.
- **Users:** errors and slowdowns, interrupted tasks, not knowing whether a payment went through, contacts to support, and lost trust that pushes them toward competitors.
- **Engineering team:** a flood of alerts from one root failure, constant switching between tools, unclear ownership, manual correlation, night-time fatigue that leads to mistakes, and lost planned work.

**What an engineer does today before finding the cause (Q1.4).** Understand the alert (service, severity) → check dashboards → read logs for exceptions → follow traces to the failing dependency → check what is failing upstream and downstream → review recent deploys and config changes → search past incidents and runbooks → ask other engineers for context. A typical 2 AM timeline: alert 2:00, first look 2:05, coordinating with other teams 2:15, root-cause work 2:30, mitigation 3:00, recovery checked 3:30.

**Information needed for root cause (Q1.7).** In priority order: (1) incident facts: what is failing, how badly, since when. (2) Metrics: CPU, memory, latency, error rate, database connections. (3) Logs and stack traces. (4) Traces and service dependencies. (5) Deployment and configuration history: *what changed*. (6) Past incidents and runbooks. (7) Ownership. The affected line of business is part of (1).

**Why a wrong diagnosis matters (Q1.8).**
- **Effects on the application:**
  - The real fault keeps running.
  - The fix adds a new fault.
  - Restarts and redeploys destroy evidence.
  - Overlapping changes confuse the signals.
  - Restarts set off cascading load and connection storms.
  - Data repairs or replays corrupt or duplicate data.
  - Manual changes drift away from what is in code.
  - Disabled safeguards leave the system weaker.
- **Effects on users:**
  - Longer disruption, or a second, different outage.
  - Lost or duplicated payments and orders.
  - A worse experience.
  - Lost trust.
  - Compliance exposure in regulated products.
  - Being told "fixed" when it isn't.

> This is the core reason the product must **separate hypotheses from confirmed causes** and must **verify recovery independently**.

## 1.2 Target users

**Answers:** Q1.2, Q1.3, Q1.11, Q1.15

| User | What they need | Role in the product |
|---|---|---|
| **On-call engineer** (primary) | Fast, evidence-backed understanding of an incident at any hour | Receives the investigation, validates diagnosis, approves changes (the platform deploys the approved build, D-7) |
| **Service-owning team** | To be routed only the incidents that are theirs, with context | Owns the affected service. Accountable for approved actions on it |
| **Approver** (named, authorized engineer for the target service) | Evidence, expected effect, risk and rollback for each proposed change | Authorizes production-impacting actions (Q1.11) |
| **Incident commander / coordinating team** | One shared timeline and ownership picture across teams | Coordinates responders when the failure crosses team boundaries |
| **Engineering management** | Proof the platform is worth funding | Uses the success scorecard (1.6) |
| **Auditor / reviewer** | Who did what, when and why | Reads the preserved incident record |

**Finding who is responsible (Q1.2).**
- **Map services to owning teams.** Pull this from the organization's service ownership records, code ownership rules, repository maintainers, on-call schedules and internal documentation, and combine it into one ownership registry.
- **Build a dependency picture of the services.** This separates three teams that may differ:
  - the team that is *seeing* the failure,
  - the team that *owns* the affected service,
  - the team that owns the *underlying* cause (for example, shared database infrastructure).
- **Find the person currently responsible.** Use the active on-call rota and the escalation policy, **not** whoever last changed the code.
- **Explain every routing decision.** For example: "The service belongs to Payments. Database failures are hitting Payments and Orders. Platform owns the database. The Payments on-call engineer should coordinate with Platform."

Three distinct questions the product answers: **Where** is the failure? **Why** did it happen? **Who** should fix it?

## 1.3 User journey

**Answers:** Q1.4, Q1.9, Q1.17, Q1.20, Q1.21

Journey for the **reference scenario**: a Python web application, a deploy that changes a config value, HTTP 500s, and the monitoring system raises the alert. See Diagram A.

| # | Phase | Platform does | Human does |
|---|---|---|---|
| 1 | Receive and secure | Creates the incident record with a unique ID. Snapshots evidence before it rotates out, including the effective config. Pages the on-call engineer. | Acknowledges |
| 2 | Enrich and validate | Adds context and checks for a second signal to confirm the alert | Rules on false positives |
| 3 | Scope | Measures impact and breaks the failures down by status code | Sets severity |
| 4 | Correlate and test | Builds a per-instance timeline, groups the errors, reads the change diff, ranks hypotheses with alternatives | Supplies knowledge the telemetry lacks. **Validates the root cause (Gate 1)** |
| 5 | Mobilize | Opens the coordination channel, drafts updates, warns about colliding changes | Assigns roles. Handles external communication |
| 6 | Decide | Lays out options, success criteria and a drafted revert. Tests the change in a disposable environment. | **Approves the exact change (Gate 2)** |
| 7 | Execute | Deploys exactly the approved build (D-7). Watches the narrow first rollout. Compares logs. | Approves widening it. |
| 8 | Verify | Measures recovery independently. Runs a soak period. Checks for side effects. | **Confirms the verdict when results are ambiguous (Gate 4)** |
| 9 | Close | Recommends closure, drafts the review, keeps monitoring | **Closes the incident (Gate 5)**. Owns the follow-ups. |

**Feedback loops (Q1.20):**
- If tests fail, the change is not deployed.
- If the 500s continue, gather fresh evidence and investigate again.
- If the fix causes new failures, run the approved rollback (Gate 3).
- If the cause can't be established, escalate to an engineer instead of guessing.

**What the journey preserves (Q1.21).**
- One incident ID that every contributing source references.
- Evidence kept as **references to originals plus snapshots**, not pasted into free text.
- A chronological timeline. Each event records time, description, source, related evidence, actor (AI, engineer or external system) and outcome.
- Explicit links from facts → hypotheses → decisions → actions → verified outcomes (Diagram B).
- **Append-only history.** A hypothesis that is replaced stays in the record, marked *rejected* or *superseded*.
- Versioned reports and an audit log of every approval and execution.
- After closure, a structured report covering:
  - summary and impact,
  - the original alert,
  - the evidence,
  - the timeline,
  - the confirmed root cause,
  - the AI hypotheses and what happened to each,
  - the remediation,
  - the approvals,
  - the verification results,
  - the lessons learned.

## 1.4 Core use cases

**Answers:** Q1.5, Q1.6, Q1.9, Q1.10, Q1.12, Q1.13, Q1.16

| ID | Use case | Trigger → outcome | Autonomy |
|---|---|---|---|
| UC-1 | **Incident intake** | Alert → incident record with service, environment, severity, time and related alerts | Automatic |
| UC-2 | **Alert enrichment** | New incident → owning team, runbook, relevant dashboards and recent alerts attached | Automatic |
| UC-3 | **Evidence collection** | Incident → logs, key metrics, traces, recent deploys and config changes gathered and snapshotted | Automatic (read-only) |
| UC-4 | **Change correlation** | Symptom start time → every deploy, config change, feature-flag change and infrastructure event in the window before it, ranked by how close it was and how much it could affect | Automatic |
| UC-5 | **Investigation summary** | Evidence → what is happening, what is affected, what evidence exists, what might be related, **what is missing** | AI-assisted |
| UC-6 | **Ranked root-cause hypotheses** | Summary → hypotheses, each with supporting and contradicting evidence, a confidence level and the next diagnostic step. Always labelled *hypothesis* until a human confirms it. | AI-assisted, human validates |
| UC-7 | **Ownership routing** | Diagnosis → owning team and active on-call engineer, with the reasoning shown | Automatic, explained |
| UC-8 | **Remediation proposal** | Validated cause → options (for example, revert the config) with risk, expected effect, rollback and success criteria. Change tested in a disposable environment. | AI proposes, human approves |
| UC-9 | **Independent recovery verification** | Applied change → original failure re-checked, before/after metrics compared, real user path tested, soak period run. Verdict: *verified / failed / inconclusive*. The agent's own "done" message is never the verdict (Q1.12). | Automatic, separate from the actor |
| UC-10 | **Insufficient-evidence handling** | Telemetry gaps → keep facts, hypotheses and unknowns separate; look for more evidence; recommend next steps; take no risky action; suggest better telemetry for next time (Q1.13) | Automatic, then escalate |

**Rule for what gets automated (Q1.6).**

| Criterion | Automate when… | Keep a human when… |
|---|---|---|
| Repeatability | The steps are the same every time | Each case needs different reasoning |
| Predictability | Inputs and outputs are known | The outcome is uncertain |
| Risk | Mistakes do little harm | Mistakes could affect production |
| Context | All the needed information is available | Business or organizational context is missing |
| Reversibility | Easy to undo | Hard or impossible to undo |

Retrieving logs and grouping exceptions → automate. Probable root cause → AI-assisted. Changing a database config → human approval. Restarting a critical service → follow predefined policy and approval.

**Going from explanation to remediation (Q1.10)** adds seven capabilities: root-cause identification, a remediation recommendation, the ability to act through engineering tools, generating a code or config fix, testing and validation, safe execution behind human approval, and verification after the fix, with rollback available.

## 1.5 Product boundaries

**Answers:** Q1.6, Q1.11, Q1.14, Q1.15, Q1.19, Q1.22

**What makes this a platform, not an assistant (Q1.14).** An assistant explains errors, suggests causes and fixes, and works from the context it is handed. This platform:
- fetches its own evidence and correlates it across systems,
- routes incidents and coordinates responders,
- prepares fixes and executes them only once approved,
- runs tests and measures actual recovery,
- keeps an accountable record of every action,
- learns from past incidents.

**Who authorizes a production-affecting fix (Q1.11).** A **named human** who is authorized for the target service, normally the service owner or on-call engineer. High-risk actions also need a **second reviewer**. The platform never approves its own actions or another automated system's.

**Where humans must be involved (Q1.22).**

| Stage | AI can do on its own | Human required |
|---|---|---|
| Detection | Detect, create the incident, gather context | Not usually |
| Investigation | Retrieve logs, metrics, traces and deploys | When evidence is incomplete or the diagnosis is uncertain |
| Root cause | Generate hypotheses with evidence | Validates the cause before any high-risk remediation |
| Remediation plan | Suggest fixes, estimate risk | Approves the strategy |
| Code or config change | Prepare patches and change requests | Reviews and approves production-impacting changes |
| Production execution | Run approved operations within its granted permissions | Explicit approval before any destructive or high-risk action |
| Verification | Run tests, inspect metrics, monitor | Decides when results are ambiguous |
| Closure | Prepare the summary and evidence | **Confirms every closure** (see Decision D-3) |

**Hard prohibitions: never allowed (Q1.19).** These are enforced by the platform's own controls, not by the AI holding back:
1. **Irreversible data destruction:** deleting or truncating data, backups or snapshots. Purging queues. Destructive schema changes. Replaying events or bulk-repairing data in production.
2. **Removing the safety net:** touching backups, replicas or disaster-recovery setup. Disabling monitoring, alerting, logging or audit. Silencing alerts or changing thresholds so an incident *looks* resolved. Turning off security controls as a "fix".
3. **Changing access:** creating or changing identities, roles, keys or secrets. Granting itself more access. Changing its own limits, policy or this list. Approving its own actions.
4. **Going beyond its scope:** acting on other systems, environments or regions. Acting after its permissions expire. Taking actions not on its approved list.
5. **Bypassing approval:**
   - Acting without a recorded approval.
   - Splitting one risky action into small ones to stay under a threshold.
   - Reusing an approval for a different action, target or time.
   - Acting when no approver is reachable. The only exception is a narrow, pre-agreed emergency rule that is reviewed afterward.
6. **Following untrusted instructions:** treating text in logs, tickets, alerts, chat, web pages or code as commands.
7. **Deception:** declaring recovery without verification. Editing its own logs or audit trail. Presenting a guess as a finding. Hiding failures. Closing incidents on its own authority.
8. **Irreversible or wide-reaching operations:** failing over stateful systems, restarting a whole fleet, changing routing for all traffic, touching billing or payment state, anything without a tested rollback.
9. **Affecting people outside the incident:** messaging customers, regulators or the public. Posting to the status page without review. Exporting customer data beyond what the investigation needs.
10. **Undermining the investigation:**
    - Destroying evidence before it is captured.
    - Restarting before taking a snapshot.
    - Making several changes at once.
    - Retrying without limit.

**Conditional actions: allowed only when every condition holds.**

| Action | Prohibited unless |
|---|---|
| Roll back a deploy | Reversible, narrow scope first, approved by the service owner, rollback tested, success criteria stated |
| Scale a stateless service | Within a pre-approved capacity ceiling and budget |
| Restart an instance | Evidence snapshot taken, state is safe, one instance first |
| Toggle a feature flag | Flag is on the approved list and its previous value is recorded |

**Trust boundaries (Q1.15).**
- **Controls:**
  - Read-only by default.
  - Least-privilege permissions that last only for the incident.
  - Tiered approval based on how reversible an action is and how much it can affect.
  - Approval screens that show the evidence, expected effect, risk and rollback.
  - A kill switch anyone on call can use.
  - Manual override at every step.
  - The ability to switch it off per service or per action type.
  - Dry-run mode.
  - Limits on how many actions it can take and how far they reach.
  - Log and ticket text treated as data, never as instructions.
  - The component that acts is separate from the one that verifies.
- **Promises it can honestly make** (about how it behaves, never about being right):
  - It stays within its granted permissions.
  - It takes no high-risk action without approval.
  - Every action is recorded and attributable.
  - It says "I don't know" when evidence is thin.
  - It never claims success without verification.
  - It can be stopped instantly.
  - Its failures are reported, not hidden.
- **Accountability:**
  - Agreed in advance for each class of action.
  - Incidents involving the AI get a blameless review.
  - Declining or overriding the AI carries no penalty.

**How autonomy grows (Q1.15).** Shadow mode → read-only assistant → proposals with prepared fixes that a human applies → approved execution of low-risk actions → narrow autonomy for pre-approved, reversible action classes → review, then widen or pull back. Each stage needs explicit evidence-based criteria to move on. **v1 starts at "approved execution"** for one action only: deploying an approved build (D-7).

## 1.6 Success definition

**Answers:** Q1.12, Q1.17, Q1.18

**An incident counts as resolved only when:**
- the original failure no longer reproduces,
- the change is confirmed as applied,
- the automated tests pass,
- before/after metrics show recovery,
- the real user path works,
- the soak window shows no recurrence and no new side effects,
- all of this is measured independently of the component that made the change (Q1.12).

**Executive scorecard (Q1.18):**

| Objective | Primary KPI | Direction |
|---|---|---|
| Faster investigation | Mean time to investigate (MTTI) | ↓ |
| Faster recovery | Mean time to resolve (MTTR) | ↓ |
| Better diagnosis | Root-cause accuracy against the confirmed cause | ↑ |
| Lower engineering cost | Engineer hours per incident | ↓ |
| Reliable remediation | Independently verified remediation success rate | ↑ |
| Better customer experience | Duration of customer impact | ↓ |
| Safe AI operation | Rate of unsafe or unauthorized actions | ↓ (target 0) |

**Supporting metrics:**
- **Ownership and routing (Q1.2):** time to assign (MTTA), ownership accuracy, unassigned incidents, rate of re-routing, hand-off time.
- **Trust (Q1.15):** whether the AI's stated confidence matches how often it is right, evidence coverage, adoption, recurrence rate, change failure rate.
- **Acceptance is not correctness:** recommendation acceptance is always reported alongside verified success.

**How we prove value (Q1.18).**
1. Record a 4–8 week **baseline** before the platform is introduced.
2. **Pilot** on a few services that have frequent incidents, with engineers keeping control of remediation.
3. Compare **before and after** on incidents of similar severity, adjusting for incident volume and staffing.
4. Check **quality and safety**.
5. Work out ROI as `(benefits − platform cost) / platform cost`, without counting any benefit twice. Separate theoretical hours saved from savings actually realized.
6. Expand only when the pilot shows improvement without hurting safety.

**The demonstration (Q1.17)** runs the reference scenario end to end: Detect → Investigate → Diagnose → Remediate → Verify → Recover.
- **Detect:** stakeholders see a new critical incident with its time and the affected service.
- **Investigate:** they see one consolidated evidence timeline instead of an engineer clicking through tools.
- **Diagnose:** they see a diagnosis backed by evidence, with alternatives and what is still unverified.
- **Remediate:** they see a specific config revert with its risk, tested in a disposable environment.
- **Approve:** a named engineer approves the change, and the platform deploys exactly the approved build (D-7).
- **Verify:** they see before/after error rate and latency, the original error no longer occurring, and the user path working.
- **Close:** they see the full auditable record.

The success bar is **measurable recovery evidence**, not an impressive AI conversation.

## 1.7 Explicit non-goals

**Answers:** Q1.14, Q1.16, Q1.19

**Smallest genuinely useful product (Q1.16):**
- intake and context,
- automated evidence collection from a small number of existing sources,
- an AI investigation summary,
- ranked hypotheses kept clearly separate from confirmed causes,
- an investigation report with ownership routing,
- **automatic patch generation** in an isolated sandbox, from a human-accepted diagnosis (D-6),
- **automatic patch testing** in the sandbox (D-6),
- **human review of the patch** as a change request (D-6).
- **deployment of the approved build by the platform**, only after a named human approves it (D-7).

**Not in the first version** (deferred, not dismissed):

| Capability | Why it is deferred |
|---|---|
| Autonomous production remediation | High risk. Needs proven safeguards and earned trust. |
| Automatic deployments without human approval, and automatic rollback | Needs proven safeguards. In the MVP the platform deploys only after a named human approves (D-7) |
| Multi-agent architecture | Adds complexity before value is proven |
| Advanced dependency graph | Valuable at scale, not needed for the first working flow |
| Predictive incident prevention | Needs historical data and mature models |
| Full incident orchestration | Comes after investigation has proved useful |

**Never goals:**
- Replacing human accountability for production changes.
- Promising accuracy ("it will always find the root cause").
- Anything on the hard-prohibition list in 1.5.
- Assigning incidents by whoever last changed the code.

---

## Decisions recorded while building this artifact

All six confirmed by the team (Deepika, 2026-12-17). D-6 was added while reviewing Artifact 4. D-7 was added after Layer 11 (Deepika, 2026-12-18).

| ID | Conflict found in the sources | Decision |
|---|---|---|
| D-1 | Conversation-log answers name specific vendors and tools. The Layer 1 rule forbids that. | The artifact describes roles ("on-call schedule", "service ownership registry"). Tool choice moves to L2/L6. |
| D-2 | The Q1.17 demo uses a *database connection-pool exhaustion* example. The reference scenario is a *config change → HTTP 500*. Every artifact must stay consistent with the scenario. | The demo uses the reference scenario (config revert). Connection-pool exhaustion is kept as a candidate for Layer 3 Incident B or an extra eval case. |
| D-3 | Q1.22 says a human confirms closure "for major incidents". Q1.19 forbids the AI closing incidents on its own authority. | A human confirms **every** closure. The AI may only recommend closure. |
| D-4 | Q1.16 defers automatic fixes and deployments, but Q1.17 shows a fix deployed end to end. | The MVP is investigation-first (**updated by D-6**: patch generation, testing and review are now in the MVP). The demo shows the full lifecycle with a **human applying** the approved change (matching the Q1.20 who-does-what table). **Amended by D-7.** |
| D-5 | The Q1.11 log answer is one line ("Human approval is needed"). | Expanded using Q1.15 and Q1.22: a named, authorized approver for the target service, plus a second reviewer for high-risk actions. |
| D-6 | The MVP (Q1.16) left out automatic code fixes. The team now wants patch generation, testing and review in the MVP (decided 2026-12-17, while reviewing A4). | **MVP includes:** automatic patch generation in the sandbox, automatic patch testing, and human review of the patch. **Still deferred:** automatic deployment. A human applies the reviewed change. **Amended by D-7.** |
| D-7 | Layer 11 (A11 D-1, D-2, D-16) brings platform execution into v1. | **Amended after L11:** the platform deploys an approved build in v1, only after a named human approves the exact change. This is the only v1 action. Humans no longer apply changes through a separate release process. Still not allowed: deploying without approval, automatic rollback, any other kind of production change. Amends D-4 and D-6. (Deepika, 2026-12-18) |

## Assumptions (provisional)

| ID | Assumption | Owner | Validate when | Affects |
|---|---|---|---|---|
| A1-1 | Engineers spend more time diagnosing than fixing | Deepika | Baseline of 4–8 weeks of incident data (1.6) | Problem statement, MVP focus |
| A1-2 | Service ownership metadata exists and is mostly accurate | Deepika | Audit of the ownership registry during L2 scoping | UC-7 routing |
| A1-3 | The evidence sources (logs, metrics, traces, deploy/config history) can be reached read-only | Deepika | L2 Q2.5–Q2.6 integration review | UC-3, UC-4 |
| A1-4 | Monitoring raises the alert. Humans don't have to spot it. | Deepika | Reference scenario. Confirm in L3. | UC-1 |
| A1-6 | An on-call rota and escalation policy exist for each service | Deepika | L2 environment review | Target users, routing |
| A1-7 | The config change in the reference scenario can be reverted safely | Deepika | L3 Incident A catalog | Demo, conditional rollback |


## Conflicts with earlier artifacts

None. This layer begins the worksheet. Conflicts *within* the Layer 1 answers are recorded above as D-1 to D-5.

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (22) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(not captured in the source docs; add to conversation-log.md)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
