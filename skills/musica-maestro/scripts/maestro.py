#!/usr/bin/env python3
"""Deterministic state bookkeeping for the musica-maestro skill.

Each command prints one receipt line, `status key=value ...`, so an agent learns the
result without reading the file it changed. Exit codes: 0 ok, 2 usage error,
3 refused (the caller must decide), 4 verification failed after a write.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import unicodedata
from datetime import UTC, datetime
from pathlib import Path

EXIT_REFUSED = 3
EXIT_VERIFY_FAILED = 4
MAX_FIELD_CHARS = 400
GIT_ARG_CHUNK = 200
FILE_ATTRIBUTE_REPARSE_POINT = 0x400
ROSTER_SCHEMA = "musica-maestro-roster-v1"
NEW_ROSTER_POLICY = "musician-batches-v1"

INSTRUMENTS = [
    "Clarinet", "Flute", "Tenor Saxophone", "Alto Saxophone", "Baritone Saxophone", "Trumpet",
    "Trombone", "French Horn", "Oboe", "Bassoon", "Euphonium", "Tuba",
]
SPANISH_NAMES = {
    "Clarinet": "clarinete", "Flute": "flauta", "Tenor Saxophone": "saxo tenor",
    "Alto Saxophone": "saxo alto", "Baritone Saxophone": "saxo baritono", "Trumpet": "trompeta",
    "Trombone": "trombon", "French Horn": "trompa", "Oboe": "oboe", "Bassoon": "fagot",
    "Euphonium": "bombardino", "Tuba": "tuba",
}
DEFAULT_CLEAN_KINDS = frozenset({"temp", "test-result", "build"})
KINDS = DEFAULT_CLEAN_KINDS | {"deliverable", "plan", "document", "handoff"}


class Refusal(Exception):
    """A condition the caller must resolve; carries the receipt fields to print."""

    def __init__(self, error: str, **fields: object) -> None:
        super().__init__(error)
        self.fields = {"error": error, **fields}


class VerificationFailure(Refusal):
    """A write whose readback does not match what was written."""


# --- receipts ---------------------------------------------------------------------


def format_value(value: object) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    if text == "" or any(ch.isspace() or ch in '"=' for ch in text):
        return json.dumps(text, ensure_ascii=False)
    return text


def format_receipt(status: str, **fields: object) -> str:
    parts = [status] + [f"{key}={format_value(value)}" for key, value in fields.items()]
    return " ".join(parts)


def split_receipt(text: str) -> list[str]:
    """Split `k=v k2="quoted value"` into `k=v` tokens with quoted values decoded."""
    decoder = json.JSONDecoder()
    tokens, index = [], 0
    while index < len(text):
        if text[index] == " ":
            index += 1
            continue
        equals = text.index("=", index)
        key = text[index:equals]
        if equals + 1 < len(text) and text[equals + 1] == '"':
            value, end = decoder.raw_decode(text, equals + 1)
        else:
            end = text.find(" ", equals + 1)
            end = len(text) if end == -1 else end
            value = text[equals + 1:end]
        tokens.append(f"{key}={value}")
        index = end
    return tokens


def now_utc() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


# --- json state -------------------------------------------------------------------


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Refusal("not-found", path=str(path)) from None
    except json.JSONDecodeError:
        raise Refusal("invalid-json", path=str(path)) from None
    if not isinstance(data, dict):
        raise Refusal("not-an-object", path=str(path))
    return data


def write_json(path: Path, data: dict, expect_rev: int) -> dict:
    """Atomically replace `path` with `data` when `expect_rev` is the live revision."""
    revision = data.get("revision")
    if not isinstance(revision, int) or isinstance(revision, bool):
        raise Refusal("missing-revision")
    live = load_json(path).get("revision", 0) if path.exists() else 0
    if live != expect_rev:
        raise Refusal("conflict", live=live, expected=expect_rev)
    if revision != live + 1:
        raise Refusal("revision-not-next", live=live, given=revision)
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temporary.open("wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)
    expected = hashlib.sha256(payload).hexdigest()
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise VerificationFailure("readback-mismatch", path=str(path))
    return {"path": str(path), "revision": revision, "sha256": expected[:16], "bytes": len(payload)}


def project(data: object, dotted: str) -> object:
    current = data
    for part in dotted.split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
        elif isinstance(current, list) and part.isdigit() and int(part) < len(current):
            current = current[int(part)]
        else:
            return "missing"
    text = json.dumps(current, ensure_ascii=False)
    if len(text) > MAX_FIELD_CHARS:
        return f"{text[:MAX_FIELD_CHARS]}... truncated, {len(text)} chars; use a narrower path"
    return text


# --- roster -----------------------------------------------------------------------


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(plain.casefold().replace("-", " ").replace("_", " ").split())


ALIASES = {normalize(name): name for name in INSTRUMENTS} | {normalize(es): en for en, es in SPANISH_NAMES.items()}


def canonical(path: str) -> str:
    return os.path.normcase(os.path.abspath(path))


def load_roster(path: Path) -> dict:
    if path.exists():
        return load_json(path)
    return {"schema": ROSTER_SCHEMA, "revision": 0, "settings": {"executionPolicy": NEW_ROSTER_POLICY}, "musicians": []}


def titles(roster: dict) -> dict[str, str]:
    musicians = roster.get("musicians", [])
    counts: dict[str, int] = {}
    for musician in musicians:
        if musician.get("instrument"):
            counts[musician["instrument"]] = counts.get(musician["instrument"], 0) + 1
    result = {}
    for musician in musicians:
        description = musician.get("description") or Path(musician.get("plan", musician["id"])).stem
        instrument = musician.get("instrument")
        if not instrument:
            result[musician["id"]] = musician.get("title") or description
            continue
        occurrence = musician.get("occurrence", 1)
        numbered = counts[instrument] > 1 or occurrence > 1
        label = f"{instrument} {occurrence}" if numbered else instrument
        result[musician["id"]] = f"{label} — {description}"
    return result


def musician_number(identifier: str) -> int:
    prefix, _, number = identifier.partition("#")
    return int(number) if prefix == "musico" and number.isdigit() else 0


def assign(roster_path: Path, plan: str, description: str | None) -> dict:
    if not Path(plan).is_file():
        raise Refusal("plan-not-found", plan=plan)
    roster = load_roster(roster_path)
    musicians = roster.setdefault("musicians", [])
    key = canonical(plan)
    for musician in musicians:
        if canonical(musician.get("plan", "")) == key:
            return {"reused": "true", "id": musician["id"], "instrument": musician.get("instrument", "none"),
                    "title": titles(roster)[musician["id"]], "revision": roster.get("revision", 0)}
    identifier = f"musico#{max((musician_number(m['id']) for m in musicians), default=0) + 1}"
    with_instrument = [m for m in musicians if m.get("instrument")]
    instrument = INSTRUMENTS[len(with_instrument) % len(INSTRUMENTS)]
    occurrence = sum(1 for m in with_instrument if m["instrument"] == instrument) + 1
    entry = {"id": identifier, "plan": os.path.abspath(plan), "instrument": instrument,
             "occurrence": occurrence, "registeredAtUtc": now_utc()}
    if description:
        entry["description"] = description
    musicians.append(entry)
    live = roster.get("revision", 0)
    roster["revision"] = live + 1
    written = write_json(roster_path, roster, live)
    return {"reused": "false", "id": identifier, "instrument": instrument, "occurrence": occurrence,
            "title": titles(roster)[identifier], "revision": written["revision"], "sha256": written["sha256"]}


def resolve(roster_path: Path, target: str) -> dict:
    roster = load_json(roster_path)
    musicians = roster.get("musicians", [])
    names = titles(roster)
    text = normalize(target)
    if text.startswith("musico#"):
        identifier = "musico#" + text.removeprefix("musico#").strip()
        for musician in musicians:
            if musician["id"] == identifier:
                return {"id": identifier, "title": names[identifier]}
        raise Refusal("not-found", target=target, available=",".join(m["id"] for m in musicians) or "none")
    name, _, number = text.partition("#")
    instrument = ALIASES.get(name.strip())
    if instrument is None or (number and not number.strip().isdigit()):
        raise Refusal("unknown-target", target=target)
    candidates = [m for m in musicians if m.get("instrument") == instrument]
    if number:
        candidates = [m for m in candidates if m.get("occurrence", 1) == int(number)]
    if not candidates:
        raise Refusal("not-found", target=target, available=",".join(m["id"] for m in musicians) or "none")
    if len(candidates) > 1:
        raise Refusal("ambiguous", target=target, matches=",".join(m["id"] for m in candidates))
    return {"id": candidates[0]["id"], "title": names[candidates[0]["id"]]}


# --- usage ------------------------------------------------------------------------

COUNTERS = ("uncached", "cached", "output")


def read_samples(ledger: Path) -> list[dict]:
    if not ledger.exists():
        return []
    return [json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines() if line.strip()]


def record_usage(ledger: Path, sample: dict) -> dict:
    for name in COUNTERS:
        if sample.get(name) is not None and sample[name] < 0:
            raise Refusal("negative-counter", counter=name)
    samples = read_samples(ledger)
    previous = next((s for s in reversed(samples)
                     if s["chat"] == sample["chat"] and s.get("generation") == sample.get("generation")), None)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(sample, ensure_ascii=False) + "\n")
    fields: dict[str, object] = {"chat": sample["chat"], "role": sample["role"], "samples": len(samples) + 1}
    if previous is None:
        fields["first"] = "true"
    reset = False
    for name in COUNTERS:
        before, after = (previous or {}).get(name), sample.get(name)
        if before is None or after is None:
            fields[f"delta_{name}"] = "unknown"
        elif after < before:
            reset = True
            fields[f"delta_{name}"] = "unknown"
        else:
            fields[f"delta_{name}"] = after - before
    if reset:
        fields["reset"] = "true"
    fields["context_pct"] = sample.get("contextPct", "unknown")
    return fields


def usage_summary(ledger: Path) -> list[str]:
    spans: dict[tuple[str, str | None], tuple[dict, dict]] = {}
    for sample in read_samples(ledger):
        key = (sample["chat"], sample.get("generation"))
        first = spans.get(key, (sample, sample))[0]
        spans[key] = (first, sample)
    roles: dict[str, dict] = {}
    for (chat, _generation), (first, last) in spans.items():
        totals = roles.setdefault(last["role"], {"chats": set(), "spans": 0, **{name: None for name in COUNTERS}})
        totals["chats"].add(chat)
        totals["spans"] += 1
        for name in COUNTERS:
            if first.get(name) is not None and last.get(name) is not None and last[name] >= first[name]:
                totals[name] = (totals[name] or 0) + last[name] - first[name]
    lines = []
    for role, totals in sorted(roles.items()):
        values = " ".join(f"{name}={'unknown' if totals[name] is None else totals[name]}" for name in COUNTERS)
        lines.append(f"role={role} chats={len(totals['chats'])} generations={totals['spans']} {values}")
    return lines


# --- artifact ownership -------------------------------------------------------------


def slug(musician: str) -> str:
    return "".join(ch if ch.isalnum() else "-" for ch in musician)


def root_key(root: Path) -> str:
    return hashlib.sha256(canonical(str(root)).encode("utf-8")).hexdigest()[:12]


def baseline_path(state: Path, musician: str, root: Path) -> Path:
    return state / f"baseline-{slug(musician)}-{root_key(root)}.json"


def ledger_path(state: Path, musician: str) -> Path:
    return state / f"ledger-{slug(musician)}.json"


def load_ledger(state: Path, musician: str) -> dict:
    path = ledger_path(state, musician)
    return load_json(path) if path.exists() else {"musician": musician, "roots": {}}


def save_plain_json(path: Path, data: dict) -> None:
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def walk_relative(root: Path) -> set[str]:
    found = set()
    for directory, subdirectories, files in os.walk(root, followlinks=False):
        relative = Path(directory).relative_to(root)
        for name in subdirectories + files:
            found.add((relative / name).as_posix())
    return found


def owned_paths(ledger: dict, root: Path) -> set[str]:
    entry = ledger["roots"].get(canonical(str(root)), {})
    return {path for path, item in entry.get("files", {}).items() if not item.get("removedAtUtc")} | set(entry.get("dirs", []))


def take_baseline(state: Path, musician: str, root: Path) -> dict:
    if not root.is_dir():
        raise Refusal("root-not-found", root=str(root))
    state.mkdir(parents=True, exist_ok=True)
    path = baseline_path(state, musician, root)
    previous = set(load_json(path)["paths"]) if path.exists() else set()
    current = walk_relative(root) - owned_paths(load_ledger(state, musician), root)
    paths = sorted(previous | current)
    save_plain_json(path, {"root": os.path.abspath(root), "updatedAtUtc": now_utc(), "paths": paths})
    return {"paths": len(paths), "added": len(current - previous), "file": str(path)}


def other_owners(state: Path, musician: str, root: Path) -> set[str]:
    owned: set[str] = set()
    for path in state.glob("ledger-*.json"):
        if path.name == ledger_path(state, musician).name:
            continue
        owned |= owned_paths(load_json(path), root)
    return owned


def inside(root: Path, candidate: Path) -> bool:
    try:
        return os.path.commonpath([canonical(str(root)), canonical(str(candidate))]) == canonical(str(root))
    except ValueError:
        return False


def add_to_ledger(state: Path, musician: str, root: Path, task: str, kind: str, targets: list[str]) -> dict:
    root = Path(os.path.abspath(root))
    base = baseline_path(state, musician, root)
    if not base.exists():
        raise Refusal("no-baseline", root=str(root))
    baseline = set(load_json(base)["paths"])
    others = other_owners(state, musician, root)
    ledger = load_ledger(state, musician)
    entry = ledger["roots"].setdefault(canonical(str(root)), {"root": str(root), "files": {}, "dirs": []})
    counts = {"added": 0, "refreshed": 0, "preexisting": 0, "mixed": 0, "outside": 0, "missing": 0, "links": 0}
    files: list[Path] = []
    for target in targets:
        path = Path(target) if os.path.isabs(target) else root / target
        path = Path(os.path.abspath(path))
        if not inside(root, path) or path == root:
            counts["outside"] += 1
        elif path.is_symlink():
            counts["links"] += 1
        elif path.is_dir():
            for directory, subdirectories, names in os.walk(path, followlinks=False):
                relative = Path(directory).relative_to(root).as_posix()
                if relative not in baseline and relative not in others and relative not in entry["dirs"]:
                    entry["dirs"].append(relative)
                files.extend(Path(directory) / name for name in names)
                subdirectories[:] = [d for d in subdirectories if not (Path(directory) / d).is_symlink()]
        elif path.is_file():
            files.append(path)
        else:
            counts["missing"] += 1
    for path in files:
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            counts["links"] += 1
        elif relative in baseline:
            counts["preexisting"] += 1
        elif relative in others:
            counts["mixed"] += 1
        else:
            known = relative in entry["files"] and not entry["files"][relative].get("removedAtUtc")
            counts["refreshed" if known else "added"] += 1
            entry["files"][relative] = {"kind": kind, "task": task, "size": path.stat().st_size,
                                        "sha256": sha256_file(path), "recordedAtUtc": now_utc()}
    state.mkdir(parents=True, exist_ok=True)
    save_plain_json(ledger_path(state, musician), ledger)
    return counts


def find_git() -> str | None:
    return os.environ.get("MAESTRO_GIT") or shutil.which("git")


def in_git_tree(root: Path) -> bool:
    return any((directory / ".git").exists() for directory in [root, *root.parents])


def tracked_paths(root: Path, relatives: list[str]) -> set[str] | None:
    """Return the tracked subset, or None when tracking cannot be determined."""
    if not relatives or not in_git_tree(root):
        return set()
    git = find_git()
    if git is None:
        return None
    tracked: set[str] = set()
    for start in range(0, len(relatives), GIT_ARG_CHUNK):
        chunk = relatives[start:start + GIT_ARG_CHUNK]
        result = subprocess.run([git, "-C", str(root), "ls-files", "-z", "--", *chunk], capture_output=True)
        if result.returncode != 0:
            return None
        tracked |= {item.decode("utf-8") for item in result.stdout.split(b"\0") if item}
    return tracked


def is_reparse(path: Path) -> bool:
    info = os.lstat(path)
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & FILE_ATTRIBUTE_REPARSE_POINT)


def file_problem(root: Path, relative: str, item: dict, baseline: set[str], others: set[str]) -> str | None:
    """Return why a recorded file must be retained, or None when it is safe to delete."""
    parts = Path(relative).parts
    if ".git" in parts:
        return "git-metadata"
    if relative in baseline:
        return "preexisting"
    if relative in others:
        return "mixed"
    path = root
    for part in parts:
        path = path / part
        if not os.path.lexists(path):
            return "absent"
        if is_reparse(path):
            return "reparse"
    info = os.lstat(path)
    if not stat.S_ISREG(info.st_mode):
        return "not-a-file"
    if info.st_nlink > 1:
        return "hardlink"
    if sha256_file(path) != item["sha256"]:
        return "modified"
    return None


def build_cleanup_plan(state: Path, musician: str, full: bool) -> Path:
    ledger = load_ledger(state, musician)
    plan = {"musician": musician, "full": full, "createdAtUtc": now_utc(),
            "eligible": [], "dirs": [], "retained": [], "alreadyAbsent": [], "outOfScope": 0}
    for entry in ledger["roots"].values():
        root = Path(entry["root"])
        base = baseline_path(state, musician, root)
        baseline = set(load_json(base)["paths"]) if base.exists() else set()
        others = other_owners(state, musician, root)
        candidates = []
        for relative, item in sorted(entry["files"].items()):
            if item.get("removedAtUtc"):
                continue
            if not full and item["kind"] not in DEFAULT_CLEAN_KINDS:
                plan["outOfScope"] += 1
                continue
            problem = file_problem(root, relative, item, baseline, others)
            if problem == "absent":
                plan["alreadyAbsent"].append({"root": str(root), "path": relative})
            elif problem:
                plan["retained"].append({"root": str(root), "path": relative, "reason": problem})
            else:
                candidates.append((relative, item))
        tracked = tracked_paths(root, [relative for relative, _ in candidates])
        for relative, item in candidates:
            if tracked is None:
                plan["retained"].append({"root": str(root), "path": relative, "reason": "tracking-unknown"})
            elif relative in tracked:
                plan["retained"].append({"root": str(root), "path": relative, "reason": "tracked"})
            else:
                plan["eligible"].append({"root": str(root), "path": relative, "sha256": item["sha256"]})
        for relative in sorted(entry["dirs"], key=lambda d: d.count("/"), reverse=True):
            plan["dirs"].append({"root": str(root), "path": relative})
    path = state / f"cleanup-plan-{slug(musician)}.json"
    save_plain_json(path, plan)
    return path


def reasons(entries: list[dict]) -> str:
    counts: dict[str, int] = {}
    for entry in entries:
        counts[entry["reason"]] = counts.get(entry["reason"], 0) + 1
    return ",".join(f"{reason}:{count}" for reason, count in sorted(counts.items())) or "none"


def apply_cleanup(state: Path, musician: str, plan_sha: str) -> dict:
    path = state / f"cleanup-plan-{slug(musician)}.json"
    if not path.exists():
        raise Refusal("no-plan")
    if len(plan_sha) < 12 or not sha256_file(path).startswith(plan_sha):
        raise Refusal("plan-digest-mismatch")
    plan = load_json(path)
    ledger = load_ledger(state, musician)
    result = {"removed": [], "retained": [], "failed": [], "alreadyAbsent": [], "dirsRemoved": [], "dirsKept": []}
    for candidate in plan["eligible"]:
        root = Path(candidate["root"])
        entry = ledger["roots"][canonical(str(root))]
        item = entry["files"][candidate["path"]]
        base = baseline_path(state, musician, root)
        baseline = set(load_json(base)["paths"]) if base.exists() else set()
        problem = file_problem(root, candidate["path"], item, baseline, other_owners(state, musician, root))
        if problem == "absent":
            result["alreadyAbsent"].append(candidate["path"])
            continue
        if problem or item["sha256"] != candidate["sha256"]:
            result["retained"].append({"path": candidate["path"], "reason": problem or "changed-since-plan"})
            continue
        target = root / candidate["path"]
        try:
            os.remove(target)
        except OSError as error:
            result["failed"].append({"path": candidate["path"], "error": type(error).__name__})
            continue
        if os.path.lexists(target):
            result["failed"].append({"path": candidate["path"], "error": "still-present"})
            continue
        item["removedAtUtc"] = now_utc()
        result["removed"].append(candidate["path"])
    for directory in plan["dirs"]:
        target = Path(directory["root"]) / directory["path"]
        if not os.path.lexists(target) or is_reparse(target) or any(target.iterdir()):
            result["dirsKept"].append(directory["path"])
            continue
        try:
            os.rmdir(target)
            result["dirsRemoved"].append(directory["path"])
        except OSError:
            result["dirsKept"].append(directory["path"])
    for root_entry in ledger["roots"].values():
        root_entry["dirs"] = [d for d in root_entry["dirs"] if d not in result["dirsRemoved"]]
    save_plain_json(ledger_path(state, musician), ledger)
    receipt_path = state / f"cleanup-result-{slug(musician)}.json"
    save_plain_json(receipt_path, {"musician": musician, "appliedAtUtc": now_utc(), **result})
    return {"removed": len(result["removed"]), "retained": len(result["retained"]), "failed": len(result["failed"]),
            "already_absent": len(result["alreadyAbsent"]), "dirs_removed": len(result["dirsRemoved"]),
            "dirs_kept": len(result["dirsKept"]), "result": str(receipt_path)}


# --- command line -----------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="maestro.py", description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)

    command = commands.add_parser("write-json", help="atomic, revision-checked JSON write from stdin")
    command.add_argument("path", type=Path)
    command.add_argument("--expect-rev", type=int, required=True, help="live revision; 0 for a new file")

    command = commands.add_parser("get", help="print selected dotted fields")
    command.add_argument("path", type=Path)
    command.add_argument("fields", nargs="+")

    command = commands.add_parser("assign", help="register a plan's Musician (idempotent)")
    command.add_argument("roster", type=Path)
    command.add_argument("--plan", required=True)
    command.add_argument("--description")

    command = commands.add_parser("resolve", help="resolve an ID or instrument alias")
    command.add_argument("roster", type=Path)
    command.add_argument("target")

    command = commands.add_parser("titles", help="print current display titles")
    command.add_argument("roster", type=Path)

    command = commands.add_parser("usage", help="record a usage sample and print its delta")
    command.add_argument("ledger", type=Path)
    command.add_argument("--chat", required=True)
    command.add_argument("--role", required=True)
    command.add_argument("--generation")
    for name in COUNTERS:
        command.add_argument(f"--{name}", type=int)
    command.add_argument("--context-pct", type=float)
    command.add_argument("--source")

    command = commands.add_parser("usage-summary", help="per-role totals")
    command.add_argument("ledger", type=Path)

    command = commands.add_parser("baseline", help="record pre-existing paths under a root")
    command.add_argument("state", type=Path)
    command.add_argument("--musician", required=True)
    command.add_argument("--root", type=Path, required=True)

    command = commands.add_parser("ledger-add", help="record files a Musician created")
    command.add_argument("state", type=Path)
    command.add_argument("--musician", required=True)
    command.add_argument("--root", type=Path, required=True)
    command.add_argument("--task", required=True)
    command.add_argument("--kind", required=True, choices=sorted(KINDS))
    command.add_argument("paths", nargs="+")

    command = commands.add_parser("cleanup-plan", help="write a verified deletion plan")
    command.add_argument("state", type=Path)
    command.add_argument("--musician", required=True)
    command.add_argument("--full", action="store_true")

    command = commands.add_parser("cleanup-apply", help="apply a confirmed deletion plan")
    command.add_argument("state", type=Path)
    command.add_argument("--musician", required=True)
    command.add_argument("--plan-sha", required=True)
    return parser


def run(arguments: argparse.Namespace) -> int:
    command = arguments.command
    if command == "write-json":
        try:
            data = json.loads(sys.stdin.read())
        except json.JSONDecodeError:
            raise Refusal("invalid-json", source="stdin") from None
        if not isinstance(data, dict):
            raise Refusal("not-an-object", source="stdin")
        print(format_receipt("ok", **write_json(arguments.path, data, arguments.expect_rev)))
    elif command == "get":
        data = load_json(arguments.path)
        print(format_receipt("ok", **{field: project(data, field) for field in arguments.fields}))
    elif command == "assign":
        print(format_receipt("ok", **assign(arguments.roster, arguments.plan, arguments.description)))
    elif command == "resolve":
        print(format_receipt("ok", **resolve(arguments.roster, arguments.target)))
    elif command == "titles":
        for identifier, title in titles(load_json(arguments.roster)).items():
            print(f"{identifier} {title}")
    elif command == "usage":
        sample = {"observedAtUtc": now_utc(), "chat": arguments.chat, "role": arguments.role,
                  "generation": arguments.generation, "contextPct": arguments.context_pct, "source": arguments.source,
                  **{name: getattr(arguments, name) for name in COUNTERS}}
        print(format_receipt("ok", **record_usage(arguments.ledger, sample)))
    elif command == "usage-summary":
        lines = usage_summary(arguments.ledger)
        print(format_receipt("ok", roles=len(lines)))
        print("\n".join(lines))
    elif command == "baseline":
        print(format_receipt("ok", **take_baseline(arguments.state, arguments.musician, Path(os.path.abspath(arguments.root)))))
    elif command == "ledger-add":
        counts = add_to_ledger(arguments.state, arguments.musician, arguments.root, arguments.task, arguments.kind, arguments.paths)
        print(format_receipt("ok", **counts))
    elif command == "cleanup-plan":
        path = build_cleanup_plan(arguments.state, arguments.musician, arguments.full)
        plan = load_json(path)
        print(format_receipt("ok", eligible=len(plan["eligible"]), retained=len(plan["retained"]),
                             already_absent=len(plan["alreadyAbsent"]), out_of_scope=plan["outOfScope"],
                             dirs=len(plan["dirs"]), reasons=reasons(plan["retained"]),
                             plan=str(path), plan_sha=sha256_file(path)[:16]))
    elif command == "cleanup-apply":
        print(format_receipt("ok", **apply_cleanup(arguments.state, arguments.musician, arguments.plan_sha)))
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    arguments = build_parser().parse_args(argv)
    try:
        return run(arguments)
    except VerificationFailure as failure:
        print(format_receipt("failed", **failure.fields))
        return EXIT_VERIFY_FAILED
    except Refusal as refusal:
        print(format_receipt("refused", **refusal.fields))
        return EXIT_REFUSED


if __name__ == "__main__":
    sys.exit(main())
