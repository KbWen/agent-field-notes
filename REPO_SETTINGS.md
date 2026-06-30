# Repo settings to apply at publish time

These are **not** applied automatically. Apply them on GitHub (web UI or `gh`) after the
repo is created. They serve discoverability across search engines (SEO), answer engines
(AEO), and generative engines (GEO).

> First: replace the `USER` placeholder with the real owner handle in `README.md` badges,
> `llms.txt`, and `field-notes.json` (`canonical_url`).

## About / description (SEO) — ≤ 350 chars, keyword-front-loaded

> Field notes on AI coding agents: real, anonymized incidents from current-generation models (2026), each with a guardrail for your AGENTS.md / CLAUDE.md. Works with Claude Code, Cursor, GitHub Copilot, Codex, Gemini.

## Topics (SEO) — up to 20

```
ai-coding-agents, claude-code, claude-md, agents-md, cursor, github-copilot,
codex, gemini, ai-agents, ai-safety, prompt-injection, llm, coding-assistant,
ai-pair-programming, guardrails, developer-tools, ai-rules, llmops, best-practices
```

Apply with:

```bash
gh repo edit KbWen/agent-field-notes \
  --add-topic ai-coding-agents --add-topic claude-code --add-topic claude-md \
  --add-topic agents-md --add-topic cursor --add-topic github-copilot \
  --add-topic codex --add-topic gemini --add-topic ai-agents --add-topic ai-safety \
  --add-topic prompt-injection --add-topic llm --add-topic coding-assistant \
  --add-topic ai-pair-programming --add-topic guardrails --add-topic developer-tools \
  --add-topic ai-rules --add-topic llmops --add-topic best-practices
```

## Website / homepage

Point at the repo itself, or a future GitHub Pages render of the README. Optional.

## Social preview image (1280×640)

Upload via **Settings → Social preview**. Objective styling: the title "Field Notes on AI
Coding Agents", the one-line subtitle, plain high-contrast background, no stock drama.
(This must be uploaded through the web UI — `gh` can't set it.)

## Why these settings

- **SEO:** the About text and topics make the repo findable by keyword on GitHub and web
  search; the README's keyword-bearing headings reinforce it.
- **AEO (answer engines):** the README FAQ answers common questions directly and
  concisely, which answer engines can extract as-is.
- **GEO (generative engines):** `llms.txt`, the machine-readable `field-notes.json`,
  stable per-note anchors (`#field-note-N`), an explicit "cite as" line, a sources
  section, and consistent terminology make the content easy for LLMs to ingest and cite
  accurately.
