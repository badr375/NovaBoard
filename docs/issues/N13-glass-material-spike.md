---
title: "Spike: glass-material feasibility in the IME window on the Galaxy S24"
labels: [agent:lead-dev, agent:design, area:design, area:perf, P1]
---
## Context
A glass material needs translucency, blur, specular rims and refraction-like distortion. IME windows have specific limits. (Audit §9.)

## Questions to answer (draft PR on `spike/glass-material`, not for merge)
1. **Cross-window blur:** does `Window.setBackgroundBlurRadius` / `FLAG_BLUR_BEHIND` work on the IME window on One UI? Behaviour with `isCrossWindowBlurEnabled()` false (power saving), and in apps that resize vs. draw behind the keyboard.
2. **Own-layer effects:** cost of `RenderEffect` blur and an AGSL `RuntimeShader` (rim light and lensing) on key layers; can the result be cached so an idle keyboard renders 0 frames?
3. **Press feedback:** a per-key highlight animation within a 120 Hz frame budget (≤ 8.3 ms) with no jank.
4. **Fallbacks:** reduce-transparency, battery saver, API < 31/33.
5. **Cost:** N09 metrics (frame time, idle frames, energy per 1,000 keystrokes) vs. the current theme.

## Acceptance
Written findings + short screen recordings attached to this issue; recommendation for M4 (approach, minSdk implications for N15, fallbacks).
