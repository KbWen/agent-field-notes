#!/usr/bin/env python3
"""Consistency checker for Field Notes on AI Coding Agents.

Verifies that README.md, LAWS.md, field-notes.json, and llms.txt agree on the
set of field notes (same count, same titles, same order, contiguous ids), that
per-note anchors exist in README.md and LAWS.md, and that relative markdown
links in README.md, README.zh-TW.md, CONTRIBUTING.md, and llms.txt resolve to
real files. It also catches facts that go stale when a note is added: the note
count quoted in prose, the "notes X to Y" ranges that separate our own incidents
from cited ones, the recorded and sources-checked dates, and cited sources
missing from a surface.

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
DATE_RE = re.compile(r"\d{4}-(?:0[1-9]|1[0-2])")
# Prose that quotes the total, e.g. "32 notes", "32 field notes", "32 則筆記".
COUNT_RE = re.compile(r"(?<![#\d])\b(\d+) (?:(?:field )?notes\b|observations\b|則筆記)")
# Prose that quotes provenance, e.g. "notes 16 to 21 and 28 to 32".
RANGE_RE = re.compile(r"\bnotes (\d+(?: to \d+)?(?:(?:, | and )\d+(?: to \d+)?)*)", re.IGNORECASE)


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


def format_ranges(ids, pair="{} to {}", joiner=" and "):
    """[1, 2, 3, 7, 8] -> '1 to 3 and 7 to 8'."""
    runs = []
    for i in ids:
        if runs and i == runs[-1][1] + 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    return joiner.join(pair.format(a, b) if a != b else str(a) for a, b in runs)


def check_dates(note, texts):
    """Every note needs a recorded date; cited notes also need a sources_checked date."""
    recorded, checked = note.get("recorded"), note.get("sources_checked")
    if not DATE_RE.fullmatch(recorded or ""):
        return [f"field-notes.json: note {note['id']} needs recorded as YYYY-MM"]
    if bool(note.get("sources")) != bool(DATE_RE.fullmatch(checked or "")):
        return [f"field-notes.json: note {note['id']} needs sources_checked (YYYY-MM) "
                f"exactly when it cites sources"]
    line = f"*Recorded:* {recorded}" + (f" · *Sources checked:* {checked}" if checked else "")
    errors = []
    for name in ("README.md", "LAWS.md"):
        section = texts[name].partition(f'<a id="field-note-{note["id"]}"></a>')[2]
        section = section.partition('<a id="field-note-')[0]
        if line not in section.splitlines():
            errors.append(f"{name}: note {note['id']} should have the line {line!r}")
    return errors


def check_prose_facts(texts, json_data):
    """Check quoted counts, provenance ranges, and sources against field-notes.json."""
    errors = []
    notes = json_data["notes"]
    cited = [n["id"] for n in notes if n.get("sources")]
    own = [n["id"] for n in notes if not n.get("sources")]
    allowed = {format_ranges(own), format_ranges(cited)}

    for name, text in texts.items():
        flat = " ".join(text.split())
        counts = [int(c) for c in COUNT_RE.findall(flat)]
        if not counts and name != "SOURCES.md":
            errors.append(f"{name}: no note count found in prose (check COUNT_RE)")
        for count in counts:
            if count != len(notes):
                errors.append(f"{name}: prose says {count} notes, expected {len(notes)}")
        if name == "README.zh-TW.md":
            expected = format_ranges(cited, "第 {} 到 {} 則", "與")
            if expected not in flat:
                errors.append(f"{name}: missing provenance range {expected!r}")
            continue
        ranges = RANGE_RE.findall(flat)
        for found in ranges:
            if found not in allowed:
                errors.append(f"{name}: stale range 'notes {found}', expected one of {sorted(allowed)}")
        for expected in allowed - set(ranges):
            errors.append(f"{name}: missing provenance range 'notes {expected}'")

    for note in notes:
        errors.extend(check_dates(note, texts))
        for url in note.get("sources", []):
            for name in ("README.md", "LAWS.md", "SOURCES.md"):
                if url not in texts[name]:
                    errors.append(f"{name}: missing source for note {note['id']}: {url}")
    return errors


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
    readme_zh = read_text(ROOT / "README.zh-TW.md")
    sources = read_text(ROOT / "SOURCES.md")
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

    errors.extend(check_prose_facts(
        {
            "README.md": readme,
            "README.zh-TW.md": readme_zh,
            "LAWS.md": laws,
            "SOURCES.md": sources,
            "llms.txt": llms,
        },
        json.loads(json_text),
    ))

    # Relative markdown link targets must exist on disk.
    link_sources = {
        "README.md": readme,
        "README.zh-TW.md": readme_zh,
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
          f"field-notes.json, and llms.txt; anchors, relative links, counts, provenance "
          f"ranges, dates, and cited sources all check out.")


if __name__ == "__main__":
    main()
