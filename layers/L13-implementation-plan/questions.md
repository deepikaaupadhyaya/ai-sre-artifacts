# L13 · Implementation Planning and Delivery — Questions

**Central question:** How do we build it?  
**Built from:** [A1](../L01-problem-discovery/artifact-01-prd.md), [A2](../L02-scope-constraints/artifact-02-scope.md), [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md), [A4](../L04-requirements/artifact-04-requirements.md), [A5](../L05-threat-modeling/artifact-05-threat-model.md), [A6](../L06-system-architecture/artifact-06-architecture.md), [A7](../L07-data-apis-events/artifact-07-data-interface-spec.md), [A8](../L08-workflows-state-machines/artifact-08-workflow-spec.md), [A9](../L09-agent-architecture/artifact-09-agent-design.md), [A10](../L10-inference-retrieval/artifact-10-inference-retrieval-spec.md), [A11](../L11-safe-remediation/artifact-11-safe-remediation-spec.md), [A12](../L12-reliability-evaluation/artifact-12-reliability-eval-spec.md)  
**Produces:** [Artifact 13 — Complete Implementation Plan](artifact-13-implementation-plan.md)  
**Questions:** 58

> **Focus.** Convert everything discovered into an executable engineering plan. Every milestone must end in an observable, demonstrable outcome.

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q13.1](#q131) | ☐ |
| [Q13.2](#q132) | ☐ |
| [Q13.3](#q133) | ☐ |
| [Q13.4](#q134) | ☐ |
| [Q13.5](#q135) | ☐ |
| [Q13.6](#q136) | ☐ |
| [Q13.7](#q137) | ☐ |
| [Q13.8](#q138) | ☐ |
| [Q13.9](#q139) | ☐ |
| [Q13.10](#q1310) | ☐ |
| [Q13.11](#q1311) | ☐ |
| [Q13.12](#q1312) | ☐ |
| [Q13.13](#q1313) | ☐ |
| [Q13.14](#q1314) | ☐ |
| [Q13.15](#q1315) | ☐ |
| [Q13.16](#q1316) | ☐ |
| [Q13.17](#q1317) | ☐ |
| [Q13.18](#q1318) | ☐ |
| [Q13.19](#q1319) | ☐ |
| [Q13.20](#q1320) | ☐ |
| [Q13.21](#q1321) | ☐ |
| [Q13.22](#q1322) | ☐ |
| [Q13.23](#q1323) | ☐ |
| [Q13.24](#q1324) | ☐ |
| [Q13.25](#q1325) | ☐ |
| [Q13.26](#q1326) | ☐ |
| [Q13.27](#q1327) | ☐ |
| [Q13.28](#q1328) | ☐ |
| [Q13.29](#q1329) | ☐ |
| [Q13.30](#q1330) | ☐ |
| [Q13.31](#q1331) | ☐ |
| [Q13.32](#q1332) | ☐ |
| [Q13.33](#q1333) | ☐ |
| [Q13.34](#q1334) | ☐ |
| [Q13.35](#q1335) | ☐ |
| [Q13.36](#q1336) | ☐ |
| [Q13.37](#q1337) | ☐ |
| [Q13.38](#q1338) | ☐ |
| [Q13.39](#q1339) | ☐ |
| [Q13.40](#q1340) | ☐ |
| [Q13.41](#q1341) | ☐ |
| [Q13.42](#q1342) | ☐ |
| [Q13.43](#q1343) | ☐ |
| [Q13.44](#q1344) | ☐ |
| [Q13.45](#q1345) | ☐ |
| [Q13.46](#q1346) | ☐ |
| [Q13.47](#q1347) | ☐ |
| [Q13.48](#q1348) | ☐ |
| [Q13.49](#q1349) | ☐ |
| [Q13.50](#q1350) | ☐ |
| [Q13.51](#q1351) | ☐ |
| [Q13.52](#q1352) | ☐ |
| [Q13.53](#q1353) | ☐ |
| [Q13.54](#q1354) | ☐ |
| [Q13.55](#q1355) | ☐ |
| [Q13.56](#q1356) | ☐ |
| [Q13.57](#q1357) | ☐ |
| [Q13.58](#q1358) | ☐ |

---

## A. Repository Design

### Q13.1

> The engineering team needs to organize its growing Python codebase. How should the repository’s package structure be designed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.2

> The API, workflow engine and agent share several data structures. Where should common contracts live?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.3

> The API needs to communicate with the workflow engine. Which modules should own this integration?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.4

> Multiple model providers require separate implementations. Where should their adapters live?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.5

> The agent contains several reusable capabilities. How should skills be organized inside the repository?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.6

> The retrieval engine needs ingestion, indexing and search capabilities. Where should this functionality be placed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.7

> The sandbox requires separate security and execution logic. How should it be isolated from ordinary application modules?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.8

> The platform needs independent recovery verification. Where should verification logic live?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.9

> The evaluation system needs datasets, test cases and scoring logic. How should these be organized?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.10

> The initial milestone does not require every planned module. Which modules should be included in M0, and which should be deferred?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.11

> The platform contains configuration values, API keys and production credentials. How should these be separated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.12

> Engineers need to modify prompts without losing historical versions. How should prompts be versioned?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.13

> Different developers use different dependency versions locally. How should dependency locking ensure reproducible environments?

- **Frame:** 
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

## B. Development Toolchain

### Q13.14

> Developers need a consistent mechanism to install and manage Python dependencies. Which dependency management approach should the project adopt?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.15

> Two developers install the same dependencies but receive different versions. How could a lockfile prevent this inconsistency?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.16

> Developers need PostgreSQL, Temporal and other supporting services running locally. How should the development environment orchestrate them?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.17

> A new engineer joins the team and needs to run the entire platform without manually configuring every dependency. Which services should the local development environment contain?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.18

> Code changes are frequently merged without checking formatting, types or tests. How should the CI pipeline validate each change?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.19

> Python code contains inconsistent formatting and common linting errors. Which static analysis tool should be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.20

> The platform contains several modules with unclear input and output types. How could static type checking detect incorrect assumptions?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.21

> The team needs to verify application behavior automatically. Which testing framework should be used?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.22

> Unit tests need to run without paying for external model calls, while some integration tests require real providers. How should offline tests and paid integration tests be separated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.23

> A developer accidentally runs an integration test using production credentials. How should the development and testing environments prevent this?

- **Frame:** 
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

## C. Testing Strategy

### Q13.24

> A Python function processes an incident but produces incorrect output for certain inputs. Which tests should isolate this behavior?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.25

> The API writes an incident to PostgreSQL, but the record contains incorrect relationships. Which database integration tests should validate this?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.26

> A Temporal workflow needs to wait for approval and resume after a signal. How should workflow behavior be tested?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.27

> The model adapter works with mocked responses but fails when communicating with the real provider. Which integration tests are required?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.28

> The sandbox needs to execute code against an actual disposable service. How should this environment be tested?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.29

> The agent can be manipulated using malicious log content. Which security tests should validate its boundaries?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.30

> Some behaviors cannot be fully verified through automated tests. Which manual demonstrations should be required before release?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.31

> The monitoring provider sends the same incident multiple times. How should duplicate intake be tested?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.32

> A Temporal worker crashes halfway through an investigation. How should workflow recovery be tested?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.33

> An approval request is replayed after a previous decision has already been recorded. How should the system prevent duplicate authorization?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.34

> An engineer modifies a patch after approval. How should the test suite verify that execution is blocked?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.35

> A production write succeeds, but the dispatcher crashes before receiving its response. How should this failure scenario be tested?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.36

> The database is restored from a backup containing active investigations. How should recovery and reconciliation be tested?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.37

> Every milestone must demonstrate tangible progress. What evidence should be required before considering a milestone complete?

- **Frame:** 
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

## D. Milestone Design

### Q13.38

> The team wants to build the platform before introducing any AI model. Which minimum capabilities would demonstrate that the core system works?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.39

> The first milestone needs a demonstrable result rather than just a collection of completed tasks. What observable end-to-end outcome should it produce?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.40

> The initial workflow operates with deterministic responses, but stakeholders now want real AI-generated diagnoses. At which milestone should actual model providers be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.41

> The platform can collect incident information but cannot make decisions about what to investigate next. At which milestone should agent capabilities be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.42

> The agent can investigate incidents but does not have access to internal runbooks. At which milestone should retrieval capabilities be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.43

> The platform generates proposed patches, but currently has no isolated execution environment. At which milestone should the sandbox be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.44

> The sandbox can successfully test patches, but production actions still lack authorization controls. At which milestone should human approval be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.45

> Approved actions can be represented and validated, but the platform cannot modify the target application. At which milestone should actual write execution be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.46

> The platform works in a development environment, but its own failures are not monitored. At which milestone should production operational monitoring be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.47

> The organization wants to establish whether future model improvements are genuinely useful. At which milestone should the baseline evaluation suite be frozen?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.48

> The team has several experimental improvements that are not essential for the initial product. Which improvements should be moved into optional experimentation rather than blocking the core implementation?

- **Frame:** 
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

## E. Project Management

### Q13.49

> The implementation contains several dependent milestones. How should dependencies between milestones be represented?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.50

> Some engineers can work on database schemas while others develop model adapters. How should parallel development opportunities be identified?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.51

> The team wants to begin coding, but critical architecture decisions remain unresolved. Which decisions must be finalized before implementation starts?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.52

> The platform depends on external model providers, but their availability and capabilities have not been confirmed. How should these unresolved dependencies be tracked?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.53

> Some implementation decisions affect production security and data integrity. Which decisions should require explicit human review?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.54

> Engineers mark tasks as completed, but stakeholders cannot establish whether the milestone actually works. How should milestone completion criteria be defined?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.55

> Management wants to see tangible progress after each milestone. Which demonstrations should be prepared for stakeholders?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.56

> The team completes the entire implementation, but another engineering team needs to understand the decisions and limitations. What should the final implementation report contain?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.57

> Engineers discover that a proposed implementation requires changing a previously approved architectural boundary. At which point should they stop and request architectural approval?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q13.58

> The platform passes most tests but still has an unresolved authorization bypass. Which failures should prevent the system from being released?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:**
