---
title: "Independent security and privacy review of the foundation"
labels: [agent:review, area:privacy, P1]
---
## Scope
- `docs/audit/2026-12-foundation-audit.md`: confirm or dispute each finding; add anything missed.
- CI and privacy gate (PR #1): can the checks be bypassed? (For example reflection, native code, a library manifest, a `build.gradle` in another module, `uses-permission` added by a library.)
- IME-specific attack surface: exported components (`SettingsActivity2` `.dict` VIEW intent filter, `SystemBroadcastReceiver`), content providers, clipboard handling, the dictionary file parser (native, untrusted input), the user-supplied library loader.
- Fixes for N02–N05 as they land.

## Output
A review comment per area, with severity; separate issues for anything new. For sensitive findings, ask the owner for a private channel first.
