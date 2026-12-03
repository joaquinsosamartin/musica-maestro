"""Structural guards: links resolve, routes stay within their byte budget, helper commands exist."""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent
DOCS = [SKILL / "SKILL.md", *sorted((SKILL / "references").glob("*.md"))]
LINK = re.compile(r"\]\((?!https?:)([^)#\s]+\.md)?(#[^)\s]+)?\)")
SPEC = importlib.util.spec_from_file_location("maestro", SKILL / "scripts" / "maestro.py")
maestro = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(maestro)

# Bytes an agent loads for a route (SKILL.md plus the files that route names).
ROUTE_BUDGETS = {
    "rehearsal here": (["SKILL.md", "references/rehearsal.md"], 14_000),
    "rehearsal managed": (["SKILL.md", "references/rehearsal.md", "references/rehearsal-managed.md", "references/providers.md"], 26_000),
    "director start": (["SKILL.md", "references/director.md", "references/register.md"], 20_000),
    "director watch": (["references/watch.md"], 4_000),
}


def anchor(heading: str) -> str:
    text = heading.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return "#" + re.sub(r"\s", "-", text)


def anchors(path: Path) -> set[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return {anchor(line.lstrip("#")) for line in lines if line.startswith("#")}


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.name)
def test_every_relative_link_and_anchor_resolves(doc):
    for target, fragment in LINK.findall(doc.read_text(encoding="utf-8")):
        if not target and not fragment:
            continue
        resolved = (doc.parent / target) if target else doc
        assert resolved.is_file(), f"{doc.name} links missing {target}"
        if fragment:
            assert fragment in anchors(resolved), f"{doc.name} links missing anchor {target}{fragment}"


def test_no_document_mentions_the_removed_supervision_file():
    for doc in DOCS:
        assert "supervision.md" not in doc.read_text(encoding="utf-8"), doc.name


@pytest.mark.parametrize("route", ROUTE_BUDGETS)
def test_route_stays_within_byte_budget(route):
    files, budget = ROUTE_BUDGETS[route]
    size = sum((SKILL / name).stat().st_size for name in files)
    assert size <= budget, f"{route} loads {size} bytes, budget {budget}"


def test_every_helper_command_named_in_docs_exists():
    parser_commands = set(maestro.build_parser()._subparsers._group_actions[0].choices)
    named = set()
    for doc in DOCS:
        named |= set(re.findall(r"maestro\.py (?:<command> )?([a-z][a-z-]+)", doc.read_text(encoding="utf-8")))
    named.discard("command")
    assert named, "docs name no helper command"
    assert named <= parser_commands, named - parser_commands
