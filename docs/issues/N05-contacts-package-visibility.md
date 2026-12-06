---
title: "Privacy: narrow contacts access and package visibility"
labels: [agent:lead-dev, area:privacy, P1, decision-needed]
---
## Context
- `READ_CONTACTS` (runtime, opt-in) feeds a contacts dictionary.
- `<queries><intent><action android:name="*"/></intent>` gives near-total package visibility. It's used to detect other IMEs and app names for suggestions. Local only, but broader than needed. (Audit §6.)

## Decision needed (owner)
Keep contact-name suggestions (opt-in, off by default) or remove the feature and the permission.

## Task
- Replace `action="*"` with the narrowest queries that still work (`android.view.InputMethod`, launcher intent) and document what breaks, if anything.
- Make sure the contacts and app-name dictionaries are **off by default** and are deleted when turned off.

## Acceptance
- Merged manifest has no wildcard query; the privacy policy allowlist is updated with a justification, or `READ_CONTACTS` is removed.
