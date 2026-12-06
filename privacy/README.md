# NovaBoard privacy gate

`scripts/privacy_check.py` with `privacy/policy.json` runs in CI on every pull request. This page says what it guarantees and, just as important, what it doesn't.

## What it checks

| Mode | Checks | Fails when |
|---|---|---|
| `source` | `app/src/*/AndroidManifest.xml`; all Gradle build files; Java/Kotlin/C/C++ under `app/src/main`; every `Log.*` call; native debug flags in `jni/Android.mk` | a permission is forbidden or isn't justified in `policy.json`; a build file names a telemetry, analytics, crash-reporting or HTTP library; source uses networking APIs (`java.net` sockets/URLs, `openConnection()`, WebView, DownloadManager, OkHttp/Retrofit/Ktor/Volley, native `<sys/socket.h>`/`<netdb.h>`/curl), or share/e-mail intents; a log call uses a variable or call that holds typed text (`word`, `text`, `chosenWord`, `ngramContext`, `getTextBeforeCursor()`, …) other than for its length; native debug logging (`FLAG_DBG`, `FLAG_DO_PROFILE`) is switched on |
| `deps` | `gradlew :app:dependencies` output for the debug, release and nouserlib runtime classpaths | a resolved (including transitive) dependency matches a forbidden group; the report is empty, says "No dependencies", or has no dependency lines (**fails closed**) |
| `apk` | the merged manifest of the built debug and release APKs, via `aapt2 dump permissions` | a permission is forbidden or unjustified (this includes permissions added by libraries); the output has no `package:` line, has an unrecognised permission line, or lists no permissions at all (**fails closed**) |

`scripts/test_privacy_check.py` proves each failure case is actually caught. It runs before the gate in CI.

## Why the permission check is the strong part

Android enforces `INTERNET` in the kernel: an app without it can't open network sockets at all, whatever its code does. So the APK manifest check, which runs on the real build output, is the main guarantee. The source and dependency scans are early warnings that explain *why* a change would need the network.

## Known limitations (what the gate does **not** prove)

1. **Other apps can carry data out.** An app without `INTERNET` can still pass data to another app: share or view intents (`ACTION_SEND`, `ACTION_VIEW` to a browser URL), content providers, exported services and broadcasts, the clipboard, or files the user saves to shared storage. Since N03 removed the gesture-data e-mail export, the source scan flags share and e-mail intents (`ACTION_SEND`, `ACTION_SENDTO`, `ACTION_SEND_MULTIPLE`, `EXTRA_EMAIL`, `mailto:`). Other intents and IPC aren't checked. They need code review (AGENTS.md §6 privacy note).
2. **System backup and device transfer** move app data without any permission. That's covered by N02, which adds a check on the backup settings.
3. **Logs and crash reports.** Logcat, the in-app log buffer and crash-report files are local, but they can leak typed text through exports and bug reports. Since N04 the log check catches typed text by **variable name**: text copied into a differently named variable, logged through a helper, or put into an exception message isn't caught. Review new log calls for this. Crash reports no longer include log lines.
4. **Static text scan.** The source scan matches patterns: reflection (`Class.forName("java.net.Socket")`), string-built class names, dynamic code loading (`DexClassLoader`, `System.load` of a user-supplied `.so`, see N06) and obfuscated code can avoid it. Native code is only checked for its `#include`s.
5. **Prebuilt binaries.** `.so` and `.jar` files in the source tree or inside dependencies aren't inspected. The kernel-level `INTERNET` enforcement still applies to them.
6. **Dependency names, not behaviour.** The dependency scan matches group IDs on a deny list. A new or renamed SDK isn't caught by name; it's caught only if it adds a permission.
7. **Debug and release only.** The `nouserlib` APK isn't built in CI (same manifest as release); its dependencies are scanned. `runTests` and `debugNoMinify` aren't shipped.
8. **Policy edits.** Anyone who can edit `privacy/policy.json` can widen the allowlist. Changes to it need the independent reviewer's approval and the owner's merge.
9. **Not a runtime test.** Nothing here runs the app. Behavioural privacy tests (password/PIN fields, incognito mode) live in the unit tests.

## Changing the policy

Add a permission to `allowed_permissions` only with a one-line justification. The PR must say why, and it needs a privacy note from the reviewer. Never add a network permission: NovaBoard is offline by design.
