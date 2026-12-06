---
title: "Privacy: stop Android cloud backup and device transfer of typing data"
labels: [agent:lead-dev, area:privacy, P0]
---
## Context
`AndroidManifest.xml` has `android:allowBackup="true"` and no `dataExtractionRules` / `fullBackupContent`. Android Auto Backup and device-to-device transfer (for example Samsung Smart Switch) can copy learned-word dictionaries, clipboard history, the gesture-data DB and settings off the device. (Audit §6.) The app already has a manual, user-started backup in settings.

## Task
- Set `android:allowBackup="false"` **and** add `android:dataExtractionRules` (API 31+) that exclude every domain from `cloud-backup` and `device-transfer`, plus `android:fullBackupContent` for API 23–30.
- Keep the in-app manual backup and restore working.
- Extend `scripts/privacy_check.py` to fail if backup is re-enabled.

## Acceptance
- `adb shell bmgr backupnow <pkg>` backs up nothing; Smart Switch transfer doesn't carry learned words (manual check on the S24, noted in the PR).
- Manual backup and restore in settings still works.
- Privacy gate test added; CI green; reviewer privacy note.
