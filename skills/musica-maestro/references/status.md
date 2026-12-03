# Markdown ensemble status and terminal view

A current-thread rehearsal shows its status inline and writes the Markdown report and view only when the user asks for a file or a separate view. Otherwise, on an explicit `status` request, save a durable UTF-8 Markdown report for the Director and every Musician, then open one separate terminal tab, falling back to a window. Use the installed `token-optimized-task-loop` skill's `scripts/progress_view.py`; resolve the actual installed helper and Python executable rather than copying the viewer. The Markdown artifact is required. The helper displays plain text with status colors and bars; do not describe it as rendered Markdown.

## Read-only report

Obtain current roster/plan coverage and latest evidence through bounded projections and verified current packets. Read full canonical/programme plans or historical handoffs only when coverage/bindings are missing, stale or contradictory. An explicit full status report still includes every required plan row; compact input never reduces report coverage. Check only live identity and status needed to reconcile them. Status may write derived report/view artifacts, but must not change plans, source, runtime settings, roster ownership or work state; do not dispatch workers, advance goals, rerun validation or clear sessions. If the Director is active, obtain its observation without taking over its roster or fabricating a fresh observation.

Use `<ensemble>/STATUS.md` as the stable report unless the user supplies another path. Preserve unrelated existing files and choose a distinct name if that path belongs to another purpose. Include:

- Report time, ensemble identity, current `Bloque A / B. Paso X / Y`, full-scope coverage, completed-step fraction and latest completed work. Preserve original block/task IDs, hierarchy and names.
- Director and all Musicians, including completed, partial, active, pending, blocked, paused, deferred, external and unreachable assignments. Show plan/task, owner, last verified generation/session, blockers, remaining work and exact next action. Keep whole plans visible, including work outside the currently executing slice. Identify missing coverage explicitly.
- Each session's actual model and effort; context used observation, timestamp and source; uncached input, cached input and output tokens in separate fields; current-generation and historical cumulative cost separately with tariff source/date/currency and estimation limits. Leave unavailable data `unknown`; do not infer actual settings from requested defaults, reuse another session's counters, invent prices or treat remaining context as used.
- Evidence-backed completion and external acceptance separately. Show percentages only when supported by an explicit basis; retain unknown, deferred and external work in the stated full-scope denominator unless the source excludes them. Keep aggregate progress unknown when unsupported.

Read back the Markdown before publication and link it in chat. An existing report is a previous observation, not proof of current live state.

## Reuse the installed terminal viewer

Create a companion UTF-8 plain-text report such as `<ensemble>/STATUS-view.txt` from the same observation. Use short block headings and one step per line, retaining original task IDs and concrete names. Include bracketed explicit status and supported percentage, for example `[active, unknown]` or `[completed, 100%]`, so the viewer can draw its bars. Keep the Markdown and text content consistent and free of secrets/raw authenticated payloads.

Call the existing helper with the absolute Markdown path as its stable report key; the file must already exist. These arguments follow the resolved Python executable and helper path:

```text
publish ABSOLUTE_STATUS.md --report ABSOLUTE_STATUS-view.txt
open ABSOLUTE_STATUS.md
```

The helper accepts any existing file as its key and stores only the derived display under `.local/progress-view` beside that key. Open once for each explicit status request. During ongoing supervision, republish the existing report after durable checkpoints or status changes without calling `open` again; its terminal refreshes automatically. Do not open a view merely because the skill was loaded.

Report a launch as requested/accepted unless visual evidence confirms the view opened. If tab launch fails, use the helper's window fallback. If no separate terminal can be launched, show status inline, disclose the launch failure and provide the exact resolved command for `watch ABSOLUTE_STATUS.md` (including Python/helper paths). This fallback does not remove the Markdown artifact requirement.
