# Register and dispatch Musicians

Ensemble state lives in a workspace-local directory, default `.local/musica-maestro/<ensemble>/`. On re-entry discover the existing roster; if several ensembles fit and the command names none, resolve which before writing. One roster and one active Director writer per ensemble. The outer controller owns the Director's terminal handle and succession record.

## Register

The Director alone writes the roster, always with `maestro.py write-json` (temporary sibling, atomic replace, revision check, verified receipt). Register each plan with `maestro.py assign ROSTER --plan PATH`: it resolves the path against the workspace, gives each canonical plan path one stable monotonic ID (`musico#N`), reuses it on retry, replacement or resume, and allocates the next wind-band instrument in registration order with its occurrence number, in the same revision. For a batch, call it in plan order. A missing named file with no objective needs clarification; create a separate plan with the loop skill's plan/adopt mode when needed.

Titles are `Instrument — assignment description` (existing task wording, else the plan objective); a lone instrument shows no number, a repeated one shows `Clarinet 1`, `Clarinet 2`, and numbers are kept after pause or completion. Get them with `maestro.py titles`. Use the title in launch messages, status, reports and handoffs. At launch and after a clear set the Musician chat title with the client's title operation (idle managed Codex CLI: `/rename`); refresh the first chat's title at its next idle boundary when its number becomes visible. If the client cannot rename, keep the roster title in reports. Assignments without an instrument keep their identity.

Every Musician-targeting command resolves its target with `maestro.py resolve ROSTER TARGET` (stable IDs, English or Spanish instrument names, diacritics ignored, `clarinete#2` = second Clarinet, a bare instrument only when unique). On an ambiguous or missing target, report the matches it prints and leave the command unapplied.

Record global and per-Musician settings, loop/goal mode, plan and worktree paths, dependencies, write scopes, branch/base/HEAD, generation, PTY and chat IDs, goal state, lifecycle, checkpoints, cumulative cost and next action. Record each intended launch with a unique assignment/generation before spawning. After an interrupted launch, inspect live sessions and get positive identity before retrying; leave ambiguous ownership blocked.

## Dispatch

Check RAM, worker capacity, overlapping write scopes and plan/worktree ownership. Dispatch independent eligible Musicians together and queue the rest with reasons; serialize conflicting writers and heavy builds. Give each managed CLI only its assignment, state directory, settings, authority and plan path. Require acknowledgement of identity and observed model/effort before work, and verify its sandbox/approval profile against the authorized launch scope (Codex mismatches: [clear-codex.md](clear-codex.md)). For goal mode establish the native goal in that Musician's chat with the plan's completion criteria, one goal per chat; preserve explicit budget and remaining allowance across rotations.

A Musician is the sole writer of its plan. Under the loop protocol it dispatches one fresh temporary worker per ready step (a roster using musician-batches-v1 replaces this with [batches](batches.md)) and collects changed paths, commands, exit results and blockers; those children report to it and their outstanding jobs go into its checkpoint. Track generated-file ownership from the first step ([cleanup](cleanup.md)). Give the Director the task ID and metrics at each transition.

An explicit `status` follows [status.md](status.md); during supervision refresh an existing report/view at durable checkpoints without opening another terminal.
