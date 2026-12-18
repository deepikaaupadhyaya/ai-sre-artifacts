# L07 · Data Architecture, APIs and Event Design — Questions

**Central question:** How is the incident lifecycle represented as data?  
**Built from:** [A4](../L04-requirements/artifact-04-requirements.md), [A6](../L06-system-architecture/artifact-06-architecture.md)  
**Produces:** [Artifact 7 — Data and Interface Specification](artifact-07-data-interface-spec.md)  
**Questions:** 64

> **Focus.** Every object the platform and the agent produce must have a defined structure, an owner and an identity. If it cannot be stored, referenced and replayed, it is not yet designed.

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q7.1](#q71) | ☐ |
| [Q7.2](#q72) | ☐ |
| [Q7.3](#q73) | ☐ |
| [Q7.4](#q74) | ☐ |
| [Q7.5](#q75) | ☐ |
| [Q7.6](#q76) | ☐ |
| [Q7.7](#q77) | ☐ |
| [Q7.8](#q78) | ☐ |
| [Q7.9](#q79) | ☐ |
| [Q7.10](#q710) | ☐ |
| [Q7.11](#q711) | ☐ |
| [Q7.12](#q712) | ☐ |
| [Q7.13](#q713) | ☐ |
| [Q7.14](#q714) | ☐ |
| [Q7.15](#q715) | ☐ |
| [Q7.16](#q716) | ☐ |
| [Q7.17](#q717) | ☐ |
| [Q7.18](#q718) | ☐ |
| [Q7.19](#q719) | ☐ |
| [Q7.20](#q720) | ☐ |
| [Q7.21](#q721) | ☐ |
| [Q7.22](#q722) | ☐ |
| [Q7.23](#q723) | ☐ |
| [Q7.24](#q724) | ☐ |
| [Q7.25](#q725) | ☐ |
| [Q7.26](#q726) | ☐ |
| [Q7.27](#q727) | ☐ |
| [Q7.28](#q728) | ☐ |
| [Q7.29](#q729) | ☐ |
| [Q7.30](#q730) | ☐ |
| [Q7.31](#q731) | ☐ |
| [Q7.32](#q732) | ☐ |
| [Q7.33](#q733) | ☐ |
| [Q7.34](#q734) | ☐ |
| [Q7.35](#q735) | ☐ |
| [Q7.36](#q736) | ☐ |
| [Q7.37](#q737) | ☐ |
| [Q7.38](#q738) | ☐ |
| [Q7.39](#q739) | ☐ |
| [Q7.40](#q740) | ☐ |
| [Q7.41](#q741) | ☐ |
| [Q7.42](#q742) | ☐ |
| [Q7.43](#q743) | ☐ |
| [Q7.44](#q744) | ☐ |
| [Q7.45](#q745) | ☐ |
| [Q7.46](#q746) | ☐ |
| [Q7.47](#q747) | ☐ |
| [Q7.48](#q748) | ☐ |
| [Q7.49](#q749) | ☐ |
| [Q7.50](#q750) | ☐ |
| [Q7.51](#q751) | ☐ |
| [Q7.52](#q752) | ☐ |
| [Q7.53](#q753) | ☐ |
| [Q7.54](#q754) | ☐ |
| [Q7.55](#q755) | ☐ |
| [Q7.56](#q756) | ☐ |
| [Q7.57](#q757) | ☐ |
| [Q7.58](#q758) | ☐ |
| [Q7.59](#q759) | ☐ |
| [Q7.60](#q760) | ☐ |
| [Q7.61](#q761) | ☐ |
| [Q7.62](#q762) | ☐ |
| [Q7.63](#q763) | ☐ |
| [Q7.64](#q764) | ☐ |

---

## A. Data Modeling

### Q7.1

> An incident arrives without a globally unique reference. How should the platform identify it across requests, workflows and services?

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

### Q7.2

> The platform supports hundreds of applications and multiple environments. How should each incident be associated with its corresponding service and environment?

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

### Q7.3

> An engineer collects a log, a metric and a distributed trace. How should each piece of collected information be represented as a reusable record?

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

### Q7.4

> Evidence records need to be independently verified and traced back to their origin. Which attributes should every evidence record contain?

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

### Q7.5

> An investigation generates four competing explanations for the same failure. How should the platform represent and distinguish these hypotheses?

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

### Q7.6

> The agent selects one likely explanation after evaluating evidence. How should the resulting diagnosis be represented?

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

### Q7.7

> A diagnosis explains the cause, but an action describes a proposed change. How should the platform distinguish these two objects?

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

### Q7.8

> An agent proposes changing three lines of code. How should the resulting patch be represented and stored?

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

### Q7.9

> An investigation produces multiple possible changes. How should each proposed operation be represented independently?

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

### Q7.10

> A production action requires human authorization. What information should an approval record preserve?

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

### Q7.11

> A production action is attempted several times because of network failures. How should each attempt be represented?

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

### Q7.12

> An external system returns an execution response. How should the platform preserve the execution outcome?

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

### Q7.13

> A repair needs to be evaluated against service health. How should the resulting verification record be represented?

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

### Q7.14

> The model makes several calls during an investigation. Which information should be preserved for every model attempt?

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

### Q7.15

> The platform needs to limit financial exposure before executing model calls. How should budget reservations be represented?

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

### Q7.16

> Multiple components need to communicate changes in incident state. How should those changes be represented as events?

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

### Q7.17

> An investigation produces large logs, reports and patch files. How should the platform reference and manage these artifacts?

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

## B. Database Design

### Q7.18

> The incident lifecycle contains incidents, evidence, hypotheses, diagnoses, patches, approvals and execution attempts. Which of these should become independent PostgreSQL tables?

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

### Q7.19

> A diagnosis belongs to an incident, but an incident may have multiple diagnoses. How should the database enforce this relationship?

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

### Q7.20

> Two incoming requests accidentally attempt to create the same incident. Which database constraints could prevent duplicate records?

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

### Q7.21

> Approval decisions and execution history must remain auditable. Which records should be immutable?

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

### Q7.22

> An incident has hundreds of evidence records and several patch candidates. How should relationships between these records be represented?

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

### Q7.23

> An engineer needs to inspect every previous approval decision. How should approval history be stored?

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

### Q7.24

> Two workers attempt to update the same incident simultaneously. How should the database prevent inconsistent updates?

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

### Q7.25

> An incident progresses through several states, and two components attempt to modify it concurrently. How should state versions be tracked?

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

### Q7.26

> Some information is highly structured while other information varies between evidence types. Which fields should be normalized into columns, and which could be represented using JSONB?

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

### Q7.27

> The application schema changes as new features are introduced. How should database migrations be managed without losing existing information?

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

## C. API Design

### Q7.28

> An external monitoring system needs to submit an incident. Which endpoint and request contract should the platform expose?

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

### Q7.29

> An engineer needs to inspect an existing incident. How should the API retrieve its current state?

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

### Q7.30

> An engineer wants to reconstruct the complete investigation. How should the API expose its event timeline?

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

### Q7.31

> An engineer needs to review an AI-generated patch. How should the API expose the corresponding artifact safely?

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

### Q7.32

> An engineer wants to authorize a proposed production action. Which API operation should accept the approval?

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

### Q7.33

> An engineer determines that a proposed patch is unsafe. How should the API record the rejection?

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

### Q7.34

> An operator needs to stop an ongoing investigation. How should cancellation be requested?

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

### Q7.35

> An orchestrator needs to determine whether the API process is running. Which endpoint should expose this information?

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

### Q7.36

> A deployment system needs to determine whether the API is ready to accept traffic. How should readiness be exposed?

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

### Q7.37

> The observability stack needs access to application metrics. Which endpoint should expose them?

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

### Q7.38

> An API request fails because the user lacks permission. How should the platform communicate this failure consistently?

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

### Q7.39

> Different user types need different access rights. How should authentication and authorization be incorporated into API design?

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

### Q7.40

> External integrations depend on API contracts that may evolve over time. How should the platform support versioning?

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

### Q7.41

> An engineer requests a patch artifact, but its internal filesystem path is exposed in the response. How should artifact access be abstracted?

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

## D. Event Architecture

### Q7.42

> An incident passes through 20 operations, but the dashboard only shows its current status. How could engineers reconstruct the entire history of the investigation?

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

### Q7.43

> Multiple components need to react when an incident changes state. How could the architecture support event-driven communication?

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

### Q7.44

> Several independent systems need to exchange events with consistent metadata. Which standard could provide a common event envelope?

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

### Q7.45

> An event is generated by the workflow engine, but downstream consumers cannot identify its source or destination. Which common fields should every event contain?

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

### Q7.46

> Two events have identical payloads but represent different occurrences. How should each event be uniquely identified?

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

### Q7.47

> Events arrive in a different order from the order in which operations occurred. How should sequencing be handled?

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

### Q7.48

> Several incidents progress simultaneously. Should events be globally ordered or ordered independently within each incident?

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

### Q7.49

> A consumer receives the same event multiple times. How should it prevent duplicate processing?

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

### Q7.50

> A consumer receives an event before receiving an earlier event. How should it detect and handle out-of-order delivery?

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

### Q7.51

> A dashboard disconnects while receiving an incident timeline. How should it resume receiving updates without losing events?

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

### Q7.52

> An engineer needs to receive real-time incident updates without repeatedly polling the API. Which streaming mechanism could support this?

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

### Q7.53

> The Temporal workflow engine maintains its own execution history. Why would exposing that internal history directly as the public incident timeline create architectural coupling?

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

## E. The Distributed Transaction Problem

### Q7.54

> PostgreSQL successfully creates an incident, but Temporal becomes unavailable before the corresponding workflow starts. How can the platform prevent the incident from remaining permanently unprocessed?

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

### Q7.55

> Temporal successfully starts a workflow, but PostgreSQL fails to save the corresponding incident record. How could this create inconsistent application state?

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

### Q7.56

> Two independent systems need to commit related changes. Why would an ordinary PostgreSQL transaction be insufficient to guarantee atomicity across both systems?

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

### Q7.57

> The API needs to save an incident and reliably arrange for a background workflow to start, even if the process crashes between these operations. Which transactional messaging pattern could solve this?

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

### Q7.58

> A durable event has been stored but has not yet been delivered to Temporal. How should a background dispatcher discover and process pending events?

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

### Q7.59

> The dispatcher starts a Temporal workflow successfully but crashes before marking the event as delivered. What should happen when the dispatcher restarts?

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

### Q7.60

> An API request is repeated because the client never received the original response. How could the system ensure that repeating the same operation does not produce duplicate effects?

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

### Q7.61

> Multiple requests need to be recognized as attempts to perform the same logical operation. How should an idempotency key be generated, stored and enforced?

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

### Q7.62

> A client reuses an existing idempotency key but sends a completely different payload. How should the API respond?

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

### Q7.63

> The dispatcher retries workflow creation after losing the previous response. How could a stable workflow identifier prevent duplicate workflow creation?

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

### Q7.64

> The team proposes Kafka to solve event delivery, but the initial platform has modest event volume. Under what workload or architectural conditions would Kafka become justified, and when would PostgreSQL plus an outbox be sufficient?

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
