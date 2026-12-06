---
title: "Design spec: iOS-inspired keyboard with glass material (original assets only)"
labels: [agent:design, area:design, P1]
---
## Context
NovaBoard's look must feel faithfully iOS-like while using only original assets. Rendering is View/Canvas-based (`KeyboardView`, `MainKeyboardView`); themes live in `KeyboardTheme.kt` and `Colors.kt`. (Audit §2, §5, §9.)

## Deliverables (in `docs/design/`, plus prototype links)
- Key geometry for phone portrait and landscape at S24 metrics (1080×2340, ~416 dpi): key sizes, gaps, corner radii, row heights, bottom-row composition, in dp.
- Typography: font choice under a GPL-compatible licence or the system font (no SF Pro), sizes and weights for labels and hints.
- Colours and materials for light and dark: base tint, translucency and alpha, blur radius, highlight/rim, shadow, pressed state, with a **flat fallback** (no blur) that still looks right.
- Popups, key previews, long-press menus, suggestion bar, emoji and clipboard panels, numpad, one-handed and split modes.
- Motion and haptics: timings in ms, easing; haptic patterns for the S24 (key, delete-repeat, space-cursor).
- Sounds: original recordings or none (no Apple recordings).
- Non-Latin layouts (RTL, CJK/Korean, Indic) and accessibility (contrast ≥ 4.5:1; reduce-transparency and power-saving behaviour).
- An **IP checklist**, signed off per asset (AGENTS.md §4.6).

## Acceptance
Owner approval recorded with `Decision:`. Implementation doesn't start before this (and N13).
