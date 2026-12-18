# L08 · Distributed Workflows and State Machines — Questions

**Central question:** How does long-running work survive failure?  
**Built from:** [A6](../L06-system-architecture/artifact-06-architecture.md), [A7](../L07-data-apis-events/artifact-07-data-interface-spec.md)  
**Produces:** [Artifact 8 — Workflow Specification](artifact-08-workflow-spec.md)  
**Questions:** 48

> **Focus.** Establish why ordinary application code is insufficient for long-running, failure-prone processes before designing the workflow. Every state and transition must be explicit.

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q8.1](#q81) | ☐ |
| [Q8.2](#q82) | ☐ |
| [Q8.3](#q83) | ☐ |
| [Q8.4](#q84) | ☐ |
| [Q8.5](#q85) | ☐ |
| [Q8.6](#q86) | ☐ |
| [Q8.7](#q87) | ☐ |
| [Q8.8](#q88) | ☐ |
| [Q8.9](#q89) | ☐ |
| [Q8.10](#q810) | ☐ |
| [Q8.11](#q811) | ☐ |
| [Q8.12](#q812) | ☐ |
| [Q8.13](#q813) | ☐ |
| [Q8.14](#q814) | ☐ |
| [Q8.15](#q815) | ☐ |
| [Q8.16](#q816) | ☐ |
| [Q8.17](#q817) | ☐ |
| [Q8.18](#q818) | ☐ |
| [Q8.19](#q819) | ☐ |
| [Q8.20](#q820) | ☐ |
| [Q8.21](#q821) | ☐ |
| [Q8.22](#q822) | ☐ |
| [Q8.23](#q823) | ☐ |
| [Q8.24](#q824) | ☐ |
| [Q8.25](#q825) | ☐ |
| [Q8.26](#q826) | ☐ |
| [Q8.27](#q827) | ☐ |
| [Q8.28](#q828) | ☐ |
| [Q8.29](#q829) | ☐ |
| [Q8.30](#q830) | ☐ |
| [Q8.31](#q831) | ☐ |
| [Q8.32](#q832) | ☐ |
| [Q8.33](#q833) | ☐ |
| [Q8.34](#q834) | ☐ |
| [Q8.35](#q835) | ☐ |
| [Q8.36](#q836) | ☐ |
| [Q8.37](#q837) | ☐ |
| [Q8.38](#q838) | ☐ |
| [Q8.39](#q839) | ☐ |
| [Q8.40](#q840) | ☐ |
| [Q8.41](#q841) | ☐ |
| [Q8.42](#q842) | ☐ |
| [Q8.43](#q843) | ☐ |
| [Q8.44](#q844) | ☐ |
| [Q8.45](#q845) | ☐ |
| [Q8.46](#q846) | ☐ |
| [Q8.47](#q847) | ☐ |
| [Q8.48](#q848) | ☐ |

---

## A. Workflow Fundamentals

### Q8.1

> An incident investigation requires several operations that must happen in a particular order. How would you represent and coordinate this sequence?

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

### Q8.2

> A normal Python function executes from beginning to end inside a process. How would its behavior need to change to support operations that continue independently of that process?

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

### Q8.3

> Incident investigations can take several minutes or hours. What problems arise when the entire investigation is tied to one HTTP request?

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

### Q8.4

> A worker crashes halfway through an investigation. What happens to its local variables and in-memory execution state?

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

### Q8.5

> The platform restarts after a deployment, but several investigations are still active. Which information must survive the restart?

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

### Q8.6

> An investigation needs to continue from its last completed step after a crash. Which execution guarantees would make this possible?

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

### Q8.7

> Engineers need to understand which operations were completed before a worker crashed. How should execution history be preserved?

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

### Q8.8

> A workflow restarts after a failure and must reconstruct its previous progress. How could historical execution records be used to reproduce that progress?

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

### Q8.9

> The workflow engine re-executes workflow code to reconstruct state. Which restrictions must be imposed on workflow code to ensure repeatable behavior?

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

### Q8.10

> Workflow code needs to coordinate operations, while external operations need to communicate with databases and model providers. How should these responsibilities be separated?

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

### Q8.11

> An external model call succeeds, but the workflow process crashes before recording the result. How should the external operation be retried and reconciled?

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

## B. Temporal

### Q8.12

> The engineering team currently manages long-running tasks using background threads and custom database flags. These tasks frequently lose progress after crashes. Which durable execution system could replace this approach?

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

### Q8.13

> Several investigations need to survive worker restarts and resume from their previous state. How should the platform preserve workflow progress?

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

### Q8.14

> A workflow exists in the system, but no process is available to execute its next operation. Which component should poll for and execute pending work?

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

### Q8.15

> Multiple workflows need to be distributed across different worker processes. How should work be routed to the appropriate workers?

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

### Q8.16

> A workflow needs to call an external API or database. Which execution unit should perform this operation?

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

### Q8.17

> A model provider becomes unavailable temporarily. How should the platform retry a failed external operation?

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

### Q8.18

> A model request takes too long and blocks workflow progress. Which time limits should be enforced around external operations?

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

### Q8.19

> An investigation needs to pause until an engineer approves a patch. How can an external human decision resume the suspended workflow?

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

### Q8.20

> An approval request remains unanswered for 24 hours. How could the workflow wait without occupying a Python process?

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

### Q8.21

> An approval expires while the workflow is waiting. What should happen to the workflow?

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

### Q8.22

> An engineer requests cancellation while the workflow is running. How should the workflow respond?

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

### Q8.23

> A new version of the workflow code is deployed while existing investigations are still running. How should the system preserve compatibility with their previous execution histories?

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

### Q8.24

> Temporal stores detailed internal execution history, while the product needs an auditable business timeline. How should these two representations remain separate?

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

## C. State Machine Design

### Q8.25

> An incident can be received, investigated, diagnosed, repaired and resolved. Which states should the incident be allowed to occupy?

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

### Q8.26

> An incident arrives for the first time and has not yet been investigated. Which initial state should represent this condition?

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

### Q8.27

> An investigation has collected evidence, but no root cause has been validated. What conditions should be satisfied before moving it from investigating to diagnosed?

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

### Q8.28

> A generated patch passes some tests but fails others. Under which conditions should it be allowed to move from testing to review?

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

### Q8.29

> An action is awaiting human authorization. Which conditions must be satisfied before it can transition into applying?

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

### Q8.30

> An approver rejects a proposed action. Which state should the action enter, and what should happen to the workflow?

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

### Q8.31

> An approval request remains unanswered beyond its expiry time. How should the action and incident state change?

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

### Q8.32

> An application crashes while a production operation is being executed. How should the platform represent the incomplete execution?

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

### Q8.33

> The dispatcher times out, but the external system may already have applied the change. How should this uncertain outcome be represented?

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

### Q8.34

> The platform cannot determine whether an external operation succeeded. Which reconciliation process should establish the actual state?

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

### Q8.35

> A repair is successfully applied, but independent verification detects continuing failures. How should the incident transition?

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

### Q8.36

> An engineer cancels an investigation before any external changes have occurred. Which state transitions should be permitted?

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

### Q8.37

> An engineer requests cancellation after a production write has started. How should the system handle cancellation without pretending that the external operation has been reversed?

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

### Q8.38

> Two workers attempt to transition an incident into incompatible states. How should invalid transitions be prevented?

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

### Q8.39

> Several systems maintain information about incident progress. Which system should own the canonical business state?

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

## D. Distributed Systems Failures

### Q8.40

> A workflow retries an operation after a worker crash, and the operation may be delivered more than once. What delivery guarantee does this represent?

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

### Q8.41

> An application discards an operation if it cannot confirm delivery, even if that means the operation may never execute. What delivery guarantee does this represent?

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

### Q8.42

> An external API may successfully execute a write even when the caller receives a timeout. Why is guaranteeing exactly-once execution of arbitrary external side effects difficult?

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

### Q8.43

> An incident triggers an API retry, a workflow retry and an SDK retry simultaneously. How could these independent retries multiply the number of requests?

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

### Q8.44

> Three components independently retry the same failing model request. How should retry ownership be centralized?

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

### Q8.45

> A remote operation times out, but the external process may still be running. How should the system handle the uncertain execution?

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

### Q8.46

> PostgreSQL becomes unavailable while a workflow is collecting evidence. Which operations can safely continue, and which must stop?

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

### Q8.47

> Temporal becomes unavailable while the API is receiving new incidents. How should the platform preserve incoming work?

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

### Q8.48

> A production write has an unknown outcome after a timeout. How should the platform establish the external state before deciding whether another operation is safe?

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
