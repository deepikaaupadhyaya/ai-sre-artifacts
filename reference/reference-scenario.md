# Reference Scenario

Used throughout the worksheet. Every artifact must remain consistent with it.

- An organization operates a **Python web application**.
- An engineer **deploys a new version**.
- The deployment **changes a configuration value**.
- The application starts returning **HTTP 500 errors**.
- The **monitoring system detects** the incident.

## Three incidents to model (Layer 3 onward)

| ID | Name | Description |
|---|---|---|
| A | Configuration regression | A deployment changes a configuration value and the application begins returning HTTP 500 errors. |
| B | Code regression | A deployment introduces a defect in application code that causes previously working functionality to fail. |
| C | Insufficient evidence | The application fails, but the available telemetry is incomplete and does not identify a cause. |

## High-level flow (from class)

```mermaid
flowchart LR
  I[Incident alert] --> S[Spawn investigation] --> E[Collect evidence via tools] --> H[Hypotheses] --> D[Diagnosis + critic]
  D --> P[Patch] --> SB[Sandbox test] --> AP{Human approval} --> X[Trusted dispatch] --> V[Independent verification]
  D -. insufficient evidence .-> ESC[Escalate to human]
```
