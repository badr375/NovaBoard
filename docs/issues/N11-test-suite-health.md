---
title: "Test-suite health: skipped tests, coverage, emulator tests, lint baseline"
labels: [agent:lead-dev, area:test, P2]
---
## Context
17 JVM test files; the `runTests` variant skips several tests known to fail; `XLinkTest` needs the network; no instrumented tests; lint isn't run in CI although `abortOnError = true`. (Audit §3, §8.)

## Task
- Confirm the fixes from PR #1 (AGP 9 unit-test task flag, `InputTest` nullability, JDK 21, crash-handler hang) keep tests green, and record how many tests run vs. skip.
- List the skipped tests with their reasons; fix them or file issues.
- Fix the exceptions that background threads throw during tests. PR #1 now logs test stderr (`standard_error`), which shows two that were hidden. Neither fails a test today, but either can hide a real failure:
  - `NameNotFoundException` for the app's own package in `App.onCreate`'s init job (`App.kt:52`, `getPackageInfo`): Robolectric's package manager doesn't know the app. 8 test classes print it.
  - `ClassCastException: ShadowInputMethodManager cannot be cast to ShadowInputMethodManager2` in `RichInputMethodManager.updateShortcutIme` (`RichInputMethodManager.kt:154`, from `refreshSubtypeCaches`): a coroutine still running after one test runs into the next test's shadow (seen in `SubtypeTest`).
- Add a JaCoCo coverage report (informational).
- Add a lint baseline (`lint-baseline.xml`) and run `lintDebug` in CI.
- Prepare an emulator job (API 34, x86_64) for instrumented tests needed by N10.
- Make `XLinkTest` opt-in so default test runs need no network.

## Acceptance
CI runs lint and reports coverage; no test needs the network by default.
