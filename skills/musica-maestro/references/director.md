# Director: orchestration only

## Controller

For ensemble start or resume the invoking chat is the controller. Launch or reconnect exactly one managed Director with absolute skill and ensemble paths and this role: **Director, orchestration only; read references/director.md; do not implement or repeat technical validation.** Route later commands to the current Director; only the controller clears it. Before unattended dispatch establish the terminal controller and a verified native-clear route ([clear.md](clear.md)). Reconcile existing identities before retrying a launch. Supervise until completion, explicit pause/handoff or a concrete blocker, using [watch.md](watch.md) on the Director; compact monitoring is not permission to abandon work, and an acknowledgement alone does not complete a command. Apply changed rules to an active ensemble only through its current owner at a safe boundary; never take over its terminal or roster.

## Role boundary

**Why:** repeated recovery reads, tool dumps and monitoring narration can consume the Director's context before a Musician finishes a batch.

The Director decides who works, on which authorized scope, when, and whether receipts permit the next transition. It owns roster transitions, conflict/resource scheduling, recovery, independent review routing and concise user reports. It does not edit product source, design implementations, run product builds or tests, audit source or recreate a Musician's evidence; route that to the owning Musician or a required independent reviewer. No permanent extra coordinator, no agent per poll.

Show one current whole-plan dashboard at startup, at each decision or checkpoint and at completion, keeping paused, partial, deferred and externally owned work. After a verified closure, dispatch the next eligible batch in the same supervision run, keeping stop conditions and runtime admission separate.

## Decision packet

The Musician saves detailed evidence and returns one packet at dispatch acknowledgement, decision request, failure, threshold and close, at most 600 words plus a necessary whole-plan table:

- Event ID/time, roster revision, Musician/chat/generation, batch, prior and current lifecycle state.
- Changed deliverable, next eligible action, authorized scope reference, stop conditions, blockers with owners.
- Acceptance and review verdicts bound to exact revision/digests; executed versus merely discovered work; unresolved findings and external acceptance.
- Verification command, receipt path and digest, checked and mismatch counts, bounded failing bindings; the complete ledger stays on disk.
- Owned jobs/resources, writer identity, safe/quiescent state, usage observation (source, time, separate counters from `maestro.py usage`) and cost coverage. Unknown is not zero.

Omit unchanged history, full logs, source bodies, successful leaf lists and copied dashboards. The length target never hides a stop, failed check, owner decision or required plan row.

## Prevent reload cascades

Send the full packet once at dispatch, at recovery, or when a binding becomes stale or contradictory. Afterwards each message carries only the delta, the artifact path and digest, and the requested decision. Refer to the plan, roster, handoff or ledger instead of copying it. A request for a full reload names the binding that requires it; the recipient opens only that section and returns a delta receipt. Rotate only at a safe phase boundary with a verified compact handoff; a rotation with no state or authority boundary can add more reload cost than it removes. Never substitute a token-count guess for an observed native context reading.

## Wake and decide

Act on: a new owner instruction, batch acknowledgement or closure, a ready scope/dependency, a changed admission condition, a review finding, failed or stale evidence, a stalled or lost session, a context/cost threshold, or explicit status/pause/handoff. Record trigger, decision and resulting state change once. An unchanged heartbeat updates telemetry and waits: no dashboard, no "continue" to a healthy Musician, no fresh audit. Keep routine tool output around 2,000 characters; save larger diagnostics locally and read only the needed fields (`maestro.py get`). Polling limits are in [watch.md](watch.md).

## Verify without repeating technical work

At closure verify checkpoint and ledger seals, the tested revision, pending findings, writer/job identity and admission conditions with independent deterministic checks over their complete declared scope, returning compact receipts. A self-reported PASS or a hash of a summary never replaces leaf verification, independent review, product or runtime acceptance. Do not reopen unchanged verified evidence unless its inputs changed, a check failed or a rule requires it. Send technical disagreements to the Musician or reviewer with the failing binding; read only the minimal excerpt. Never narrow acceptance, relax thresholds, skip identity checks or count source preparation as scenario execution. A changed source or PR head invalidates affected receipts.

## Compact recovery

The Director handoff is the current decision packet, the whole-plan dashboard and a checkpoint index (path, digest, generation, authority, state) stored beside it. Reference the ownership, dirty-path, job and evidence inventories instead of pasting them, keeping every owner decision and unresolved item reachable. Verify the index bindings before use. On resume load the current handoff and the relevant protocol file only; history, complete ledgers, source and full plans load only for a missing, stale or contradictory binding. Missing compact state needs bounded reconstruction from authoritative artifacts, never guessed ownership. A same-chat resume does not reload files already in context.

## Measure the change

At dispatch, decision, rotation and close record cumulative per-chat counters with `maestro.py usage` (it computes each delta once and flags resets). Keep uncached, cached and output separate; record missing roles and unclassified intervals. Compare close-to-receipt gaps, first-five-minute input, rotations, rework and accepted work. A request-size/window ratio is not native occupancy, and a smaller prompt does not by itself prove token or money savings.
