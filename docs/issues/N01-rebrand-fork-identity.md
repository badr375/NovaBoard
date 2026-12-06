---
title: "Rebrand fork identity: application ID, name, icon, links, THIRD_PARTY.md"
labels: [agent:lead-dev, area:build, P1, decision-needed]
---
## Context
The app still installs as `helium314.keyboard` ("HeliBoard"), so it clashes with an installed HeliBoard and its update channels. Links in README, fastlane metadata, `FUNDING.yml`, issue templates and in-app links point to HeliBorg. Licences of the bundled `.dict` files and `bn-khipro.mim` aren't documented. (Audit §5, §8.)

## Decision needed (PM)
- Final `applicationId` (suggestion: `io.github.badr375.novaboard`) and display name.
- Icon: keep the CC-BY-SA icon (attribution required) or commission an original one from the design agent.

## Task
- Change `applicationId` and the app label **only**. Keep `namespace = "helium314.keyboard.latin"` and all Java/Kotlin packages and JNI names, so the engine diff stays at zero and upstream merges stay easy.
- Update user-visible links and metadata; replace upstream issue templates and `FUNDING.yml`.
- Add `THIRD_PARTY.md` listing the source and licence of every bundled dictionary, the `.mim` file, the icon and fonts.
- Keep upstream copyright and licence notices; add NovaBoard to the README credits.

## Acceptance
- NovaBoard and HeliBoard can be installed side by side on the S24.
- `git grep -n "HeliBorg/HeliBoard"` shows only attribution and credits.
- CI green.
