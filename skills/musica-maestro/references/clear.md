# Unattended native clear

A standalone rehearsal uses its own lifecycle instead: [rehearsal-managed.md](rehearsal-managed.md#pause-handoff-clear-and-resume) for managed-terminal, and [rehearsal.md](rehearsal.md#current-thread-default) for current-thread, which cannot clear itself. That route is not a bypass for a Director-owned Musician.

## Controller and preflight

Clear from a terminal controller outside the conversation being cleared. The invoking chat controls the Director's managed CLI; the Director controls one managed CLI per Musician. Keep the outer controller alive for Director reset and reattachment. Use a signed-in workspace profile with its existing approvals. Before dispatch, prove the route on each new idle terminal: identity, clear, identity again, with two different session IDs and the intended model and effort recorded. Host specifics: Codex in [clear-codex.md](clear-codex.md); Claude Code and Copilot CLI in [providers.md](providers.md#native-terminal-controls).

## Rotation

1. Verify the handoff on disk, the current owner and old chat ID. Quiesce temporary workers and goal continuation. Persist a pending rotation (prior run state, old ID, checkpoint digest) with `maestro.py write-json`.
2. At the idle composer run the native clear. A shell clear, Ctrl+L, `/goal clear`, `/compact`, an archive, or a chat message containing "/clear" is not this operation.
3. Read identity again. Require a different chat ID in that terminal with the intended workspace, model and effort, and record the new ID and generation before any assignment. If interrupted, compare the live ID with the pending rotation before clearing again; if it already changed, finish verification instead of clearing twice.
4. Send only the verified checkpoint path, identity, plan and exact resume request. A Director gets its compact handoff/checkpoint index and the orchestration-only role ([compact recovery](director.md#compact-recovery)) and completes roster reconciliation before dispatch. Do not preload old handoffs, roster history or unrelated protocol files. Require readback of the generation and next task. Re-establish a requested active goal against remaining work; keep paused assignments idle.

A new terminal can also resume an idle old chat by exact ID and clear it there; a fresh replacement alone does not satisfy a required clear. If the native operation cannot be verified, keep the checkpoint and report the capability blocker. Never ask a person to type `/clear` as part of the normal loop.
