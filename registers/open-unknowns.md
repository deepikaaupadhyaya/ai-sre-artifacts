# Open Unknowns

Collected from the Unknowns section of each layer's artifact; the artifact stays the source. Layers L1, L3 and L7 have no unknowns of their own.

| ID | Layer / Q | Unknown | Owner | Blocks | Resolved in |
|---|---|---|---|---|---|
| U2-1 | L2 | The single monthly model-budget figure ($150 vs $300) | Deepika | Per-incident caps |  |
| U2-2 | L2 | Real incident volume and spike profile | Deepika | Concurrency, storage, cost |  |
| U2-3 | L2 | Which environment(s) the pilot org runs on | Deepika | 2.1, connector priorities |  |
| U2-4 | L2 | Source document for "production data stays in approved infrastructure" | Deepika | Fixed-requirement status |  |
| U4-1 | L4 | Which spend limits apply: Q4.21 or A2 §2.4 (links to U2-1) | Deepika | NFR-006 |  |
| U4-2 | L4 | Reserved concurrency split under the 30 ceiling | Deepika | NFR-017 |  |
| U4-3 | L4 | Milestone for every requirement | Deepika | Layer 13 |  |
| U4-4 | L4 | Post-fix watch and stabilization window by priority. Team's current view: 15 min minimum for every incident; 15–30 min typical; a few hours for blocker / high-priority incidents (P0/P1). A3 says ≥ 15 min (A3-3), FR-017 says 30 min to several hours. To revisit once later layers give concrete data | Deepika | FR-017, A3-3 || A11 D-11: 15-min floor + Q11.86 failure-type windows after a stabilization period (Deepika, 2026-12-18) |
| U4-5 | L4 | Whether NFR-009 (independent, immutable backups in a separate account/region) and NFR-010 (minimum viable service on independent infrastructure, warm standby in a second region, Q4.25) are in v1, given A2's single environment (D-7) and ~$500/month budget (§2.4) | Deepika | NFR-009, NFR-010, A2 §2.1/§2.4 || A12 D-11: NFR-009 in v1, NFR-010 later phase (Deepika, 2026-12-18) |
| U5-1 | L5 | Which [phase: L6/L11/L13] controls are in v1. **Sandbox part decided in A6 D-3:** microVM per job, gVisor for tier-1 low-risk jobs, gated managed sandbox as fallback, no plain containers (SC-25a in v1). Other controls still open | Deepika | L6 architecture, L11 safe remediation, L13 milestones |  |
| U6-1 | L6 | v1 packing of DU-01–DU-08: which roles share a process. The answers differ: Q6.3/Q6.5 keep the collector and analysis apart; Q6.38 puts both in DU-03 | Deepika | L13 milestones, L11 |  |
| U6-2 | L6 | Repository layout: Q6.6 vs Q6.23 | Deepika | L13 M0 |  |
| U6-3 | L6 | Temporal self-hosted vs Temporal Cloud (data-handling terms, cost) | Deepika | U2-1 budget |  |
| U6-4 | L6 | Managed PostgreSQL HA settings (synchronous multi-zone replication, point-in-time recovery) | Deepika | U2-1 budget, L12 |  |
| U6-5 | L6 | Observability backend: self-hosted vs managed service; must be in an independent failure domain | Deepika | U2-1 budget |  |
| U6-6 | L6 | Which of Claude and ChatGPT is primary and which is secondary | Deepika | Provider evaluation on Incidents A, B, C |  |
| U8-1 | L8 | Length of the second (escalation) approval timer; Q8.21 says only "shorter" | Deepika | §8.6 implementation |  |
| U8-2 | L8 | Per-severity thresholds for DIAGNOSED: minimum evidence references, confidence threshold, and the severity at which human review becomes mandatory (Q8.27 names them, no values) | Deepika | §8.4 guard, L12 evaluation |  |
| U9-1 | L9 | Evidence-coverage weights and critical requirements per investigation class (Q9.49 values are illustrative) | Deepika | §9.11 coverage metric, L12 evaluation |  |
| U9-2 | L9 | Dependency-neighbourhood depth for automatic scope (Q9.42 says "bounded by depth", no value) | Deepika | §9.4 scope computation |  |
| U10-1 | L10 | Whether an OpenAI (ChatGPT) adapter is in v1 (A6 lists ChatGPT for main tasks) | Deepika | §10.1 matrix, U6-6, fallback options | A10 D-4: OpenAI adapter in v1 (Deepika, 2026-12-18) |
| U10-2 | L10 | Per-incident ceiling on concurrent model requests by priority (Q10.31 example not adopted) | Deepika | §10.6, with A4 U4-2 |  |
| U10-3 | L10 | Chunk size target, maximum, minimum and overlap (Q10.43's two sets) | Deepika | §10.10, §10.13 tuning |  |
| U10-4 | L10 | Physical storage of immutable index revisions with SQLite FTS5 | Deepika | §10.9 implementation |  |
| U10-5 | L10 | Permission rule when several engineers share an investigation (intersection vs per-viewer filter) | Deepika | §10.9 permissions, UI | A10 D-13: filter per viewer (Deepika, 2026-12-18) |
| U10-6 | L10 | Staleness signal weights for staleness_score (Q10.54 says provisional, no values) | Deepika | §10.9 stale detection |  |
| U11-1 | L11 | Recovery-contract threshold values per service (availability, error rate, latency, saturation, business function); Q11.81 examples not adopted | Deepika | §11.12 verifier, L12 |  |
| U11-2 | L11 | Sandbox resource-profile values (CPU, memory, processes, workspace, tmpfs) per profile; Q11.16 / Q11.33 values illustrative | Deepika | §11.3–§11.4 launcher |  |
| U12-1 | L12 | Minimum sample sizes and the statistical definition of "material regression" for evaluation claims and each canary stage (Q12.63, Q12.81 give no values) | Deepika | A12 §12.9, §12.11 |  |
| U12-2 | L12 | Size and category mix of the golden dataset and its splits (Q12.52, Q12.54, Q12.62 give no numbers) | Deepika | A12 §12.8 |  |
