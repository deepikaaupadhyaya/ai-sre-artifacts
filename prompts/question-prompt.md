# Per-question prompt (send to Claude and ChatGPT separately)

```
We are designing an AI SRE agent (AISRE). Below is question [Qn.x] from Layer [n] — [layer name] — of our engineering worksheet.

FOCUS FOR THIS LAYER:
[paste the layer focus line from questions.md]

QUESTION (verbatim):
[paste question exactly]

CONTEXT FROM EARLIER ARTIFACTS:
[2–5 lines from the artifacts this layer is built from]

OUR FRAME / KNOWNS / UNKNOWNS / ASSUMPTIONS (raw, may be wrong):
[paste]

Do three things:
1. Identify unknowns we missed.
2. Challenge each of our assumptions.
3. Propose an answer in four parts: Knowns · Unknowns · Assumptions (provisional) · Answer (scoped to this question only).

Do not add components, tools or features the question does not ask about.
```

## After both replies
- Where do they agree? Which unknowns did each raise? Where do they disagree?
- Cut anything the question didn't ask for.
- Decide, record what's still unknown + owner, commit to the log and artifact section.
