---
title: "Offline typing-accuracy benchmark with synthetic touches"
labels: [agent:lead-dev, area:engine, area:test, P1]
---
## Context
Key geometry changes in the redesign will change correction accuracy. JVM tests shadow `BinaryDictionary`, so the native engine isn't exercised today. (Audit §3.)

## Task
- Build a benchmark that replays **synthetic** touch sequences (key centres + Gaussian noise; configurable σ in key widths; occasional neighbour-key slips, omissions and transpositions) for a public-domain word and sentence list in en-US first, then de, fr and es.
- Run it through the **real native engine**: either the host build (`jni/HostUnitTests.mk`) or an instrumented test on an emulator in CI. Pick one in the PR and justify it.
- Metrics: top-1 word accuracy, top-3, wrong-autocorrection rate, and accuracy versus noise σ. Output Markdown + JSON; CI uploads the report as an artifact (not a gate at first).
- **No real user keystrokes**, ever. Test data is synthetic or public-domain only.

## Acceptance
Benchmark runs in CI; baseline report committed to `docs/perf/`; documented how to run it locally.
