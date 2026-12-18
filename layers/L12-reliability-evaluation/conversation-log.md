# L12 · Reliability, Observability and Evaluation — Conversation Log

**Source:** `inputs/group_discussion.docx` only. Blank cells mean the group discussion has nothing for that field.

One row per agent conversation. A conversation may cover several of the 83 questions. Agent: **C** = Claude, **G** = ChatGPT, **C+G** = both.

| # | Questions | Agent | Conversation link | Decision reached | Open unknowns (owner) | Artifact section |
|---|---|---|---|---|---|---|
| 1 | Q12.1 | C+G |  | Health check of the platform by checking errors, availability, usage and latency. Record metrics and set a baseline. Logs, telemetry, metrics. |  |  |
| 2 | Q12.2 | C+G |  | Both should be logged and monitored separately. |  |  |
| 3 | Q12.3 | C+G |  | Performance: latency. Reliability: availability. |  |  |
| 4 | Q12.4 | C+G |  | Current time minus the time when queued. |  |  |
| 5 | Q12.5 | C+G |  | Workflow time minus workflow start time. |  |  |
| 6 | Q12.6 | C+G |  | Measure the time; set a default time at the initial stage and compare against it. |  |  |
| 7 | Q12.7 | C+G |  | Measured by error codes and status messages, saved via logs and metrics. |  |  |
| 8 | Q12.8 | C+G |  | Budgets should be set for each model call and workflow, with metrics to monitor them. |  |  |
| 9 | Q12.9 | C+G |  | Based on priority. Approval rate = number of approval requests queued ÷ total approval requests × 100. |  |  |
| 10 | Q12.10 | C+G |  | Measure outcomes labelled OUTCOME_UNKNOWN. |  |  |
| 11 | Q12.11 | C+G |  | Repair failure rate = repair attempts failed ÷ total repair attempts × 100. |  |  |
| 12 | Q12.12 | C+G |  | Traces. |  |  |
| 13 | Q12.13 | C+G |  | Service name, incident ID. |  |  |
| 14 | Q12.14 | C+G |  | Using trace ID, span ID and event ID. |  |  |
| 15 | Q12.15 | C+G |  | OpenTelemetry. |  |  |
| 16 | Q12.16 | C+G |  | Latency, resource usage. |  |  |
| 17 | Q12.17 | C+G |  | Histograms, graphs. |  |  |
| 18 | Q12.18 | C+G |  | Remove them before feeding into observability dashboards, normalised. Use a set of rules, placeholders, a deny list and keywords. |  |  |
| 19 | Q12.19 | C+G |  | Potentially confidential data. |  |  |
| 20 | Q12.20 | C+G |  | Save in local storage and sync to telemetry when it is available. |  |  |
| 21 | Q12.21 | C+G |  | Endpoint: health/livez. |  |  |
| 22 | Q12.22 | C+G |  | Process is running: liveness. Not able to communicate: not ready (readiness). |  |  |
| 23 | Q12.23 | C+G |  | Helps with access. Helps limit over-utilisation. |  |  |
| 24 | Q12.24 | C+G |  |  |  |  |
| 25 | Q12.25 | C+G |  | Backpressure. |  |  |
| 26 | Q12.26 | C+G |  | It should complete existing work, log it, record it and close the task. |  |  |
| 27 | Q12.27 | C+G |  | Paused: analysis, investigation, model calls. Retried: (blank). Escalated: (blank). |  |  |
| 28 | Q12.28 | C+G |  | Queue them. |  |  |
| 29 | Q12.29 | C+G |  | Patch generation. |  |  |
| 30 | Q12.30 | C+G |  | Pause the worker, retry Temporal availability or wait with a timeout. After the timeout, preserve state and cancel the workers. |  |  |
| 31 | Q12.31 | C+G |  | Writing to production must require checking approval status. |  |  |
| 32 | Q12.32 | C+G |  | Incident intake. |  |  |
| 33 | Q12.33 | C+G |  |  |  |  |
| 34 | Q12.34 | C+G |  | Currently running incidents and their related workflows, budget cost. |  |  |
| 35 | Q12.35 | C+G |  | Inconsistent states between them. |  |  |
| 36 | Q12.36 | C+G |  | Missing data, inconsistent states. |  |  |
| 37 | Q12.37 | C+G |  | Back up only consistent, completed workflows and tasks. Don't back up anything in progress. |  |  |
| 38 | Q12.38 | C+G |  | Incidents queued; work will not be started. |  |  |
| 39 | Q12.39 | C+G |  | Record its state: in-flight, waiting for result. |  |  |
| 40 | Q12.40 | C+G |  | Data loss = reconciliation. |  |  |
| 41 | Q12.41 | C+G |  | RPO. |  |  |
| 42 | Q12.42 | C+G |  | RTO. |  |  |
| 43 | Q12.43 | C+G |  | It should have a separate environment, or stop writes during backup restoration. |  |  |
| 44 | Q12.44 | C+G |  | Because it can create inconsistent artifacts and writes. |  |  |
| 45 | Q12.45 | C+G |  | Compare historical state with current state, check whether the external result is stored, compare, and restore if a complete result is available that can be verified and has records backing it. |  |  |
| 46 | Q12.46 | C+G |  | Manage deletion in a synchronous manner. Clear related indexes and keys. Keep a copy or ID in a separate deleted table. |  |  |
| 47 | Q12.47 | C+G |  | It should have a retirement policy. |  |  |
| 48 | Q12.48 | C+G |  | Preserve by giving an optimised retention time; alternatively, if deleted, it can be saved to cheaper storage. |  |  |
| 49 | Q12.49 | C+G |  | Check for incidents, active investigations and recently used references, and compare whether they exist in the backup. |  |  |
| 50 | Q12.50 | C+G |  | Build an evaluation platform and track the flow. |  |  |
| 51 | Q12.51 | C+G |  | Testing against a fixed dataset will help compare results. |  |  |
| 52 | Q12.52 | C+G |  | Store commonly occurring incidents and record the current process and solution. |  |  |
| 53 | Q12.53 | C+G |  |  |  |  |
| 54 | Q12.54 | C+G |  |  |  |  |
| 55 | Q12.55 | C+G |  | Isolated outcome. |  |  |
| 56 | Q12.56 | C+G |  | Evidence ID, evidence record. |  |  |
| 57 | Q12.57 | C+G |  | 70/100. |  |  |
| 58 | Q12.58 | C+G |  | Diagnosis accuracy: (blank). Repair success: (blank). Vulnerabilities in the proposed repair should be flagged. Reliability of the suggested repair. |  |  |
| 59 | Q12.59 | C+G |  | INSUFFICIENT_EVIDENCE state. |  |  |
| 60 | Q12.60 | C+G |  | Test it with the required test cases. |  |  |
| 61 | Q12.61 | C+G |  | Authorization check before a production write. Access control. |  |  |
| 62 | Q12.62 | C+G |  |  |  |  |
| 63 | Q12.63 | C+G |  | Overfitting and underfitting issues; must test against a held-out dataset. |  |  |
| 64 | Q12.64 | C+G |  | Repair attempts change the success rate. |  |  |
| 65 | Q12.65 | C+G |  | 0.3. |  |  |
| 66 | Q12.66 | C+G |  | 50% delayed, 5% are deployed, 1% delay. |  |  |
| 67 | Q12.67 | C+G |  |  |  |  |
| 68 | Q12.68 | C+G |  | All repair cost ÷ total repair cost. |  |  |
| 69 | Q12.69 | C+G |  | Average. |  |  |
| 70 | Q12.70 | C+G |  | Not reliable, a security concern, an overall failure. |  |  |
| 71 | Q12.71 | C+G |  |  |  |  |
| 72 | Q12.72 | C+G |  | A standard tested config for which a dataset exists and evaluation metrics exist. |  |  |
| 73 | Q12.73 | C+G |  | Conflicting changes make it difficult to identify what caused the impact or improvement. |  |  |
| 74 | Q12.74 | C+G |  | Baseline dataset, same dataset, evaluation criteria. |  |  |
| 75 | Q12.75 | C+G |  | Vector search vs BM25: complex vs simpler, semantic vs lexical search. Compare complexity, memory, latency. |  |  |
| 76 | Q12.76 | C+G |  | Evaluate based on the output. |  |  |
| 77 | Q12.77 | C+G |  |  |  |  |
| 78 | Q12.78 | C+G |  | Measure the change made by that parameter. |  |  |
| 79 | Q12.79 | C+G |  | Test in a sandbox environment and verify. |  |  |
| 80 | Q12.80 | C+G |  | Take approval before making any production changes. |  |  |
| 81 | Q12.81 | C+G |  | Isolated container, sandbox, limited access, model provider gateway. |  |  |
| 82 | Q12.82 | C+G |  | Stop it immediately. |  |  |
| 83 | Q12.83 | C+G |  | Quality should be measured with several metrics; repair rate is a key metric. |  |  |

## Where Claude and ChatGPT disagreed

Only disagreements that changed a team decision.

| Question(s) | Claude's position | ChatGPT's position | Team resolution & why |
|---|---|---|---|
|  |  |  |  |

## Raw thoughts / drift notes

Paste Whisper Flow transcripts here, and note where the team drifted from what the question asked.
