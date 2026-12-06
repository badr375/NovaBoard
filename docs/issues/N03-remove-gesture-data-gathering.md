---
title: "Privacy: remove the gesture-data gathering feature"
labels: [agent:lead-dev, area:privacy, P0]
---
## Context
Upstream's opt-in research feature (NLNet gesture-typing project) stores typed words with gesture traces in a local DB and can e-mail them to the upstream author. Upstream marks it temporary. It conflicts with NovaBoard rule 2 (no keystroke logging). (Audit §6.)

Files: `latin/utils/GestureDataGathering.kt`, `GestureDataDao.kt`, `GestureDataGatheringSettings.kt`, `settings/screens/gesturedata/*`, `GestureFileProvider` + `res/xml/gesture_data_path.xml`, hooks in `LatinIME.java`, `InputLogic.java`, `KeyboardActionListenerImpl.kt`, `ToolbarUtils.kt`, `Database.kt`, settings navigation, `SaveGestureDataTest.kt`.

## Task
- Remove the feature and all hooks, with the **smallest possible change to the input-logic files** (remove the calls only).
- Add a DB migration that **drops the gesture-data table** and deletes leftover files on upgrade.
- Remove the related strings (in English; translations can be cleaned up by Weblate sync or a script).

## Acceptance
- No code path stores words outside the engine's dictionaries.
- Upgrading from a build with gathered data deletes that data.
- Typing tests unchanged and green; reviewer privacy note.
