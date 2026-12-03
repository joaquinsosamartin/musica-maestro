# Rehearsal in a managed terminal

Load after [rehearsal.md](rehearsal.md) when executionLocation is `managed-terminal`. The invoking chat launches exactly one Musician and is only its transport, liveness and recovery controller: no Director CLI, agent, dashboard or roster. Select [the host provider](providers.md) first; Codex steps apply only to Codex. This route overrides Director-only topology, roster ownership and per-step fresh workers for this session only.

## Launch

1. Read only what establishes plan, authority, acceptance, scope and ownership. Show the whole-plan dashboard and latest completed work. Verify live writers/jobs and Git/worktree identity. Record the pending launch and state directory before launching; a retry reconciles it instead of launching twice. Check RAM/capacity first. No new worktree is implied.
2. Resolve the authorized model, effort and profile. Launch one managed CLI in the exact workspace with the [native transport](clear.md) (Codex: [clear-codex.md](clear-codex.md)), substituting **Musician** for Director. Prove idle `/status` → `/clear` → `/status` with different IDs and the intended profile before assigning work. If the route or model is unavailable, record blocked; never fall back to a Director, another model or weaker permissions.
3. Assign: **Independent rehearsal Musician, not Director. Read SKILL.md, references/rehearsal.md and your plan. Implement directly; do not create a Director, edit session.json or launch a worker for every step.** Pass only state/plan paths, identity, settings, authority, deliverable, write scope, acceptance and stop conditions. Require acknowledgement of role, observed profile, generation and next action. Record chat/PTY/generation with `maestro.py write-json`.
4. Loop mode: the Musician implements, validates and records each coherent batch and continues until completion, explicit stop, required checkpoint or a concrete blocker. Goal mode: establish and read back the native goal and remaining budget in that chat; if unsupported, report blocked rather than running loop mode as goal mode.

## Supervise

Use event monitoring or bounded waits of at most 60 s. The controller owns transport, identity and recovery only; it reads the compact checkpoint and bindings, never repeats the technical audit. Monitor liveness, chat identity, context/cost triggers and decision/closure receipts; record samples with `maestro.py usage`. No heartbeat narration, repeated "continue" messages or duplicate audits. If the controller cannot stay available, checkpoint or report the blocker; never claim unattended recovery of an unobserved process.

The Musician returns changed paths, exact commands and results, evidence bindings, findings, blockers and next action; logs stay on disk. Apply the earlier of the context/cost trigger and the loop's checkpoint cadence; a Director-only threshold override does not apply. At completion the controller verifies the bindings, relays results and records lifecycle without repeating implementation or tests.

## Pause, handoff, clear and resume

Pause/handoff: stop new phases and request a safe checkpoint. Preserve prior ACTIVE/PAUSED intent and any native goal/budget. Wait for acknowledged quiescence and account for every owned worker, job and resource; protect unrelated sessions. The Musician saves its handoff with full inventories; the controller verifies scope, bindings and identity before recording paused/checkpointed. Never clear a live source writer.

Clear: record the pending rotation (old chat/generation, checkpoint digest), run the verified native clear in that PTY at idle, require a different chat ID and the intended profile, record the new generation, then assign recovery. Reconcile an interrupted rotation first; if the chat already changed, finish verification instead of clearing twice. A new terminal alone is not proof of clear. With expired transport, prove the old writer is gone before exact-chat reattachment. Capability failure stays blocked with the verified handoff.

Resume: verify topology, authority, live session/writer/job identities, Git state, checkpoint, ownership, evidence and pending launch/rotation with bounded checks. Reattach a matching writer; reconcile contradictions before dispatch. Restore plan, ID, mode, remaining budget and pause intent; show the dashboard and latest completed work. Load history only for a changed, missing or conflicting binding. A paused session stays paused unless the user asks to continue (`resume` is that request); `clear` restores earlier intent and does not cancel an owner pause.
