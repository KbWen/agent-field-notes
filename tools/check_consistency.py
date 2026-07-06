#!/usr/bin/env python3
"""Consistency checker for Field Notes on AI Coding Agents.

Verifies that README.md, LAWS.md, field-notes.json, and llms.txt agree on the
set of field notes (same count, same titles, same order, contiguous ids), that
per-note anchors exist in README.md and LAWS.md, and that relative markdown
links in README.md, CONTRIBUTING.md, and llms.txt resolve to real files.

Stdlib only. Run from anywhere; paths are resolved relative to the repo root
(the parent of this file's directory).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

HEADER_RE = re.compile(r"^### Field Note #(\d+) — (.+?)\s*$", re.MULTILINE)
ANCHOR_RE = re.compile(r'<a id="field-note-(\d+)"></a>')
LLMS_BULLET_RE = re.compile(r"^- Field Note #(\d+) — (.+?)\s*$", re.MULTILINE)
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def read_text(path: Path) -> str:
    """Read a file as UTF-8 and normalize CRLF/CR to LF."""
    data = path.read_text(encoding="utf-8")
    return data.replace("\r\n", "\n").replace("\r", "\n")


def norm(title: str) -> str:
    """Normalize whitespace for exact-match comparison across surfaces."""
    return " ".join(title.split())


def parse_markdown_notes(text: str):
    """Return ordered [(id, title), ...] from '### Field Note #N — Title' headers."""
    return [(int(n), norm(t)) for n, t in HEADER_RE.findall(text)]


def parse_anchors(text: str):
    """Return the set of note numbers with a '<a id="field-note-N"></a>' anchor."""
    return {int(n) for n in ANCHOR_RE.findall(text)}


def parse_llms_notes(text: str):
    """Return ordered [(id, title), ...] from llms.txt '- Field Note #N — Title' bullets."""
    return [(int(n), norm(t)) for n, t in LLMS_BULLET_RE.findall(text)]


def parse_json_notes(text: str):
    """Return ordered [(id, title), ...] from field-notes.json, plus parse errors."""
    data = json.loads(text)  # raises JSONDecodeError on malformed JSON
    notes = data.get("notes", [])
    return [(int(n["id"]), norm(n["title"])) for n in notes]


def find_md_links(text: str):
    """Return relative link targets (strip anchors/query) from markdown link syntax."""
    targets = []
    for target in MD_LINK_RE.findall(text):
        target = target.strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = target.split("#", 1)[0].split(" ", 1)[0]
        if target:
            targets.append(target)
    return targets


def main():
    errors = []

    readme = read_text(ROOT / "README.md")
    laws = read_text(ROOT / "LAWS.md")
    llms = read_text(ROOT / "llms.txt")
    contributing = read_text(ROOT / "CONTRIBUTING.md")
    json_text = read_text(ROOT / "field-notes.json")

    try:
        json_notes = parse_json_notes(json_text)
    except json.JSONDecodeError as exc:
        print(f"FAIL: field-notes.json is not valid JSON: {exc}")
        sys.exit(1)

    readme_notes = parse_markdown_notes(readme)
    laws_notes = parse_markdown_notes(laws)
    llms_notes = parse_llms_notes(llms)

    surfaces = {
        "README.md": readme_notes,
        "LAWS.md": laws_notes,
        "field-notes.json": json_notes,
        "llms.txt": llms_notes,
    }

    for name, notes in surfaces.items():
        if not notes:
            errors.append(f"{name}: no field notes parsed (check the format regex)")

    counts = {name: len(notes) for name, notes in surfaces.items()}
    if len(set(counts.values())) > 1:
        errors.append(f"count mismatch across surfaces: {counts}")

    # ids contiguous from 1, using README as the reference order/count.
    reference = readme_notes
    expected_ids = list(range(1, len(reference) + 1))
    actual_ids = [n for n, _ in reference]
    if actual_ids != expected_ids:
        errors.append(
            f"README.md ids not contiguous from 1: got {actual_ids}, expected {expected_ids}"
        )

    # Pairwise comparison of (id, title) order against README as baseline.
    for name, notes in surfaces.items():
        if name == "README.md":
            continue
        if notes != reference:
            errors.append(f"{name} does not match README.md order/ids/titles:")
            max_len = max(len(notes), len(reference))
            for i in range(max_len):
                left = reference[i] if i < len(reference) else None
                right = notes[i] if i < len(notes) else None
                if left != right:
                    errors.append(f"  index {i}: README.md={left!r} vs {name}={right!r}")

    # Anchors in README.md and LAWS.md for every N.
    readme_anchors = parse_anchors(readme)
    laws_anchors = parse_anchors(laws)
    expected_anchor_ids = set(expected_ids)
    missing_readme_anchors = expected_anchor_ids - readme_anchors
    missing_laws_anchors = expected_anchor_ids - laws_anchors
    if missing_readme_anchors:
        errors.append(f"README.md missing anchors for: {sorted(missing_readme_anchors)}")
    if missing_laws_anchors:
        errors.append(f"LAWS.md missing anchors for: {sorted(missing_laws_anchors)}")

    # Relative markdown link targets must exist on disk.
    link_sources = {
        "README.md": readme,
        "CONTRIBUTING.md": contributing,
        "llms.txt": llms,
    }
    for name, text in link_sources.items():
        for target in find_md_links(text):
            resolved = (ROOT / target).resolve()
            if not resolved.exists():
                errors.append(f"{name}: broken relative link -> {target}")

    if errors:
        print("FAIL: consistency check found the following problems:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    print(f"PASS: {len(reference)} field notes consistent across README.md, LAWS.md, "
          f"field-notes.json, and llms.txt; all anchors and relative links resolved.")


if __name__ == "__main__":
    main()
