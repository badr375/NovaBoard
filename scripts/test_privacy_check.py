#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Self-tests for privacy_check.py: the gate must catch what it claims to catch.

Run with: python3 -I scripts/test_privacy_check.py
"""
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import privacy_check as pc  # noqa: E402

POLICY = Path(__file__).resolve().parent.parent / "privacy" / "policy.json"

MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
{perms}
  <application/>
</manifest>
"""


def perm(name, tag="uses-permission"):
    return f'  <{tag} android:name="{name}" />'


class FakeRepo:
    def __init__(self, perms=(), sources=None, gradle="", android_mk="FLAG_DBG ?= false\nFLAG_DO_PROFILE ?= false\n"):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        main = self.root / "app/src/main"
        main.mkdir(parents=True)
        (main / "AndroidManifest.xml").write_text(MANIFEST.format(perms="\n".join(perms)))
        for rel, text in (sources or {}).items():
            p = main / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(textwrap.dedent(text))
        (self.root / "app/build.gradle.kts").write_text(gradle)
        if android_mk is not None:
            (main / "jni").mkdir(exist_ok=True)
            (main / "jni/Android.mk").write_text(android_mk)

    def run(self):
        policy = pc.Policy.load(POLICY)
        report = pc.Report()
        pc.check_manifests(policy, report, self.root)
        pc.check_build_files(policy, report, self.root)
        pc.check_sources(policy, report, self.root)
        pc.check_log_calls(policy, report, self.root)
        self.tmp.cleanup()
        return report.errors


class PermissionTests(unittest.TestCase):
    def test_allowed_permissions_pass(self):
        self.assertEqual(FakeRepo([perm("android.permission.VIBRATE")]).run(), [])

    def test_internet_is_forbidden(self):
        errors = FakeRepo([perm("android.permission.INTERNET")]).run()
        self.assertTrue(any("forbidden permission android.permission.INTERNET" in e for e in errors))

    def test_sdk23_tag_is_checked(self):
        errors = FakeRepo([perm("android.permission.ACCESS_NETWORK_STATE", "uses-permission-sdk-23")]).run()
        self.assertTrue(errors)

    def test_unknown_permission_needs_justification(self):
        errors = FakeRepo([perm("android.permission.POST_NOTIFICATIONS")]).run()
        self.assertTrue(any("not in privacy/policy.json" in e for e in errors))

    def test_dynamic_receiver_pattern_allowed(self):
        policy = pc.Policy.load(POLICY)
        self.assertIsNone(policy.permission_problem("helium314.keyboard.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"))


class SourceTests(unittest.TestCase):
    def test_http_url_connection_caught(self):
        errors = FakeRepo(sources={"java/A.java": """
            import java.net.HttpURLConnection;
            class A {}
        """}).run()
        self.assertTrue(any("java.net networking" in e for e in errors))

    def test_open_connection_caught(self):
        errors = FakeRepo(sources={"java/B.kt": "val c = url.openConnection()\n"}).run()
        self.assertTrue(errors)

    def test_native_socket_caught(self):
        errors = FakeRepo(sources={"jni/c.cpp": "#include <sys/socket.h>\n"}).run()
        self.assertTrue(errors)

    def test_uri_and_url_decoder_are_fine(self):
        errors = FakeRepo(sources={"java/C.kt": "import java.net.URI\nimport java.net.URLDecoder\n"}).run()
        self.assertEqual(errors, [])

    def test_share_intent_caught(self):
        errors = FakeRepo(sources={"java/E.kt": "val i = Intent(Intent.ACTION_SEND).putExtra(Intent.EXTRA_STREAM, uri)\n"}).run()
        self.assertTrue(any("Share / e-mail intents" in e for e in errors))

    def test_mail_intent_caught(self):
        errors = FakeRepo(sources={"java/F.kt": "val i = Intent(Intent.ACTION_SENDTO, Uri.parse(\"mailto:x@example.org\"))\n"}).run()
        self.assertTrue(any("Share / e-mail intents" in e for e in errors))

    def test_ime_action_send_is_fine(self):
        errors = FakeRepo(sources={"java/G.kt": "EditorInfo.IME_ACTION_SEND -> R.string.label_send_key\n"}).run()
        self.assertEqual(errors, [])

    def test_comments_ignored(self):
        errors = FakeRepo(sources={"java/D.kt": "// java.net.URL is not used here\n"}).run()
        self.assertEqual(errors, [])


class LogPrivacyTests(unittest.TestCase):
    """N04: typed text must never reach a log call."""

    def typed_text_errors(self, code, name="java/L.kt"):
        return [e for e in FakeRepo(sources={name: code}).run() if "typed text in log call" in e]

    def test_kotlin_template_with_word_caught(self):
        self.assertTrue(self.typed_text_errors('Log.d(TAG, "picked $word")\n'))

    def test_kotlin_template_expression_caught(self):
        self.assertTrue(self.typed_text_errors('Log.d(TAG, "first ${first.word} (${first.score})")\n'))

    def test_java_concatenation_caught(self):
        self.assertTrue(self.typed_text_errors('Log.w(TAG, "did set " + text + " ok");\n', "java/L.java"))

    def test_multi_line_call_caught(self):
        code = 'Log.e(TAG, "Cannot update counter. "\n        + " context: " + ngramContext);\n'
        self.assertTrue(self.typed_text_errors(code, "java/L.java"))

    def test_input_connection_read_caught(self):
        code = 'Log.i(TAG, "got " + mIC.getTextBeforeCursor(5, 0));\n'
        self.assertTrue(self.typed_text_errors(code, "java/L.java"))

    def test_length_is_fine(self):
        code = 'Log.d(TAG, "committing " + text.length() + " characters");\nLog.d(TAG, "${word.length} chars")\n'
        self.assertEqual(self.typed_text_errors(code, "java/L.kt"), [])

    def test_word_inside_message_literal_is_fine(self):
        self.assertEqual(self.typed_text_errors('Log.d(TAG, "setting composing text of length 3")\n'), [])

    def test_commented_out_call_ignored(self):
        self.assertEqual(self.typed_text_errors('// Log.d(TAG, "picked $word")\n'), [])

    def test_native_debug_flag_enabled_caught(self):
        errors = FakeRepo(android_mk="FLAG_DBG ?= true\nFLAG_DO_PROFILE ?= false\n").run()
        self.assertTrue(any("FLAG_DBG ?= false" in e for e in errors))

    def test_missing_native_makefile_fails_closed(self):
        errors = FakeRepo(android_mk=None).run()
        self.assertTrue(any("Android.mk not found" in e for e in errors))


class DependencyTests(unittest.TestCase):
    def test_firebase_in_build_file_caught(self):
        errors = FakeRepo(gradle='implementation("com.google.firebase:firebase-analytics:22.0.0")').run()
        self.assertTrue(any("forbidden dependency" in e for e in errors))

    def test_resolved_okhttp_caught(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("releaseRuntimeClasspath\n+--- androidx.core:core-ktx:1.17.0\n\\--- com.squareup.okhttp3:okhttp:4.12.0\n")
        report = pc.Report()
        pc.check_deps(pc.Policy.load(POLICY), report, [f.name])
        Path(f.name).unlink()
        self.assertEqual(len(report.errors), 1)


class AaptParsingTests(unittest.TestCase):
    def test_dump_permissions_format(self):
        out = textwrap.dedent("""\
            package: helium314.keyboard
            uses-permission: name='android.permission.VIBRATE'
            uses-permission-sdk-23: name='android.permission.READ_CONTACTS'
            permission: helium314.keyboard.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION
            uses-permission: name='helium314.keyboard.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION'
        """)
        self.assertEqual(pc.parse_aapt_permissions(out), [
            "android.permission.VIBRATE",
            "android.permission.READ_CONTACTS",
            "helium314.keyboard.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION",
        ])

    def test_empty_aapt_output_fails_closed(self):
        perms, problems = pc.analyze_aapt_output("")
        self.assertEqual(perms, [])
        self.assertTrue(any("no 'package:' line" in p for p in problems))
        self.assertTrue(any("no permissions parsed" in p for p in problems))

    def test_package_without_permissions_fails_closed(self):
        _, problems = pc.analyze_aapt_output("package: io.github.badr375.novaboard\n")
        self.assertTrue(any("no permissions parsed" in p for p in problems))

    def test_unknown_permission_line_format_fails_closed(self):
        out = "package: x\nuses-permission: name='android.permission.VIBRATE'\nuses-permission: android.permission.INTERNET\n"
        perms, problems = pc.analyze_aapt_output(out)
        self.assertEqual(perms, ["android.permission.VIBRATE"])
        self.assertTrue(any("unrecognised" in p for p in problems))

    def test_normal_aapt_output_has_no_problems(self):
        _, problems = pc.analyze_aapt_output("package: x\nuses-permission: name='android.permission.VIBRATE'\n")
        self.assertEqual(problems, [])


class DependencyFailClosedTests(unittest.TestCase):
    def run_deps(self, text):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write(text)
        report = pc.Report()
        pc.check_deps(pc.Policy.load(POLICY), report, [f.name])
        Path(f.name).unlink()
        return report.errors

    def test_empty_report_fails(self):
        self.assertTrue(self.run_deps(""))

    def test_no_dependencies_configuration_fails(self):
        self.assertTrue(self.run_deps("debugRuntimeClasspath\nNo dependencies\n"))

    def test_report_without_dependency_lines_fails(self):
        self.assertTrue(self.run_deps("something unexpected\n"))

    def test_no_report_given_fails(self):
        report = pc.Report()
        pc.check_deps(pc.Policy.load(POLICY), report, [])
        self.assertTrue(report.errors)


if __name__ == "__main__":
    unittest.main(verbosity=1)
