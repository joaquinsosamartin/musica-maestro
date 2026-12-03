---
name: musica-maestro
metadata:
  author: "Joaquín Sosa"
  homepage: "https://joaquinsosa.es"
description: Run Maestro, either one independent Musician through rehearsal (ensayo) in this thread or a managed terminal, or an ensemble where one Director orchestrates a Musician per plan. Use for explicit Maestro or rehearsal/ensayo commands and their plan, start, batches, status, pause, handoff, clear, review, comments and clean. Plain single loops without Maestro or rehearsal use token-optimized-task-loop.
---

# Musica Maestro

**Roles.** A *Musician* owns one plan: implementation, validation and evidence. In an ensemble the *Director* only orchestrates (scheduling, scope and admission, recovery, review routing, reporting) and the invoking chat is the *controller* that owns the Director terminal and its succession. A rehearsal has no Director.

**Invariants (always on).**
1. One writer per state file: the Director alone writes the ensemble roster; a rehearsal's `session.json` owner is set in rehearsal.md. Musicians own their plan, evidence and artifact ledger, never a roster.
2. The Director never implements or repeats technical validation, and never launches another Director.
3. Orchestration and review grant no merge, publication, deployment or runtime authority. Missing evidence stays unknown or partial; nobody approves their own work.
4. Resume preserves topology, location, ownership, pause intent, per-role settings, review settings and budgets. Missing or contradictory topology is reconciled, never defaulted to a new Director. Installing or updating this skill changes no live session.
5. Load only the file the current route needs; rules already loaded stay in effect; a link is not an instruction to preload. Detailed evidence stays on disk; agents exchange compact receipts and deltas.
6. State bookkeeping goes through `scripts/maestro.py` in this skill's directory (resolve its absolute path once). Never print a whole roster, ledger or plan to read one field.

## Route

| Role / event | Load |
|---|---|
| `rehearsal` / `ensayo` (any subcommand; default location `rehearsal here`, this thread) or standalone state on resume; takes precedence over ensemble launch | [rehearsal.md](references/rehearsal.md) |
| Managed-terminal launch on any provider | [providers.md](references/providers.md) |
| Ensemble start or resume (controller) | [director.md](references/director.md) § Controller, then [clear.md](references/clear.md) |
| Director start or resume | [director.md](references/director.md), then [register.md](references/register.md) or [recovery.md](references/recovery.md) |
| Director watching running Musicians, thresholds | [watch.md](references/watch.md) |
| Context rotation (`clear`) | [clear.md](references/clear.md); Codex hosts add [clear-codex.md](references/clear-codex.md) |
| Musician assignment | installed token-optimized-task-loop skill, the assignment, its plan and [batches.md](references/batches.md) |
| Batch dispatch or closure | [batches.md](references/batches.md) |
| `help` or bare invocation | [commands.md](references/commands.md); show effective defaults |
| `status` | [status.md](references/status.md) |
| `clean`, output ownership setup | [cleanup.md](references/cleanup.md) |
| Review enabled, PR created, plan completion, `comments`, `evidence` | [closeout.md](references/closeout.md); [review-profiles.md](references/review-profiles.md) only for an enabled review |

## Defaults

Durable plans and reports are English; honor workspace progress labels. Default model for Director, Musicians and reviewers is set by the host engine: Codex launches GPT-6.1 Sol with medium effort, Claude launches Sonnet 5.5 with medium effort, any other host inherits its signed-in model. An explicit user or workspace requirement overrides it. First configuration uses that default, a context-used trigger of 40% or a lower applicable ceiling, and applicable cost limits. Read observed model and effort from the client; never substitute requested settings for observations or choose an unauthorized fallback. Execution policy for new rosters is in [batches.md](references/batches.md).

## State helper

Run it with the interpreter command in `scripts/python.txt` (written by the installer; otherwise `python3`, or `py -3` on Windows); `<command> -h` lists arguments. It needs Python 3.11+. Each command prints one receipt line and exits non-zero on refusal. Without Python, say so, give the installer's `--install-python` route, and do the same bookkeeping by hand as the referenced file describes.

| Need | Command |
|---|---|
| Write roster or `session.json` atomically with revision check and verified readback | `write-json PATH --expect-rev N < new.json` |
| Read fields without dumping the file | `get PATH field.path ...` |
| Register a plan's Musician (stable ID, instrument, title; idempotent) | `assign ROSTER --plan PATH [--description TEXT]` |
| Resolve `musico#3`, `clarinete#2`, `flute` to a stable ID | `resolve ROSTER TARGET` |
| Current display titles | `titles ROSTER` |
| Record a usage sample and get the per-chat delta | `usage LEDGER --chat ID --role ROLE [--uncached N --cached N --output N --context-pct P]` |
| Per-role usage totals for reports | `usage-summary LEDGER` |
| Artifact baseline, ledger, clean plan and apply | `baseline`, `ledger-add`, `cleanup-plan`, `cleanup-apply` (see cleanup.md) |
