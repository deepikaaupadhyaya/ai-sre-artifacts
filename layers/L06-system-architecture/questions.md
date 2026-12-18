# L06 · System Architecture — Questions

**Central question:** What components do we need?  
**Built from:** [A4](../L04-requirements/artifact-04-requirements.md), [A5](../L05-threat-modeling/artifact-05-threat-model.md)  
**Produces:** [Artifact 6 — System Architecture Document](artifact-06-architecture.md)  
**Questions:** 39

> **Focus.** Derive the architecture from responsibilities. Parts A and B must be complete before any technology is named in Part C. Name components by responsibility, not product.

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q6.1](#q61) | ☐ |
| [Q6.2](#q62) | ☐ |
| [Q6.3](#q63) | ☐ |
| [Q6.4](#q64) | ☐ |
| [Q6.5](#q65) | ☐ |
| [Q6.6](#q66) | ☐ |
| [Q6.7](#q67) | ☐ |
| [Q6.8](#q68) | ☐ |
| [Q6.9](#q69) | ☐ |
| [Q6.10](#q610) | ☐ |
| [Q6.11](#q611) | ☐ |
| [Q6.12](#q612) | ☐ |
| [Q6.13](#q613) | ☐ |
| [Q6.14](#q614) | ☐ |
| [Q6.15](#q615) | ☐ |
| [Q6.16](#q616) | ☐ |
| [Q6.17](#q617) | ☐ |
| [Q6.18](#q618) | ☐ |
| [Q6.19](#q619) | ☐ |
| [Q6.20](#q620) | ☐ |
| [Q6.21](#q621) | ☐ |
| [Q6.22](#q622) | ☐ |
| [Q6.23](#q623) | ☐ |
| [Q6.24](#q624) | ☐ |
| [Q6.25](#q625) | ☐ |
| [Q6.26](#q626) | ☐ |
| [Q6.27](#q627) | ☐ |
| [Q6.28](#q628) | ☐ |
| [Q6.29](#q629) | ☐ |
| [Q6.30](#q630) | ☐ |
| [Q6.31](#q631) | ☐ |
| [Q6.32](#q632) | ☐ |
| [Q6.33](#q633) | ☐ |
| [Q6.34](#q634) | ☐ |
| [Q6.35](#q635) | ☐ |
| [Q6.36](#q636) | ☐ |
| [Q6.37](#q637) | ☐ |
| [Q6.38](#q638) | ☐ |
| [Q6.39](#q639) | ☐ |

---

## A. Decompose The System

### Q6.1

> The team implements the entire incident lifecycle inside one Python function. An investigation takes 10 minutes, and the HTTP request times out. How should responsibilities be separated to avoid keeping the request open?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.2

> The API needs to acknowledge an incident immediately, but investigation requires several minutes. Which operations should happen synchronously and which should happen asynchronously?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.3

> The API process currently receives requests, collects logs, calls models and executes patches. How would you separate its responsibilities?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.4

> Several investigations need to run independently while the API continues accepting new requests. What should a background processing component be responsible for?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.5

> The team proposes creating a separate deployable service for every module. What operational problems could this introduce?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.6

> A growing application contains many unrelated responsibilities inside a single codebase. How could the code be organized without introducing distributed service complexity?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.7

> A small engineering team wants to deploy its initial platform quickly while retaining clear module boundaries. Which architectural approach would support this?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.8

> The API and background processing systems need different runtime behavior, but share domain logic and database contracts. How could they run as separate processes while sharing one codebase?

- **Frame:** 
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

## B. Component Identification

> Identify every major component. Name each by its responsibility, not by a product.

### Q6.9

> An external monitoring system detects an incident. Which component should receive and validate the incoming incident?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.10

> The platform needs to preserve incident information across restarts. Which component should manage persistent incident records?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.11

> An investigation needs to resume after a worker crashes. Which component should manage durable workflow progress?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.12

> The agent needs to communicate with multiple AI providers. Which component should own model inference requests?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.13

> Engineers have internal runbooks that the AI needs during investigations. Which component should retrieve relevant knowledge?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.14

> The platform needs to collect logs and metrics from customer applications. Which component should coordinate evidence collection?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.15

> The agent has collected evidence and needs to identify possible causes. Which component should generate diagnoses?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.16

> A diagnosis needs independent review before becoming an actionable recommendation. Which component should evaluate it?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.17

> AI-generated code needs to be executed against a test suite. Which component should own this operation?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.18

> A production repair requires human authorization. Which component should manage approval?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.19

> An approved action needs to modify an external system. Which component should execute that operation?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.20

> A repair has been applied, but its effectiveness is unknown. Which component should independently verify recovery?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.21

> Large logs, diffs and test outputs exceed the practical size of database records. Where should these artifacts be stored?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.22

> Engineers need to understand whether the AI SRE platform itself is healthy. Which component should collect and expose platform telemetry?

- **Frame:** 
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

## C. Technology Selection

> Answer only after Parts A and B are complete. Select each technology against a responsibility already identified. Then fill the candidate-stack table in the artifact (accept / reject / replace → ADR).

### Q6.23

> The platform needs to expose HTTP endpoints and validate incoming requests. Which Python framework would satisfy these requirements?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.24

> The system stores structured incident records and transactional state. Which database technology should be evaluated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.25

> Multiple engineers modify database schemas over time. How should schema changes be tracked and applied safely?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.26

> Investigations can take several minutes or hours, and must survive process crashes. Which workflow technology supports this requirement?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.27

> The platform needs to communicate with multiple model providers. Which providers should be supported initially?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.28

> Different providers expose different request and response formats. How should the platform hide these differences?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.29

> The agent needs access to internal runbooks. Which retrieval strategy would be appropriate for the first implementation?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.30

> AI-generated code needs to be executed in an isolated environment. Which execution isolation approach should be used?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.31

> The platform needs to expose metrics and dashboards. Which observability technologies should be considered?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.32

> Engineers need to run the entire system locally without deploying every component independently. How should the development environment be assembled?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.33

> The team is considering additional technologies that introduce operational overhead. Which technologies should be avoided initially, and what evidence would justify introducing them later?

- **Frame:** 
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

## D. Architecture Views

### Q6.34

> A new engineer joins the project and cannot understand how the platform’s major components communicate. How would you represent the complete architecture visually?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.35

> The API, PostgreSQL and Temporal each have different responsibilities. How would you represent their communication and dependencies in an architecture diagram?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.36

> The agent needs to communicate with a model gateway, which communicates with multiple model providers. How would you represent this relationship?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.37

> The sandbox must never directly authorize production actions. How would you represent the relationship between sandbox, approval service and trusted dispatcher?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.38

> The architecture contains logical modules and independently deployed processes. How would you distinguish them visually and explain their deployment boundaries?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q6.39

> Some components process untrusted code or hold production credentials. How would you identify which components need separate security boundaries?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:**
