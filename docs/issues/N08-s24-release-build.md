---
title: "Build: Galaxy S24 release build (arm64-only, shrunk, signed in CI)"
labels: [agent:lead-dev, area:build, P1]
---
## Context
Releases ship 4 ABIs and don't shrink resources. The S24 needs only `arm64-v8a`. There's no signing in CI. (Audit §8.)

## Task
- Add an `arm64-v8a`-only release variant (or an ABI split) with `isShrinkResources = true`; keep R8.
- Signing from GitHub Actions secrets (`NOVABOARD_KEYSTORE_*`), never committed; unsigned when secrets are missing (PRs from forks).
- Manual "release" workflow that builds the signed APK, runs privacy gates and uploads the artifact plus SHA-256.
- Record APK size before and after in the PR.

## Acceptance
Signed arm64 APK installs and runs on the S24; size reduction documented; privacy gates pass on the release APK.
