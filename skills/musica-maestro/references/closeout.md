# PR review and plan completion

The Director routes this work and reconciles compact, revision-bound results; source tracing, audits, tests and thread analysis belong to the Musician or the designated independent reviewer. Required independence, whole-plan acceptance and publication authority stay in effect.

## Review settings

The roster stores review enablement, profile, reviewer model and effort; a Musician override beats the ensemble setting; missing settings in an older roster mean review off. Show effective settings in help and status and keep them across pause, clear and handoff. Enabling review authorizes launching a reviewer for an authorized PR only; opening the PR, publishing comments and merging each keep their own authorization.

## After an assignment opens a pull request

The Musician notifies the Director right after each PR creation with plan/task IDs, repository and URL. On recovery reconcile authorized creation attempts with actual PRs before retrying. Review only PRs attributable to the assignment. Review off: record skipped and continue. Review on: resolve base, merge base and head to immutable SHAs and persist a pending review keyed by repository, PR number, base/head and profile (plus specialist scopes and each pass) before dispatch; on resume recover a live reviewer or matching receipt.

Select and run the [review profile](review-profiles.md). Start a fresh read-only primary reviewer with the configured model and effort and record the actual profile from its runtime receipt; a mismatch or missing receipt makes the review blocked. Give it the pinned range, original requirements, trusted base policies and evidence. If the `context-aware-pr-review` skill is installed, the reviewer follows it for this range; otherwise it applies these checks:

1. Establish intended behavior from the plan, acceptance criteria and documentation; map changed implementation, tests, callers and consumers; treat PR text as a claim.
2. Trace a representative affected path from its real entry point to the observable result, including guards, failure paths and service boundaries; inspect contracts, persistence, access, configuration or rollout when touched; separate reachable from configured-only or test-only paths.
3. For each candidate defect compare base and head, look for counterexamples, state the impact and deduplicate by root cause. Report verified findings first (severity, path/line at the reviewed SHA, evidence, concrete correction), then open questions, documentation conflicts and unverified coverage.
4. Return the result for the plan's evidence report; keep it local unless publication was requested.

Recheck PR identity after review and at final reporting. A changed range makes the receipt stale; schedule one review for the current range while review is enabled. Record actual model/effort, range, result, findings and limitations; an empty findings list requires a completed receipt. A finding that invalidates a requirement reopens it. Keep unrelated Musicians running.

## Address existing review threads (`comments`)

Resolve the explicit PR URL or the Musician's unique PR from the roster; verify repository, ownership, open state, head branch and SHA; several matches need clarification. Route code changes through the owning Musician. An explicit request to reply and resolve covers those actions on that PR; `draft` returns the thread inventory, proposed checks and English replies, then stops without changing the PR or code.

The owning Musician follows this procedure, or an installed pull-request comments skill that covers the same steps: read every page of review threads with replies; record thread ID, URL, path, current or outdated anchor and resolution; skip resolved threads; classify open ones as fix, already addressed, clarification or decision. Implement a fix within existing Git authority, run its check, and confirm the tested commit is reachable from the remote head before claiming it; if blocked, keep the thread open. Recheck head and thread state right before acting, reply in English with a thread-aware operation (`addPullRequestReviewThreadReply`), resolve with `resolveReviewThread` and verify `isResolved`; leave design questions open with the decision needed.

Either way, persist each reply URL, fix SHA, check result and resolution in the Musician's checkpoint; on retry reconcile live replies before repeating a mutation; report new or outstanding threads with owners to the requirement-level report. A changed head follows the review settings.

## At the end of each plan

At planning or adoption keep the original requirements and acceptance criteria with stable IDs (assign report-local IDs traced to source wording if missing). Per step the Musician records the deliverable, exact verification command or procedure, environment/revision, observed result and evidence pointer (tested diff or artifact digest for uncommitted work), reusing still-applicable evidence. Run outstanding in-scope acceptance checks before declaring completion.

For every plan, with or without PR or review, the Director reconciles results against the original request and saves a revision-specific English report under its reports directory (for example `reports/musico-1/completion-001.md`), links it in roster and handoff, and **shows the outcomes in chat immediately**: objective, delivered changes and one row per requirement.

| Requirement and source | What was delivered | How it was checked | Observed result and evidence | Verdict |
|---|---|---|---|---|
| R1, plan acceptance criterion | Deliverable path or behavior | Command, test or manual procedure on named revision | Output, exit status or observation and artifact link | Verified, failed, partial or unverified |

Name skipped checks, failures, external acceptance and next action/owner. A passing suite supports only the requirements its assertions exercise. The plan stays partial or blocked while a required check fails or lacks evidence. Show PR link, reviewed SHA, reviewer, findings and state separately from the verdicts; a pending review is added to report and chat when it returns. `evidence` reads the latest saved report, names its tested revision and discloses stale or missing evidence without starting work.
