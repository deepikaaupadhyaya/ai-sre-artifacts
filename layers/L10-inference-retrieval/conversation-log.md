# L10 · Inference Engineering and Knowledge Retrieval — Conversation Log

**Source:** `inputs/group_discussion.docx` only. Blank cells mean the group discussion has nothing for that field.

One row per agent conversation. A conversation may cover several of the 64 questions. Agent: **C** = Claude, **G** = ChatGPT, **C+G** = both.

| # | Questions | Agent | Conversation link | Decision reached | Open unknowns (owner) | Artifact section |
|---|---|---|---|---|---|---|
| 1 | Q10.1 | C+G |  | LLM. |  |  |
| 2 | Q10.2 | C+G |  | Model name. |  |  |
| 3 | Q10.3 | C+G |  |  |  |  |
| 4 | Q10.4 | C+G |  | We own the infrastructure: we can scale it up and down, train, and keep data private. External: changes in cost, changes in models, compliance. |  |  |
| 5 | Q10.5 | C+G |  | Evaluation: number of tokens, model weights, cost, benchmark, parameters. |  |  |
| 6 | Q10.6 | C+G |  | Infrastructure. |  |  |
| 7 | Q10.7 | C+G |  | If it has to scale, or if data is sensitive, legal or financial. |  |  |
| 8 | Q10.8 | C+G |  | Cloud infrastructure. |  |  |
| 9 | Q10.9 | C+G |  | Provider: model efficiency, effectiveness, performance. Application: latency, reliability, limits, token limit. |  |  |
| 10 | Q10.10 | C+G |  | Introduce one internal model interface by creating a standardized contract. |  |  |
| 11 | Q10.11 | C+G |  | Remove the old interface and add the new provider interface. |  |  |
| 12 | Q10.12 | C+G |  | ModelRequest type. |  |  |
| 13 | Q10.13 | C+G |  | ModelRequest: instructions, tool, tool name. |  |  |
| 14 | Q10.14 | C+G |  | ModelResult. |  |  |
| 15 | Q10.15 | C+G |  | Text, tool calls and other structured content in one response. |  |  |
| 16 | Q10.16 | C+G |  | Tool proposal: name, id, incident id, tool_id, reason. |  |  |
| 17 | Q10.17 | C+G |  | ModelResponse: failed, reason: rejected. Application uses an alternate provider. |  |  |
| 18 | Q10.18 | C+G |  | Token limit → |  |  |
| 19 | Q10.19 | C+G |  | Disconnected. |  |  |
| 20 | Q10.20 | C+G |  | State: truncated / partial / incomplete. |  |  |
| 21 | Q10.21 | C+G |  | Test. |  |  |
| 22 | Q10.22 | C+G |  |  |  |  |
| 23 | Q10.23 | C+G |  | Model version, incident id, investigation id, request model, response. |  |  |
| 24 | Q10.24 | C+G |  | Capabilities, input parameters, weights. |  |  |
| 25 | Q10.25 | C+G |  | Token. |  |  |
| 26 | Q10.26 | C+G |  | Tokens depend on input and output. |  |  |
| 27 | Q10.27 | C+G |  | Number of model calls × input. Control: limit the number of model calls, input and output size. |  |  |
| 28 | Q10.28 | C+G |  | Business requirement, type of incident. |  |  |
| 29 | Q10.29 | C+G |  | Stop when the limit is hit and report. |  |  |
| 30 | Q10.30 | C+G |  | Workflow executor. Queue. |  |  |
| 31 | Q10.31 | C+G |  | Strict limit on the number of parallel calls. |  |  |
| 32 | Q10.32 | C+G |  | Check the current window before every request. |  |  |
| 33 | Q10.33 | C+G |  | Window time vs model response time. |  |  |
| 34 | Q10.34 | C+G |  | Calculate total token usage across model calls, irrespective of the module. |  |  |
| 35 | Q10.35 | C+G |  | Based on historical data, miscellaneous. |  |  |
| 36 | Q10.36 | C+G |  | Because we do not know how much budget was consumed. |  |  |
| 37 | Q10.37 | C+G |  | Limit the number of retries. |  |  |
| 38 | Q10.38 | C+G |  | Without auth it cannot know the identity, so no auth means no model call. |  |  |
| 39 | Q10.39 | C+G |  | Cost, budget; if all requests are sent, response quality is unknown, as is the number of tokens consumed. |  |  |
| 40 | Q10.40 | C+G |  | Documentation, artifacts. |  |  |
| 41 | Q10.41 | C+G |  | It can give relevant business information that improves the response and shapes the answers. |  |  |
| 42 | Q10.42 | C+G |  | By adding new documents to RAG. Relevant documents should be ingested at a time. |  |  |
| 43 | Q10.43 | C+G |  | Chunking. |  |  |
| 44 | Q10.44 | C+G |  | Preserve the context. |  |  |
| 45 | Q10.45 | C+G |  | BM25. |  |  |
| 46 | Q10.46 | C+G |  | Least important. |  |  |
| 47 | Q10.47 | C+G |  | Keyword matching search is BM25, but vector embedding does a vector search and will be faster. |  |  |
| 48 | Q10.48 | C+G |  |  |  |  |
| 49 | Q10.49 | C+G |  | Hybrid retrieval. |  |  |
| 50 | Q10.50 | C+G |  | BM25 is keyword search, faster, cost efficient. |  |  |
| 51 | Q10.51 | C+G |  | By result quality: whether results are relevant to the context. |  |  |
| 52 | Q10.52 | C+G |  | Versioning runbooks. |  |  |
| 53 | Q10.53 | C+G |  | Version revision file. Snapshot. |  |  |
| 54 | Q10.54 | C+G |  | Versioning, status / label. |  |  |
| 55 | Q10.55 | C+G |  | Deleted, reference and cached data. |  |  |
| 56 | Q10.56 | C+G |  | Check for auth before accessing, auth id. |  |  |
| 57 | Q10.57 | C+G |  | Context contract with ground truth, specific parameters, requirement list and expectations stated. |  |  |
| 58 | Q10.58 | C+G |  | Based on their source of origin. |  |  |
| 59 | Q10.59 | C+G |  | Scoring / ranking them by how much they agree or disagree with the hypothesis. |  |  |
| 60 | Q10.60 | C+G |  | Compressing it. |  |  |
| 61 | Q10.61 | C+G |  |  |  |  |
| 62 | Q10.62 | C+G |  | Record the sources; provenance should not be removed during compression. |  |  |
| 63 | Q10.63 | C+G |  | A summary only has a limited view of the scope. For additional info we need the source. |  |  |
| 64 | Q10.64 | C+G |  | Used during the time of the diagnosis. |  |  |

## Where Claude and ChatGPT disagreed

Only disagreements that changed a team decision.

| Question(s) | Claude's position | ChatGPT's position | Team resolution & why |
|---|---|---|---|
|  |  |  |  |

## Raw thoughts / drift notes

Paste Whisper Flow transcripts here, and note where the team drifted from what the question asked.
