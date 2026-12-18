# L04 · Functional and Non-Functional Requirements — Questions

**Central question:** What must the system do, and how well must it do it?  
**Built from:** [A1](../L01-problem-discovery/artifact-01-prd.md), [A2](../L02-scope-constraints/artifact-02-scope.md), [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md)  
**Produces:** [Artifact 4 — Requirements Specification](artifact-04-requirements.md)  
**Questions:** 34

> **Focus.** Distinguish what the system does from how well it must do it. Every requirement must be measurable; a requirement that cannot be tested is not yet a requirement. Part C: propose a value, explain the rationale, mark every unmeasured value provisional.

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q4.1](#q41) | ☐ |
| [Q4.2](#q42) | ☐ |
| [Q4.3](#q43) | ☐ |
| [Q4.4](#q44) | ☐ |
| [Q4.5](#q45) | ☐ |
| [Q4.6](#q46) | ☐ |
| [Q4.7](#q47) | ☐ |
| [Q4.8](#q48) | ☐ |
| [Q4.9](#q49) | ☐ |
| [Q4.10](#q410) | ☐ |
| [Q4.11](#q411) | ☐ |
| [Q4.12](#q412) | ☐ |
| [Q4.13](#q413) | ☐ |
| [Q4.14](#q414) | ☐ |
| [Q4.15](#q415) | ☐ |
| [Q4.16](#q416) | ☐ |
| [Q4.17](#q417) | ☐ |
| [Q4.18](#q418) | ☐ |
| [Q4.19](#q419) | ☐ |
| [Q4.20](#q420) | ☐ |
| [Q4.21](#q421) | ☐ |
| [Q4.22](#q422) | ☐ |
| [Q4.23](#q423) | ☐ |
| [Q4.24](#q424) | ☐ |
| [Q4.25](#q425) | ☐ |
| [Q4.26](#q426) | ☐ |
| [Q4.27](#q427) | ☐ |
| [Q4.28](#q428) | ☐ |
| [Q4.29](#q429) | ☐ |
| [Q4.30](#q430) | ☐ |
| [Q4.31](#q431) | ☐ |
| [Q4.32](#q432) | ☐ |
| [Q4.33](#q433) | ☐ |
| [Q4.34](#q434) | ☐ |

---

## A. Functional Requirements

### Q4.1

> An engineer submits an incident to the platform. What sequence of operations should happen after submission?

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

### Q4.2

> Monitoring systems send the same alert multiple times. How should the platform prevent duplicate investigations?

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

### Q4.3

> An investigation is created without sufficient context to identify the affected application. Which information should be mandatory?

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

### Q4.4

> An investigation needs information from several external systems. How should the evidence collection process work?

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

### Q4.5

> The agent identifies three possible causes for an incident. How should these competing hypotheses be represented?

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

### Q4.6

> The system has collected evidence and needs to determine the most likely root cause. How should diagnoses be generated?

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

### Q4.7

> Two hypotheses have conflicting supporting evidence. How should the system evaluate and compare them?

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

### Q4.8

> The AI cannot confidently identify a root cause. How should the system represent an inconclusive diagnosis?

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

### Q4.9

> A diagnosis indicates that a code change is required. How should the system convert the diagnosis into a proposed patch?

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

### Q4.10

> A patch has been generated, but its correctness is unknown. How should the platform test it?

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

### Q4.11

> A patch passes automated tests but could affect production. How should a human review and authorize it?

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

### Q4.12

> A patch has been approved. How should the platform execute the authorized operation?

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

### Q4.13

> A repair has been applied, but the service may still be unhealthy. How should the platform verify recovery?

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

### Q4.14

> An engineer wants to stop an ongoing investigation. How should cancellation work?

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

### Q4.15

> An engineer needs to understand every action taken during an incident. How should the platform expose its timeline?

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

## B. Non-Functional Requirements

### Q4.16

> The incident intake service becomes unavailable occasionally. What reliability target should it meet?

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

### Q4.17

> A worker crashes halfway through an investigation. How should the system recover without losing progress?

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

### Q4.18

> PostgreSQL becomes unavailable while several incidents are active. What should happen to the ongoing investigations?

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

### Q4.19

> Monitoring detects an incident, but the platform takes several minutes to acknowledge it. How should acknowledgement latency be measured and bounded?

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

### Q4.20

> An investigation continues consuming resources indefinitely. What maximum execution duration should be enforced?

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

### Q4.21

> An incident triggers hundreds of model calls and unexpectedly increases the cloud bill. What expenditure limits should be enforced?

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

### Q4.22

> Several incidents arrive simultaneously. How should the system manage concurrent investigations?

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

### Q4.23

> Application logs contain customer information and credentials. How should the platform protect sensitive information?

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

### Q4.24

> The database is corrupted and the team needs to restore operations. What recovery guarantees should be established?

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

### Q4.25

> A complete platform failure occurs. How long can the organization tolerate the platform remaining unavailable?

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

### Q4.26

> Engineers cannot determine why investigations are slow. Which performance measurements should the platform expose?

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

### Q4.27

> An external dependency becomes degraded but is not completely unavailable. How should the platform respond?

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

## C. Quantifying Requirements

> For every question here: propose a value, give the rationale, mark every unmeasured value **provisional**.

### Q4.28

> An engineer submits an incident and expects an immediate response. What should the API intake p95 latency target be?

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

### Q4.29

> The incident is accepted, but its processing event takes too long to become available to workers. What should the event publication p95 target be?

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

### Q4.30

> A model provider occasionally takes several minutes to return a response. What maximum model-call duration should be allowed?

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

### Q4.31

> A model returns malformed output several times for the same incident. How many model attempts should the platform permit?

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

### Q4.32

> An approval request remains unanswered for several days. How long should an approval remain valid?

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

### Q4.33

> An investigation generates excessive input and output tokens. How should cumulative token limits be established?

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

### Q4.34

> The system receives more incidents than its workers can handle. What maximum concurrent investigation count should be enforced?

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
