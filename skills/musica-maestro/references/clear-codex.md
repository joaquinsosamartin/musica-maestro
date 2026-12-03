# Codex terminal transport and Windows recovery

Load only on Codex hosts, with [clear.md](clear.md).

## Transport

1. Resolve the installed codex executable. Start it with `exec_command`, `tty=true`, the exact workdir, `--no-alt-screen`, `-m MODEL` and one `-c` TOML assignment for `model_reasoning_effort` (transport-appropriate quoting), under the authorized sandbox and profile. Keep the returned PTY `session_id`; the Codex chat ID is a separate value. Wait for the ready composer. Before treating a sign-in screen as an authentication blocker, reconcile the child's workspace and approval profile with the parent (below).
2. Send slash commands through `write_stdin`: the characters, then a separate `\r` to the **same** session (for example `/status`, then `\r`). Read only the Session field with bounded output; never dump the whole status card. Follow terminal updates until the command has executed.
3. Identity for [clear.md](clear.md) rotation is `/status`; the clear is `/clear` then `\r` at the idle composer.

## Windows launch

If PowerShell transport fails before launch with `CreateProcess` / `Access denied (os error 5)`, use `exec_command` with `shell="C:/Windows/System32/cmd.exe"` and `login=false`, the absolute Codex executable directly in `cmd` with its arguments and no nested `cmd /c`. Keep workdir, `tty=true`, `--no-alt-screen`, model and authorized profile; quote paths with spaces for that transport. Observed with Codex CLI 0.172.0; diagnose the current installation rather than assuming the cause.

The `-c` value must arrive as one TOML assignment, for example `model_reasoning_effort="medium"`, with literal quotes and no extra shell-quote layer or backslashes. A harmless argv probe through the same transport verifies it; in the observed CMD transport `-c model_reasoning_effort="medium"` worked and backslashed quotes kept unwanted backslashes. Do not reuse POSIX single quotes unchecked. Read `/status` for model and effort before assignment and after the idle clear proof: a menu correction can be lost on clear when the launch override is malformed. Repair the per-launch arguments and repeat the proof; never change global model settings to fix it.

## Inherited profile and hooks

A child can inherit a different permission profile. Inspect `/status` and `/permissions` before diagnosing tool denial or requesting sign-in. If it differs from an already authorized parent profile, restore only that profile through native controls and verify it in `/status` (an authorized Full Access session should not launch a Workspace/Ask child). This never expands scope: an unauthorized profile is reported, and global config or credentials are not modified.

Launch, hook execution and authentication are separate diagnoses. For `Hook failed`, inspect `/hooks` for the effective event, command, active state and trust; a configuration inventory is not an execution receipt. A denied Store `pwsh` alias can coexist with a working classic PowerShell; probe the executable separately from the hook and label attribution as inference unless a log names the hook. Hook/config edits, ACL changes and disabling hooks need separate authorization; a working shell fallback proves nothing about hook success.

Source: [Codex CLI slash commands](https://developers.openai.com/codex/cli/slash-commands).
