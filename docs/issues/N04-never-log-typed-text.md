---
title: "Privacy: never log typed text, in any build type; add a CI check"
labels: [agent:lead-dev, area:privacy, P0]
---
## Context
- `RichInputConnection.java:751` logs committed text **unconditionally**: `Log.w(TAG, "did set " + text + ", but got " + …)`.
- With *debug mode* enabled in settings (`DebugFlags.DEBUG_ENABLED`, a user preference, also in release builds), `InputLogic`, `Suggest`, the spell checker and dictionary classes log words and n-gram context.
- The custom `Log` object (`latin/utils/Log.kt`) keeps up to 12,000 lines in memory, and the user can export them.
(Audit §6.)

## Task
- Remove or redact every log statement that can contain user text (words, suggestions, n-gram context, clipboard, composing text). Log lengths or hashes instead.
- Make text-dumping debug flags compile-time `false` in release builds.
- Add a check (a lint rule or a script in `privacy_check.py`) that flags `Log.*` calls interpolating known text variables in `latin/`, `keyboard/` and `jni/`; start with an allowlist baseline if needed.

## Acceptance
- Typing a sentence with debug mode on, then exporting the log, shows no typed words (manual test noted in the PR).
- The check runs in CI.
- Engine behaviour unchanged (only log statements touched); reviewer privacy note.
