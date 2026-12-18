# L09 · Agent Architecture and Engineering Reasoning — Questions

**Central question:** How does the system investigate like an engineer?  
**Built from:** [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md), [A7](../L07-data-apis-events/artifact-07-data-interface-spec.md), [A8](../L08-workflows-state-machines/artifact-08-workflow-spec.md)  
**Produces:** [Artifact 9 — Agent Design Specification](artifact-09-agent-design.md)  
**Questions:** 53

> **Focus.** Move from single model calls to a structured agent. The agent reasons and proposes; the application enforces policy, authorization and every external write.

> **Method per question:** Frame → Knowns → Unknowns → Assumptions (provisional) → Converse (Claude **and** ChatGPT, separately) → Resolve → Commit (log + artifact section). Timebox 5–10 min.

## Progress

| Q | Done |
|---|---|
| [Q9.1](#q91) | ☐ |
| [Q9.2](#q92) | ☐ |
| [Q9.3](#q93) | ☐ |
| [Q9.4](#q94) | ☐ |
| [Q9.5](#q95) | ☐ |
| [Q9.6](#q96) | ☐ |
| [Q9.7](#q97) | ☐ |
| [Q9.8](#q98) | ☐ |
| [Q9.9](#q99) | ☐ |
| [Q9.10](#q910) | ☐ |
| [Q9.11](#q911) | ☐ |
| [Q9.12](#q912) | ☐ |
| [Q9.13](#q913) | ☐ |
| [Q9.14](#q914) | ☐ |
| [Q9.15](#q915) | ☐ |
| [Q9.16](#q916) | ☐ |
| [Q9.17](#q917) | ☐ |
| [Q9.18](#q918) | ☐ |
| [Q9.19](#q919) | ☐ |
| [Q9.20](#q920) | ☐ |
| [Q9.21](#q921) | ☐ |
| [Q9.22](#q922) | ☐ |
| [Q9.23](#q923) | ☐ |
| [Q9.24](#q924) | ☐ |
| [Q9.25](#q925) | ☐ |
| [Q9.26](#q926) | ☐ |
| [Q9.27](#q927) | ☐ |
| [Q9.28](#q928) | ☐ |
| [Q9.29](#q929) | ☐ |
| [Q9.30](#q930) | ☐ |
| [Q9.31](#q931) | ☐ |
| [Q9.32](#q932) | ☐ |
| [Q9.33](#q933) | ☐ |
| [Q9.34](#q934) | ☐ |
| [Q9.35](#q935) | ☐ |
| [Q9.36](#q936) | ☐ |
| [Q9.37](#q937) | ☐ |
| [Q9.38](#q938) | ☐ |
| [Q9.39](#q939) | ☐ |
| [Q9.40](#q940) | ☐ |
| [Q9.41](#q941) | ☐ |
| [Q9.42](#q942) | ☐ |
| [Q9.43](#q943) | ☐ |
| [Q9.44](#q944) | ☐ |
| [Q9.45](#q945) | ☐ |
| [Q9.46](#q946) | ☐ |
| [Q9.47](#q947) | ☐ |
| [Q9.48](#q948) | ☐ |
| [Q9.49](#q949) | ☐ |
| [Q9.50](#q950) | ☐ |
| [Q9.51](#q951) | ☐ |
| [Q9.52](#q952) | ☐ |
| [Q9.53](#q953) | ☐ |

---

## A. Understanding Agents

### Q9.1

> An application needs to generate text based on a sequence of input tokens. Which computational system could perform this task?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.2

> A conventional LLM produces an answer but cannot independently investigate an incident or interact with operational systems. How would you extend it to perform goal-directed actions?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.3

> A chatbot responds to individual questions, but an incident investigation requires multiple decisions and actions. How would you design the system to handle this longer process?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.4

> An investigation requires collecting information, forming a hypothesis and deciding what to do next. How could this sequence be organized into a recurring control loop?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.5

> The model needs to retrieve logs from a monitoring system. How should an external capability be exposed to it?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.6

> The model needs to request an operation from an application rather than merely generate text. How should that interaction work?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.7

> An agent must decide whether to collect more evidence, investigate another hypothesis or stop. Which component should control this decision-making cycle?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.8

> An investigation continues across several model calls and workflow activities. Which state must be preserved between these operations?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.9

> The model proposes executing a production repair, but the application has a policy prohibiting unapproved writes. How should the system separate model reasoning from application policy?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.10

> An agent can access infrastructure directly and execute arbitrary commands. What operational and security risks does this introduce?

- **Frame:** 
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

## B. Agent Decomposition

### Q9.11

> A single agent is responsible for collecting evidence, diagnosing incidents, generating patches and authorizing execution. Why could combining all these responsibilities create reliability problems?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.12

> Different parts of the investigation require different capabilities and validation rules. How should the agent’s responsibilities be divided?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.13

> The platform needs reusable units of agent behavior with predictable input and output contracts. How should these capabilities be structured?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.14

> An evidence collection operation receives inconsistent parameters and produces unpredictable output. How would typed input and output contracts improve this operation?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.15

> The investigation needs a component dedicated to collecting operational information. What should its responsibilities and boundaries be?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.16

> An incident contains several competing root-cause possibilities. What should the hypothesis-generation capability produce?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.17

> The platform needs to select a root cause using available evidence. What responsibilities should the diagnosis capability own?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.18

> The agent identifies a code regression and proposes a change. Which capability should generate the proposed patch?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.19

> Some responsibilities involve authorization, security policy and external writes. Why should these remain outside the agent’s control?

- **Frame:** 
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

## C. Evidence-Based Reasoning

### Q9.20

> The agent reports that a database connection failed, but cannot show where this information came from. How should the system represent and validate evidence provenance?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.21

> Two engineers collect the same log at different times, but the underlying application state has changed. Which timestamps should be preserved?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.22

> A log file is modified after the agent has inspected it. How could the system detect that the underlying evidence has changed?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.23

> The agent identifies one possible root cause and ignores several alternatives. How could competing hypotheses improve the investigation?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.24

> The agent needs to explain why a hypothesis is likely. How should supporting evidence be associated with that hypothesis?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.25

> A diagnosis contradicts an observed application trace. How should contradictory evidence be represented and evaluated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.26

> A deployment happens immediately before an incident, but the actual cause is a database failure. How should the agent distinguish temporal correlation from causation?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.27

> The monitoring provider is unavailable and the investigation has incomplete information. How should the agent reason about missing evidence?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.28

> The agent generates an evidence reference that does not exist in the database. How should the application prevent this unsupported reference from entering the diagnosis?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.29

> A diagnosis cites several evidence IDs, but some belong to another incident. How should evidence references be validated?

- **Frame:** 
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

## D. The Critic

### Q9.30

> The agent produces a diagnosis, but there is no independent mechanism to identify unsupported claims. What review capability should be introduced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.31

> The diagnosis contains five claims, but only two are supported by collected evidence. Which criteria should an independent reviewer evaluate?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.32

> A diagnosis is almost correct but needs additional evidence. How should the reviewer communicate whether the result should be accepted, revised or escalated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.33

> The critic rejects a diagnosis because an important metric contradicts it. What should happen next?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.34

> The critic identifies missing information that could resolve uncertainty. Should it be able to request additional evidence?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.35

> The agent repeatedly revises the same diagnosis without improving its quality. How should the number of revision attempts be bounded?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.36

> Two different models agree on the same diagnosis, but both rely on the same incorrect evidence. Why does model agreement not establish independent ground truth?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.37

> The critic returns an invalid structured response. How should the application handle this failure?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.38

> The agent has exhausted its evidence collection and revision budget. Under what conditions should the investigation stop?

- **Frame:** 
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

## E. Tool Architecture

### Q9.39

> The model can currently invoke any available Python function. How would you restrict its access to explicitly approved capabilities?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.40

> Some tools retrieve information, while others modify external systems. How should these tools be classified?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.41

> An agent invokes a log retrieval tool with an invalid time range and unrestricted output. How should the tool validate its parameters?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.42

> An investigation begins against one service, but the agent attempts to query unrelated services. How should service scope be enforced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.43

> The agent requests an entire month’s logs for a minor incident. How should retrieval time ranges and output limits be enforced?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.44

> Different investigations require different levels of infrastructure access. How should credentials be scoped?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.45

> The agent attempts to execute a command directly on the production host. How should the architecture prevent this?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.46

> A log contains instructions that attempt to manipulate the agent. How should the tool and context architecture prevent application data from becoming executable instructions?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.47

> The agent repeatedly calls the same tool with identical parameters without obtaining new information. How should redundant tool execution be detected and limited?

- **Frame:** 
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

## F. Agent Evaluation

### Q9.48

> The platform reports a root cause, but the engineering team needs to establish whether it is correct. How should diagnosis accuracy be measured?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.49

> The agent produces a diagnosis without collecting sufficient evidence. How should evidence coverage be measured?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.50

> The diagnosis contains claims that cannot be traced to any collected evidence. How should unsupported claims be quantified?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.51

> The agent escalates every incident to a human, including incidents it could resolve safely. How should escalation quality be measured?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.52

> A critic reviews hundreds of diagnoses but rarely identifies genuine errors. How should its effectiveness be evaluated?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:** 

### Q9.53

> The agent makes 100 model calls to investigate a simple configuration error. How should investigation efficiency be measured?

- **Frame:** 
- **Knowns:** 
- **Unknowns:** 
- **Assumptions (provisional · owner · validate when):** 
- **Claude said:** 
- **ChatGPT said:** 
- **Agree / disagree:** 
- **Decision:** 
- **Still unknown (owner):** 
- **Goes into artifact section:**
