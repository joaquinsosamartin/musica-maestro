# Maestro commands

Print this table on `help` or a bare invocation, with the effective defaults. Prefix commands with `$musica-maestro` in Codex. Accept quoted paths, several plans and natural English. Musician targets accept a stable ID or an instrument alias in English or Spanish (`clarinet#2`, `clarinete#2`), resolved with `maestro.py resolve`.

| Command | Effect |
|---|---|
| `help` | Show every command and the active defaults. |
| `rehearsal [here\|managed] [loop\|goal] <plan-or-objective>` | One independent Musician, no Director. Default: loop, in this thread. `managed` (alias `terminal`) uses a managed terminal. Alias `ensayo`, `ensayo aquí`. |
| `rehearsal plan\|resume\|status\|pause\|handoff\|clear ...` | Standalone lifecycle; see rehearsal.md. |
| `plan "objective"` | Create and register a sequential plan per initiative. |
| `plan A.md B.md` | Register or adopt the plans into separate loop plans; source files are preserved. |
| `start [loop\|goal] [plans or objectives]` | Prepare missing plans, then supervise the named or all ready plans. Default loop. |
| `status` | Save the Markdown report for Director and Musicians and open its terminal view. |
| `threshold 35% [musico#1]` | Set the context-used trigger globally or per Musician, within the workspace ceiling. |
| `model <model effort>` / `modelo` | Director model and effort (default: Codex GPT-6.1 Sol medium, Claude Sonnet 5.5 medium). |
| `submodel [musico#1] <model effort>` / `submodelo` | Musician model and effort; temporary workers inherit it unless set separately. |
| `review on [musico#1] [model effort]` | Review each PR the scope opens (off by default; configured reviewer, else the host default: Codex GPT-6.1 Sol medium, Claude Sonnet 5.5 medium). |
| `review profile [musico#1] auto\|standard\|adversarial` | How enabled reviews run; auto adds an adversarial panel for high-risk changes. |
| `review off [musico#1]` | Disable future automatic reviews for the scope. |
| `comments <PR URL or musico#1> [draft]` | Owning Musician addresses review threads; `draft` prepares replies without changing PR or code. |
| `evidence [musico#1]` | Latest requirement-by-requirement report. |
| `pause [musico#1]` | Quiesce a Musician or the ensemble at safe checkpoints. |
| `handoff [musico#1]` | Park one Musician, or gather all handoffs and write the Director handoff. |
| `clear [musico#1\|director]` | Checkpoint, native clear, verify the new chat, restore prior running/paused state. Default target: Director. |
| `resume [musico#1 or handoff path]` | Verify durable and live state and continue from the next eligible step. |
| `clean musico#1` | Remove owned temporary test and build artifacts. |
| `clean all musico#1` | Also remove the Musician's created deliverables and handoffs (confirmed list). |
