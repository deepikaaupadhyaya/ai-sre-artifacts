# AI SRE — Engineering Worksheet Project

From an incident alert to a verified recovery: **13 layers → 13 artifacts → 645 questions.**
Source of truth: [`reference/AI_SRE_Engineering_Worksheet_1.pdf`](reference/AI_SRE_Engineering_Worksheet_1.pdf). Layer names and numbering follow the PDF (the class runbook's names differ slightly — the PDF wins).

## Rules
- Work layers **strictly in order**. A layer can't close until every artifact it's built from exists.
- No implementation until Layer 13. Layer 1 names **no technology**.
- Every assumption is **provisional**, with an owner and a validation condition → `registers/assumptions.md`.
- Every question goes to **Claude and ChatGPT separately**; disagreements that changed a decision get logged.
- Reference scenario (Python web app → deploy changes config → HTTP 500 → monitoring alert) must stay consistent across all artifacts.

## Layer map

| # | Layer | Central question | Artifact | Built from | Qs | Done |
|---|---|---|---|---|---|---|
| 1 | [Problem Discovery](layers/L01-problem-discovery/questions.md) | What problem are we actually solving? | [A1 Product Requirements Document](layers/L01-problem-discovery/artifact-01-prd.md) |  | 22 | ◐ draft |
| 2 | [Scope and Constraints](layers/L02-scope-constraints/questions.md) | What are we allowed to build? | [A2 Scope and Constraints Document](layers/L02-scope-constraints/artifact-02-scope.md) | A1 | 23 | ◐ draft |
| 3 | [SRE Fundamentals](layers/L03-sre-fundamentals/questions.md) | How does an incident actually happen? | [A3 Incident and Evidence Catalog](layers/L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md) | A1, A2 | 37 | ◐ draft |
| 4 | [Functional and Non-Functional Requirements](layers/L04-requirements/questions.md) | What must the system do, and how well must it do it? | [A4 Requirements Specification](layers/L04-requirements/artifact-04-requirements.md) | A1, A2, A3 | 34 | ◐ draft |
| 5 | [Threat Modeling](layers/L05-threat-modeling/questions.md) | What can go wrong? | [A5 Threat Model](layers/L05-threat-modeling/artifact-05-threat-model.md) | A3, A4 | 28 | ◐ draft |
| 6 | [System Architecture](layers/L06-system-architecture/questions.md) | What components do we need? | [A6 System Architecture Document](layers/L06-system-architecture/artifact-06-architecture.md) | A4, A5 | 39 | ◐ draft |
| 7 | [Data Architecture, APIs and Event Design](layers/L07-data-apis-events/questions.md) | How is the incident lifecycle represented as data? | [A7 Data and Interface Specification](layers/L07-data-apis-events/artifact-07-data-interface-spec.md) | A4, A6 | 64 | ◐ draft |
| 8 | [Distributed Workflows and State Machines](layers/L08-workflows-state-machines/questions.md) | How does long-running work survive failure? | [A8 Workflow Specification](layers/L08-workflows-state-machines/artifact-08-workflow-spec.md) | A6, A7 | 48 | ◐ draft |
| 9 | [Agent Architecture and Engineering Reasoning](layers/L09-agent-architecture/questions.md) | How does the system investigate like an engineer? | [A9 Agent Design Specification](layers/L09-agent-architecture/artifact-09-agent-design.md) | A3, A7, A8 | 53 | ◐ draft |
| 10 | [Inference Engineering and Knowledge Retrieval](layers/L10-inference-retrieval/questions.md) | How do we run models reliably and give them the right information? | [A10 Inference and Retrieval Specification](layers/L10-inference-retrieval/artifact-10-inference-retrieval-spec.md) | A2, A9 | 64 | ◐ draft |
| 11 | [Patch Generation, Sandboxing, Approval and Execution](layers/L11-safe-remediation/questions.md) | How does a recommendation become a controlled, verified change? | [A11 Safe Remediation Specification](layers/L11-safe-remediation/artifact-11-safe-remediation-spec.md) | A5, A8, A9 | 92 | ◐ draft |
| 12 | [Reliability, Observability and Evaluation](layers/L12-reliability-evaluation/questions.md) | How do we establish that it works under realistic failure? | [A12 Reliability and Evaluation Specification](layers/L12-reliability-evaluation/artifact-12-reliability-eval-spec.md) | A3, A4, A10, A11 | 83 | ☐ |
| 13 | [Implementation Planning and Delivery](layers/L13-implementation-plan/questions.md) | How do we build it? | [A13 Complete Implementation Plan](layers/L13-implementation-plan/artifact-13-implementation-plan.md) | A1–A12 | 58 | ☐ |

```mermaid
flowchart TD
  A1 --> A2
  A1 --> A3
  A2 --> A3
  A1 --> A4
  A2 --> A4
  A3 --> A4
  A3 --> A5
  A4 --> A5
  A4 --> A6
  A5 --> A6
  A4 --> A7
  A6 --> A7
  A6 --> A8
  A7 --> A8
  A3 --> A9
  A7 --> A9
  A8 --> A9
  A2 --> A10
  A9 --> A10
  A5 --> A11
  A8 --> A11
  A9 --> A11
  A3 --> A12
  A4 --> A12
  A10 --> A12
  A11 --> A12
  A12 --> A13
```

## Folder layout

```
ai-sre/
├── README.md                 ← this file: map, rules, status
├── reference/                ← worksheet PDF, planning runbook, reference scenario
├── prompts/                  ← per-question prompt template
├── registers/                ← cross-layer: assumptions, decisions (ADRs), open unknowns, conflicts
├── layers/LNN-<name>/
│   ├── inputs/               ← the layer doc you share + notes/transcripts
│   ├── questions.md          ← every question with the 7-step method slots
│   ├── conversation-log.md   ← one row per agent conversation + disagreements
│   └── artifact-NN-<name>.md ← the deliverable: required sections + acceptance checks
├── review/                   ← defence sheet + phase-1 MVP for the review session
└── scripts/status.py         ← progress report
```

## Per-layer loop
1. Drop the layer doc into `inputs/`.
2. Work `questions.md` top to bottom with `prompts/question-prompt.md`; tick the progress table.
3. Log every conversation in `conversation-log.md`.
4. Write the artifact in your own words + mermaid diagram; run the acceptance checks.
5. Update the registers; run `python3 scripts/status.py`.
