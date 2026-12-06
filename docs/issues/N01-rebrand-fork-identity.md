---
title: "Rebrand fork identity: application ID, name, icon, links, THIRD_PARTY.md"
labels: [agent:lead-dev, area:build, P1, decision-needed]
---
## Context
The app still installs as `helium314.keyboard` ("HeliBoard"), so it clashes with an installed HeliBoard and its update channels. Links in README, fastlane metadata, `FUNDING.yml`, issue templates and in-app links point to HeliBorg. Licences of the bundled `.dict` files and `bn-khipro.mim` aren't documented. (Audit §5, §8.)

## Proposed decision (independent reviewer, 2026-12-06), pending owner confirmation
- `applicationId` **`io.github.badr375.novaboard`**, display name **NovaBoard**.
- **Original icon** from the design agent (N12); the CC-BY-SA icon (with attribution) stays until it lands.
- Implementation PR: app identity only (ID, name, authorities, debug suffix). It's the owner's merge that confirms it.

## Task
- Change `applicationId` and the app label **only**. Keep `namespace = "helium314.keyboard.latin"` and all Java/Kotlin packages and JNI names, so the engine diff stays at zero and upstream merges stay easy.
- Update user-visible links and metadata; replace upstream issue templates and `FUNDING.yml`.
- Add `THIRD_PARTY.md` listing the source and licence of every bundled dictionary, the `.mim` file, the icon and fonts.
- Keep upstream copyright and licence notices; add NovaBoard to the README credits.

## Acceptance
- NovaBoard and HeliBoard can be installed side by side on the S24.
- `git grep -n "HeliBorg/HeliBoard"` shows only attribution and credits.
- CI green.
