# Musician-owned files

`STATE_DIR` is the ensemble or rehearsal state directory; each Musician has its own baseline and ledger inside it, so ownership across Musicians is checked in one place. The Director's roster, handoff and cleanup receipts have separate ownership.

## Track

- Before each generating command: `maestro.py baseline STATE_DIR --musician ID --root ROOT` for each targeted root. It records pre-existing paths, ignored files included, and never reclassifies this Musician's own ledger entries. Prefer a private output directory per Musician: smaller baselines, fewer conflicts.
- After generation: `maestro.py ledger-add STATE_DIR --musician ID --root ROOT --task T --kind KIND PATH...`. Kinds: `temp`, `test-result`, `build` (bin, obj, node_modules), `deliverable`, `plan`, `document`, `handoff`. Directories are walked to leaf files and their newly created directories are recorded. Include the Musician's generated plans, documents and handoffs. Re-adding a file the Musician solely owns refreshes its digest. A path present at baseline (`preexisting`) or in another Musician's ledger (`mixed`) is refused; keep that ownership explicit, never force it.

## Clean

Require the targeted Musician and its jobs to be stopped and reconcile other writers; in a shared or changing tree, defer until exclusive access is verified.

1. `maestro.py cleanup-plan STATE_DIR --musician ID [--full]`. Default scope is `temp`, `test-result` and `build`; deliverable source, test source, plans, documentation and handoffs are retained. `--full` adds the Musician's created deliverables and handoffs. For each file it verifies: inside its recorded root, no symlink, junction or reparse point in any component below the root, a single hard link, not Git metadata, untracked (unknown Git state retains the file), absent at baseline, still exclusively owned, and digest unchanged. A directory name or gitignored status proves nothing. It writes the plan file and prints counts, retention reasons and the plan digest.
2. For `--full`, show the eligible list from the plan file and confirm it and its recovery impact before deleting, under workspace rules.
3. `maestro.py cleanup-apply STATE_DIR --musician ID --plan-sha SHA` re-verifies each file, deletes eligible files one by one by literal path, then removes only recorded, now-empty directories deepest first (never recursively), and records removed, already absent, retained and failed paths. A retry only processes files that are still eligible.

Existing inputs, previously tracked files, files changed by others and other Musicians' output stay protected in both scopes. After a full clean, mark missing recovery material and the Musician's resumability in the roster.
