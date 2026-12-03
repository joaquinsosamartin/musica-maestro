# Watch, measure and checkpoint

Keep each managed terminal supervised with event/wait monitoring or bounded polling of at most 60 s per wait, multiplexing independent reads. The outer controller watches the Director the same way. Unchanged heartbeats trigger no dashboard rewrite, technical audit or message to a healthy Musician. Do not invent an automatic callback, stop the controller or leave a live plan unsupervised to save tokens; keep user updates at the host-required cadence, combining unchanged observations.

## Usage

Read context from the live footer or a provider usage event bound to the current chat ID; at safe boundaries `/status` (Codex) or `/context` (Claude, Copilot) if needed. Distinguish percentage used from remaining. Record each observation with `maestro.py usage LEDGER --chat ID --role ROLE ...` so time, source and counters stay on disk and the delta is computed once; it prints only the delta. At dispatch, decision change, threshold and close report time, source, context, actual model, uncached input, cached input, output and a cost estimate with tariff date and currency (upper bound of a sourced range). Unavailable fields stay `unknown`; historical cost stays distinct from the current generation (`usage-summary`).

Trigger at the first of: the configured context limit, the workspace cost trigger (for example, above USD 3 per worker), or the loop skill's five-task checkpoint. Without telemetry, checkpoint conservatively after one bounded step and name the missing measurement. When the workspace requires it, show the threshold notice between literal `*****  MESSAGE  *****` delimiters with a red indicator.

## At a threshold

Stop admitting new steps and let in-flight writes reach a safe boundary. For a long step, request a checkpoint through the provider's steering mechanism when available. Wait for acknowledged quiescence before clearing. For goals, pause continuation through supported lifecycle controls while checkpointing and keep earlier intent. Context/cost rotation runs [clear.md](clear.md); a five-task checkpoint resumes from the verified checkpoint when work remains.
