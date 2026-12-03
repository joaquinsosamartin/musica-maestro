<div align="center">

<img src="assets/banner.svg" alt="Musica Maestro: conduct your AI coding agents" width="100%">

<br>

[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.1.0-f59e0b?style=for-the-badge)](package.json)
[![Node](https://img.shields.io/badge/node-%E2%89%A5%2020.1-5fa04e?style=for-the-badge&logo=nodedotjs&logoColor=white)](https://nodejs.org)
[![Python](https://img.shields.io/badge/python-%E2%89%A5%203.11-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![Clients](https://img.shields.io/badge/clients-Claude%20%C2%B7%20Codex%20%C2%B7%20Copilot-7c3aed?style=for-the-badge)](#supported-clients)

[![Skills](https://img.shields.io/badge/skills-2-0ea5e9?style=flat-square)](skills)
[![Reference guides](https://img.shields.io/badge/reference%20guides-15-6366f1?style=flat-square)](skills/musica-maestro/references)
[![Python tests](https://img.shields.io/badge/python%20tests-38-22c55e?style=flat-square)](skills/musica-maestro/tests)
[![Evals](https://img.shields.io/badge/evals-35-22c55e?style=flat-square)](skills/musica-maestro/evals/evals.json)
[![Runtime dependencies](https://img.shields.io/badge/runtime%20dependencies-1-64748b?style=flat-square)](package.json)
[![Credentials packaged](https://img.shields.io/badge/credentials%20packaged-0-64748b?style=flat-square)](#security-and-privacy)

**Run sequential plans through an orchestration-only Director and one named Musician per plan,<br>or rehearse a single task with one independent Musician. No Director required.**

[Quick start](#quick-start) ·
[How it works](#how-it-works) ·
[Supported clients](#supported-clients) ·
[Rehearsal](#rehearsal-ensayo) ·
[Package contents](#package-contents)

</div>

---

## At a glance

| | |
|---|---|
| **Director** | Schedules, decides admission, routes review, recovers sessions and reports. It never implements. |
| **Musicians** | One named worker per plan. Each implements and validates its own plan. |
| **Rehearsal (ensayo)** | A single independent Musician, in the current thread by default or in a managed terminal on request. |
| **Plan control** | Planning, pause/resume, handoffs, verified native context reset and scoped cleanup. |
| **Quality gates** | Optional PR review, review-thread follow-up and requirement-level evidence. |
| **Batteries included** | Both skills, the Claude task worker and a local terminal connector ship in one package. |

## How it works

```mermaid
flowchart LR
    P["Plans (A.md, B.md, ...)"] --> D{{"Director<br/>orchestration only"}}
    D -->|admits| M1["Musician 1<br/>plan A"]
    D -->|admits| M2["Musician 2<br/>plan B"]
    M1 --> R["Review and evidence"]
    M2 --> R
    R -->|compact changed-state packets| D
    D --> O["Status, handoffs, cleanup"]
    E["Rehearsal / ensayo"] -. no Director .-> M3["One independent Musician"]
```

The Director sees compact changed-state packets instead of full repeated logs and ledgers, so its context stays small while complete integrity checks remain required.

## Quick start

Requirements: Node.js 20.1+ with npm, and Git. Python 3.11+ is needed at run time (see [Python helper](#python-helper)).

```sh
npx --yes github:joaquinsosamartin/musica-maestro#main claude-desktop
```

Replace the last argument with `codex`, `codex-desktop`, `claude-code`, `claude-desktop`, `copilot` or `all`. For a private repository, authenticate Git with read access first. Use a release tag or commit instead of `main` to pin the installation.

From a local checkout:

```sh
npm install --ignore-scripts && node install.mjs claude-desktop
```

In Windows PowerShell 5.1, use `npm.cmd install --ignore-scripts` followed by `node install.mjs claude-desktop`.

Re-run the installer to update. It backs up differing files before replacement, keeps other skills and connector entries, and reports the backup location. Start a fresh chat or restart the desktop client after installing.

### Try it

```text
musica-maestro plan "Verify that notification retries preserve delivery status"
musica-maestro start loop A.md B.md
musica-maestro pause clarinete#1
musica-maestro clear clarinete#1
musica-maestro evidence musico#1
```

For Desktop, give the absolute project path when starting. In a team workspace, its own model and authorization policies apply. Separate terminals inherit the local CLI's native account, sandbox and permission prompts; ordinary task approval does not grant permission to bypass those prompts.

## Supported clients

| Target | Where it runs | How to start |
|---|---|---|
| `codex`, `codex-desktop` | Personal skills in `~/.agents/skills`. Unattended reset requires a signed-in Codex CLI and a controllable PTY. | `$musica-maestro help` |
| `claude-code` | Skills and task worker under `~/.claude` (or `CLAUDE_CONFIG_DIR`), local terminal connector in user MCP settings. | `/musica-maestro help` |
| `claude-desktop` | Local MCP integration in Desktop chat, plus the Claude Code worker and skills. | Ask "Use Musica Maestro and show help." |
| `copilot` | Personal skills and local MCP connector for GitHub Copilot CLI. Other local Copilot surfaces can discover personal skills according to their version. | Ask "Use Musica Maestro to plan this task." |
| `all` | Installs each supported local target. Linux excludes Claude Desktop unless an explicit config path is supplied. | Use the selected client's invocation above. |

### Claude-only setup

Codex and an OpenAI account are optional. Both Claude targets reuse Claude Code if its native executable is on `PATH` or in `~/.local/bin`. If it is absent, the installer provisions the official Claude Code npm package in `~/.musica-maestro/claude-code` and prints the executable path. Sign in to Claude Code and trust the intended project in its normal terminal on first use. API usage and subscription terms belong to the selected provider. Desktop chat can read help without that sign-in; starting local agents needs the authenticated engine.

Desktop uses a local connector with guide and terminal tools. This one-command route is distinct from uploading a native account skill. Enterprise policies must allow local connectors.

Installer options:

| Option | Purpose |
|---|---|
| `--desktop-config "/absolute/path/to/claude_desktop_config.json"` | Custom or managed Claude Desktop config location. The installer finds the standard Windows/macOS one on its own. |
| `--engine-path "/absolute/path/to/claude"` | Nonstandard Claude Code or native Copilot executable. |
| `--python ABSOLUTE_PYTHON` | Use a specific Python interpreter. |
| `--install-python` | Install Python as part of setup. |

Copilot users need Copilot CLI for local worker execution. Codex clients resolve their own Codex CLI. Full goal/clear support depends on the runtime and a successful preflight in the selected worktree.

### Python helper

`skills/musica-maestro/scripts/maestro.py` keeps rosters, sessions, usage and cleanup ledgers deterministic, and the optional progress viewer also uses it. The installer looks for Python (`py -3`, `python`, `python3`, and per-user installs on Windows), writes the interpreter it found to `scripts/python.txt` for every selected client, and reports `Python: MISSING` when there is none.

To install it as part of setup, run interactively and answer `y`, or add `--install-python`. Windows uses `winget install --exact --id Python.Python.3.13 --scope user`, macOS uses Homebrew; elsewhere the installer names python.org or your package manager. Set `MUSICA_MAESTRO_PYTHON_INSTALL` to a JSON command array for a managed install route.

```sh
node install.mjs claude-code --install-python
node install.mjs codex --install-python
```

## Rehearsal (ensayo)

```text
$musica-maestro rehearsal "Implement the scoped task"
$musica-maestro ensayo "Implement the scoped task"
$musica-maestro rehearsal here
$musica-maestro ensayo aquí
$musica-maestro ensayo terminal "Implement in a separate managed terminal"
$musica-maestro rehearsal resume PATH_TO_HANDOFF
$musica-maestro rehearsal status PATH_TO_SESSION
```

- A new rehearsal runs one implementing Musician **directly in the current thread**, with no child terminal, controller or Director.
- `here` / `aquí` / `aqui` explicitly adopts the current thread's unambiguous work and decisions.
- `rehearsal managed` / `ensayo terminal` requests a separate managed terminal and transport controller.
- Resume preserves the recorded location and ownership of existing sessions; updating the package does not migrate active work.
- Independent review is scoped to meaningful deliverables while mandatory gates remain intact.
- Resource monitoring prefers supported events or bounded deterministic watchers and compact changed-state receipts instead of repeated full-context polling.
- Optional loop/goal mode defaults to loop. Planning, status, pause, handoff, clear and resume keep explicit ownership and acceptance rules.
- State is private to the rehearsal and does not detach a Musician from a running ensemble.

Current-thread work requires the host's actual file, edit and validation tools. Desktop chat with only the terminal connector needs managed rehearsal for local implementation. Native goal/reset capabilities are checked, not assumed: when current-thread self-clear cannot be verified, save a safe handoff and resume through a supported user or client reset instead. Required independent review remains independent.

> These instruction changes do not by themselves prove token savings or a successful native rehearsal trial.

## Security and privacy

- No account credentials are packaged.
- Separate terminals inherit the local CLI's native account, sandbox and permission prompts.
- The installer backs up any file it would replace and keeps other skills and connector entries.
- This package does not publish itself.

## Package contents

| Path | What it is |
|---|---|
| [`skills/musica-maestro`](skills/musica-maestro) | The portable instructions, 15 reference guides, templates, evals and the deterministic state helper. |
| [`skills/token-optimized-task-loop`](skills/token-optimized-task-loop) | The plain sequential task loop and its progress viewer. |
| [`agents/token-loop-worker.md`](agents/token-loop-worker.md) | The Claude Code task worker. |
| [`install.mjs`](install.mjs) | Installs for one client. |
| [`bridge.mjs`](bridge.mjs) | Manages local coding-agent terminals over MCP. |
| [`receipt.mjs`](receipt.mjs) | Records Claude's native session-start event to verify clear. |
| [`test`](test) | Installer and MCP checks. They use disposable profiles. |

## Development

```sh
npm ci --ignore-scripts
npm test
```

## License and credits

Released under the [MIT License](LICENSE). Created by [Joaquín Sosa](https://joaquinsosa.es).

Further reading: [Codex skills](https://developers.openai.com/codex/skills) · [Claude Code skills](https://code.claude.com/docs/en/skills) · [Claude Desktop local connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) · [GitHub Copilot skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills)
