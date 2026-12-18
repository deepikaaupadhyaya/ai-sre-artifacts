# L02 · Scope and Constraints — Questions

**Central question:** What are we allowed to build?  
**Built from:** [A1](../L01-problem-discovery/artifact-01-prd.md)  
**Produces:** [Artifact 2 — Scope and Constraints Document](artifact-02-scope.md)  
**Questions:** 23

> **Focus.** Architecture starts with constraints, not technology selection. Establish boundaries, budgets and assumptions before choosing any tool.

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q2.1](#q21) | ☐ |
| [Q2.2](#q22) | ☐ |
| [Q2.3](#q23) | ☐ |
| [Q2.4](#q24) | ☐ |
| [Q2.5](#q25) | ☐ |
| [Q2.6](#q26) | ☐ |
| [Q2.7](#q27) | ☐ |
| [Q2.8](#q28) | ☐ |
| [Q2.9](#q29) | ☐ |
| [Q2.10](#q210) | ☐ |
| [Q2.11](#q211) | ☐ |
| [Q2.12](#q212) | ☐ |
| [Q2.13](#q213) | ☐ |
| [Q2.14](#q214) | ☐ |
| [Q2.15](#q215) | ☐ |
| [Q2.16](#q216) | ☐ |
| [Q2.17](#q217) | ☐ |
| [Q2.18](#q218) | ☐ |
| [Q2.19](#q219) | ☐ |
| [Q2.20](#q220) | ☐ |
| [Q2.21](#q221) | ☐ |
| [Q2.22](#q222) | ☐ |
| [Q2.23](#q223) | ☐ |

---

## A. Environment

### Q2.1

> An organization wants to deploy the platform across several engineering teams. Should the initial system serve one engineering organization or multiple independent organizations?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.2

> The organization’s applications use different programming languages. Which languages should the initial platform support?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.3

> Some applications run on cloud infrastructure while others operate on private infrastructure. Which deployment environments should the platform support?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.4

> The organization already uses monitoring platforms. How should the new platform integrate with these existing systems?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.5

> The investigation requires logs, metrics and traces, but the platform currently has no access to them. Which data access permissions and integrations must be established?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.6

> An engineer needs to understand whether a failure was caused by a recent deployment. How could the platform access deployment history and source repositories?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.7

> Real production incidents contain sensitive information and are difficult to reproduce. Should the initial implementation use real incidents or sanitized synthetic fixtures?

- **Frame:** 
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

## B. Scope

### Q2.8

> Stakeholders expect a sophisticated dashboard, but the engineering team has limited time. Could the first version operate using only a CLI and HTTP API?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.9

> The team is considering deploying the application on Kubernetes even though the initial workload is small. What operational problem would Kubernetes solve, and is that problem present yet?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.10

> Engineers propose splitting every component into an independent microservice. What problems would this introduce, and does the initial workload justify them?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.11

> The initial implementation requires an AI model, but the team is considering training its own model. What capabilities would justify developing a custom model?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.12

> The team wants to operate its own GPU infrastructure. What workload, cost or control requirements would justify this investment?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.13

> Several organizations may eventually use the platform. Which technical and security requirements would multi-tenant operation introduce?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.14

> The AI can generate a repair but the team is not ready to let it modify production. How could execution be restricted to a disposable environment?

- **Frame:** 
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

## C. Constraints

### Q2.15

> The organization has a limited initial infrastructure budget. How should infrastructure spending be bounded?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.16

> Every incident requires several model calls. How would you establish an acceptable model expenditure per incident?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.17

> The organization experiences sudden traffic spikes and multiple services can fail simultaneously. How many concurrent incidents should the system support?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.18

> Some investigations require several minutes to collect evidence and evaluate hypotheses. How long should an investigation be allowed to run?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.19

> The model provider becomes unavailable during an incident. How should the platform behave?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.20

> Several architectural requirements have not yet been validated. How would you distinguish fixed requirements from assumptions?

- **Frame:** 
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

## D. Decisions And Assumptions

### Q2.21

> The team records a decision to use PostgreSQL, but this choice is based on an unverified assumption about data volume. How would you distinguish this architectural decision from the assumption behind it?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.22

> An assumption about model availability turns out to be false after implementation. Which assumptions could invalidate the architecture if they change?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q2.23

> Multiple engineering decisions remain unresolved. How would you record these decisions, their rationale, their owners and the conditions required to validate them?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:**
