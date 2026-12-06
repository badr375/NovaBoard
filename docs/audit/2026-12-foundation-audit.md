# NovaBoard foundation audit (HeliBoard baseline)

- **Date:** 2026-12-06
- **Author:** Lead developer agent (Claude)
- **Baseline:** `main` @ `1063863` ("upgrade version and translations", HeliBoard 4.3-beta2, versionCode 4301), forked from `HeliBorg/HeliBoard`
- **Scope:** architecture, typing engine, multilingual support, licensing, privacy, dependencies, build system, fitness for the NovaBoard goal (iOS-style keyboard with a glass material, Galaxy S24, fully offline)
- **Method:** static reading of the source tree, manifest and build files, plus the first CI runs on GitHub Actions (PR #1). Green run [47684254810](https://github.com/badr375/NovaBoard/actions/runs/47684254810): 188 unit tests pass; the debug APK builds; privacy gates pass on sources, the resolved dependencies (857 lines) and the merged APK manifest. Nothing has been run on a device yet.

Issue IDs `N01`–`N16` refer to the drafts in [`docs/issues/`](../issues/). They become GitHub issues once Issues is enabled on the repository.

---

## 1. Summary

HeliBoard is a mature, well-structured, offline-first keyboard. It's a strong foundation for NovaBoard. It has **no internet permission, no networking code and no telemetry or analytics libraries** (verified by the new privacy gate). The typing engine is the proven AOSP LatinIME stack (Java/Kotlin input logic over a C++ dictionary and suggestion core). We should keep it unchanged while we build test and performance baselines.

The audit found **three privacy issues that conflict with NovaBoard's rules** ("no keystroke logging", "complete offline privacy"). They should be fixed before any redesign work:

| # | Finding | Severity | Issue |
|---|---|---|---|
| 1 | `android:allowBackup="true"` with no backup rules. Android Auto Backup can copy learned-word dictionaries, clipboard history and settings to the user's Google cloud backup. Device-to-device transfer (e.g. Samsung Smart Switch) is also allowed. | **High** | N02 |
| 2 | An opt-in **gesture data gathering** feature (NLNet research project) stores typed words with gesture traces in a local database and offers to e-mail them to the upstream author. Upstream labels it temporary ("remove … end of 2026 latest"). | **High** (conflicts with "no keystroke logging" even though it's opt-in) | N03 |
| 3 | Typed text can reach the log: `RichInputConnection.java:751` logs the committed text **unconditionally** (`Log.w`) when a consistency check fails. When the user enables *debug mode* in settings, more `Log` calls print words and n-gram context. The custom `Log` object keeps up to 12,000 lines **in memory** that the user can export. Crash reports also embed the last 100 log lines and are written to the app's external files folder. | **Medium–High** | N04 |

Other findings are about fitness for the goal (glass rendering, S24 build, test coverage) and supply-chain hygiene. They're listed below.

## 2. Architecture

| Layer | Where | Notes |
|---|---|---|
| IME service | `latin/LatinIME.java` (1,639 lines) | `InputMethodService`; wires keyboard, input logic, dictionaries, settings. Direct-boot aware, device-protected storage by default. |
| Input logic | `latin/inputlogic/InputLogic.java` (2,779 lines), `latin/RichInputConnection.java`, `latin/WordComposer.java` | Commit and compose logic, auto-correction, auto-capitalisation, double-space period, undo. **Core of typing feel; preserve.** |
| Suggestions | `latin/suggestions/Suggest.kt`, `latin/DictionaryFacilitatorImpl.kt` | Merges main, user-history, personal, contacts and app-name dictionaries; multilingual scoring. |
| Native core | `app/src/main/jni/` (~33k lines C++, AOSP) | Binary dictionary format, proximity info, typing and gesture suggestion policies (`src/suggest/`). Built with ndk-build (`Android.mk`). |
| Keyboard model | `keyboard/` (`KeyboardBuilder.kt`, `KeyboardState.kt`, `PointerTracker`, `keyboard_parser/`) | Layouts parsed from JSON/simple text in `assets/layouts` (Floris-style format). |
| Rendering | `keyboard/KeyboardView.java`, `MainKeyboardView.java`, `internal/KeyPreview*`, gesture trail drawers | Classic `View` + `Canvas`. Keys are drawn into an **offscreen `Bitmap` buffer** that's redrawn only when invalidated; the view uses a hardware layer. Good for battery; relevant to the glass work (§8). |
| Theming | `latin/common/Colors.kt`, `keyboard/KeyboardTheme.kt` | Colour-based themes, user background image, dynamic colour (Android 12+). Styles: Material, Holo, Rounded. |
| Settings UI | `settings/` (Jetpack Compose, Material 3) | Separate from the keyboard view. |

Code size: ~34.7k lines Kotlin, ~32.9k Java, ~33k C/C++. Package names are still `helium314.keyboard.*`; there's also legacy `com.android.inputmethod.*` for JNI class names. **Don't rename JNI packages.** The native code binds to those names.

## 3. Typing engine

- **Tap typing:** proximity-based correction in native code (`ProximityInfo` + `TouchPositionCorrection`), with per-key hit boxes taken from layout geometry. Key geometry changes in the redesign *will* change accuracy, so the benchmark (N10) must exist before geometry changes.
- **Gesture (glide) typing:** needs the **closed-source** Google `libjni_latinime` ("swypelibs"). The user supplies it by importing the file. `JniUtils.java` checks it against a known per-ABI SHA-256 and then calls `System.load`. The `nouserlib` build type disables this. Policy decision needed (N06).
- **Learning:** user-history dictionaries are stored on device; incognito mode is respected (including by gesture data gathering).
- **Tests:** 17 JVM test files (Robolectric). `BinaryDictionary` is **shadowed**, so the native engine isn't exercised in JVM tests. The `runTests` build type skips a few tests known to fail and one network test (`XLinkTest`, which contacts Codeberg). There are no instrumented tests (N11).
- **The unit tests didn't run on this baseline.** CI (PR #1) found these problems: AGP 9 no longer creates the `testRunTestsUnitTest` task by default; `InputTest.kt` didn't compile after `mainKeyboardView` became nullable upstream; and Robolectric needs JDK 21 for SDK 36. Once those were fixed, the suite **hung forever**: the crash handler in `DebugFlags.kt` calls `defaultUncaughtExceptionHandler!!`, which is null in JVM tests, and the resulting NPE killed a coroutine worker so `App.onCreate`'s `runBlocking { jobs.joinAll() }` never returned. PR #1 fixes all four; the only app-code change is a null-safe call in that crash handler (no change on devices).

## 4. Multilingual support

- ~102 translated UI locales (`res/values-*`), managed upstream via Weblate.
- 82 main layouts plus symbol, number, numpad, functional and emoji layouts (`assets/layouts`); 81 locale key-text files for popups and extra keys.
- 18 bundled dictionaries (~32 MB): bg, bn, de, el, en-GB, en-US, es, fr, hu, it, nl, pl, pt-BR, pt-PT, ro, ru, sv, tr. More can be imported by the user (offline file import; the app itself never downloads).
- Multilingual typing (several languages at once) is supported by the suggestion layer.
- Note: an iOS-style redesign must keep RTL (`supportsRtl`), CJK/Korean and Indic layouts working. Design specs must say how non-Latin layouts map to the new key geometry (N12).

## 5. Licensing

- Project: **GPL-3.0-only** (`LICENSE`). 463 files carry `SPDX-License-Identifier: GPL-3.0-only`, 682 carry Apache-2.0 (AOSP-derived), 22 Java/Kotlin files have no SPDX header.
- App icon: CC-BY-SA-4.0.
- Consequences for NovaBoard: the fork **must stay GPL-3.0-only**, keep copyright and licence notices, and publish complete corresponding source for any distributed APK. New files should carry `SPDX-License-Identifier: GPL-3.0-only`.
- Gaps: the licences and provenance of the 18 bundled `.dict` files and of `bn-khipro.mim` aren't documented in-repo. Add a `THIRD_PARTY.md` (part of N01).
- **Apple design IP (important for the redesign):** we can make an *iOS-inspired* look, but we must not ship Apple's assets or marks. That means no SF Pro/SF Compact fonts (licensed for Apple platforms only), no SF Symbols, no Apple Color Emoji, no recorded Apple key-click sounds, no traced screenshots, and no "Apple", "iOS" or "Liquid Glass" in the app name, icon or store listing. All assets must be original or under a compatible licence. This isn't legal advice; get a qualified opinion before any public release. Guardrails are in AGENTS.md and N12.
- Upstream's `AI_USAGE.md` forbids AI-generated issues and PRs **in the upstream project**. NovaBoard is a separate fork with its own rules (AGENTS.md). Our agents **must never open issues or PRs against `HeliBorg/HeliBoard`**.

## 6. Privacy

Verified clean (by `scripts/privacy_check.py`, PR #1):

- Permissions: `READ_USER_DICTIONARY`, `WRITE_USER_DICTIONARY`, `RECEIVE_BOOT_COMPLETED`, `VIBRATE`, `READ_CONTACTS`. **No `INTERNET`**, no network-state permissions.
- No networking APIs in 594 source files (Java, Kotlin, C++); no analytics, crash-reporting or HTTP libraries in build files.
- `dependenciesInfo` is excluded from the APK (no Google-signed dependency blob).
- Clipboard history and learned words stay in app storage; there's incognito mode.

Findings:

| Finding | Detail | Issue |
|---|---|---|
| Cloud backup / device transfer | `allowBackup="true"`, no `dataExtractionRules`/`fullBackupContent`. On Android 12+ cloud backup and D2D transfer include app files and DBs. The app already has a manual, local, user-driven backup in settings, so we can turn system backup off without losing a feature. | N02 |
| Gesture data gathering | `latin/utils/GestureDataGathering.kt`, `GestureDataDao.kt`, `settings/screens/gesturedata/*`, `GestureFileProvider`. Opt-in; skips password, e-mail and no-learning fields and incognito mode, and needs the glide library. Stores words with traces in a local DB; shares by e-mail intent to a hard-coded (obfuscated) address. Still a word log, so it conflicts with NovaBoard's rules. | N03 |
| Typed text in logs | `RichInputConnection.java:751` (unconditional); debug-mode-gated logs in `InputLogic`, `Suggest`, the spell checker and the dictionaries; in-memory log buffer of 12k lines, exportable. Crash reports (`DebugFlags.kt`) write the last 100 log lines to external app storage. | N04 |
| Contacts and app names | `READ_CONTACTS` (runtime, opt-in) feeds a contacts dictionary. `<queries><intent><action android:name="*"/>` gives near-total package visibility (used to detect other IMEs and app names for suggestions). Local only, but broader than needed. | N05 |
| User-supplied native library | `System.load` of a user-imported closed-source `.so`, checked against a SHA-256. Can't be audited; runs inside the IME process with access to every keystroke. | N06 |

## 7. Dependencies and supply chain

- AndroidX core-ktx 1.17.0, RecyclerView, Autofill, ViewPager2; kotlinx-serialization 1.11.0; Compose BOM 2025.11.01 + Material 3; Navigation Compose 2.9.8; `sh.calvin.reorderable` 3.1.0; `com.github.skydoves:colorpicker-compose` 1.1.3. Several are pinned to older versions because newer ones need minSdk 23.
- Test: JUnit 4, Mockito 5.23, Robolectric 4.16.1, kotlin-test.
- **JitPack** (`https://jitpack.io`) is declared for all projects but no dependency appears to need it. It's a needless supply-chain risk (N07).
- No Gradle dependency verification (`verification-metadata.xml`), no Dependabot/Renovate (N07).
- The Gradle wrapper has `distributionSha256Sum` set (good); CI now validates the wrapper JAR.

## 8. Build system

- Gradle 9.7.1 wrapper, AGP 9.1.1, Kotlin 2.4.0, Java 17 bytecode target (JDK 21 needed to run the tests: Robolectric with SDK 36), compileSdk/targetSdk 37, **minSdk 21**, NDK 28.0.13004108, ndk-build.
- Build types: `release`, `nouserlib`, `debug` (minified, `.debug` suffix), `runTests` (CI), `debugNoMinify`.
- `isShrinkResources = false`; the APK ships 4 ABIs (`armeabi-v7a`, `arm64-v8a`, `x86`, `x86_64`). A Galaxy S24 only needs `arm64-v8a`, and an S24-targeted release could be much smaller (N08).
- `applicationId` is still `helium314.keyboard`. That clashes with an installed HeliBoard and with its update channels (N01).
- `lint { abortOnError = true }`, but lint wasn't run in the old CI. We'll add it after a baseline exists (N11).
- Old CI: a manual debug APK workflow and a PR test build limited to `app/src/main/java**` paths, with actions unpinned. Replaced by `ci.yml` (PR #1).

## 9. Fitness for the NovaBoard goal

**Glass material on Android:**
- The keyboard is an IME window. A real "see-through" blur of the app behind the keyboard needs **cross-window blur** (`Window.setBackgroundBlurRadius` / `FLAG_BLUR_BEHIND`, API 31+, `WindowManager.isCrossWindowBlurEnabled()`). The system turns it off in power-saving mode and on some devices. Most apps *resize* above the keyboard, so often there's little content behind it to blur. A convincing look will rely mostly on our own rendering: layered translucency, specular rim highlights and refraction-like distortion, using `RenderEffect` (API 31) and AGSL `RuntimeShader` (API 33) on the keyboard's own layers. Feasibility and battery cost must be measured on the S24 first (N13).
- The existing offscreen-bitmap redraw model is battery-friendly. **An idle keyboard must render zero frames**, so the S24's adaptive 120 Hz display can drop its refresh rate. Glass effects must be static or press-triggered, never continuously animated.
- minSdk 21 vs API 31/33 effects: either raise minSdk or keep a flat fallback path (N15).

**Typing accuracy and responsiveness:** there's no baseline today. Add a synthetic, offline accuracy benchmark (N10) and S24 latency and battery measurements (N09) **before** changing geometry or rendering.

## 10. Risks

1. Diverging from upstream makes security and bug fixes harder to pull in. Rebrand only at the edges and keep engine code untouched while possible (N16).
2. Glass effects can cost GPU time and battery. Every visual change needs the N09 protocol numbers.
3. Apple IP: see §5.
4. The closed-source glide library would undermine the "fully auditable" claim if enabled by default (N06).
