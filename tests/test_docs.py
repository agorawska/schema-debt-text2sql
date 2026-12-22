"""The generated pages are current, and links in the documentation lead to existing files."""
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools" / "docs"))

import build  # noqa: E402

ELSEWHERE = {"tools/bielik_v3.2_chat_template.jinja",  # a file of another repository
             "tests/expected_results.json"}  # in the source folder of each detector
DOCS = [p for p in REPO.rglob("*.md") if not {".venv", "paper", ".claude", "vendor"} & set(p.relative_to(REPO).parts)]


@pytest.fixture(scope="module")
def pages():
    return build.build()


def test_generated_pages_are_current(pages):
    stale = [p.relative_to(REPO).as_posix() for p, text in pages.items()
             if not p.is_file() or p.read_text(encoding="utf-8") != text]
    assert not stale, f"run tools/docs/build.py: {stale[:5]}"


def test_every_reported_trial_has_a_conversation(pages):
    assert sum(p.name == "conversation.md" for p in pages) == 768


def headings(path):
    text = path.read_text(encoding="utf-8")
    return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in re.findall(r"(?m)^#+ (.+)$", text)}


def test_links_lead_to_existing_files():
    broken, anchors = [], {}
    for page in DOCS:
        text = re.sub(r"(?ms)^(> )?```.*?^(> )?```", "", page.read_text(encoding="utf-8"))
        for target, anchor in re.findall(r"\]\((?!https?:|mailto:)([^)#\s]*)(?:#([^)\s]+))?\)", text):
            file = (page.parent / target).resolve() if target else page
            if not file.exists():
                broken.append(f"{page.relative_to(REPO)}: {target}")
            elif anchor and anchor not in anchors.setdefault(file, headings(file)):
                broken.append(f"{page.relative_to(REPO)}: {target}#{anchor}")
    assert not broken, broken[:10]


def test_paths_in_the_documentation_exist():
    """`analysis/...`, `docs/...` and similar paths in backquotes, outside generated pages."""
    missing = []
    for page in DOCS:
        if page.name == "conversation.md":
            continue
        for path in re.findall(r"`((?:analysis|blind_review|docs|harness|logs|schema_debt|tests|tools)/[\w./-]*)`", page.read_text(encoding="utf-8")):
            if path not in ELSEWHERE and not (REPO / path).exists():
                missing.append(f"{page.relative_to(REPO)}: {path}")
    assert not missing, missing
