---
title: "Galaxy S24 performance and battery baseline (protocol + numbers)"
labels: [agent:lead-dev, area:perf, P1]
---
## Context
Every visual and input change will be judged against these numbers. Nothing exists today. (Audit §9.)

## Task
Write `docs/perf/PROTOCOL.md` and record a baseline in `docs/perf/baseline-<date>.md` for the current HeliBoard look on the S24:
- **Touch-to-commit latency:** Perfetto trace from `MotionEvent` to `InputConnection.commitText`/`setComposingText` (p50/p95), with a scripted `adb shell input` or UiAutomator typing run.
- **Frame timing:** `dumpsys gfxinfo <pkg> framestats` while typing; janky frames %, p95 frame time at 120 Hz.
- **Idle cost:** frames rendered while the keyboard is shown and idle for 60 s (target **0**); check the display refresh rate drops.
- **Energy:** `dumpsys batterystats` and the Perfetto power profile for a 10-minute scripted typing session vs. keyboard hidden; mAh per 1,000 keystrokes, CPU and GPU time.
- **Cold start:** time to first keyboard frame after process death; memory (PSS).
- Device state: One UI version, refresh-rate mode, battery saver off, fixed brightness, same test text.

## Acceptance
Protocol is repeatable by anyone; baseline numbers committed; the PR template asks for these numbers on rendering and input PRs.
