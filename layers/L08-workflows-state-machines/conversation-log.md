# L08 · Distributed Workflows and State Machines — Conversation Log

**Source:** `inputs/group_discussion.docx` only. Blank cells mean the group discussion has nothing for that field.

One row per agent conversation. A conversation may cover several of the 48 questions. Agent: **C** = Claude, **G** = ChatGPT, **C+G** = both.

| # | Questions | Agent | Conversation link | Decision reached | Open unknowns (owner) | Artifact section |
|---|---|---|---|---|---|---|
| 1 | Q8.1 | C+G |  | Evidence collection module; hypothesis creation; diagnosis creation; diagnosis approval; action; patch creation / fix. |  |  |
| 2 | Q8.2 | C+G |  | Async, with a unique ID and related IDs. |  |  |
| 3 | Q8.3 | C+G |  | If it fails, the entire process fails. No understanding of the reason for failure. |  |  |
| 4 | Q8.4 | C+G |  | Local variables destroyed. In-memory execution state is also destroyed. |  |  |
| 5 | Q8.5 | C+G |  | Postgres database (incident table, evidence table). Inside worker → in-flight workers' workflow IDs and information saved in the DB. |  |  |
| 6 | Q8.6 | C+G |  | Status of the investigation; workflow ID. |  |  |
| 7 | Q8.7 | C+G |  | Saved in the Postgres DB; Temporal. |  |  |
| 8 | Q8.8 | C+G |  | Check the status of the current worker: in-flight, delivered, etc. Check timeouts; if timed out, fetch the worker ID, related data and the Temporal history for the investigation ID. Restart / reassign the worker with the same data. |  |  |
| 9 | Q8.9 | C+G |  | Maintain idempotency. Do not reassign states. |  |  |
| 10 | Q8.10 | C+G |  | Operations by the worker. External operations by the model gateway. External operations that communicate with databases and model providers → adapters. Transactional outbox replay. |  |  |
| 11 | Q8.11 | C+G |  | The model call will happen again. Nothing is recorded. |  |  |
| 12 | Q8.12 | C+G |  | Durable model operation. |  |  |
| 13 | Q8.13 | C+G |  | By taking the history from Temporal for that workflow. |  |  |
| 14 | Q8.14 | C+G |  | Workflow orchestrator. |  |  |
| 15 | Q8.15 | C+G |  | Temporal task queue. P1, P2, P3 (based on priority). |  |  |
| 16 | Q8.16 | C+G |  | Activity. |  |  |
| 17 | Q8.17 | C+G |  | Exponential backoff. Retry with timeout. Secondary model option once retries are exhausted. |  |  |
| 18 | Q8.18 | C+G |  | 10 mins. Based on the issue's priority: P1, P2. |  |  |
| 19 | Q8.19 | C+G |  | Notify the worker. |  |  |
| 20 | Q8.20 | C+G |  | Wait for a signal. Since a signal is async, it will not occupy the process. Once the signal is received, it can move to the next task. |  |  |
| 21 | Q8.21 | C+G |  | Retry. Check for timeout. |  |  |
| 22 | Q8.22 | C+G |  | Check the engineer's authority and record the cancellation request. If it is an authorized engineer, then stop; otherwise record the attempt and notify. |  |  |
| 23 | Q8.23 | C+G |  | Check the format and structure from previous versions. |  |  |
| 24 | Q8.24 | C+G |  | Maintain an audit trail. The business timeline is stored in Postgres. The business timeline can be told by events. |  |  |
| 25 | Q8.25 | C+G |  |  |  |  |
| 26 | Q8.26 | C+G |  | Received. |  |  |
| 27 | Q8.27 | C+G |  | evidence_collection_state. It should propose a hypothesis based on the collected evidence. Evidence collection → investigate 1 → hypothesis creation → investigate 2 → root cause. |  |  |
| 28 | Q8.28 | C+G |  | It should pass all the mandatory tests. |  |  |
| 29 | Q8.29 | C+G |  | If it is authorized. |  |  |
| 30 | Q8.30 | C+G |  | APPROVAL_REJECTED. The state will reject further actions; record and cancel the work. |  |  |
| 31 | Q8.31 | C+G |  | EXPIRED. Action – unapproved. Incident state change – expired / unresolved. |  |  |
| 32 | Q8.32 | C+G |  | PENDING. |  |  |
| 33 | Q8.33 | C+G |  | UNCERTAIN. |  |  |
| 34 | Q8.34 | C+G |  | Check the last state and recent changes. Reconciliation. |  |  |
| 35 | Q8.35 | C+G |  | Verification failing → notify → based on the failure, take action (rollback, patch, diagnosis, hotfix) → verification_failing. Not_resolved. |  |  |
| 36 | Q8.36 | C+G |  | Engineer cancelled → state moves to CANCELLED; finish the existing task and cancel the workflow. |  |  |
| 37 | Q8.37 | C+G |  | CANCELLED. |  |  |
| 38 | Q8.38 | C+G |  | Stopping the work. |  |  |
| 39 | Q8.39 | C+G |  | DB. |  |  |
| 40 | Q8.40 | C+G |  | The worker retries after a crash. It will have the same workflow ID and workflow history. It will not be delivered more than once, since it starts from where it left off. |  |  |
| 41 | Q8.41 | C+G |  | At-most-once stable delivery. |  |  |
| 42 | Q8.42 | C+G |  | This type of execution only guarantees once, so it may not. Arbitrary side effects: if there is an issue or error in between, under this policy we cannot continue or retry the process. |  |  |
| 43 | Q8.43 | C+G |  | If there are no guardrails, the system can duplicate / overwrite. |  |  |
| 44 | Q8.44 | C+G |  | By recording the number of retries and putting a limit on the number of retries. |  |  |
| 45 | Q8.45 | C+G |  | Stop this external process. Record the progress. |  |  |
| 46 | Q8.46 | C+G |  | Evidence fetch is safe. Evidence analysis should stop. Evidence-related activity should stop. Temporal can do its work. |  |  |
| 47 | Q8.47 | C+G |  | By adding it to the database, it can acknowledge the incident, record it and return the incident ID. Once Temporal becomes available, it will start the workflow. |  |  |
| 48 | Q8.48 | C+G |  | By taking the status. |  |  |

## Where Claude and ChatGPT disagreed

Only disagreements that changed a team decision.

| Question(s) | Claude's position | ChatGPT's position | Team resolution & why |
|---|---|---|---|
|  |  |  |  |

## Raw thoughts / drift notes

Paste Whisper Flow transcripts here, and note where the team drifted from what the question asked.
