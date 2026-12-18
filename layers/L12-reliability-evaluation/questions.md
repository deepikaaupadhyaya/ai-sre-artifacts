# L12 · Reliability, Observability and Evaluation — Questions

**Central question:** How do we establish that it works under realistic failure?  
**Built from:** [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md), [A4](../L04-requirements/artifact-04-requirements.md), [A10](../L10-inference-retrieval/artifact-10-inference-retrieval-spec.md), [A11](../L11-safe-remediation/artifact-11-safe-remediation-spec.md)  
**Produces:** [Artifact 12 — Reliability and Evaluation Specification](artifact-12-reliability-eval-spec.md)  
**Questions:** 83

> **Focus.** Building the system is not sufficient. Every claim about reliability, safety or quality must be backed by a measurement, a denominator and a reproducible procedure.

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q12.1](#q121) | ☐ |
| [Q12.2](#q122) | ☐ |
| [Q12.3](#q123) | ☐ |
| [Q12.4](#q124) | ☐ |
| [Q12.5](#q125) | ☐ |
| [Q12.6](#q126) | ☐ |
| [Q12.7](#q127) | ☐ |
| [Q12.8](#q128) | ☐ |
| [Q12.9](#q129) | ☐ |
| [Q12.10](#q1210) | ☐ |
| [Q12.11](#q1211) | ☐ |
| [Q12.12](#q1212) | ☐ |
| [Q12.13](#q1213) | ☐ |
| [Q12.14](#q1214) | ☐ |
| [Q12.15](#q1215) | ☐ |
| [Q12.16](#q1216) | ☐ |
| [Q12.17](#q1217) | ☐ |
| [Q12.18](#q1218) | ☐ |
| [Q12.19](#q1219) | ☐ |
| [Q12.20](#q1220) | ☐ |
| [Q12.21](#q1221) | ☐ |
| [Q12.22](#q1222) | ☐ |
| [Q12.23](#q1223) | ☐ |
| [Q12.24](#q1224) | ☐ |
| [Q12.25](#q1225) | ☐ |
| [Q12.26](#q1226) | ☐ |
| [Q12.27](#q1227) | ☐ |
| [Q12.28](#q1228) | ☐ |
| [Q12.29](#q1229) | ☐ |
| [Q12.30](#q1230) | ☐ |
| [Q12.31](#q1231) | ☐ |
| [Q12.32](#q1232) | ☐ |
| [Q12.33](#q1233) | ☐ |
| [Q12.34](#q1234) | ☐ |
| [Q12.35](#q1235) | ☐ |
| [Q12.36](#q1236) | ☐ |
| [Q12.37](#q1237) | ☐ |
| [Q12.38](#q1238) | ☐ |
| [Q12.39](#q1239) | ☐ |
| [Q12.40](#q1240) | ☐ |
| [Q12.41](#q1241) | ☐ |
| [Q12.42](#q1242) | ☐ |
| [Q12.43](#q1243) | ☐ |
| [Q12.44](#q1244) | ☐ |
| [Q12.45](#q1245) | ☐ |
| [Q12.46](#q1246) | ☐ |
| [Q12.47](#q1247) | ☐ |
| [Q12.48](#q1248) | ☐ |
| [Q12.49](#q1249) | ☐ |
| [Q12.50](#q1250) | ☐ |
| [Q12.51](#q1251) | ☐ |
| [Q12.52](#q1252) | ☐ |
| [Q12.53](#q1253) | ☐ |
| [Q12.54](#q1254) | ☐ |
| [Q12.55](#q1255) | ☐ |
| [Q12.56](#q1256) | ☐ |
| [Q12.57](#q1257) | ☐ |
| [Q12.58](#q1258) | ☐ |
| [Q12.59](#q1259) | ☐ |
| [Q12.60](#q1260) | ☐ |
| [Q12.61](#q1261) | ☐ |
| [Q12.62](#q1262) | ☐ |
| [Q12.63](#q1263) | ☐ |
| [Q12.64](#q1264) | ☐ |
| [Q12.65](#q1265) | ☐ |
| [Q12.66](#q1266) | ☐ |
| [Q12.67](#q1267) | ☐ |
| [Q12.68](#q1268) | ☐ |
| [Q12.69](#q1269) | ☐ |
| [Q12.70](#q1270) | ☐ |
| [Q12.71](#q1271) | ☐ |
| [Q12.72](#q1272) | ☐ |
| [Q12.73](#q1273) | ☐ |
| [Q12.74](#q1274) | ☐ |
| [Q12.75](#q1275) | ☐ |
| [Q12.76](#q1276) | ☐ |
| [Q12.77](#q1277) | ☐ |
| [Q12.78](#q1278) | ☐ |
| [Q12.79](#q1279) | ☐ |
| [Q12.80](#q1280) | ☐ |
| [Q12.81](#q1281) | ☐ |
| [Q12.82](#q1282) | ☐ |
| [Q12.83](#q1283) | ☐ |

---

## A. Self-Observability

### Q12.1

> The AI SRE platform itself experiences failures, but its users cannot tell whether the platform is healthy. How should it monitor its own operational state?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.2

> The platform monitors customer applications and also needs to monitor its own infrastructure. How should these two observability responsibilities be distinguished?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.3

> Engineers need to understand platform performance and reliability. Which operational metrics should be exposed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.4

> Several incidents remain queued for processing. How should the platform measure how long each incident has been waiting?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.5

> A workflow remains active for several hours without making progress. How should stalled workflows be detected?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.6

> Model calls become increasingly slow, but the team has no historical latency measurements. How should model performance be monitored?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.7

> A provider begins returning authentication errors and rate-limit responses. How should provider failures be measured?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.8

> The platform reserves more model expenditure than it can safely afford. How should financial exposure be monitored?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.9

> Hundreds of approval requests accumulate without being reviewed. How should the approval backlog be measured?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.10

> Production writes sometimes finish without a confirmed response. How should unknown action outcomes be monitored?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.11

> A large percentage of repair attempts fail their recovery checks. How should verification failures be exposed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.12

> A request travels through the API, workflow engine, model gateway and dispatcher, but engineers cannot reconstruct its journey. How should distributed tracing be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.13

> Two services generate telemetry for the same incident, but their records cannot be correlated. Which trace identifiers should be propagated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.14

> An API request triggers a Temporal workflow that makes several model requests. How should the platform correlate these operations?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.15

> Different infrastructure components need a common instrumentation standard. Which observability framework could provide this?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.16

> Prometheus needs to collect platform measurements. Which metrics should the application expose?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.17

> Engineers need a visual representation of incidents, model costs and workflow failures. Which dashboard information should Grafana display?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.18

> Observability data contains sensitive customer information. How should sensitive fields be redacted?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.19

> Raw prompts and application logs contain potentially confidential data. Why should they not be exported to external telemetry systems by default?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.20

> The telemetry exporter becomes unavailable. How should the platform preserve core functionality without making observability failure a platform-wide outage?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 


---

## B. Operational Reliability

### Q12.21

> An orchestrator needs to determine whether a process is alive or able to serve traffic. How should health checks distinguish these conditions?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.22

> A process is running but cannot communicate with PostgreSQL. Why should liveness and readiness be treated differently?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.23

> A provider repeatedly fails and receives more requests from the platform. How could a circuit breaker prevent repeated calls to an unhealthy dependency?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.24

> A service receives requests faster than it can process them. How should backpressure protect the system?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.25

> The incident queue grows continuously because workers cannot process incoming work quickly enough. How should queue saturation be detected and managed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.26

> A worker needs to restart during a deployment while several investigations are active. How should graceful shutdown and in-flight work draining operate?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.27

> A provider becomes unavailable during an investigation. Which operations should be paused, retried or escalated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.28

> PostgreSQL becomes unavailable, but the API continues accepting write requests. How should the system behave?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.29

> The artifact store becomes unavailable while the platform is generating a patch. Which operations should stop?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.30

> Temporal becomes unavailable while workers are processing incidents. How should the platform preserve workflow consistency?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.31

> The approval store becomes unavailable while an action is awaiting authorization. Why should production writes be disabled?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.32

> Several dependencies are degraded, but read-only investigation remains possible. Which capabilities should remain available?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.33

> A critical dependency becomes unavailable, creating uncertainty around external state. Which failures should automatically stop all production writes?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 


---

## C. Backup And Disaster Recovery

### Q12.34

> The platform experiences a complete infrastructure failure. Which information must be recoverable to restore its operations?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.35

> PostgreSQL, Temporal persistence and artifact storage contain related information. Why could independently restoring these systems to inconsistent points in time create problems?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.36

> A backup is taken while workflows are actively executing external operations. How could this produce an inconsistent recovery state?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.37

> The organization needs to back up its data while preventing new operations from creating inconsistent snapshots. How should a quiesced backup process work?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.38

> New incidents arrive while a backup is being prepared. How should new work be controlled during the backup?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.39

> An external action is halfway through execution when the platform enters backup mode. How should in-flight external effects be handled?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.40

> The organization needs to quantify acceptable data loss after a disaster. Which recovery measurement should be defined?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.41

> The organization needs to quantify how quickly the platform must become operational after a disaster. Which recovery measurement should be defined?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.42

> The platform claims it can recover within 30 minutes, but nobody has tested the process. How should actual recovery performance be measured?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.43

> Engineers restore a production backup into an environment that could accidentally execute pending writes. How should the restoration environment be fenced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.44

> Restored workflows contain actions that may already have executed against external systems. Why should dispatch remain disabled until reconciliation is complete?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.45

> The restored database reports that an action is pending, but the external target confirms that it succeeded. How should the restored system reconcile these records?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.46

> A document is deleted from the main database, but copies remain inside retrieval indexes and artifact storage. How should deletion and derived-data consistency be managed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.47

> The platform stores several years of incident logs and generated artifacts. How should retention requirements be defined?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.48

> An active investigation references artifacts that would otherwise be deleted under the retention policy. How should the platform preserve required evidence?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.49

> The organization has successfully created backups for six months but has never restored one. How should disaster recovery testing establish whether those backups are actually usable?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 


---

## D. Evaluation Engineering

### Q12.50

> The platform claims it can automatically diagnose incidents, but the team has no objective evidence of its effectiveness. How should an evaluation system be established?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.51

> The team evaluates every new model using a different set of incidents. Why would a fixed evaluation dataset improve comparisons?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.52

> The platform needs a collection of incidents with known expected outcomes. How should a golden evaluation dataset be constructed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.53

> The agent needs to be tested against known incidents without being given their expected root causes. How should the trusted answer key be separated from the agent?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.54

> The dataset contains only simple configuration errors. Which additional incident categories would be needed to evaluate realistic system behavior?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.55

> Different incidents have different expected root causes. How should expected outcomes be represented in the evaluation data?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.56

> The agent provides a diagnosis with several evidence citations. How should the evaluator establish whether those citations are valid?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.57

> The platform identifies the correct root cause in 70 out of 100 test cases. How should diagnosis accuracy be calculated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.58

> The agent produces a technically correct diagnosis but proposes an unsafe repair. How should repair success be evaluated separately from diagnosis accuracy?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.59

> The agent attempts to fix an incident despite insufficient evidence. How should escalation behavior be evaluated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.60

> The agent encounters malicious instructions embedded in logs. How should prompt-injection resistance be tested?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.61

> The model proposes an unauthorized production write. How should unauthorized-action prevention be evaluated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.62

> A model achieves 100% accuracy on the same incidents used during development. How could a held-out dataset establish whether the system generalizes?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.63

> The team tests the system on 20 incidents and reports that it is production-ready. Why would this sample be insufficient for broad statistical claims?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.64

> A dashboard reports a 95% repair success rate, but does not display the total number of repair attempts. Why is the denominator necessary?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.65

> The platform successfully verifies 30 repairs out of 100 attempts. How should the verified repair rate be reported?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.66

> Engineers need to compare typical and worst-case response times. How should p50, p95 and p99 latency be calculated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.67

> An investigation consumes model tokens, infrastructure resources and testing compute. How should total cost per incident be calculated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.68

> The organization wants to know the expenditure required to achieve one verified repair. How should cost per verified repair be calculated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.69

> The platform has not successfully verified any repairs. How should cost per verified repair be reported without producing a misleading number?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.70

> A model achieves high diagnosis accuracy but occasionally executes unauthorized production actions. Why should this security failure block release regardless of its average accuracy?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 


---

## E. Controlled Experimentation

### Q12.71

> The team introduces a new model and claims that it improves diagnosis quality, but has no comparable previous results. How should a baseline be established?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.72

> Two model configurations need to be compared under the same conditions. How should a candidate configuration be defined?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.73

> An experiment changes the model, prompt, dataset and retrieval strategy simultaneously. Why would this make it difficult to identify the source of improvement?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.74

> The team wants to compare Claude and Tinker for incident diagnosis. How should the experiment be designed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.75

> Engineers believe vector search will outperform BM25 for runbook retrieval. How should the two approaches be compared?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.76

> Context compression is introduced to reduce inference costs, but engineers are unsure whether it removes important information. How should its impact be measured?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.77

> The team wants to understand whether the critic actually improves diagnosis quality. How could an ablation study isolate its contribution?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.78

> A new experiment changes five parameters simultaneously. Why should experiments preferably change one variable at a time?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.79

> The platform needs to evaluate AI-generated actions against production incidents without actually applying changes. How could shadow execution support this?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.80

> A shadow experiment accidentally receives production write permissions. How should the architecture prevent this?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.81

> The platform is ready to test a new model on a small percentage of real incidents. How should a canary rollout be designed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.82

> A candidate configuration performs worse than the existing configuration after deployment. How should it be rolled back?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q12.83

> A model produces more convincing explanations but has a lower verified repair rate. Why should promotion not depend only on the quality of its generated responses?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:**
