# Contributing to Field Notes on AI Coding Agents

Thanks for wanting to add a field note. The whole value of this collection is that
every note is grounded in a real incident and written honestly — so the bar is about
authenticity and safety, not polish.

## What a field note looks like

Four small parts:

1. **Title** — short (≤ 8 words), plain, no drama. An observation, not a slogan.
2. **Observation** — one sentence: the pattern to watch for.
3. **From experience** — one or two sentences describing the real incident behind it.
4. **What to do** — the concrete guardrail: what to put in your rules file, or how to act.

See any entry in [`LAWS.md`](./LAWS.md) for the exact shape.

## The bar (please read before submitting)

Every submission must be:

- **Anonymized.** No company, client, person, team, product, or repository names. No
  file paths, URLs, IDs, or secrets — a generic technical anecdote only. If in doubt,
  strip it out.
- **Your own words and your own incident.** Don't paste someone else's writing, and
  don't retell someone else's story as if it were your own. If you're referencing a
  publicly reported incident, cite it as such rather than presenting it as personal
  experience.
- **Backed by a real incident.** "This is best practice" is not enough — there should
  be a concrete thing that happened. No incident, no note.
- **Objective and humble in tone.** A calm observation about current-generation models,
  not a warning in capital letters. These notes describe how things are now and may
  evolve as models improve.
- **Free of secrets, always.** Never include a real credential, key, or token, even as
  an "example."

## How to submit

- **Issue form (easiest):** open a [New field note](./.github/ISSUE_TEMPLATE/new-field-note.yml)
  issue and fill in the four fields. We'll help shape it into a note.
- **Pull request:** add your note to `LAWS.md` in the standard format, mirror it into
  `README.md` and `field-notes.json` (and `llms.txt` if titles change), and check the
  boxes in the PR template. CI runs `tools/check_consistency.py` to verify these four
  surfaces stay in sync automatically. It also flags the places that go stale when a note
  is added: the total quoted in prose, the "notes X to Y" ranges, the dates, and `SOURCES.md`.
- **Dates:** give each note a `recorded` month. If you re-read the sources of a cited note,
  update its `sources_checked` month. Reports that a note no longer holds on a newer model
  are as welcome as new notes.

Prefer not to be named? Say so, and we'll credit the note anonymously.

## Review

Every submission is reviewed before merge — for anonymization, for a real incident, for
tone, and to avoid duplicates. Near-duplicates may be merged into the strongest existing
note. This keeps the collection small and trustworthy; the scarcity is the point. Review
also protects the collection from planted or unsafe "guardrails," so please don't be
surprised if we ask a question or two.

## License

By contributing, you agree that your contribution is licensed under
[CC BY 4.0](./LICENSE), the same as the rest of the project.
