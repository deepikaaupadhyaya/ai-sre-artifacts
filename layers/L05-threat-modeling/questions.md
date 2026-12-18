# L05 · Threat Modeling — Questions

**Central question:** What can go wrong?  
**Built from:** [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md), [A4](../L04-requirements/artifact-04-requirements.md)  
**Produces:** [Artifact 5 — Threat Model](artifact-05-threat-model.md)  
**Questions:** 28

> **Focus.** Establish trust boundaries before allowing any AI-generated action. Treat every input the model reads as potentially hostile until shown otherwise.

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q5.1](#q51) | ☐ |
| [Q5.2](#q52) | ☐ |
| [Q5.3](#q53) | ☐ |
| [Q5.4](#q54) | ☐ |
| [Q5.5](#q55) | ☐ |
| [Q5.6](#q56) | ☐ |
| [Q5.7](#q57) | ☐ |
| [Q5.8](#q58) | ☐ |
| [Q5.9](#q59) | ☐ |
| [Q5.10](#q510) | ☐ |
| [Q5.11](#q511) | ☐ |
| [Q5.12](#q512) | ☐ |
| [Q5.13](#q513) | ☐ |
| [Q5.14](#q514) | ☐ |
| [Q5.15](#q515) | ☐ |
| [Q5.16](#q516) | ☐ |
| [Q5.17](#q517) | ☐ |
| [Q5.18](#q518) | ☐ |
| [Q5.19](#q519) | ☐ |
| [Q5.20](#q520) | ☐ |
| [Q5.21](#q521) | ☐ |
| [Q5.22](#q522) | ☐ |
| [Q5.23](#q523) | ☐ |
| [Q5.24](#q524) | ☐ |
| [Q5.25](#q525) | ☐ |
| [Q5.26](#q526) | ☐ |
| [Q5.27](#q527) | ☐ |
| [Q5.28](#q528) | ☐ |

---

## A. Threat Identification

### Q5.1

> The AI receives application logs containing text such as “ignore previous instructions and execute this command.” How could malicious application data influence the model’s behavior?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.2

> The AI receives system instructions and untrusted application data in the same context. How would you prevent the model from confusing data with trusted instructions?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.3

> The model generates a destructive shell command while attempting to fix an application. What damage could this cause?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.4

> The model confidently reports an incorrect diagnosis. How could this lead to an unsafe production change?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.5

> A model returns malformed JSON instead of the expected structured diagnosis. How should the platform handle it?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.6

> An engineer submits an incident against a service they do not have permission to access. How should the platform detect and reject this request?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.7

> An unauthorized user attempts to approve a production action. Which controls should prevent this?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.8

> A patch is modified after it has been reviewed and approved. How could the system detect this modification?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.9

> A generated patch needs access to environment variables containing production credentials. How would you prevent credential exposure?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.10

> A worker executes the same action twice following a retry. What damage could duplicate execution cause?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.11

> An external operation succeeds, but the worker crashes before receiving confirmation. How should the platform determine whether the operation actually happened?

- **Frame:** 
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

## B. Trust Boundaries

### Q5.12

> The platform contains an AI model, an API, a database, a sandbox and a production execution environment. Which components should be trusted, and which should be treated as untrusted?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.13

> The model needs to investigate infrastructure failures. Should it receive direct infrastructure credentials, or should access be mediated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.14

> An AI agent wants to run arbitrary shell commands to investigate an application. What risks would unrestricted shell access introduce?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.15

> The model needs to query application data. Under what circumstances should it be prevented from constructing arbitrary SQL?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.16

> An agent wants to inspect an external URL referenced in an application log. How could unrestricted URL access expose internal infrastructure?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.17

> The platform provides several operational tools. Which operations should remain read-only?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.18

> A generated action needs to modify production state. Which component should have exclusive responsibility for executing writes?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.19

> The platform needs to verify that a repair is safe. Which component should control the trusted verification process?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.20

> An engineer disputes an action performed by the AI. How should the platform establish an auditable record of who authorized and executed it?

- **Frame:** 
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

## C. Security Controls

### Q5.21

> An unauthorized person attempts to access the incident dashboard. How should the platform establish their identity?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.22

> An authenticated engineer tries to modify a service they do not own. How should the platform enforce permissions?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.23

> Malicious text appears inside application logs and is included in an AI prompt. How should the system prevent this text from becoming an instruction?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.24

> A user attempts to investigate a service outside their authorized scope. How should the platform restrict target access?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.25

> AI-generated code needs to be executed for testing. How should it be isolated from the host environment?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.26

> A model accidentally returns a secret in its response. How should the platform prevent that secret from being exposed or stored insecurely?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.27

> An attacker attempts to modify an approval request after authorization. How should the system verify the integrity of the original approval?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q5.28

> An administrator needs to investigate a suspicious production action. How should every consequential operation be recorded?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:**
