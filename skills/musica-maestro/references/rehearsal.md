# Rehearsal: one independent Musician

Topology `standalone-musician-v1`: one implementing Musician, no Director, no roster. It reuses Maestro's identity, evidence and recovery without paying for an operational Director. Independent means independent of a Director, not unsupervised background execution: it changes no installed loop skill, migrates no ensemble and confers no Git, publication, deployment or runtime authority. Never enroll, detach or take over a Musician of an existing ensemble.

## Location

| Invocation | executionLocation | Also load |
|---|---|---|
| `rehearsal` / `ensayo`, `rehearsal here`, `ensayo aquí` / `ensayo aqui` | `current-thread` (new-session default) | nothing |
| `rehearsal managed`, `ensayo terminal`, or an explicit request for a separate managed terminal | `managed-terminal` | [rehearsal-managed.md](rehearsal-managed.md), [providers.md](providers.md) |

Resume preserves the persisted location. Changing it needs an explicit user request and a verified idle ownership transfer, never a silent terminal launch. If the host cannot read, edit and validate local files (for example a Desktop chat with only the terminal connector), report that limit, offer managed rehearsal and wait for the user's choice.

## Commands

Syntax: `rehearsal [here|managed] [loop|goal] <plan-or-objective>`; `ensayo` aliases every subcommand, `terminal` aliases `managed`, optional `start` before the mode is accepted. Default mode is loop. Resolve an existing named plan; otherwise scope the objective with the loop skill's plan/adopt procedure. Preserve unrelated plans and worktrees. An empty invocation shows the syntax and launches nothing.

- `plan <objective>`: save and read back the plan, give the launch command; start nothing.
- `resume <state-or-handoff>`: verify and reconnect the recorded standalone identity.
- `status [state-path]`: read-only apart from derived report artifacts; no validation, dispatch, goal advance or clear.
- `pause|handoff|clear [state-path]`: act only on the selected session.

Resolve an omitted state path only when exactly one standalone session exists in the workspace; otherwise list matches and ask before mutating. A state path inside an ensemble is not a request to detach its Musician: report the ownership boundary. A generic `resume` of a verified standalone handoff routes here, never to ensemble startup.

## State

One private directory per initiative, default `.local/musica-maestro/rehearsals/<unique-name>/`; preserve existing ones. `session.json` (UTF-8) holds: schema/topology `standalone-musician-v1`, monotonic `revision`, observation time (UTC), stable Musician ID and display name, controller identity, mode, executionLocation, canonical plan, authority and scope references, repository/worktree/branch/base/HEAD, settings and budget, lifecycle and prior intent, chat/generation/PTY, pending launch or rotation, checkpoint path and digest, next action, and the ownership, dirty-path, job/resource, usage and evidence inventories. Unknowns stay explicit; keep every unresolved item.

Write it only with `maestro.py write-json` (atomic, revision-checked, verified receipt) and read fields with `maestro.py get`; do not re-read the whole file to verify a write. Owner: in current-thread the Musician itself; in managed-terminal the controller alone (the Musician owns plan, handoff, evidence and artifact ledger). Identity is `musico#1` with title `Clarinet — <objective>` unless the user named it; separate state directories disambiguate identical names. Reuse ID and name on recovery.

## Current thread (default)

This conversation is the sole Musician: no Director, managed CLI, external controller or routine worker. With an explicit plan or objective, use it. Without one, adopt the thread's clearly identified initiative through the loop skill's adopt procedure and its latest handoff, keeping scope, user decisions and authority, worktree identity, dirty-path ownership, completed and partial work, evidence, blockers and next step. Several plausible initiatives: ask which before writing. Never adopt work owned by another active thread or controller.

Show the whole-plan dashboard and latest completed work, save the adopted plan and compact state, then continue the next authorized task. A rehearsal invocation with an objective, or explicit `here` adoption, authorizes that in-scope continuation; `rehearsal plan` stays plan-only. Record the current chat ID when exposed, otherwise `unknown`; controller and PTY are `null`, never invented. Keep the current permissions and model; if a required profile cannot be verified, disclose it and follow the applicable model rules.

Loop mode follows the saved plan; goal mode needs a supported native goal tool with actual readback, otherwise report the capability blocker. Normal progress replaces liveness polling.

At a context or cost threshold, or on pause/handoff: save the handoff (same ownership, evidence and job inventories), quiesce owned work, stop at a safe boundary and give the exact resume instruction. The thread cannot clear itself: do not pretend to, borrow another thread's PTY, launch a Director or move into a managed terminal. Use an external clear route only if one is actually available, authorized and verified with the native protocol; otherwise return control with the checkpoint. A later new thread resumes from state without claiming the old chat was cleared.

## Work, review and waits (both locations)

Implement in coherent deliverable batches: planning, source changes, tests and evidence by the Musician. The loop skill's fresh-worker-per-step rule does not apply. No extra implementing worker without express authorization and disjoint ownership; check resources first. Use an independent read-only reviewer only when the workflow requires it or the user asks; give it the acceptance criteria, exact changed paths or revision, relevant evidence and one bounded question. Reuse a review only while its scope and bindings are valid. The implementer never supplies its own independent approval; missing required coverage stays partial. Default Maestro auto-review is off; keep an explicit existing review setting and reviewer, recorded under [closeout](closeout.md) rules.

For serial resource waits use a bounded watcher or event notification that writes raw samples to disk and returns only readiness, failure, threshold or deadline. One readiness sample is not runtime admission. Without events, use bounded waits and compact changed-state reads within the host's limits; no repeated full snapshots, plan reloads, heartbeat messages or unchanged re-audits. Continue eligible non-conflicting work while blocked; keep required checks at dispatch, ownership transfer, rotation and admission.

## Status and completion

Status shows one standalone row, `Director: none`, the controller/Musician roles and the full plan including partial, deferred and external work, using [status](status.md) with the session state as input. At completion the Musician saves the requirement-level report under its state directory, bound to exact evidence/revision and to independent review where required. Local proof and external acceptance stay separate.
