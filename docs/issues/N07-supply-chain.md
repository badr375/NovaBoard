---
title: "Supply chain: remove JitPack, add Gradle dependency verification and update bot"
labels: [agent:lead-dev, area:build, P1]
---
## Context
`build.gradle.kts` adds `https://jitpack.io` to all projects although no dependency appears to need it. There's no `gradle/verification-metadata.xml` and no automated dependency updates. (Audit §7.)

## Task
- Remove JitPack; prove the build resolves without it (CI).
- Generate `gradle/verification-metadata.xml` (SHA-256) and commit it; document how to update it in AGENTS.md.
- Add Dependabot config for `github-actions` (keeps SHA pins current) and `gradle` (weekly, grouped). PRs it opens still need review.

## Acceptance
CI green with verification on; an unknown artifact checksum fails the build.
