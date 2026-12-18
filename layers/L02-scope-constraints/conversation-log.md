# L02 · Scope and Constraints — Conversation Log

**Source:** `inputs/group_discussion_layer2.docx` only. Blank cells mean the group discussion has nothing for that field.

One row per agent conversation. A conversation may cover several of the 23 questions. Agent: **C** = Claude, **G** = ChatGPT, **C+G** = both.

| # | Questions | Agent | Conversation link | Decision reached | Open unknowns (owner) | Artifact section |
|---|---|---|---|---|---|---|
| 1 | Q2.1 | C+G |  | One engineering organization at the initial level. |  |  |
| 2 | Q2.2 | C+G |  | The most-used language: Python. |  |  |
| 3 | Q2.3 | C+G |  | If the data matters (payment, legal), use private infrastructure. Otherwise cloud. |  |  |
| 4 | Q2.4 | C+G |  | Integrate with the existing monitoring systems and access the relevant information for evidence and correlation. |  |  |
| 5 | Q2.5 | C+G |  | Read-only. Access to the log dashboard. |  |  |
| 6 | Q2.6 | C+G |  | Saved history and provenance check. Design the system to save evidence, past changes, GitHub history and logs. |  |  |
| 7 | Q2.7 | C+G |  | Sanitized: for building the initial system and testing against simulated real-world issues. Then move to real incidents. |  |  |
| 8 | Q2.8 | C+G |  | Only CLI and HTTP API. At least a minimal dashboard to start. Can use an already-available dashboard. |  |  |
| 9 | Q2.9 | C+G |  | Kubernetes creates multiple instances that can handle service failures. For the MVP, use Docker only. Use Kubernetes later, when complexity increases. |  |  |
| 10 | Q2.10 | C+G |  | Start simple with a monolith service. Move to microservices later. Extra infrastructure increases cost, time and complexity, and needs sound Kubernetes knowledge. |  |  |
| 11 | Q2.11 | C+G |  | Training needs a dataset, infrastructure cost, hours of training, testing and validation, and fine-tuning to business requirements. Go with open-source or frontier models. |  |  |
| 12 | Q2.12 | C+G |  | Adds unnecessary complexity, needs field expertise, cost and time. GPUs are needed when building our own model or fine-tuning, at lakhs of investigations per day, or if the data is sensitive. |  |  |
| 13 | Q2.13 | C+G |  | Isolate data strictly. Org ID and keys, OAuth. Technical: auth, permissions, unique ID. Security: "7" (as written). |  |  |
| 14 | Q2.14 | C+G |  | Make the modification in an isolated environment and test it. Move to production only if it succeeds. |  |  |
| 15 | Q2.15 | C+G |  | Start with CLI and HTTP API. Monolithic architecture. No dashboard, no microservices, no model, no GPU. |  |  |
| 16 | Q2.16 | C+G |  |  |  |  |
| 17 | Q2.17 | C+G |  | 3–5 incidents max. Kill low-priority ones for any urgent production issue and restart them later. Queue. |  |  |
| 18 | Q2.18 | C+G |  | Build the system, then evaluate it on real incidents to see how long it realistically takes. Set a timeout. Based on priority, deprioritize or move to the background. |  |  |
| 19 | Q2.19 | C+G |  | A few retries, then a timeout. Save the current state and progress, and report or escalate. |  |  |
| 20 | Q2.20 | C+G |  | **Fixed requirements:** scope of the incident, models, server, usage limit, cost. **Assumptions:** time to solve. |  |  |
| 21 | Q2.21 | C+G |  |  |  |  |
| 22 | Q2.22 | C+G |  | **Frame:** the model we chose does not fit our requirements. **Assumption:** the model could fit. Mentioned: using a small model / custom implementation, PostgreSQL, microservices. |  |  |
| 23 | Q2.23 | C+G |  | Requirements document, PRD, saving state at each step, logs. |  |  |

## Where Claude and ChatGPT disagreed

Only disagreements that changed a team decision.

| Question(s) | Claude's position | ChatGPT's position | Team resolution & why |
|---|---|---|---|
|  |  |  |  |

## Raw thoughts / drift notes

Paste Whisper Flow transcripts here, and note where the team drifted from what the question asked.
