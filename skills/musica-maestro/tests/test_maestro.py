"""Behavioral tests for scripts/maestro.py: one positive and one negative set per use case."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "maestro.py"
SPEC = importlib.util.spec_from_file_location("maestro", SCRIPT)
maestro = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(maestro)

GIT = shutil.which("git") or os.environ.get("MAESTRO_GIT")


def run(*args: str, stdin: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    """Run the CLI the way an agent does and return the completed process."""
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=cwd,
    )


def receipt(process: subprocess.CompletedProcess) -> dict[str, str]:
    """Parse the first output line `status key=value ...` into a dict."""
    line = process.stdout.splitlines()[0]
    status, _, rest = line.partition(" ")
    fields = {"status": status}
    for token in maestro.split_receipt(rest):
        key, _, value = token.partition("=")
        fields[key] = value
    return fields


# --- write-json -----------------------------------------------------------------


def test_write_json_creates_first_revision_and_prints_digest(tmp_path):
    target = tmp_path / "session.json"
    result = run("write-json", str(target), "--expect-rev", "0", stdin=json.dumps({"revision": 1, "a": "é"}))
    assert result.returncode == 0, result.stderr
    fields = receipt(result)
    assert fields["status"] == "ok" and fields["revision"] == "1"
    assert json.loads(target.read_text(encoding="utf-8")) == {"revision": 1, "a": "é"}
    assert not list(tmp_path.glob(".*.tmp"))


def test_write_json_refuses_stale_expected_revision(tmp_path):
    target = tmp_path / "roster.json"
    target.write_text(json.dumps({"revision": 3}), encoding="utf-8")
    result = run("write-json", str(target), "--expect-rev", "2", stdin=json.dumps({"revision": 3}))
    assert result.returncode == maestro.EXIT_REFUSED
    assert receipt(result)["error"] == "conflict" and receipt(result)["live"] == "3"
    assert json.loads(target.read_text(encoding="utf-8")) == {"revision": 3}


def test_write_json_refuses_revision_that_is_not_next(tmp_path):
    target = tmp_path / "roster.json"
    target.write_text(json.dumps({"revision": 3}), encoding="utf-8")
    result = run("write-json", str(target), "--expect-rev", "3", stdin=json.dumps({"revision": 5}))
    assert result.returncode == maestro.EXIT_REFUSED
    assert receipt(result)["error"] == "revision-not-next"


def test_write_json_refuses_invalid_json_and_missing_revision(tmp_path):
    target = tmp_path / "s.json"
    assert run("write-json", str(target), "--expect-rev", "0", stdin="{nope").returncode == maestro.EXIT_REFUSED
    assert run("write-json", str(target), "--expect-rev", "0", stdin="{}").returncode == maestro.EXIT_REFUSED
    assert not target.exists()


# --- get ------------------------------------------------------------------------


def test_get_projects_nested_fields_and_reports_missing(tmp_path):
    target = tmp_path / "s.json"
    target.write_text(json.dumps({"revision": 2, "chat": {"id": "abc"}, "jobs": [{"pid": 7}]}), encoding="utf-8")
    fields = receipt(run("get", str(target), "chat.id", "jobs.0.pid", "nothing.here"))
    assert fields["chat.id"] == '"abc"' and fields["jobs.0.pid"] == "7" and fields["nothing.here"] == "missing"


def test_get_truncates_large_values(tmp_path):
    target = tmp_path / "s.json"
    target.write_text(json.dumps({"big": ["x" * 50] * 100}), encoding="utf-8")
    result = run("get", str(target), "big")
    assert len(result.stdout) < maestro.MAX_FIELD_CHARS + 200
    assert "truncated" in result.stdout


def test_get_refuses_missing_file(tmp_path):
    assert run("get", str(tmp_path / "absent.json"), "a").returncode == maestro.EXIT_REFUSED


# --- assign / titles / resolve ----------------------------------------------------


def make_roster(tmp_path: Path, plans: list[str]) -> Path:
    roster = tmp_path / "roster.json"
    for name in plans:
        (tmp_path / name).write_text("# plan", encoding="utf-8")
        result = run("assign", str(roster), "--plan", str(tmp_path / name), "--description", name.removesuffix(".md"))
        assert result.returncode == 0, result.stdout + result.stderr
    return roster


def test_assign_allocates_ids_and_instruments_in_order(tmp_path):
    roster = make_roster(tmp_path, ["a.md", "b.md"])
    data = json.loads(roster.read_text(encoding="utf-8"))
    assert [m["id"] for m in data["musicians"]] == ["musico#1", "musico#2"]
    assert [m["instrument"] for m in data["musicians"]] == ["Clarinet", "Flute"]
    assert data["revision"] == 2
    assert data["settings"]["executionPolicy"] == "musician-batches-v1"


def test_assign_is_idempotent_for_the_same_canonical_plan(tmp_path):
    roster = make_roster(tmp_path, ["a.md"])
    again = run("assign", str(roster), "--plan", str(tmp_path / "." / "a.md"))
    assert receipt(again)["reused"] == "true" and receipt(again)["id"] == "musico#1"
    assert json.loads(roster.read_text(encoding="utf-8"))["revision"] == 1


def test_assign_cycles_instruments_and_numbers_repeats(tmp_path):
    plans = [f"p{i}.md" for i in range(13)]
    roster = make_roster(tmp_path, plans)
    lines = run("titles", str(roster)).stdout.splitlines()
    assert any(line.startswith("musico#1 Clarinet 1 — p0") for line in lines)
    assert any(line.startswith("musico#13 Clarinet 2 — p12") for line in lines)
    assert any(line.startswith("musico#2 Flute — p1") for line in lines)


def test_assign_keeps_legacy_entries_without_instrument(tmp_path):
    roster = tmp_path / "roster.json"
    roster.write_text(json.dumps({"revision": 4, "musicians": [{"id": "musico#7", "plan": "old.md", "description": "legacy"}]}), encoding="utf-8")
    (tmp_path / "n.md").write_text("x", encoding="utf-8")
    fields = receipt(run("assign", str(roster), "--plan", str(tmp_path / "n.md")))
    assert fields["id"] == "musico#8" and fields["instrument"] == "Clarinet"
    data = json.loads(roster.read_text(encoding="utf-8"))
    assert data["musicians"][0] == {"id": "musico#7", "plan": "old.md", "description": "legacy"}
    assert "settings" not in data


def test_assign_refuses_missing_plan_file(tmp_path):
    result = run("assign", str(tmp_path / "roster.json"), "--plan", str(tmp_path / "ghost.md"))
    assert result.returncode == maestro.EXIT_REFUSED and receipt(result)["error"] == "plan-not-found"


@pytest.mark.parametrize("target, expected", [
    ("musico#2", "musico#2"),
    ("Músico#2", "musico#2"),
    ("clarinete#2", "musico#13"),
    ("CLARINET#1", "musico#1"),
    ("flauta", "musico#2"),
    ("saxo tenor", "musico#3"),
    ("Tenor-Saxophone#1", "musico#3"),
])
def test_resolve_accepts_ids_and_bilingual_aliases(tmp_path, target, expected):
    roster = make_roster(tmp_path, [f"p{i}.md" for i in range(13)])
    assert receipt(run("resolve", str(roster), target))["id"] == expected


@pytest.mark.parametrize("target, error", [
    ("clarinete", "ambiguous"),
    ("musico#99", "not-found"),
    ("violin", "unknown-target"),
    ("clarinet#5", "not-found"),
])
def test_resolve_refuses_ambiguous_or_unknown_targets(tmp_path, target, error):
    roster = make_roster(tmp_path, [f"p{i}.md" for i in range(13)])
    result = run("resolve", str(roster), target)
    assert result.returncode == maestro.EXIT_REFUSED and receipt(result)["error"] == error


def test_resolve_ambiguous_lists_matches(tmp_path):
    roster = make_roster(tmp_path, [f"p{i}.md" for i in range(13)])
    assert receipt(run("resolve", str(roster), "clarinete"))["matches"] == "musico#1,musico#13"


# --- usage ----------------------------------------------------------------------


def test_usage_first_sample_has_no_delta_then_computes_delta(tmp_path):
    ledger = tmp_path / "usage.jsonl"
    first = receipt(run("usage", str(ledger), "--chat", "c1", "--role", "Director", "--uncached", "100", "--cached", "1000", "--output", "10"))
    assert first["first"] == "true" and first["delta_uncached"] == "unknown"
    second = receipt(run("usage", str(ledger), "--chat", "c1", "--role", "Director", "--uncached", "150", "--cached", "1600", "--output", "25"))
    assert (second["delta_uncached"], second["delta_cached"], second["delta_output"]) == ("50", "600", "15")


def test_usage_flags_counter_reset_and_keeps_missing_counters_unknown(tmp_path):
    ledger = tmp_path / "usage.jsonl"
    run("usage", str(ledger), "--chat", "c1", "--role", "M", "--uncached", "100", "--output", "5")
    fields = receipt(run("usage", str(ledger), "--chat", "c1", "--role", "M", "--uncached", "20", "--output", "9"))
    assert fields["reset"] == "true" and fields["delta_uncached"] == "unknown"
    assert fields["delta_output"] == "4" and fields["delta_cached"] == "unknown"


def test_usage_refuses_negative_counter(tmp_path):
    result = run("usage", str(tmp_path / "u.jsonl"), "--chat", "c", "--role", "M", "--uncached", "-1")
    assert result.returncode == maestro.EXIT_REFUSED


def test_usage_summary_sums_per_role_and_separates_generations(tmp_path):
    ledger = tmp_path / "usage.jsonl"
    for chat, gen, value in [("d", "1", 10), ("d", "1", 30), ("m1", "1", 5), ("m1", "1", 15), ("m1", "2", 100), ("m1", "2", 160)]:
        run("usage", str(ledger), "--chat", chat, "--generation", gen, "--role", "Director" if chat == "d" else "Musician", "--uncached", str(value))
    lines = run("usage-summary", str(ledger)).stdout.splitlines()
    assert "role=Director chats=1 generations=1 uncached=20 cached=unknown output=unknown" in lines
    assert "role=Musician chats=1 generations=2 uncached=70 cached=unknown output=unknown" in lines


# --- baseline / ledger / cleanup ----------------------------------------------------


@pytest.fixture
def workspace(tmp_path):
    root = tmp_path / "ws"
    (root / "src").mkdir(parents=True)
    (root / "src" / "keep.cs").write_text("old", encoding="utf-8")
    state = tmp_path / "state"
    state.mkdir()
    return root, state


def generate(root: Path) -> None:
    (root / "bin" / "Debug").mkdir(parents=True)
    (root / "bin" / "Debug" / "app.dll").write_bytes(b"\x00\x01")
    (root / "report.md").write_text("deliverable", encoding="utf-8")


def track(state: Path, root: Path, musician: str = "musico#1") -> None:
    assert run("baseline", str(state), "--musician", musician, "--root", str(root)).returncode == 0
    generate(root)
    assert run("ledger-add", str(state), "--musician", musician, "--root", str(root), "--task", "T1", "--kind", "build", "bin").returncode == 0
    assert run("ledger-add", str(state), "--musician", musician, "--root", str(root), "--task", "T1", "--kind", "deliverable", "report.md").returncode == 0


def test_ledger_add_refuses_preexisting_and_other_musicians_files(workspace):
    root, state = workspace
    run("baseline", str(state), "--musician", "musico#2", "--root", str(root))
    track(state, root)
    pre = receipt(run("ledger-add", str(state), "--musician", "musico#1", "--root", str(root), "--task", "T", "--kind", "temp", "src/keep.cs"))
    assert pre["preexisting"] == "1" and pre["added"] == "0"
    mixed = receipt(run("ledger-add", str(state), "--musician", "musico#2", "--root", str(root), "--task", "T", "--kind", "temp", "report.md"))
    assert mixed["mixed"] == "1" and mixed["added"] == "0"


def test_ledger_add_refreshes_digest_for_sole_owner(workspace):
    root, state = workspace
    track(state, root)
    (root / "report.md").write_text("edited by owner", encoding="utf-8")
    fields = receipt(run("ledger-add", str(state), "--musician", "musico#1", "--root", str(root), "--task", "T2", "--kind", "deliverable", "report.md"))
    assert fields["refreshed"] == "1"
    assert receipt(run("cleanup-plan", str(state), "--musician", "musico#1", "--full"))["eligible"] == "2"


def test_ledger_add_requires_baseline(workspace):
    root, state = workspace
    (root / "x.tmp").write_text("x", encoding="utf-8")
    result = run("ledger-add", str(state), "--musician", "musico#1", "--root", str(root), "--task", "T", "--kind", "temp", "x.tmp")
    assert result.returncode == maestro.EXIT_REFUSED and receipt(result)["error"] == "no-baseline"


def test_ledger_add_refuses_path_outside_root(workspace, tmp_path):
    root, state = workspace
    run("baseline", str(state), "--musician", "musico#1", "--root", str(root))
    outside = tmp_path / "outside.txt"
    outside.write_text("x", encoding="utf-8")
    fields = receipt(run("ledger-add", str(state), "--musician", "musico#1", "--root", str(root), "--task", "T", "--kind", "temp", str(outside)))
    assert fields["outside"] == "1" and fields["added"] == "0"


def test_repeated_baseline_keeps_own_files_owned(workspace):
    root, state = workspace
    track(state, root)
    run("baseline", str(state), "--musician", "musico#1", "--root", str(root))
    plan = receipt(run("cleanup-plan", str(state), "--musician", "musico#1"))
    assert plan["eligible"] == "1"


def test_default_clean_removes_build_output_and_keeps_deliverables(workspace):
    root, state = workspace
    track(state, root)
    plan = receipt(run("cleanup-plan", str(state), "--musician", "musico#1"))
    assert plan["eligible"] == "1"
    applied = receipt(run("cleanup-apply", str(state), "--musician", "musico#1", "--plan-sha", plan["plan_sha"]))
    assert applied["removed"] == "1" and applied["dirs_removed"] == "2"
    assert not (root / "bin").exists()
    assert (root / "report.md").exists() and (root / "src" / "keep.cs").exists()


def test_full_clean_includes_deliverables(workspace):
    root, state = workspace
    track(state, root)
    plan = receipt(run("cleanup-plan", str(state), "--musician", "musico#1", "--full"))
    assert plan["eligible"] == "2"


def test_cleanup_retains_modified_file(workspace):
    root, state = workspace
    track(state, root)
    (root / "bin" / "Debug" / "app.dll").write_bytes(b"changed")
    plan = receipt(run("cleanup-plan", str(state), "--musician", "musico#1"))
    assert plan["eligible"] == "0" and "modified:1" in plan["reasons"]


def test_cleanup_apply_refuses_wrong_plan_digest(workspace):
    root, state = workspace
    track(state, root)
    run("cleanup-plan", str(state), "--musician", "musico#1")
    result = run("cleanup-apply", str(state), "--musician", "musico#1", "--plan-sha", "0" * 16)
    assert result.returncode == maestro.EXIT_REFUSED and (root / "bin" / "Debug" / "app.dll").exists()


def test_cleanup_apply_reverifies_and_never_removes_non_empty_directory(workspace):
    root, state = workspace
    track(state, root)
    plan = receipt(run("cleanup-plan", str(state), "--musician", "musico#1"))
    (root / "bin" / "Debug" / "app.dll").write_bytes(b"changed after plan")
    (root / "bin" / "foreign.txt").write_text("someone else", encoding="utf-8")
    applied = receipt(run("cleanup-apply", str(state), "--musician", "musico#1", "--plan-sha", plan["plan_sha"]))
    assert applied["removed"] == "0" and applied["retained"] == "1"
    assert (root / "bin" / "foreign.txt").exists()


def test_cleanup_retry_after_apply_finds_nothing_left(workspace):
    root, state = workspace
    track(state, root)
    plan = receipt(run("cleanup-plan", str(state), "--musician", "musico#1"))
    run("cleanup-apply", str(state), "--musician", "musico#1", "--plan-sha", plan["plan_sha"])
    again = receipt(run("cleanup-plan", str(state), "--musician", "musico#1"))
    assert again["eligible"] == "0"


@pytest.mark.skipif(not hasattr(os, "link"), reason="hard links unsupported")
def test_cleanup_retains_hard_linked_file(workspace):
    root, state = workspace
    track(state, root)
    os.link(root / "bin" / "Debug" / "app.dll", root / "src" / "alias.dll")
    plan = receipt(run("cleanup-plan", str(state), "--musician", "musico#1"))
    assert plan["eligible"] == "0" and "hardlink:1" in plan["reasons"]


@pytest.mark.skipif(GIT is None, reason="git not available")
def test_cleanup_retains_tracked_file(workspace):
    root, state = workspace
    subprocess.run([GIT, "init", "-q", str(root)], check=True)
    track(state, root)
    subprocess.run([GIT, "-C", str(root), "add", "-f", "bin/Debug/app.dll"], check=True)
    plan = receipt(run("cleanup-plan", str(state), "--musician", "musico#1"))
    assert plan["eligible"] == "0" and "tracked:1" in plan["reasons"]


def test_cleanup_retains_everything_in_git_tree_when_git_is_unavailable(workspace, monkeypatch):
    root, state = workspace
    (root / ".git").mkdir()
    track(state, root)
    monkeypatch.setattr(maestro, "find_git", lambda: None)
    plan_path = maestro.build_cleanup_plan(state, "musico#1", full=False)
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    assert plan["eligible"] == [] and plan["retained"][0]["reason"] == "tracking-unknown"


# --- receipt format -----------------------------------------------------------------


def test_receipt_quotes_values_with_spaces():
    line = maestro.format_receipt("ok", title="Clarinet — a b", n=1)
    assert line == 'ok title="Clarinet — a b" n=1'
    assert dict(t.split("=", 1) for t in maestro.split_receipt(line[3:]))["title"] == "Clarinet — a b"
