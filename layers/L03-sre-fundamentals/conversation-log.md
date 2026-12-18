# L03 · SRE Fundamentals — Conversation Log

**Source:** `inputs/group_discussion.docx` only. Blank cells mean the group discussion has nothing for that field.

One row per agent conversation. A conversation may cover several of the 37 questions. Agent: **C** = Claude, **G** = ChatGPT, **C+G** = both.

| # | Questions | Agent | Conversation link | Decision reached | Open unknowns (owner) | Artifact section |
|---|---|---|---|---|---|---|
| 1 | Q3.1 | C+G |  | User opens the app and nothing appears on screen. If they are fetching data: no related data for the user / API failed / network failure / server down. |  |  |
| 2 | Q3.2 | C+G |  | Unique identifier; database (search, update, fetch); load balancing; CDN; state management; concurrency / async call handling. Note: "Claude answers better than chat. We decided to move with Claude. Better framing." |  |  |
| 3 | Q3.3 | C+G |  | HTTP request → CDN → server → DB (identifier mismatch, foreign key missing, not found). DB → server → CDN → response to client. |  |  |
| 4 | Q3.4 | C+G |  | REST API / API / GraphQL / cloud service (Firebase). |  |  |
| 5 | Q3.5 | C+G |  | Database. |  |  |
| 6 | Q3.6 | C+G |  | V1 (initial version) → V2 deployed → DB update → interface changes. |  |  |
| 7 | Q3.7 | C+G |  | Compare the application's behavior before and after the environment variable change. |  |  |
| 8 | Q3.8 | C+G |  | Look into the updated code for changes and whether they cause breaking changes. Git history: check the last/recent commit. Look at PRs and evidence before merging code. |  |  |
| 9 | Q3.9 | C+G |  | Crash rate increases, failures increase, usage of some services goes down significantly. |  |  |
| 10 | Q3.10 | C+G |  | Complete outage: different geographies face the same issue and can't access basic services; a major service is down. 40% failing: (left blank). |  |  |
| 11 | Q3.11 | C+G |  | Latency; slowdown in response; database too large; heavy server load; type of storage used. |  |  |
| 12 | Q3.12 | C+G |  | Incident: logs, traces and deployment info. Where it started → all connected services, connected libraries → all connected third parties → connected APIs → connected data → database connection, server. Stack traces, errors, HTTP codes, deployment failures, deployments that took longer, anomaly detection. |  |  |
| 13 | Q3.13 | C+G |  | Fix the incident: rollback / fix / patch / deployment / update or degradation / restart. |  |  |
| 14 | Q3.14 | C+G |  | Stop the current version from running or deploying. Roll back to the previous version. |  |  |
| 15 | Q3.15 | C+G |  | Lifecycle of the incident. |  |  |
| 16 | Q3.16 | C+G |  | Based on evidence, responsibility moves to the owner of the part that caused it. |  |  |
| 17 | Q3.17 | C+G |  | Time, data, API, status message. |  |  |
| 18 | Q3.18 | C+G |  | Failure rate, success rate. |  |  |
| 19 | Q3.19 | C+G |  | Track from the beginning of the request → which API it calls, in order, checking logs and failures at each → status message and status code of each request. |  |  |
| 20 | Q3.20 | C+G |  | An incident can happen for multiple reasons. Logs may be limited to some services or platforms and miss reasons like latency, deployment or third-party libraries. Insufficient information in logs. |  |  |
| 21 | Q3.21 | C+G |  | Latency; latency percentiles (p95, p50, p99); performance metric (MTTI); cache; CPU saturation. |  |  |
| 22 | Q3.22 | C+G |  | Success rate, failure rate, latency. |  |  |
| 23 | Q3.23 | C+G |  | System check, resource utilization, resource allocation. |  |  |
| 24 | Q3.24 | C+G |  | Resource allocation check, CPU, cache invalidation. |  |  |
| 25 | Q3.25 | C+G |  | Running system health check, background application running, resources. |  |  |
| 26 | Q3.26 | C+G |  | Past changes for the new deployment; recent changes / commits; upgrade, downgrade; what code changes were deployed. |  |  |
| 27 | Q3.27 | C+G |  | Could be the deployment, but could also be another reason for the error rate increase. Multiple service calls could cause errors. Increase in server load. |  |  |
| 28 | Q3.28 | C+G |  | Calculate the error and success rate; create histograms and visualizations; show correlation; link to the services it is based on. |  |  |
| 29 | Q3.29 | C+G |  | Service load, failure rate, spikes, response time, latency, CPU usage, resource allocation. |  |  |
| 30 | Q3.30 | C+G |  | Dashboard. |  |  |
| 31 | Q3.31 | C+G |  | Our system should be able to log the info to that platform, with a common identifier, based on request ID. |  |  |
| 32 | Q3.32 | C+G |  | Use its API, OAuth; consume it and use it. We can create a dashboard based on this. |  |  |
| 33 | Q3.33 | C+G |  | Incident A: last deployment information, when the deployment happened, any code change, library updates, logs, metrics. Incident B: code commits, PR history. Incident C: counter, metrics, correlation. |  |  |
| 34 | Q3.34 | C+G |  | Incident A: if the issue happens after the last deployment. Incident B: if the issue happens after the last code changes were deployed. |  |  |
| 35 | Q3.35 | C+G |  | Observation: since it's an unrelated DB failure, it could have been there before as well, without anyone knowing. |  |  |
| 36 | Q3.36 | C+G |  | Look for other metrics and logs; wait for it; find correlation; use an alternative. |  |  |
| 37 | Q3.37 | C+G |  | Evidence analysis timeout. |  |  |

## Where Claude and ChatGPT disagreed

Only disagreements that changed a team decision.

| Question(s) | Claude's position | ChatGPT's position | Team resolution & why |
|---|---|---|---|
|  |  |  |  |

## Raw thoughts / drift notes

Paste Whisper Flow transcripts here, and note where the team drifted from what the question asked.
