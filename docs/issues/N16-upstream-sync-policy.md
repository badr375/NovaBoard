---
title: "Decision: how we track upstream HeliBoard"
labels: [agent:pm, area:build, P2, decision-needed]
---
## Context
Upstream keeps fixing bugs, translations and security issues. The more we change engine and package code, the harder merges get. Upstream's rules forbid AI-generated contributions, so **we never open issues or PRs there**.

## Proposal (lead dev)
- Add `upstream` as a remote; a monthly `chore/upstream-sync-YYYY-MM` PR that merges `HeliBorg/HeliBoard` `main` (or tagged releases), with conflicts resolved and CI green.
- Keep NovaBoard changes in new files or classes where possible (new theme and rendering classes, not rewritten originals).
- Security fixes upstream are pulled in as soon as they're noticed.
- Translations stay from upstream Weblate, plus NovaBoard-only strings in a separate resource file.

## Acceptance
`Decision:` recorded; the process goes into AGENTS.md.
