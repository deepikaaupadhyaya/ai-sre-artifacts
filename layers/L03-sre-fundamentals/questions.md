# L03 · SRE Fundamentals — Questions

**Central question:** How does an incident actually happen?  
**Built from:** [A1](../L01-problem-discovery/artifact-01-prd.md), [A2](../L02-scope-constraints/artifact-02-scope.md)  
**Produces:** [Artifact 3 — Incident and Evidence Catalog](artifact-03-incident-evidence-catalog.md)  
**Questions:** 37

> **Focus.** Understand the domain before designing the automation. Describe how software fails and how engineers investigate it; do not design the platform in this layer. Complete every artifact section for each of the three incidents (A, B, C).

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q3.1](#q31) | ☐ |
| [Q3.2](#q32) | ☐ |
| [Q3.3](#q33) | ☐ |
| [Q3.4](#q34) | ☐ |
| [Q3.5](#q35) | ☐ |
| [Q3.6](#q36) | ☐ |
| [Q3.7](#q37) | ☐ |
| [Q3.8](#q38) | ☐ |
| [Q3.9](#q39) | ☐ |
| [Q3.10](#q310) | ☐ |
| [Q3.11](#q311) | ☐ |
| [Q3.12](#q312) | ☐ |
| [Q3.13](#q313) | ☐ |
| [Q3.14](#q314) | ☐ |
| [Q3.15](#q315) | ☐ |
| [Q3.16](#q316) | ☐ |
| [Q3.17](#q317) | ☐ |
| [Q3.18](#q318) | ☐ |
| [Q3.19](#q319) | ☐ |
| [Q3.20](#q320) | ☐ |
| [Q3.21](#q321) | ☐ |
| [Q3.22](#q322) | ☐ |
| [Q3.23](#q323) | ☐ |
| [Q3.24](#q324) | ☐ |
| [Q3.25](#q325) | ☐ |
| [Q3.26](#q326) | ☐ |
| [Q3.27](#q327) | ☐ |
| [Q3.28](#q328) | ☐ |
| [Q3.29](#q329) | ☐ |
| [Q3.30](#q330) | ☐ |
| [Q3.31](#q331) | ☐ |
| [Q3.32](#q332) | ☐ |
| [Q3.33](#q333) | ☐ |
| [Q3.34](#q334) | ☐ |
| [Q3.35](#q335) | ☐ |
| [Q3.36](#q336) | ☐ |
| [Q3.37](#q337) | ☐ |

---

## A. Software Systems

### Q3.1

> A user opens an application, but nothing appears on the screen. Trace the journey of their request through the underlying software components.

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

### Q3.2

> A web application receives thousands of simultaneous requests. Which responsibilities must the application components perform to process these requests?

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

### Q3.3

> A user sends an HTTP request, but the application returns an error. What happens between receiving the request and returning the response?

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

### Q3.4

> An application needs to receive requests from external clients. What component should expose the communication interface?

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

### Q3.5

> An application needs to persist customer information even after restarting. What component should manage that information?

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

### Q3.6

> An engineer introduces a new version of an application. What sequence of operations takes place when that version is deployed?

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

### Q3.7

> An application behaves differently after an environment variable changes, even though its source code remains identical. How would you distinguish the impact of configuration from the impact of application code?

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

### Q3.8

> A deployment introduces a regression and causes previously working functionality to fail. How would you investigate and isolate the change responsible?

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

## B. Incident Management

### Q3.9

> A production application suddenly stops responding to users. What conditions would cause the engineering team to declare and track this situation as an incident?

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

### Q3.10

> The application is technically running, but 40% of requests are failing. How should the engineering team distinguish this from a complete outage?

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

### Q3.11

> An application remains available, but its response time increases from 100 ms to 8 seconds. How should the engineering team characterize this situation?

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

### Q3.12

> Engineers have collected logs, traces and deployment information but have not yet identified the underlying cause. What investigation process should they follow?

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

### Q3.13

> Engineers identify the cause of an incident but still need to restore normal service. What actions could resolve the problem?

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

### Q3.14

> A new deployment causes failures across the application. How could the engineering team return to a previously working version?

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

### Q3.15

> An incident passes through several operational stages, from detection to closure. How would you define and track this lifecycle?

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

### Q3.16

> An incident cannot be resolved by the first engineer who investigates it. How should responsibility move to another engineer or team?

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

## C. Observability

### Q3.17

> Engineers need to understand what happened inside an application after an error occurred. What information should the application record about individual events?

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

### Q3.18

> Management wants to know how many requests failed during the previous hour. What numerical measurements should the application expose?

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

### Q3.19

> A request passes through five different services, and the final service returns an error. How could engineers reconstruct the journey of that request?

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

### Q3.20

> Engineers have application logs but cannot determine how frequently a failure occurs. Why are logs alone insufficient?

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

### Q3.21

> Users complain that the application is slow, but the engineering team has no measurement of response duration. Which metric should be collected?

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

### Q3.22

> An application suddenly starts returning errors for 30% of requests. Which measurements would help establish the severity of the problem?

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

### Q3.23

> A service becomes unavailable because its CPU is saturated. Which resource measurements would help identify this condition?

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

### Q3.24

> An application starts crashing because it consumes increasing amounts of memory. Which measurements would help diagnose this behavior?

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

### Q3.25

> A background processing system accumulates thousands of pending jobs. How would engineers measure and detect this accumulation?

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

### Q3.26

> A failure begins immediately after a deployment. What deployment information should be available to correlate changes with incidents?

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

### Q3.27

> A deployment happens at exactly the same time that error rates increase. Why is this insufficient by itself to prove that the deployment caused the incident?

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

## D. Operational Tooling

### Q3.28

> An engineering team needs to collect numerical measurements from its applications and expose them for querying. Which responsibilities should its metrics collection system perform?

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

### Q3.29

> Engineers want to visualize service health, error rates and resource consumption. Which capabilities should their monitoring dashboard provide?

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

### Q3.30

> An organization operates multiple services and needs to reconstruct request journeys across them. Which instrumentation and telemetry standards would support this?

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

### Q3.31

> The organization already uses an external error-tracking platform. How should the AI SRE platform consume information from it?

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

### Q3.32

> The AI SRE platform needs information from several operational tools without directly depending on their internal implementations. How should this integration be designed?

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

## E. Practical Scenarios

> Model the three incidents in [reference scenario](../../reference/reference-scenario.md): A — config regression, B — code regression, C — insufficient evidence.

### Q3.33

> For each incident, which information should the platform collect before proposing a diagnosis?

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

### Q3.34

> A hypothesis suggests that a recent deployment caused the incident. Which observations would strengthen this hypothesis?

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

### Q3.35

> The deployment happened immediately before the incident, but the application logs show an unrelated database connection failure. Which observations would contradict the original hypothesis?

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

### Q3.36

> The monitoring provider becomes unavailable during the investigation. How should the platform proceed?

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

### Q3.37

> An investigation has exhausted its evidence sources but still cannot establish a root cause. Under which conditions should it stop and escalate?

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
