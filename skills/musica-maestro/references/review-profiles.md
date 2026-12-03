# Review profiles and specialists

The Director applies this procedure whenever an enabled Maestro review starts.

## Select a profile

Store the review profile alongside enablement and model in the ensemble roster. Apply a Musician override before the ensemble default. Changing the profile alone leaves enablement unchanged. Use auto for missing profile settings. Show the effective setting in help and status.

- **standard** runs the primary technical review plus specialists for materially affected areas.
- **adversarial** adds a blind second technical review and a separate challenge of candidate findings.
- **auto** selects adversarial for a merge-readiness assessment, changes affecting authentication or authorization, migrations or data integrity, public contracts, cross-service behavior, broad operational impact, or material unresolved contradictions. Otherwise select standard. Record the trigger and escalate if a trigger emerges during the primary review.

## Assign specialists

Have the primary read-only reviewer inspect the diff and its reachable callers, returning a compact affected-area/trigger brief to the Director. The Director selects and schedules the required coverage from that brief; it does not repeat source tracing. For each affected area, identify the file or execution path that triggered it and give one temporary read-only reviewer the corresponding brief. Combine overlapping briefs when one reviewer can cover them. Skip unrelated areas. With limited capacity, serialize independent reviews.

| Changed surface | Specialist checks |
|---|---|
| Endpoints, DTOs or events | Compare producer and consumer contracts, defaults and backwards compatibility. |
| Persistence and migrations | Check existing data, constraints, concurrent writes, transaction boundaries, backfill and recovery. |
| Configuration and rollout | Trace defaults, environment precedence, feature flags and mixed-version behavior. |
| Authentication, authorization or sensitive data | Inspect identity propagation, permission checks, tenant isolation, disclosure and retention along reachable paths. |
| Caches | Check key scope, invalidation, TTL and stale reads. |
| Queues, workers or scheduled jobs | Check redelivery, idempotency, retries, failure handling and ordering. |
| Dependencies and packaging | Check changed versions, compatibility and concrete packaging or redistribution implications. Refer policy decisions to the accountable owner. |
| Operations and observability | Trace failure signals, useful diagnostics, correlation, alerts and documented recovery. |

Give each specialist the immutable scope, trusted policy, relevant acceptance criteria, and its brief. Use the configured reviewer model and effort. Record the actual identity and scope. When an independent specialist is unavailable, the primary reviewer may perform the bounded check and must identify that coverage as primary-only. Mark unexamined areas explicitly.

## Run the adversarial panel

1. The Director launches a separate fresh, read-only reviewer with no inherited conversation. Provide the same base, merge base, head, trusted policies, test evidence and exclusions. Withhold author reasoning, primary findings and specialist conclusions. Ask it to inspect changed behavior independently and return evidence-backed candidate defects. Use the configured review model by default. A user-specified alternative needs an available, authorized model and verified runtime identity. Independent context can use the same model.
2. After the blind pass, send the combined candidates to a fresh challenger. Ask it to seek guards, unreachable paths, base-version behavior, duplicate root causes and unsupported severity. For each candidate return confirmed, refuted or unresolved with a source citation and reason.
3. The primary reviewer reconciles the evidence. Confirm a finding only with PR causality, a concrete triggering condition, reachable path, observable consequence and a correction tied to the pinned source. Preserve unresolved questions and dissent. Count shared root causes once. Agreement among agents supplies no proof.
4. If an independent pass cannot run, record the requested and executed coverage as partial with the missing role and reason. Keep any verified findings. Resume the missing pass when possible; never present an incomplete panel as a completed adversarial review.

## Return evidence to the Director

Include requested and executed profile, trigger, specialist areas checked or skipped, actual models and efforts, reviewer roles and run IDs, reviewed SHAs, challenged findings and remaining gaps. Save this in the PR receipt and link it from the plan evidence. Check available RAM before spawning and apply normal rotation and cost tracking. Bind each pass to role, scope, model and range; reuse matching receipts on resume and reconcile any live reviewer before dispatch. A changed PR range makes old findings stale. Keep reporting and publication under the existing closeout rules.
