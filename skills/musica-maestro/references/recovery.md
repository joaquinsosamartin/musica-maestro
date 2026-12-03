# Handoff and recovery

## Musician handoff

Each Musician writes a versioned handoff in its own state directory: objective, authority, exact repository/worktree/branch/base/HEAD, dirty paths and ownership, plan and task IDs, decisions, evidence and review findings, costs, terminal and job IDs including temporary workers, blockers and the exact next command. Verify scope and evidence after writing. Never include secrets or raw authenticated payloads.

## Director handoff

Freeze dispatch, request a checkpoint from every active Musician and collect a consistent roster revision covering queued, paused, completed, deferred, externally owned and unreachable assignments. Record each checkpoint path, digest and generation; name any missing acknowledgement and its last-known state. An incomplete barrier is partial and blocks duplicate dispatch. Write the dashboard, last completed work and exact resume instruction into the Director handoff ([compact recovery](director.md#compact-recovery)). Verify every snapshot binding with deterministic checks that return counts, mismatches and paths, not bodies. A targeted pause, clear or handoff leaves other Musicians supervised.

## Resume

Verify live state, then show the full dashboard and latest completed work before implementation. Reconcile every session, process, job, Git identity, artifact ledger and evidence binding with the snapshot through compact receipts: complete reconciliation, not a full-text reload. Open detailed artifacts only for changed, missing or contradictory evidence. Reattach a matching active writer. Replace a stale PTY handle with an owned CLI resuming the exact recorded chat only after the old writer has stopped. Run native clear if a rotation was pending. Replay only unfinished transitions, restore pause intent, queue conflicts and continue. A missing checkpoint needs reconciliation from the plan, live changes and last evidence before assigning a writer. Report local validation and externally owned acceptance separately.
