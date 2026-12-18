# Artifact 11 — Safe Remediation Specification

**Layer:** L11 · Patch Generation, Sandboxing, Approval and Execution
**Central question:** How does a recommendation become a controlled, verified change?
**Built from:** [A5](../L05-threat-modeling/artifact-05-threat-model.md), [A8](../L08-workflows-state-machines/artifact-08-workflow-spec.md), [A9](../L09-agent-architecture/artifact-09-agent-design.md) (worksheet), plus [A1](../L01-problem-discovery/artifact-01-prd.md), [A2](../L02-scope-constraints/artifact-02-scope.md), [A3](../L03-sre-fundamentals/artifact-03-incident-evidence-catalog.md), [A4](../L04-requirements/artifact-04-requirements.md), [A6](../L06-system-architecture/artifact-06-architecture.md), [A7](../L07-data-apis-events/artifact-07-data-interface-spec.md), [A10](../L10-inference-retrieval/artifact-10-inference-retrieval-spec.md) and their decisions
**Sources:** `inputs/conversation_log.docx` (Q11.1–Q11.92). The group discussion is used only for the conversation log.
**Status:** Draft v1 · **Reviewed by:** — · **Date:** 2026-12-18

> **Layer focus (worksheet):** the critical safety layer. Patch generation, sandboxing, testing, approval, dispatch and verification are separate engineering problems with separate owners. **No component may both propose and authorize a change.**

> **Scope change made in this layer (D-1, D-2).**
> - **v1 executes:** the Trusted Dispatcher **executes approved changes in production in v1**, after human approval and never on its own authority. The only v1 operation is **`deploy_artifact`**.
> - **Earlier decisions amended:** this reverses the "later phase / human applies" decisions in A1 D-4 and D-6, A2 §2.6, A4 D-1, A5 D-1, A6 D-2, A7 D-10 and A8 D-3. Each of those artifacts carries a dated amendment.
> - **Human release path removed (D-16):** the earlier v1 path where a human applies the change through the release process is gone. Every v1 production change goes through the dispatcher.
> - **Still not done:** automatic rollback on the platform's own authority is still not allowed (D-3).

**Carried forward:**
- **Patch:** proposal-only Patch Generator; read-only repo, isolated workspace, no merge or deploy credentials (A9 §9.2).
- **Sandbox:** single-use microVM per job, gVisor only for tier-1 low-risk jobs, gated managed sandbox as fallback, no plain containers (A6 D-3, kept by D-5).
- **Patch gates:** VERIFYING → AWAITING_APPROVAL (A8 §8.4, Q8.28), action states and execution guards (A8 D-2, Q8.29), Execution Reconciler (A8 §8.9).
- **Approval:** `POST /api/v1/approval-requests/{id}/decisions` (A7 §7.4); approval wait and expiry per A4 NFR-015 and A8 D-4 (kept by D-8).
- **Records:** ActionRevision with `action_digest`, approvals bound to revision and digest, append-only revocations, invalidations and consumptions (A7 Q7.7–Q7.10).
- **Tools and credentials:** classes T0–T6 and credential tiers C0–C5 (A9 D-6). Execution is T5 / C4, now v1 for `deploy_artifact` only.
- **Human closure:** a human confirms every closure (A1 D-3).

## Section tracker

| Required section | Questions this section answers | Done |
|---|---|---|
| 11.1 Patch schema | Q11.1, Q11.2, Q11.4, Q11.5, Q11.7, Q11.10–Q11.12 | ☑ |
| 11.2 Diff and hashing strategy | Q11.3, Q11.5, Q11.8, Q11.9 | ☑ |
| 11.3 Sandbox threat model | Q11.13, Q11.14, Q11.22, Q11.23, Q11.31–Q11.34 | ☑ |
| 11.4 Resource isolation | Q11.15–Q11.21, Q11.24–Q11.30 | ☑ |
| 11.5 Trusted test harness | Q11.6, Q11.35–Q11.48 | ☑ |
| 11.6 Approval API | Q11.50, Q11.53, Q11.57, Q11.58, Q11.60–Q11.64 | ☑ |
| 11.7 Authorization matrix | Q11.49, Q11.51, Q11.52, Q11.59, Q11.66 | ☑ |
| 11.8 Immutable action schema | Q11.54–Q11.56, Q11.68, Q11.70 | ☑ |
| 11.9 Dispatcher contract | Q11.65, Q11.67–Q11.69, Q11.73 | ☑ |
| 11.10 Idempotency ledger | Q11.70–Q11.72, Q11.77 | ☑ |
| 11.11 Reconciliation strategy | Q11.74–Q11.78 | ☑ |
| 11.12 Verification predicates | Q11.79–Q11.88, Q11.92 | ☑ |
| 11.13 Rollback strategy | Q11.89–Q11.91 | ☑ |

All 92 questions are covered.

### Diagram A — Remediation pipeline and separation of authority

```mermaid
flowchart LR
    subgraph PROP["Proposes (no authority)"]
        PG["Patch Generator<br/>unified diff vs pinned base_commit_sha"]
    end
    subgraph VAL["Validates (trusted, deterministic)"]
        PV["Patch Validator<br/>zones · paths · size caps · digests"]
        SB["Trusted Sandbox Launcher<br/>microVM per job (A6 D-3)"]
        TH["Trusted Test Harness<br/>baseline vs candidate"]
    end
    subgraph AUTH["Authorizes (humans + policy)"]
        PE["Policy Engine"]
        AP["Approval Service<br/>quorum + veto, bound to action_digest"]
    end
    subgraph EXE["Executes (v1: deploy_artifact only)"]
        DP["Trusted Dispatcher<br/>reload · revalidate · claim · conditional deploy"]
        TGT["Deployment target<br/>idempotency-key ledger"]
    end
    subgraph CHK["Checks independently"]
        RC["Execution Reconciler"]
        RV["Recovery Verifier<br/>VERIFIED / FAILED / INCONCLUSIVE"]
        RG{"Resolution gate"}
    end
    PG -->|patch revision| PV --> SB --> TH -->|attestation| PE --> AP -->|approved action_revision_id| DP --> TGT
    DP -.->|UNKNOWN| RC --> TGT
    TGT --> RV --> RG
    RG -->|all predicates + human closure| RES["RESOLVED → CLOSED"]
```

---

## 11.1 Patch schema

**Answers:** Q11.1, Q11.2, Q11.4, Q11.5, Q11.7, Q11.10–Q11.12

**Representation (Q11.1).** A change is an **immutable, hash-pinned patch revision**: a standard unified diff against an exact base commit, with a per-file manifest and structured metadata.
- **Never** prose, a rewritten file, or a pull-request pointer alone.
- **No direct changes:** the AI never edits the production repository, runs arbitrary edit commands or replaces deployed files.
- **Storage:** the diff is an immutable artifact; PostgreSQL holds metadata and links to incident, diagnosis, verification and approval (A7 `patches`, `patch_revisions`).

```yaml
patch_revision:
  revision_id, patch_id, revision_no
  incident_id, diagnosis_id
  repository_id, target_branch
  base_commit_sha            # full SHA, resolved once from branch head (Q11.5)
  base_tree_hash
  resolved_at, branch_head_at_resolve
  deployed_version_at_resolve   # commit or image digest running when the patch was started
  diff_ref, diff_format: unified
  diff_hash                  # §11.2
  revision_digest            # §11.2
  files_changed, lines_added, lines_removed
  produced_by: { agent role, run_id, model served version, skill and prompt versions }
  supersedes_revision_id
  status                     # derived from validation and reviews (A8 repair states)

patch_file:
  path                       # repo-relative; no absolute paths, no ".."
  change_type: modify | add | delete | rename | mode_change
  pre_image_hash, post_image_hash
  hunks: [ { old_start, old_len, new_start, new_len } ]
  language, is_binary
  flags: sensitive_path | ci_or_build_file | dependency_manifest | hidden_unicode | symlink
```

**Pre- and post-image hashes:** pre-image hashes prove the patch applies to the file state it was written for. Post-image hashes prove that what is later deployed equals what was approved.

**Display (Q11.2):**
- **What the viewer shows:** a line-level diff with file path, line numbers, context, the change rationale, linked evidence and verification results.
- **v1 delivery:** API / CLI-first, raw unified diff through the API, rendered in the CLI. A graphical reviewer comes later.

**Editable boundaries (Q11.4).** A deny-by-default, platform-owned **patch policy** classifies every path into a zone. Each patch gets a platform-declared scope (zones, files, change amount), never a model-declared one. A patch that spans zones is **split**, each part with its own review and approval.

| Enforcement point | Purpose |
|---|---|
| Source retrieval | Limit what repository data the agent can read |
| Model instructions | State permitted modifications |
| **Patch Validator** (authoritative) | Reject unauthorized paths and operations from the *computed* diff, incl. path traversal, symlinks, renames (source and destination), mode changes, binary edits, writes outside the workspace |
| Sandbox | Filesystem and execution boundaries |
| Trusted Dispatcher | Re-validates permissions before execution |

A path policy alone is not enough: permitted code can still be malicious, so isolation, verification and review stay mandatory.

**Pinned source revision (Q11.5):**
- **Resolved once:** "latest" is resolved to an immutable commit **once, in platform code, before the agent reads anything**. The sandbox checks out that SHA, never a branch name.
- **Kept reachable:** the base commit is pinned with a ref (e.g. `refs/agent/base/<revision_id>`) and mirrored if the repository could lose history.
- **Branch movement** is a drift event that produces a **new revision**, never a silent re-target.

**Rationale (Q11.7)** is stored as structured, hunk-anchored claims, separate from the diff and validated in code (same claim model as A9 §9.7):

```yaml
patch_rationale_claim:
  claim_id, revision_id, diff_hash
  anchor: { path, hunk_no, new_line_start, new_line_end }
  change_kind: constant_changed | condition_altered | call_added | null_check_added | error_handling_changed | retry_added | config_value_changed | ...
  statement
  type: observed_fact | inference | assumption
  role: load_bearing | supporting | contextual
  evidence: [ { evidence_id, content_hash, span } ]
  code_refs: [ { path, blob_hash, line_range, base_commit_sha } ]
  diagnosis_ref: { diagnosis_id, version, hypothesis_id, claim_id? }
  expected_effect
  would_be_wrong_if
  alternatives_considered: [ { description, reason_rejected } ]
  authored_by: { role, run_id, model_served_version, skill_version }
```

**Rationale rules:**
- **Every hunk is explained:** every hunk needs at least one claim. An unexplained hunk is flagged `unexplained_change` and blocks review.
- **Every claim anchors:** a claim with no hunk is rejected.
- **Three levels of "why":** why the change exists (diagnosis), why this line (hunk claim), why not something else (alternatives).
- **Assumptions:** an assumption alone cannot support a load-bearing claim.
- **Causal claims:** need a mechanism, not timing (A9 §9.6).

**Several candidates (Q11.10):**
- **Separate patches:** each candidate is its own patch, with its own revisions, validation, risk and approval.
- **Links:** candidates link to the diagnosis through a many-to-many justification record, and to each other through an **alternative group**.
- **Never** stored as a list inside the diagnosis or as variants inside one patch.

**Bounding candidates (Q11.11, D-12).** Deterministic limits are enforced by the coordinator and budget gateway, and validation is spent in stages from cheap to expensive. Values are provisional (A11-1):

| Repair budget | Limit |
|---|---|
| Distinct candidates per incident | 3 |
| Revisions per candidate (incl. initial) | 2 |
| Total candidate revisions | 6 |
| Concurrent sandboxes per incident | 2 |
| Files modified per revision | 5 |
| Added + deleted lines per revision | 200 |
| Verification timeout per revision | **120 s** (A8 §8.5 sandbox row amended) |
| Total repair-stage deadline | **10 min** (A4 T-1 patch row amended) |
| Combined inference + sandbox budget | **$2** per incident repair stage |

- **Cost model:** `C_repair = C_generation + C_review + C_verification` and `C_revision = C_model + C_sandbox + C_tools`.
- **Before each candidate:** check `C_spent + C_reserved + C_next ≤ C_limit`, with the reservation made transactionally (A10 §10.5).
- **What drives the limits:** severity, service criticality, diagnosis confidence, repair complexity, history and blast radius. A critical incident may get more resources, **never weaker controls**.

**All candidates fail (Q11.12):**
- **Fail closed:** no failing patch goes near production.
- **Then:** keep the evidence, classify why each failed, pivot to a safer path (reversible mitigation through normal approval, or more investigation), and escalate with a clear package. A8: rework exhausted → ESCALATED.

| Failure | Response |
|---|---|
| Diff does not apply to base | Reject or regenerate |
| Compilation | Refine candidate |
| Regression test | Reject candidate |
| Repair (reproduction) test | Refine strategy or revisit diagnosis |
| Security test | Reject and assess security implications |
| Infrastructure (sandbox crash) | Bounded infrastructure retry; **not** evidence the patch is bad |
| Inconclusive verification | More evidence or escalate |
| Budget exhausted | Stop generation, escalate |

## 11.2 Diff and hashing strategy

**Answers:** Q11.3, Q11.5, Q11.8, Q11.9

**Full replacement file → deterministic diff (Q11.3):**
1. **Pin the pre-image:** read the file at `base_commit_sha` from the repository, never from the model's memory or context. Record `pre_image_hash`.
2. **Take the model's file as the post-image candidate.** Normalize only mechanically and recorded (line endings, trailing newline, encoding; reject non-UTF-8). Content is never "fixed".
3. **Compute the diff** with a standard algorithm (Myers or patience / histogram via git or a vetted library) with fixed settings, and record the algorithm and parameters.
4. **Round-trip check:** apply the diff to the pre-image; the result must hash to `post_image_hash`. A mismatch is a tooling defect.
5. **Canonicalize and hash;** store the diff by `diff_hash` with the per-file manifest.

**Two digests (Q11.8):**

| Digest | Over | Answers |
|---|---|---|
| `diff_hash` (artifact digest) | SHA-256 of the canonical unified-diff bytes | "Is this the same textual change?"; dedup, carrying review forward when only the base moved |
| `revision_digest` (identity) | SHA-256 of a canonical envelope (below) | "Is this the same change **in the same source context**?" |

```text
revision_digest = SHA-256( canonical_encoding({
  "schema": "patch-identity/1",
  "repository_id": ...,
  "base_commit_sha": ...,
  "base_tree_hash": ...,
  "files": [ {"path","change_type","pre_image_hash","post_image_hash","mode"} ... sorted by path ],
  "diff_hash": ...
}) )
```

- **Same text, different base:** equal `diff_hash` with a different `revision_digest` means the same edit text against a different source revision.
- **What binds to it:** validation, approval and execution bind to `revision_digest` (and, through the action, to `action_digest`, §11.8).

**Detecting change after testing (Q11.9):**
- **Sealed revisions:** each revision is sealed with both digests. Validation, rationale, reviews, approval requests and approvals store the digest they refer to.
- **Model's only write path:** "propose a new revision" (a new row with `supersedes_revision_id`). Database privileges and triggers make sealed revisions insert-only.
- **Recompute on use:** the digest is recomputed from the actual artifact **at each point of use**. A different digest is a different artifact, so earlier test results and approvals do not apply.

## 11.3 Sandbox threat model

**Answers:** Q11.13, Q11.14, Q11.22, Q11.23, Q11.31–Q11.34

**Why never run a patch on a production server (Q11.13):**

| Risk | Consequence |
|---|---|
| Unrestricted privileges | Reads or modifies customer data, secrets, tokens |
| Lateral movement | Scans and attacks internal services and databases |
| Persistence | Backdoors and scheduled tasks that survive rollback |
| Data exfiltration | Compliance breach |
| Denial of service | Resource exhaustion, crashes |
| Trust violation | Legal and reputational harm |
| Audit blind spot | No immutable record of what changed |
| No rollback safety | Live changes that are hard to undo |

**Isolation boundary (Q11.14, Q11.31, Q11.32, D-5).** Ordinary containers share the host kernel, so a kernel or runtime exploit, a bad volume, excess capabilities, an exposed runtime socket, shared hardware (side channels), weak resource enforcement or network misconfiguration can break isolation. **A6 D-3 applies:**

| Case | Runtime |
|---|---|
| Default for generated code | **Single-use microVM per job** (Firecracker / Kata) on a dedicated, credential-free host pool |
| Tier-1 low-risk jobs only | gVisor |
| MicroVMs unavailable | Gated managed sandbox service (A6-1) |
| Plain containers | **Not used** for generated code |

| Threat focus | Choice (Q11.32 guide) |
|---|---|
| Kernel escape, host FS mount, module load, kernel CVEs, compliance needs hardware isolation | microVM |
| Syscall misuse with minimal pipeline change | gVisor (tier-1 only) |

The container hardening in §11.4 (non-root, dropped capabilities, seccomp, read-only rootfs) still applies **inside** the chosen boundary as defence in depth.

**No production credentials (Q11.22):**
- **Why:** a compromised sandbox would carry them into production (lateral movement); they also leak through logs and artifacts, break rotation and violate compliance.

| Item | Sandbox policy |
|---|---|
| `APP_ENV=test`, test DB host, synthetic records, mock payment / email providers | Allowed |
| Short-lived sandbox-only credential | Only when necessary |
| Production DB password, cloud credentials, signing keys | Prohibited |
| Model-provider API key | Prohibited |
| Service-account tokens | Prohibited by default (`automountServiceAccountToken: false` where Kubernetes is used) |

- **Repository credentials:** the trusted **artifact retrieval service** holds repository credentials and stages authorized files **before** untrusted execution. Those credentials never enter the sandbox.

**Docker socket (Q11.23):**
- **What it exposes:** an exposed daemon socket gives **host-administrator-equivalent** control. The code can start privileged containers, mount the host root filesystem, persist, and tamper with images.
- **Rootless daemons:** they reduce this, but their socket must still never be reachable.
- **Rule:** **never mount any runtime socket.** Monitor runtime API use; if tooling truly needs the API, use a filtering proxy, never the raw socket.

**Prohibited configurations:**
- `--privileged`;
- `--pid=host` / host network;
- host `/proc` or host path mounts;
- runtime sockets;
- unconfined seccomp / AppArmor / SELinux.

**Who configures the sandbox (Q11.33):**
- **Exclusive authority:** the **Trusted Sandbox Launcher**, governed by the **Policy Engine**.
- **Spec source:** the policy engine derives the spec from the service registry, verification policy and budget.
- **The model may say *what* to test,** never the boundary: not privilege, host mounts, network, resource overrides, security profiles, execution identity or credential injection.
- **Changing a baseline profile:** goes through propose → validate (policy as code) → security approval → apply → audit, owned by platform and security, never by a patch.

```json
{
  "sandbox_profile": "python-standard-v1",
  "runtime": "microvm",
  "cpu_limit": "<profile>",
  "memory_limit_mib": "<profile>",
  "pids_limit": "<profile>",
  "workspace_limit_mib": "<profile>",
  "network_policy": "deny_all",
  "run_as_non_root": true,
  "privileged": false,
  "timeout_seconds": 120,
  "production_credentials": false
}
```

**Profile values:** illustrative only (D-13, U11-2). Q11.33's example (2 CPU, 2048 MiB, 128 processes, 4096 MiB workspace, 600 s) is not adopted. The 120 s timeout is D-12.

**Launcher tamper-proofing (Q11.34):**
- **Separate planes:** a physically and logically separate **trusted control plane** and **untrusted execution plane**. The launcher is never in a source tree a patch can write.
- **Launcher image:** immutable, pulled by digest, read-only, with an immutable host path where used. The execution plane cannot signal or ptrace it.

### Diagram B — Control plane vs execution plane

```mermaid
flowchart TB
    subgraph CP["Trusted control plane (not writable by any patch)"]
        PE["Policy Engine → sandbox spec<br/>(profile, limits, deny-all network)"]
        LA["Trusted Sandbox Launcher<br/>image by digest, read-only"]
        RS["Artifact retrieval service<br/>holds repo credentials"]
        TS["Trusted test suite + harness<br/>pinned revision, read-only"]
        CO["Result collector<br/>sanitize · size-limit · attest"]
    end
    subgraph XP["Untrusted execution plane (one per verification attempt)"]
        MV["Single-use microVM (gVisor only tier-1)"]
        WS["Workspace: base commit + patch<br/>non-root · read-only rootfs · tmpfs"]
        RUN["Tests run against candidate"]
    end
    PE --> LA --> MV
    RS -->|stage files at base_commit_sha| WS
    TS -->|mounted read-only| RUN
    MV --> WS --> RUN --> CO
    CO --> DB[("PostgreSQL metadata +<br/>artifact storage")]
    X1["No production credentials · no Docker socket ·<br/>no host mounts · no metadata service · no internet"] -.- MV
    LA -->|"timeout → kill + confirm termination → destroy"| MV
```

## 11.4 Resource isolation

**Answers:** Q11.15–Q11.21, Q11.24–Q11.30

**Principle:** limits are enforced **by the kernel or virtualization runtime**, never by instructions to the AI (Q11.17).

**Own filesystem and processes (Q11.15, Q11.16, Q11.18):**

| Mechanism | Isolates / restricts |
|---|---|
| PID namespace | Visible process tree (cannot see or signal host processes) |
| Mount namespace + overlay | Private filesystem; read-only base + thin writable layer |
| NET namespace | Network stack; `none` by default |
| USER namespace | Maps container root to an unprivileged host identity |
| IPC, UTS, CGROUP, TIME namespaces | IPC objects, hostname, cgroup view, clock offsets |
| Linux capabilities | Drop **all** |
| seccomp | Restricted syscall set (runtime default or stricter) |
| AppArmor / SELinux | Mandatory access control |
| Unix permissions | Non-root UID / GID |

**Execution privileges (Q11.20):**
- **Identity:** non-root.
- **Privilege controls:** all capabilities dropped; `no-new-privileges`; privileged mode prohibited.
- **Filesystem:** read-only rootfs; writable only in an approved workspace and tmpfs.
- **System access:** seccomp; no devices; AppArmor or SELinux; user namespaces.
- **Who sets it:** the launcher sets this from the platform profile; the model cannot request root.

**Network (Q11.21):** deny by default.

| Destination | Policy |
|---|---|
| Public internet, production DB, internal production APIs, cloud metadata, other sandboxes, cluster control plane | Denied |
| Approved mock services | Conditionally allowed |
| Dependency repository | Only during trusted preparation (dependencies staged before untrusted execution) |

**Network mechanisms:**
- `--network none` (or a microVM with host-controlled virtual networking and firewall);
- an allow-list proxy / DNS only if needed;
- `NET_RAW` / `NET_ADMIN` dropped;
- attempted connections logged.

Access is granted explicitly, never inherited from the host.

**Resource limits (Q11.17, Q11.19, Q11.24–Q11.27)** use cgroup v2 per sandbox, independent of other workloads:

| Resource | Control | Behavior at limit |
|---|---|---|
| CPU | `cpu.max` (**hard** quota) | Throttled; soft shares are not used for untrusted code |
| Memory | `memory.max`, `memory.swap.max = 0`, `memory.oom.group = 1` | ENOMEM / group OOM kill |
| Processes | `pids.max` | `fork()` fails with EAGAIN (fork bombs contained) |
| Disk | Size-limited tmpfs + quota on any writable volume | ENOSPC |
| Block I/O | `io.max` | Throttled |

**Where outcomes come from:** the trusted runner records them from runtime data, not from the process's own output. Example: `{status: RESOURCE_LIMIT_EXCEEDED, reason: MEMORY_LIMIT, oom_killed: true}`. An OOM is not proof of malice, but the patch is **not promoted** if verification could not complete.

**Profile values** are illustrative (U11-2).

**Timeouts (Q11.28):**
- **Who enforces it:** an **external trusted supervisor** enforces a wall-clock deadline (120 s per revision, D-12). An in-app timeout is not enough.
- **Kill sequence:** the launcher kills the whole environment (`--init` reaps children) and **confirms termination**.
- **Temporal's role:** a Temporal activity timeout alone does not prove the sandbox stopped. If termination can't be confirmed, the attempt enters a `cleanup_pending` / uncertain state.

**Clean environments (Q11.29):** **one disposable sandbox per verification attempt**, never reused, because leftovers (config, binaries, temp files, altered fixtures) invalidate the next result.
1. Resolve the immutable base image digest.
2. Retrieve the exact source commit.
3. Validate the patch artifact and its hash.
4. Provision a fresh sandbox with a private workspace.
5. Add approved dependencies and sanitized fixtures.
6. Apply the patch and run the verification plan.
7. Export bounded artifacts via the trusted collector.
8. Destroy the sandbox and its temporary resources.

**Sharing rule:** base images may be shared; mutable environments never are.

**Cleanup (Q11.30):**
- auto-remove on exit;
- runtime deadline plus SIGKILL after a grace period;
- the launcher confirms the VM or container is gone;
- a **periodic sweeper** removes orphans older than their deadline and alerts;
- leaked resources are measured.

## 11.5 Trusted test harness

**Answers:** Q11.6, Q11.35–Q11.48

**Test types (Q11.35–Q11.37, Q11.40):**

| Test | Purpose |
|---|---|
| Incident reproduction | Original failure fails on the baseline and passes on the candidate |
| Unit (pytest; service frameworks via adapters) | Modified functions: normal, invalid, boundary, exceptions |
| Integration | Real dependencies in the sandbox (PostgreSQL, Redis, queues, mock external APIs), representative schemas, no production data |
| Regression | Existing unit / integration / e2e tests protecting prior behavior |
| Security | Static analysis, scanners |
| End-to-end | Critical flows |
| Performance | Latency or resource regressions when relevant |

**Which tests are mandatory:** decided by a **deterministic verification policy** per service, change scope and risk. Not every incident needs every test.

**Reproducing the failure (Q11.38):**
- **What is rebuilt:** the conditions, from investigation evidence: source revision and dependency versions, sanitized inputs and configuration, DB state, feature flags, concurrency / resource / network conditions, and expected behavior from contracts or runbooks.
- **Data:** sanitized and synthetic only; never production secrets (§11.3).
- **When it can't be reproduced:** the limitation is recorded explicitly, never claimed as verified.

**Before and after (Q11.39).** The same incident test runs in two equivalent environments; the patch is the only variable.

| Baseline | Candidate | Meaning |
|---|---|---|
| Expected failure | Pass | Supports the repair |
| Expected failure | Fail | Repair unsuccessful |
| Pass | Pass | Original failure not reproduced |
| Pass | Fail | Regression introduced |
| Execution error | Any | Inconclusive |
| Unrelated failure | Pass | Original failure not established |

**A pass is not evidence of a repair unless the original failure was established first.** Intermittent failures need repeated trials or statistical comparison.

**Regressions (Q11.41):**
- **Newly failing tests:** `R = P_baseline ∩ F_candidate`, compared by stable test IDs.
- **v1 policy:** **zero newly introduced failures in mandatory tests.**
- **Other checks:** baseline failures recorded separately; newly skipped or missing mandatory tests detected.
- **A pass percentage never decides acceptance** (A8 Q8.28).

**Trusted tests stay independent (Q11.6, Q11.42, Q11.43):**

| Zone | Contents | Agent access |
|---|---|---|
| Trusted test assets | Existing tests, fixtures, snapshots, golden files, helpers, runner / coverage config, CI pipelines, linters, scanner configs, hooks, CODEOWNERS | Read-only |
| Security policy and platform controls | Authorization rules, IAM / network policy, secret references, the editability policy, tool registry, prompts, budgets | Human-only, outside any repo the agent can modify |
| New-test lane | Designated path, **add-only** | Allowed, see below |

**How independence is enforced:**
- **Trusted copy:** the harness runs from the **trusted test suite at a pinned revision**, mounted read-only, not from the candidate's tree.
- **Validator:** the authoritative diff validator rejects any touch of a protected path (incl. renames, deletes, mode changes, symlinks).
- **Repository controls:** branch protection and CODEOWNERS.
- **Flagged event:** any test-weakening change is a security-relevant event.
- **New tests (add-only lane):**
  - each must fail on the base and pass with the fix (A8 Q8.28 reproduction gate);
  - they are additive evidence, untrusted until independently validated and frozen;
  - they never replace the trusted suite's verdict.
- **Changing an existing test:** a separate, human-reviewed change with the test owner's approval, never bundled with the fix it would validate.
- **The boundary (Q11.43):** the read-only, independently approved harness. The patch generator may propose, never authorize.

**Returned artifacts (Q11.44):**

| Artifact | Purpose |
|---|---|
| Test report, stdout / stderr, stack traces, exit status / signal, termination_reason | Outcomes and failures |
| Coverage report | Code exercised |
| Resource usage (CPU, peak memory, pids, I/O, duration) | Limits respected |
| Filesystem changes | What the run touched |
| Security scan report | Detected issues |
| Execution manifest | Source, patch, environment, test versions |
| Build artifact digest | Identity of the tested executable |
| **Verification attestation** | Authenticated record from the trusted runner |

**Output handling:** sanitized, size-limited and treated as untrusted. Never host data, secret-bearing environment variables or core dumps unless authorized. PostgreSQL holds metadata, and artifact storage holds bulk (A7).

```json
{
  "verification_id": "VER-001",
  "incident_id": "INC-001",
  "patch_revision_id": "PATCH-003-R2",
  "execution_attempt_id": "EXEC-001",
  "execution_status": "COMPLETED",
  "verification_outcome": "PASSED",
  "tests": { "total": 120, "passed": 120, "failed": 0, "skipped": 0 },
  "baseline_failure_reproduced": true,
  "original_failure_resolved": true,
  "new_regressions": 0,
  "duration_ms": 18400,
  "artifact_ids": ["ART-101", "ART-102"]
}
```

**Binding results (Q11.45).** Verification belongs to an immutable revision, not to a mutable patch ID. Each record carries:
- `verification_id`, `incident_id`;
- `patch_revision_id`, `patch_digest` (revision_digest);
- `base_commit_sha`, `resulting_tree_digest`;
- `test_suite_digest`, `sandbox_image_digest`;
- `execution_attempt_id`;
- `policy_version`, `outcome`.

**Crash, timeout, inconclusive (Q11.46–Q11.48).** **Execution status and verification outcome are separate.**

| Execution status | Verification outcome |
|---|---|
| COMPLETED | PASSED / FAILED / INCONCLUSIVE |
| INFRASTRUCTURE_ERROR | INCONCLUSIVE (`reason_code: SANDBOX_WORKER_CRASH`, retryable) |
| TIMED_OUT | INCONCLUSIVE |
| RESOURCE_LIMIT_EXCEEDED | FAILED or INCONCLUSIVE per the harness's evidence |
| CANCELLED | NOT_EVALUATED |

**Rules:**
- **App crash during a mandatory test,** established by the harness, can be FAILED. An **infrastructure crash** before trustworthy results is INCONCLUSIVE.
- **Retries:** another attempt runs within the retry and repair budgets (§11.1, A8 §8.5); the failed attempt is kept for audit.
- **Deadlocks:** handled by the external watchdog (§11.4).
- **Unavailable dependency:** an explicit **INCONCLUSIVE** with mandatory test-coverage information (which critical tests did not run and why). Never a forced pass or fail.
- **Mapping to A8 repair states:** PASSED → READY_FOR_REVIEW; FAILED → TEST_FAILED; INCONCLUSIVE → not promoted.

## 11.6 Approval API

**Answers:** Q11.50, Q11.53, Q11.57, Q11.58, Q11.60–Q11.64

**Endpoints (A7 §7.4, plus revocation):**

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/approval-requests/{id}` | Immutable approval package (below) |
| POST | `/api/v1/approval-requests/{id}/decisions` | `{decision: approve \| reject \| request_changes, reason}` — **no patch, action or target content accepted** |
| POST | `/api/v1/approvals/{approval_id}/revocations` | `{reason}` (Q11.63) |

**Identity (Q11.50):**
- **Authentication:** through the organization's IdP (OIDC / SSO, e.g. Keycloak, Entra ID, Okta) (A5-2).
- **Token validation:** subject, issuer, audience, expiry, auth time and auth context (MFA).
- **High-risk changes:** need **recent authentication or step-up MFA**.
- **Approver identity** comes from the session, **never** from an `approved_by` field.

**Approval package (Q11.53).** Immutable, platform-assembled, verified against digests:

| Item | Source |
|---|---|
| Action digest, patch revision ID and digest | Platform (§11.2, §11.8) |
| Incident summary, affected service, business impact | Incident record / diagnosis |
| Full unified diff (verified against `diff_hash`) | Patch artifact |
| Rationale claims and evidence links | §11.1 |
| Sandbox verification: before / after, regressions, coverage, resource use, termination reason, attestation | §11.5 |
| Provenance: image digest, security profile, runtime | Sandbox record |
| Risk / blast radius, affected services | Policy engine + patch analysis |
| **Target environment and expected current revision** | §11.8 |
| Rollback plan (previous verified artifact) | §11.13 |
| Required quorum and the approver's eligibility | Policy engine |
| Policy / compliance flags, prior similar incidents | Policy engine, knowledge base |

**Policy changes (Q11.57):**
- **On each approval:** store `policy_id`, `policy_version`, `policy_digest`, `policy_evaluation_id`.
- **Before execution:** the dispatcher evaluates the **current** policy:
  - prohibited → deny;
  - more approvers needed → obtain them;
  - policy cannot be retrieved → **fail closed**;
  - material conditions changed → fresh approval.
- **MVP:** any change to the applicable approval policy version marks affected approvals **stale**.

**Expiry (Q11.58, D-8).**
- **Values:** **A4 NFR-015.**
  - Request expiry: 30 min (P0), 2 h (P1), 24 h (P2–P3).
  - Approval validity: 4 h (P0/P1), 24 h (P2–P3).
  - Escalate at 50 % of the time, then expire (A8 D-4).
- **Fields:** `requested_at`, `request_expires_at`, `approved_at`, `authorization_expires_at`.
- **Who checks:** Temporal timers drive reminders. **The dispatcher also checks expiry against authoritative server time**, so a delayed timer cannot let an expired approval run.
- **After expiry:** a new request is needed. Expiry after execution has started does not by itself stop the operation.
- Q11.58's risk-based values are illustrative only.

**Conflicting decisions (Q11.60, D-9):**
- **Decisions are immutable events.** An approve / reject can't change, only be superseded by a revocation.
- **Atomic recompute:** each decision runs `SELECT … FOR UPDATE` on the approval request, validates the approver, inserts the decision, recomputes quorum and updates the state.

| Risk | Approval requirement | Rejection |
|---|---|---|
| Low | One designated approver | Any authorized rejection blocks |
| Medium | One service owner | Blocks |
| High | **Two distinct qualified approvers** (= A1 D-5 approver + second reviewer) | Blocks |
| Critical | Multiple designated roles | Blocks |

**After approval:** a later authorized rejection blocks an approved-but-unclaimed action (veto). Once execution is claimed, cancellation and recovery rules apply. This **replaces A8 §8.6 "first valid decision wins"** (A8 amended).

**Substitution attack (Q11.61):**
- **The attack:** if the decision endpoint accepted patch content, an attacker could swap in different code that the approver never saw.
- **Prevention:** decisions carry **no content**; they reference `approval_request_id`, which is bound to `action_revision_id` + `action_digest`; the dispatcher reloads from trusted storage (§11.9).

**Rejection (Q11.62)** is a durable, terminal authorization decision. In **one transaction**:
1. insert the immutable rejection;
2. update the aggregate approval state;
3. invalidate execution eligibility;
4. insert the outbox event `approval.rejected` (A7 D-4).

**Workflow notice:** the outbox delivers it to Temporal (A7 §7.7, A8 §8.6). **Even before Temporal sees it, the dispatcher consults the authoritative approval state** before any write.

**Revocation (Q11.63):**
- **Representation:** an explicit, auditable, atomic operation, recorded as a separate append-only revocation (A7 `approval_revocations`); the original approval is kept.
- **Race with dispatch:** the database decides **revocation vs execution claim**. The claim is the commitment point; the dispatcher keeps claim-to-submit short and re-checks cancellation where possible.

| Execution state | Revocation effect |
|---|---|
| Pending approval | Withdraw / cancel request |
| Approved, not claimed | Revoke, prevent dispatch |
| Claimed, not submitted | Attempt to stop submission |
| External execution started | Request safe cancellation (A8 Q8.37) |
| Completed | Consider an authorized rollback (§11.13) |
| Outcome unknown | Reconcile (§11.11) |

**Revocation withdraws permission; cancellation stops work; rollback reverses a change.** These are three different operations.

**Audit record (Q11.64).** Append-only and tamper-evident (A5 SC-31). No tokens, secrets or unnecessary production data.
- **Identity:** `audit_event_id`, `tenant_id`, `incident_id`.
- **Approval:** `approval_request_id`, `approval_decision_id`.
- **What was authorized:** `action_revision_id`, `action_digest`, `patch_revision_id`, `patch_digest`.
- **Who:** `approver_subject_id`, `approver_roles_snapshot`.
- **Decision:** `decision`, `decision_reason`, `decision_at` (UTC).
- **Policy:** `policy_version`, `policy_digest`.
- **Context:** `verification_id`, `service_target_id`, `authorization_expires_at`, `authentication_context`.
- **Links:** `correlation_id`, `execution_attempt_id`.

## 11.7 Authorization matrix

**Answers:** Q11.49, Q11.51, Q11.52, Q11.59, Q11.66

**Self-authorization (Q11.49).** It breaks **separation of duties**. The proposer would be its own decider, its confidence would become permission, one injected instruction could steer proposal and approval together, and nobody independent would be accountable (A9 §9.1).

**Authorization (Q11.51) = RBAC + resource scope:**
- **RBAC:** whether the user holds an approval permission.
- **Resource scope:** service ownership, environment and tenant decide where it applies.
- **Failed attempts:** recorded and notified.

**Roles (Q11.52, D-10):** the A5 roles (A5-1) plus a read-only **Auditor**.

| Permission | Viewer | Engineer | On-call SRE | Service owner | Production approver | Platform admin | Auditor |
|---|---|---|---|---|---|---|---|
| View incidents, review patches | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Start / cancel investigation | — | ✓ | ✓ | ✓ | — | — | — |
| Approve / reject action (own services, per quorum §11.6) | — | — | — | ✓ | ✓ | — | — |
| Revoke own approval | — | — | — | ✓ | ✓ | — | — |
| Manage service registry, security policy, users | — | — | — | — | — | ✓ | — |
| Read audit history | — | — | — | Scoped | Scoped | Scoped | ✓ |
| Execute production action directly | — | — | — | — | — | — | — |

**Role rules:**
- **Scoping:** all permissions are tenant- and resource-scoped.
- **No direct execution:** nobody executes production actions directly. Only the **Trusted Dispatcher's workload identity** does, per approved action.
- **Admins aren't approvers:** an administrator is **not** automatically an approver.
- **Critical changes:** may require different individuals to initiate and approve.

**Capabilities per component (Q11.66).** Separate workload identities, scoped short-lived credentials, server-side policy; every capability check is audited.

| Component | Capabilities | Never |
|---|---|---|
| Agent / Patch Generator | Propose (T3), read-only repo at pinned commit (C2) | Approve, execute, production credentials |
| Sandbox Launcher | Create / destroy sandboxes from platform profiles | Production access |
| Sandbox workload | Run the exact patch digest in its workspace | Network, credentials, host access |
| Approval Service | Record decisions | Execute |
| **Trusted Dispatcher** | `deploy_artifact` on one approved target, credential minted per action after re-verification (C4) | Other operations, other targets |
| Execution Reconciler | Read-only target inspection | Writes |
| Recovery Verifier | Read-only telemetry and probes | Writes |
| Platform admin | Configuration, users, policy | Approve-patch (unless time-boxed emergency grant, logged) |

**Revocation:** revoking a capability takes effect at the next privileged call.

**Approver lost permissions (Q11.59).**
- **Before execution:** the dispatcher re-validates that the approval quorum consists of **currently authorized** principals, using authoritative authorization state (not an old token).
- **Lost permission:** the historical approval is **retained**, execution eligibility is **denied**, and a fresh valid approval is needed.
- **Identity or authorization system unavailable:** **fail closed.**

## 11.8 Immutable action schema

**Answers:** Q11.54–Q11.56, Q11.68, Q11.70

**Binding (Q11.54).** Approval is bound to an **immutable action manifest**, not to `patch_id`. This prevents the TOCTOU case where revision 2 runs on revision 1's approval.

```json
{
  "action_id": "ACT-101",
  "action_revision_id": "ACT-101-R1",
  "incident_id": "INC-001",
  "tenant_id": "TENANT-001",
  "operation": "deploy_artifact",
  "patch_revision_id": "PATCH-003-R1",
  "patch_digest": "sha256:…",
  "base_commit_sha": "…",
  "resulting_tree_digest": "sha256:…",
  "build_artifact_digest": "sha256:…",
  "verification_id": "VER-002",
  "target": { "service_target_id": "TARGET-001", "environment": "production", "resource_ref": "…" },
  "expected_current_revision": "DEPLOY-041",
  "expected_configuration_version": "…",
  "execution_plan_digest": "sha256:…",
  "rollback_plan": { "previous_artifact_digest": "sha256:…" },
  "policy_version": "v3",
  "risk_class": "high"
}
```

**Digest and binding:**
- `action_digest = SHA-256(canonical serialization of the manifest)`. It is the A7 `action_digest` on ActionRevision.
- The approval references `action_digest`. The dispatcher **independently reloads** the manifest and requires `D_approved = D_requested`; a mismatch denies execution.
- **MVP:** immutable records, strict write permissions and digest checks (logical binding). Digitally signed authorization records (KMS / HSM) are among the A5 controls whose v1 status L13 decides (D-4, U5-1).
- **A hash does not prove who approved:** authentication, authorization and record integrity are also needed.

**Exact target (Q11.55):**
- **Platform-populated:** the target is a structured, **platform-populated, read-only** identity (stage, application / service ID, cluster or host, namespace where applicable, cloud account / tenant, infra type), resolved from the service registry. The engineer never edits it.
- **At execution:** the dispatcher resolves the live target from those components and requires a match.

**Source revision (Q11.56).** The approval binds:
- `base_commit_sha`;
- `resulting_tree_digest`;
- `build_artifact_digest` — **the exact verified build is deployed, never rebuilt from the patch**;
- `expected_deployment_revision`;
- `expected_configuration_version`.

**Identities (Q11.70):**

| Identifier | Identifies |
|---|---|
| `incident_id` | Investigation |
| `action_id` | Logical action (UUIDv7, A7 D-14) — never `hash(service + revision)`, since a restart and a deploy could collide |
| `action_revision_id` | Exact action content |
| `action_digest` | Content integrity |
| `idempotency_key` | The authorized external operation (bound to revision + target) |
| `execution_attempt_id` | One invocation attempt |

**Rule:** retrying keeps the identity; a genuinely new action gets a new one.

**Trusted storage only (Q11.68):**
- **Request shape:** an execution request carries **only** `action_revision_id`.
- **What the dispatcher loads:** the revision and its digest, target, artifact digest, expected revisions, approval bound to the digest, and the verification attestation, all from trusted storage.
- **Never trusts supplied arguments:** otherwise the approval is meaningless.
- **Any material change** = a new revision, with fresh verification and approval.

## 11.9 Dispatcher contract

**Answers:** Q11.65, Q11.67–Q11.69, Q11.73

**Model tool calls (Q11.65).** A model tool call that touches production is an **untrusted proposal**. It passes through:
1. schema validation;
2. scope;
3. action policy;
4. risk;
5. verification and human approval;
6. dispatcher authorization;
7. controlled execution.

**The model proposes; policy and approval authorize; the Trusted Dispatcher executes.** The agent never holds production write credentials, a shell, deploy credentials or write endpoints (A9 §9.1, T5 / C4).

**Action registry (Q11.67, D-2):**
- **Typed registry, no general command interface:** no `execute_shell`, `execute_python` or `execute_sql`.
- **Per handler:** each handler declares its parameter schema, permitted targets, risk class, authorization requirements, idempotency contract and reconciliation strategy.

| Operation | Parameters | v1 |
|---|---|---|
| **`deploy_artifact`** | artifact digest, target ID, expected current revision | **Yes**, the only v1 operation |
| `restart_deployment`, `scale_deployment`, `update_config`, `rollback_deployment`, `revert_commit` | per Q11.67 | No. Added only after each has its own safety contract (Q11.67). Rollback in v1 is a new `deploy_artifact` (D-3) |

**Execution-time checks (Q11.69, TOCTOU).** An approval proves the action was authorized under certain conditions, not that they still hold. Immediately before execution the dispatcher validates (with A8 Q8.29):

| Check | Required |
|---|---|
| Approval | Valid, unexpired (server time), not revoked; quorum of **currently** authorized approvers |
| Action integrity | `action_digest` matches |
| Artifact integrity | Matches the verified `build_artifact_digest` |
| Incident state | Still eligible for repair |
| Cancellation | None effective |
| Target identity | Tenant, service, environment, resource |
| Deployment revision | Equals `expected_current_revision` |
| Current policy | Still permits the operation |
| Concurrency | No conflicting operation owns the target |
| Previous execution | No unresolved execution of the same action |
| Verification evidence | Attestation still applicable |
| Operational restrictions | Change freeze / maintenance windows permit |

**Approval is necessary but not sufficient.** Example: patch on revision A, verified 12:03, approved 12:05, revision B deployed 12:07, dispatch at 12:08 → **rejected as stale**.

**Unexpected version (Q11.73).** The revision check is **not** check-then-write. The target enforces it **atomically** as part of the mutation (compare-and-set):

| Target | Mechanism |
|---|---|
| Deployment platform | Expected active deployment revision |
| Kubernetes (if used) | resourceVersion / conditional patch |
| REST API | ETag + `If-Match` |
| PostgreSQL-backed | Conditional update on version |
| Git | Expected HEAD / conditional ref update |

**If the precondition fails:** the dispatcher fetches the current state, the patch is reassessed, and a new revision goes through verification and approval. **The dispatcher never silently rebases or overwrites the expected revision.**

### Diagram C — Dispatcher contract

```mermaid
sequenceDiagram
    autonumber
    participant W as Workflow (remediation queue)
    participant D as Trusted Dispatcher
    participant S as Trusted storage (PostgreSQL)
    participant T as Deployment target
    participant R as Execution Reconciler
    W->>D: execute(action_revision_id)  ← reference only
    D->>S: reload immutable action revision + approval + attestation
    D->>D: recompute action_digest == approved digest
    D->>S: revalidate: approval valid/unexpired/unrevoked, quorum of CURRENTLY authorized approvers, current policy, incident eligible, no cancel, target identity, freeze, no conflicting or unresolved execution
    D->>S: atomic claim + write-ahead attempt (APPLYING, idempotency_key)
    D->>T: deploy_artifact(artifact_digest, expected_current_revision, Idempotency-Key)
    alt response received
        T-->>D: applied / rejected (no effect)
        D->>S: record APPLIED / FAILED
    else timeout or lost response
        D->>S: record OUTCOME_UNKNOWN (never FAILED)
        R->>T: key ledger · operation ID · deployed digest · audit events
        R->>S: verdict + attribution (A8 §8.9)
    end
    Note over D,T: expected-revision check is enforced atomically by the target (compare-and-set)
```

**Runtime:** the dispatcher is DU-07 (A6) on the `remediation` task queue (A8 §8.1), now **v1**. It has a single attempt for the non-idempotent write and reconciles on timeout (A8 §8.2).

## 11.10 Idempotency ledger

**Answers:** Q11.70–Q11.72, Q11.77

**Stable key on retry (Q11.71):**
- **Same key:** every attempt of an authorized operation sends the same `Idempotency-Key` (bound to `action_revision_id` + target).
- **What makes it work:** **the target must recognize and enforce the key.** Dispatcher-side deduplication alone cannot guarantee a single external effect.

**Platform-side ledger** (A7 execution tables, now v1):
- **Fields:** `execution_attempt_id`, `action_revision_id`, `idempotency_key`, `intent_written_at`, `submitted_at`, `external_operation_id`, `status` (A8 D-2 action states), `response_ref`, `reconciliation_id`.
- **Write-ahead:** the intent is written **before** contacting the target.

**Target-side key ledger (Q11.72).** The deployment target keeps an action-key ledger:
- **Storage:** a unique constraint on `action_key`, recording the first processing result.
- **On a repeat:** returns the **same result** without re-executing.

**Requirements on targets** (each `deploy_artifact` target adapter must document how it meets them):
- durable idempotency;
- atomic conditional mutation;
- a queryable operation record (for reconciliation).

**Exactly-once (Q11.77):**
- **Why it's impossible from one side:** the dispatcher and target are independent systems. After a crash, the dispatcher's database cannot know whether the remote write happened. Without target support it must choose between retrying (risking a duplicate) and not retrying (risking a lost action). A PostgreSQL transaction or Temporal workflow cannot atomically commit a remote deployment.

| Guarantee | Meaning | Limitation |
|---|---|---|
| At-most-once | Zero or one execution | May be lost |
| At-least-once | Keep trying | Duplicates possible |
| Exactly-once **effect** | One logical effect | Needs target cooperation |

**What the platform does:**
- durable orchestration;
- stable action identities;
- target-supported idempotency;
- conditional writes;
- reconciliation.

**The platform never advertises unconditional exactly-once** (A8 Q8.42).

## 11.11 Reconciliation strategy

**Answers:** Q11.74–Q11.78

**Lost response (Q11.74):**
1. persist the attempt;
2. send;
3. the target applies the change;
4. the response is lost;
5. the attempt becomes **OUTCOME_UNKNOWN**;
6. the **Execution Reconciler** checks the target;
7. the confirmed outcome is recorded.

**What the reconciler inspects (strongest first, A8 §8.9):**
- the target-side key ledger;
- the external operation ID;
- the production resource revision;
- the deployed artifact digest;
- external audit events;
- expected postconditions.

| Observation | Meaning |
|---|---|
| Target ledger confirms success | APPLIED |
| Deployment still running | In progress, wait |
| Target proves rejection without effect | FAILED (NOT_APPLIED) |
| Artifact deployed, attribution missing | Desired state observed, **attribution uncertain** (someone else may have deployed it) |
| Target unavailable | Still UNKNOWN |

**Timeout ≠ failure (Q11.75).** A timeout only means no response arrived in time: stragglers, network delay, async work, throttling or an aggressive timeout setting. Marking it failed triggers unsafe retries and duplicate effects.

```python
# wrong
except TimeoutError:
    action.status = "FAILED"; retry_action()
# right
except TimeoutError:
    action.status = "OUTCOME_UNKNOWN"; schedule_reconciliation(action.id)
```

**Uncertainty is an explicit state; it is never silently converted to failure.**

**Mechanism (Q11.76):** the **Execution Reconciler** (A8 D-3, now covering dispatcher writes in v1), a durable background process using read-only target inspection. There are three distinct reconcilers:

| Reconciler | Establishes |
|---|---|
| Workflow reconciler (A7 §7.7 sweeper) | Every persisted incident has its workflow |
| **Execution Reconciler** | Outcome of uncertain external writes |
| Recovery Verifier (§11.12) | Whether the service recovered |

**When automatic retry is prohibited (Q11.78):**

| Situation | Automatic retry |
|---|---|
| Read-only query timed out | Permitted within budget |
| Write with a target-supported idempotency key | Conditionally |
| Target confirms previous attempt had no effect | Conditionally (fresh authorization, A8 §8.9) |
| **Non-idempotent write with unknown outcome** | **Prohibited** |
| Idempotency ledger unavailable or key expired | Prohibited unless another guarantee exists |
| Approval expired or revoked | Prohibited |
| Target revision changed | Prohibited for a new mutation |
| Irreversible operation, uncertain outcome | Prohibited without a proven safe replay contract |
| Partial execution detected | Reconcile and assess |
| Cancellation effective (incl. by a human) | Prohibited for new mutations |
| Retry budget exhausted | Escalate |

## 11.12 Verification predicates

**Answers:** Q11.79–Q11.88, Q11.92

**Execution success ≠ recovery (Q11.79).** A dispatcher "success" only confirms the operation completed without reporting an error. Users may still see errors, so recovery is judged on **independent signals**.

**Independent verifier (Q11.80).** The **Recovery Verifier** (A9 §9.2) collects **its own** production evidence and evaluates predicates fixed before the change (covered by the approval, A6 Q6.20). It never takes the AI's claim. Evidence types:
- endpoint and readiness probes;
- custom business probes;
- behavioral metrics (error rate, latency p95 / p99, error logs, resources);
- synthetic transactions;
- baseline comparison with statistical confidence;
- canary signals where the deployment uses canaries.

**Recovery contract (Q11.81, D-14)** per registered service and incident type. Predicates follow the four golden signals (latency, traffic, errors, saturation) plus business function:

| Predicate | Example form |
|---|---|
| Availability | Successful probes ≥ target |
| Error rate | HTTP 5xx ≤ threshold (or baseline) |
| Latency | p95 / p99 ≤ threshold (or baseline + budget) |
| Saturation | CPU / memory / pool ≤ threshold |
| Traffic | Enough requests for a meaningful evaluation |
| Dependency health | Required dependencies healthy |
| Business function | E.g. checkout success ≥ target |
| Original failure | Original error signature below threshold |
| Regression safety | No new critical regression |
| Observation duration | Window satisfied (below) |

**Threshold values are per service and still open (U11-1).** Q11.81's example values are illustrative.

**Health checks (Q11.82).** Several levels, never one endpoint:
- liveness and readiness (`/health/live`, `/health/ready`, A7 D-6);
- critical API endpoints with payload schema;
- DB, cache and queue connectivity;
- authentication flow;
- TLS and DNS;
- feature flags;
- downstream dependencies.

"Accessible" only if **all critical** checks pass; otherwise degraded.

**Reproducing the original failure (Q11.83).** The failure signature is preserved from investigation, e.g. `{failure_signature: DB_CONNECTION_POOL_EXHAUSTED, endpoint: /api/checkout, method: POST, response_status: 500, trigger_condition: concurrent_checkout_requests, evidence_ids}`.

| Stage | Expected |
|---|---|
| Original version in sandbox | Reproduces the 500 |
| Patched version in sandbox | Reproduction test passes |
| Production after deployment | Safe synthetic probe succeeds |
| Production observation | Original error signature below threshold |

**Production probes never recreate harmful overload or modify customer data.** Where unsafe, incident telemetry and representative synthetic traffic are used instead.

**Error rate (Q11.84):**
- **Formula:** `ErrorRate = failed / total × 100`, aggregated over the observation window with enough traffic.
- **One success is not recovery.**
- **Segmenting:** results are segmented by affected endpoint, version, region and user group, so healthy unrelated traffic can't hide continued checkout failures.

**Errors vs latency (Q11.85).** Both are contract predicates, each with its own threshold.

| Situation | Outcome |
|---|---|
| Errors improve, latency within budget | Can be VERIFIED; trade-off documented |
| Errors improve, latency beyond budget | **FAILED** (latency predicate violated) → §11.13 |
| Errors don't improve | FAILED |
| Both worsen | FAILED |

**Observation window (Q11.86, D-11).** A **stabilization period** (rollout completes, caches warm, traffic normalizes; severe safety violations still watched), then an observation window of **at least 15 minutes**, extended by failure type:

| Failure type | Window |
|---|---|
| Simple process restart, frequent HTTP errors | 15 min (floor) |
| Intermittent API failures | 15–30 min or longer |
| Memory leak | Hours, by recurrence |
| Scheduled background job | At least one execution cycle |

**What extends it:**
- original failure frequency (a failure that recurs every 2 h can't be cleared in 15 min);
- traffic volume;
- severity;
- rollout speed;
- dependency cycles;
- telemetry delay.

**This closes A4 U4-4 (provisional, A11-2).**

**New failures after repair (Q11.87).** During the window and a follow-up period:
- alert on error count, latency, resources and service KPIs beyond baseline;
- watch flag state;
- check canary health where used.

A regression after VERIFIED is treated as a **new incident** linked to the action.

**Three outcomes (Q11.88, D-6):**

| Outcome | Definition |
|---|---|
| **VERIFIED** | All mandatory predicates satisfied with sufficient trustworthy evidence |
| **FAILED** | At least one mandatory predicate demonstrably violated |
| **INCONCLUSIVE** | Recovery cannot be established: evidence missing, stale, contradictory or insufficient |

**Replaces:** these replace RECOVERED / PARTIALLY_RECOVERED / NOT_RECOVERED / REGRESSION_DETECTED (A6 D-12, A7 D-15, A8 amended). Partial recovery and a detected regression are both **FAILED**, with the violated predicates listed.

**Resolution gate (Q11.92).** `Resolved = ExecutionSettled ∧ RecoveryVerified ∧ ClosurePolicySatisfied`.
- **No shortcut:** the state machine rejects any transition from REMEDIATING / execution straight to RESOLVED.
- **Unmet predicate:** one unsatisfied required predicate blocks RESOLVED, however healthy things look.

| State | Meaning |
|---|---|
| RESOLVED | Recovery established with required evidence (A8) |
| CLOSED | Administratively complete; **a human confirms** (A1 D-3) |
| ESCALATED | Engineer intervention required |
| CANCELLED (investigation) | Stopped (A8 §8.7) |
| Closed as unresolved | Administrative closure without verified recovery |

**A manual closure never falsifies the verification outcome.**

## 11.13 Rollback strategy

**Answers:** Q11.89–Q11.91

### Diagram D — Verification, failure and rollback

```mermaid
flowchart TD
    A["Action APPLIED (or reconciled APPLIED)"] --> ST["Stabilization period"]
    ST --> OW["Observation window ≥ 15 min<br/>longer by failure type (Q11.86)"]
    OW --> EV{"Recovery predicates<br/>(per-service recovery contract)"}
    EV -->|"all mandatory satisfied<br/>with trustworthy evidence"| V["VERIFIED"]
    EV -->|"a mandatory predicate violated"| F["FAILED"]
    EV -->|"evidence missing / stale /<br/>contradictory / insufficient"| I["INCONCLUSIVE"]
    F --> RR{"Re-run verification once<br/>(transient?)"}
    RR -->|passes| V
    RR -->|"2nd consecutive FAILED"| ESC["Incident ESCALATED"]
    F -.->|"engineer decides to reverse"| RB["Rollback = NEW action:<br/>deploy_artifact(previous verified artifact)<br/>own digest · preconditions · approval · verification"]
    RB --> A
    I --> ESC2["Collect more evidence or ESCALATED"]
    V --> G{"Resolution gate:<br/>execution settled ∧ VERIFIED ∧ closure policy"}
    G --> RES["RESOLVED → human confirms → CLOSED (A1 D-3)"]
```

**Failed verification (Q11.89, D-7):**
1. **Record** patch / action IDs, predicate results, environment and evidence.
2. **Re-run verification once** to rule out a transient. If it passes → VERIFIED.
3. **Second consecutive FAILED → incident ESCALATED.** A8's routing (INVESTIGATING / REMEDIATION_PLANNING / ESCALATED) applies to the first FAILED where the evidence points elsewhere.
4. **Escalate immediately,** whatever the count, when critical paths (payment, authentication, data integrity) or security are affected, or when compliance requires manual sign-off.
5. **No automatic revert.** Reversing the change is a **new, separately approved action** (below). The action stays APPLIED and the incident stays OPEN (A8 Q8.35).

**Why rollback needs its own authorization (Q11.90):**
- **It is a production change too.** Example: blindly rolling back to A could erase an engineer's later revision C.
- **What it gets:** its own identity, target preconditions, risk assessment, approval, execution record and recovery verification.
- **The original approval does not cover any rollback** (A8 D-2, A1 Gate 3).

**Representation (Q11.91, D-3).** A rollback is a **new `deploy_artifact` action** deploying the **previous verified artifact**:

```json
{
  "action_id": "ACT-117",
  "operation": "deploy_artifact",
  "purpose": "rollback",
  "rolls_back_action_id": "ACT-101",
  "rolls_back_action_revision_id": "ACT-101-R1",
  "build_artifact_digest": "<previous verified artifact digest>",
  "expected_current_revision": "<the artifact ACT-101 deployed>",
  "reason": "Recovery verification FAILED twice (latency predicate)"
}
```

**Rules:**
- **Precondition:** `expected_current_revision` must equal what the original action deployed. If someone deployed since, the rollback is **rejected** and reassessed (§11.9).
- **Same pipeline:** it goes through the same approval quorum, execution checks, idempotency, reconciliation and recovery verification.
- **Audit:** it links both actions (`rolls_back_action_id`) and the authorizer's identity, time and reason.

---

## Decisions recorded while building this artifact

| ID | Conflict / question | Decision |
|---|---|---|
| D-1 | L11 designs a Trusted Dispatcher that writes to production; A1 D-4 / D-6, A2 §2.6, A4 D-1, A5 D-1, A6 D-2, A7 D-10, A8 D-3 made platform execution later phase (human applies). | **Dispatcher executes in v1**, only after human approval. All listed decisions **amended** (dated amendment in each artifact). |
| D-2 | Which v1 operations (Q11.67 MVP: deploy, restart, rollback; full registry adds scale, update_config, revert_commit). | **`deploy_artifact` only.** Others need their own safety contract first. |
| D-3 | How a rollback runs with only `deploy_artifact`. | **New, separately approved `deploy_artifact`** of the previous verified artifact, with expected-revision check. |
| D-4 | A5 heavy controls marked [phase: L6/L11/L13] (U5-1) now that execution is in v1. | **Decided in L13**; U5-1 stays open. |
| D-5 | Sandbox: L11 starts from hardened containers; A6 D-3 says microVM, gVisor tier-1 only, no plain containers. | **A6 D-3 kept.** L11 container hardening applies inside it. |
| D-6 | Recovery outcomes: Q11.88 VERIFIED / FAILED / INCONCLUSIVE vs A7 D-15 / A6 D-12 five names. | **Q11.88's three.** A6 D-12, A7 D-15 and A8 amended; partial recovery and regression = FAILED. |
| D-7 | Q11.89: re-run, revert, escalate after 3 (or 2). Q11.90 / A8 D-2: rollback is a new approved action. | **Re-run once; 2nd consecutive FAILED → ESCALATED; no automatic revert.** |
| D-8 | Approval expiry: Q11.58 by risk vs A4 NFR-015. | **A4 NFR-015 kept** (A8 D-4); Q11.58 values illustrative. |
| D-9 | Quorum: Q11.60 by risk + rejection veto vs A8 §8.6 "first valid decision wins". | **Q11.60 quorum + veto** (consistent with A1 D-5). **A8 §8.6 amended.** |
| D-10 | Roles: Q11.52 vs A5 (A5-1). | **A5 roles + read-only Auditor.** |
| D-11 | Observation window: Q11.86 by failure type vs Q11.81 ≥ 15 min vs open A4 U4-4. | **15-minute floor, longer by Q11.86 failure type**, after a stabilization period. **Closes A4 U4-4** (provisional). |
| D-12 | Repair budget Q11.11 vs A8 sandbox timeouts (5 min / 10 min) and A4 T-1 patch row (45 min / 60 min / 4 h). | **All Q11.11 values adopted**: 3 candidates, 2 revisions each, 6 total, 2 concurrent sandboxes, 5 files, 200 lines, **120 s per revision, 10 min repair stage, $2**. **A8 §8.5 and A4 T-1 amended.** |
| D-13 | Sandbox resource profile values (Q11.16 / Q11.33 examples). | **Illustrative only**; rules fixed, values open (U11-2). |
| D-14 | Recovery predicate thresholds (Q11.81 examples, A3-1). | **Per-service recovery contract; values open** (U11-1). |
| D-15 | Group discussion differs from final answers (e.g. Q11.12 "move to next diagnosis"; Q11.16 "full VM"; Q11.42 "no new test"; Q11.46 sandbox crash = "failed"; Q11.63 revoked = "pending approval"). | **Final answers used.** |
| D-16 | With the dispatcher in v1 (D-1, D-2), the earlier v1 path where a human applies the approved change through the release process (A8 `release_record` / `reconcile_release`) overlaps it. | **Human release path removed.** All v1 production changes go through the Trusted Dispatcher; any operation other than `deploy_artifact` is out of v1. (Deepika, 2026-12-18) |

## Assumptions (provisional)

| ID | Assumption | Owner | Validate when | Section |
|---|---|---|---|---|
| A11-1 | The Q11.11 repair caps (3 candidates, 2 revisions, 2 concurrent sandboxes, 5 files, 200 lines, 120 s per revision, 10 min, $2) are workable; Q11.11 calls them starting values to calibrate | Deepika | Replay Incidents A, B, C (A3) in the sandbox; compare with workload measurements and service risk | 11.1 |
| A11-2 | A 15-minute floor plus Q11.86's failure-type windows is long enough to establish recovery | Deepika | Pilot: compare verdicts with later reopen / recurrence data | 11.12 |

## Unknowns (open)

| ID | Unknown | Owner | Blocks |
|---|---|---|---|
| U11-1 | Recovery-contract threshold values per service (availability, error rate, latency, saturation, business function) | Deepika | §11.12 verifier, L12 |
| U11-2 | Sandbox resource-profile values (CPU, memory, processes, workspace, tmpfs) per profile | Deepika | §11.3–§11.4 launcher |

**Open items from earlier layers:**
- U5-1: v1 subset of heavy controls (L13).
- U8-1: escalation timer.
- U8-2: diagnosis thresholds.
- U2-1 / U4-1: spend caps.

**Closed here:** U4-4.

## Conflicts with earlier artifacts

| Conflict | With | Decision |
|---|---|---|
| Platform production execution later phase | A1 D-4 / D-6, A2 §2.6, A4 D-1, A5 D-1, A6 D-2, A7 D-10, A8 D-3 | D-1: amended, v1 execution (`deploy_artifact` only) |
| Execution tool class T5 / credential tier C4 later phase | A9 §9.4 | Now v1 for `deploy_artifact` (A9 amended) |
| Automatic rollback | A4 FR-016 (later phase), A1 Gate 3 | Consistent: still no automatic rollback (D-3, D-7) |
| Sandbox isolation | A6 D-3, A5 SC-25a | D-5: kept |
| Recovery verdict names | A6 D-12, A7 D-15, A8 | D-6: amended |
| Approval decision handling | A8 §8.6 | D-9: amended to quorum + veto |
| Approval expiry | A4 NFR-015, A8 D-4 | D-8: consistent |
| Sandbox verification timeouts; patch generation time | A8 §8.5, A4 T-1 | D-12: amended |
| Post-fix watch window | A4 U4-4, A3-3 | D-11: U4-4 closed; A3-3 (15 min min) consistent |
| Roles | A5-1 | D-10: A5 roles + Auditor |
| Action states, execution guards, reconciliation | A8 D-2, Q8.29, §8.9 | Consistent |
| Patch gate (reproduction, regressions) | A8 Q8.28 | Consistent |
| Endpoints, events, records | A7 §7.4, D-4, Q7.7–Q7.12 | Consistent; revocation endpoint added |
| Human confirms closure | A1 D-3 | Consistent (resolution gate) |
| Kubernetes examples in the answers | A2-10 (no Kubernetes assumed) | Kubernetes mechanisms apply only if Kubernetes is used |
| Signed approvals (KMS / HSM) | A5 D-4 heavy controls | D-4: decided in L13; v1 MVP = logical binding |

## Acceptance checks before submission

- [x] Every required section above is present and complete.
- [x] Every section lists the questions it answers, and every question in this layer (92) is answered by at least one section.
- [x] Every assumption is marked provisional and has a named owner and a validation condition.
- [ ] Every Claude/ChatGPT disagreement that affected a decision is recorded with the team's resolution. *(none recorded)*
- [x] Consistent with every artifact it is built from; any conflict is recorded as an explicit decision.
- [x] Produced with the coding agent and saved in the repository.
