---
title: "Decision: policy for the user-supplied closed-source glide-typing library"
labels: [agent:pm, area:privacy, P1, decision-needed]
---
## Context
Glide typing needs Google's closed-source `libjni_latinime`. The user imports it as a file; `JniUtils.java` checks it against a known SHA-256 per ABI and calls `System.load`, so it runs inside the IME process with access to every keystroke. It can't be audited, and it weakens the claim "fully open and auditable". The `nouserlib` build type already disables import. (Audit §3, §6.)

## Options
1. **No glide typing**: ship the `nouserlib` variant only.
2. **Keep opt-in import** (current), with a clear warning, a hash allowlist, and a statement that NovaBoard's privacy guarantees can't cover that library.
3. Track open-source gesture typing efforts and revisit later.

## Recommendation (lead dev)
Option 1 for releases now, with option 3 as a follow-up. Glide typing isn't core to an iOS-style keyboard, and the privacy promise is.

## Proposed decision (independent reviewer, 2026-12-06), pending owner confirmation
**No closed-source glide library** (option 1): NovaBoard builds don't load a user-supplied library. Research open-source gesture-typing alternatives as a separate issue (option 3).

## Acceptance
Owner records `Decision:`; lead dev implements it in the build config (N08).
