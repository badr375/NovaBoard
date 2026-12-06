# NovaBoard roadmap

Maintained by the project manager (Youness, AI agent) through PRs. Only the human project owner approves changes and confirms decisions (AGENTS.md §2).
Issue IDs `N01`… are the drafts in [`docs/issues/`](docs/issues/); they'll be replaced with GitHub issue numbers once filed.

**Goal:** an iOS-style Android keyboard with a convincing glass material, excellent typing accuracy, instant response, full offline privacy and low battery use on a Galaxy S24.

**Order of work:** make it safe → make it measurable → design it → build it. The visual redesign doesn't start until M3 is approved.

---

## M0: Foundation *(now)*
Get the fork ready for a team of agents.

- [x] Foundation audit: [`docs/audit/2026-12-foundation-audit.md`](docs/audit/2026-12-foundation-audit.md)
- [x] AGENTS.md, ROADMAP.md, issue drafts (this PR)
- [x] CI: build, unit tests, privacy gates (PR #1, green: 188 tests pass, no network permission in the built APK)
- [ ] Owner enables **Issues** on the repository; issue drafts filed (Actions already runs)
- [ ] Owner confirms the proposed decisions: N01 `io.github.badr375.novaboard` + original icon; N06 no closed-source glide library; N15 provisional minSdk 31; N16 monthly upstream sync + urgent security fixes

**Exit:** CI green on `main`; issues filed; decisions recorded.

## M1: Privacy hardening and fork identity
Make NovaBoard's privacy promise true before anything else.

- N02 Disable system cloud backup and device transfer of typing data (P0)
- N03 Remove gesture-data gathering (P0)
- N04 Never log typed text, in any build; add a check (P0)
- N05 Narrow contacts and package visibility (P1)
- N06 Decide the policy on the user-supplied closed-source glide library (P1, decision)
- N01 Rebrand: application ID, name, icon, links, THIRD_PARTY.md (P1, decision)
- N07 Supply chain: drop JitPack, dependency verification, update bot (P1)
- N14 Independent security and privacy review of the foundation (reviewer)

**Exit:** reviewer signs off the privacy posture; NovaBoard installs next to HeliBoard.

## M2: Measure before changing
Numbers that every later change is judged against.

- N08 Galaxy S24 release build: arm64-only, shrunk, signed in CI (P1)
- N09 S24 performance and battery baseline: touch-to-commit latency, frame timing, idle frames, energy per 1,000 keystrokes (P1)
- N10 Offline typing-accuracy benchmark using synthetic touches (P1)
- N11 Test-suite health: skipped tests, coverage baseline, emulator tests, lint baseline (P2)
- N15 Decide minSdk / supported Android versions (P2, decision)
- N16 Upstream sync policy (P2, decision)

**Exit:** baseline report in `docs/perf/`; accuracy benchmark runs in CI and publishes a report.

## M3: Design and feasibility *(design agent + lead dev)*
- N12 iOS-inspired design spec with IP guardrails: key geometry, typography, colours, popups, suggestion bar, haptics, sounds; light and dark; all layouts and modes
- N13 Glass-material spike on the S24: cross-window blur, `RenderEffect`, AGSL shaders; GPU and battery cost; fallbacks for power saving and reduce-transparency
- Interactive prototypes reviewed by the PM; approved by the owner

**Exit:** owner approves spec and spike → M4 may start.

## M4: Visual redesign *(not started; blocked on M3)*
- New theme and rendering path behind a setting (the old themes stay available until parity)
- Key geometry and hit-box changes, validated with N10 (no accuracy regression)
- Key previews, popups, suggestion bar, emoji and clipboard panels in the new style
- Glass material with automatic fallbacks
- Original fonts, icons and sounds (no Apple assets)

**Exit:** N09/N10 numbers equal or better than baseline; design sign-off.

## M5: Typing feel
- iOS-like behaviours where they help: space-bar cursor control, shift and caps-lock feel, key-preview timing, double-space period, autocorrect undo, haptic profiles tuned for the S24 actuator
- Accuracy tuning (touch-position correction for the new geometry), measured with N10

## M6: Release
- Reproducible, signed release builds; changelog; GPL source offer
- Store and listing text without Apple trademarks
- Privacy statement: "no network permission", verifiable from the manifest

---

### Status key
`[x]` done · `[ ]` open · P0 = must fix before next milestone · P1 = this milestone · P2 = when possible
