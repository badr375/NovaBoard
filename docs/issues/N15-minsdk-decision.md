---
title: "Decision: minSdk and supported Android versions"
labels: [agent:pm, area:build, P2, decision-needed]
---
## Context
minSdk is 21. Several dependencies are held back because newer versions need 23. The glass material needs API 31 (`RenderEffect`, cross-window blur) and API 33 (AGSL). The S24 runs Android 14+.

## Options
1. Keep 21 and maintain a flat fallback (the most work; widest reach).
2. Raise to 26 or 29: unblocks dependency updates; keep a fallback for < 31.
3. Raise to 31: one rendering path plus AGSL detection for < 33.

## Recommendation (lead dev)
Decide after the N13 spike. Leaning towards option 2 (29), since NovaBoard targets modern devices.

## Proposed decision (independent reviewer, 2026-12-06), pending owner confirmation
**Provisional minSdk 31** (option 3): one rendering path with `RenderEffect` and cross-window blur; AGSL feature-detected for API 31–32. Confirm after the N13 spike. Raising minSdk is its own PR, after the P0 privacy fixes.

## Acceptance
`Decision:` recorded; follow-up implementation issue filed.
