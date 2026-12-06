# AGENTS.md: how the NovaBoard team works

Read this first. It replaces long repeated prompts. If something here conflicts with an issue or a chat message, raise it on GitHub; don't silently pick one.

## 1. Project in one paragraph

**NovaBoard** is a fork of [HeliBoard](https://github.com/HeliBorg/HeliBoard) (GPL-3.0-only). The goal: an Android keyboard with a **faithful iOS-style look and feel and a convincing glass material**, **excellent typing accuracy**, **instant response**, **complete offline privacy** and **low battery use**. The reference device is the **Samsung Galaxy S24** (arm64-v8a, Android 14+ / One UI 6+, adaptive 1–120 Hz display). We keep HeliBoard's typing engine unchanged at first and change the look and behaviour around it, measuring as we go.

Key documents: [ROADMAP.md](ROADMAP.md) · [foundation audit](docs/audit/2026-12-foundation-audit.md) · [issue drafts](docs/issues/) · [privacy policy for CI](privacy/policy.json)

## 2. Team and roles

| Role | Who | Owns | Labels |
|---|---|---|---|
| Project manager | **Youness** (human) | Priorities, scope, decisions marked `decision-needed`, **merging PRs**, milestones | `agent:pm` |
| Lead developer | **Claude** (Claude Code) | Architecture, implementation, CI, branches and PRs, technical issues | `agent:lead-dev` |
| Design | **Claude Design** | Prototypes, design specs (geometry, colour, motion, haptics), original assets | `agent:design` |
| Independent reviewer | **ChatGPT** | Code review, security and privacy review of every PR; can block | `agent:review` |

Only the **project manager merges**. Agents never merge their own PRs and never push to `main`.

## 3. Non-negotiable rules

1. **No network, ever.** No `INTERNET` or network-state permission, no networking APIs, no HTTP/analytics/crash/telemetry libraries, no WebView. The app must work fully offline. CI enforces this (`scripts/privacy_check.py`).
2. **No keystroke logging.** Never write typed text, words, suggestions or n-gram context to logs, files, crash reports or analytics, in any build type. Learned-word data stays in the engine's own dictionaries, on the device.
3. **No data leaves the device** through system backup, device transfer or share intents unless the user starts an explicit, local export.
4. **Preserve the typing engine** (`latin/inputlogic`, `latin/suggestions`, `latin/Dictionary*`, `jni/`) until the accuracy benchmark (N10) and S24 baselines (N09) exist. Any engine change needs before/after numbers in the PR.
5. **Battery first.** An idle keyboard renders zero frames. No continuous animations, no polling, no wakelocks. Visual changes need N09 measurements.
6. **Original assets only.** iOS-*inspired*, never Apple's property: no SF Pro/SF Compact fonts, no SF Symbols, no Apple emoji images, no Apple sound recordings, no traced screenshots, and no "Apple", "iOS" or "Liquid Glass" in the app name, icon or store text. Fonts, icons and sounds must be ours or under a GPL-compatible licence, recorded in `THIRD_PARTY.md`.
7. **Licence.** Everything stays GPL-3.0-only. New source files start with `// SPDX-License-Identifier: GPL-3.0-only`. Keep existing copyright and Apache-2.0 headers.
8. **Upstream is not our workspace.** Never open issues, PRs or comments on `HeliBorg/HeliBoard` (their rules ban AI-generated contributions). Always target `badr375/NovaBoard` explicitly (for example `gh api repos/badr375/NovaBoard/pulls …`; a plain `gh pr create` on a fork may default to the upstream repo).
9. **No secrets in the repo.** Signing keys and the like go in GitHub Actions secrets only.
10. **Don't start the visual redesign** (M4) until the PM approves the design spec (N12) and the glass spike (N13).

## 4. How we communicate (GitHub is the shared workspace)

- **Issues** are the unit of work. One topic per issue, with labels: `agent:*` (owner), `area:*`, a priority (`P0` urgent, `P1` this milestone, `P2` later), and `decision-needed` when the PM must choose.
- **Decisions** are recorded as a comment on the issue that starts with `Decision:` and is made by the PM. Agents quote the decision link in their PRs.
- **Hand-offs** go in issue comments starting with `@role handoff:`, saying what's done, what's next, and links. Mention people by role in text (for example "Design agent"); don't use GitHub `@` mentions for agents without accounts.
- **Status:** each agent keeps its open issues current. Stale for a week means a comment explaining why.
- Keep comments short and factual. Link files as `path:line`. No pasted walls of logs; attach CI artifacts or link the run.

## 5. Branches and pull requests

- Branch from the latest `main`: `<type>/<short-topic>`, where type is `feat`, `fix`, `privacy`, `ci`, `docs`, `design`, `perf`, `test`, `spike` or `chore`. One concern per branch.
- Open PRs against `badr375/NovaBoard:main` using the PR template. Link the issue (`Closes #n` only when it fully closes it).
- Every PR needs: **green CI**, **review by the independent reviewer**, and **PM approval and merge**. Squash-merge is the default.
- A PR touching any of these needs an explicit privacy note from the reviewer: `AndroidManifest.xml`, `privacy/policy.json`, logging, backup, file sharing, dictionaries, the clipboard, or the native-library loader.
- Spike branches (`spike/*`) may be throwaway. Open them as **draft** PRs, and put conclusions in the issue.
- Don't rewrite history on shared branches. Force-push only your own unmerged branch.

## 6. Build, test, privacy checks

```bash
./gradlew testRunTestsUnitTest          # JVM unit tests (Robolectric), the variant CI uses
./gradlew assembleDebug                 # debug APK, package suffix .debug
python3 -I scripts/test_privacy_check.py # self-test of the privacy gate
python3 -I scripts/privacy_check.py source              # manifests, sources, build files
python3 -I scripts/privacy_check.py apk  app/build/outputs/apk/debug/*.apk  # merged manifest (needs aapt2)
```

CI (`.github/workflows/ci.yml`) runs all of the above on every PR. Adding a permission means adding it to `privacy/policy.json` **with a justification**, and the reviewer must approve it.

Toolchain: JDK 21 to run the build and Robolectric tests (app bytecode targets Java 17), Gradle 9.7.1 (wrapper), AGP 9.1.1, Kotlin 2.4.0, NDK 28.0.13004108, compile/target SDK 37, minSdk 21 (under review, N15).

## 7. Code map (where things are)

| Area | Path |
|---|---|
| IME service | `app/src/main/java/helium314/keyboard/latin/LatinIME.java` |
| Input logic (engine; preserve) | `…/latin/inputlogic/InputLogic.java`, `…/latin/RichInputConnection.java`, `…/latin/WordComposer.java` |
| Suggestions and dictionaries (engine; preserve) | `…/latin/suggestions/`, `…/latin/DictionaryFacilitatorImpl.kt`, `…/latin/dictionary/` |
| Native engine (preserve) | `app/src/main/jni/` (C++; JNI classes use `com.android.inputmethod.*` names, **don't rename**) |
| Key layout model | `…/keyboard/internal/KeyboardBuilder.kt`, `…/keyboard/internal/keyboard_parser/`, `app/src/main/assets/layouts/` |
| Touch handling | `…/keyboard/PointerTracker.java`, `…/keyboard/internal/TouchPositionCorrection.java` |
| Rendering (redesign target) | `…/keyboard/KeyboardView.java`, `…/keyboard/MainKeyboardView.java`, `…/keyboard/internal/KeyPreview*` |
| Themes and colours (redesign target) | `…/keyboard/KeyboardTheme.kt`, `…/latin/common/Colors.kt` |
| Settings UI (Compose) | `…/settings/` |
| Tests | `app/src/test/java/helium314/keyboard/` |

`…` = `app/src/main/java/helium314/keyboard`

## 8. Role playbooks

**Lead developer (Claude):** pick up issues labelled `agent:lead-dev` in priority order. Small PRs. Every PR body includes *What / Why / Verification / Risks*, and S24 numbers when rendering, input or engine code changes. Turn reviewer findings into commits or follow-up issues; never ignore them.

**Design (Claude Design):** deliver specs as Markdown in `docs/design/` plus prototype links, with exact values (dp, colours with alpha, corner radii, blur radii, timings in ms, haptic patterns). Cover light and dark mode, all keyboard modes (letters, symbols, numpad, emoji, clipboard), non-Latin layouts, landscape, one-handed and split modes, and accessibility (contrast ≥ 4.5:1 for key labels; behaviour with "reduce transparency" and power saving). Assets are original SVG or vector drawables.

**Independent reviewer (ChatGPT):** review every PR for correctness, security and privacy. Use GitHub review states: *Request changes* blocks the merge. Check the rules in §3 explicitly, and say in the review that you did. Security findings that can't be public yet: ask the PM for a private channel, and don't post exploit details in public comments.

**Project manager (Youness):** answer `decision-needed` issues with a `Decision:` comment, keep ROADMAP.md milestones current, merge only when CI is green and the reviewer has approved.

## 9. Definition of done

- [ ] CI green (build, tests, privacy gates)
- [ ] Reviewer approved; privacy note present where §5 requires it
- [ ] No new permission without a justification in `privacy/policy.json`
- [ ] Engine untouched, or before/after accuracy numbers attached
- [ ] Rendering or input changes: S24 latency, frame and battery numbers attached (N09 protocol)
- [ ] Docs updated (this file, ROADMAP.md or `docs/`) if behaviour or process changed
