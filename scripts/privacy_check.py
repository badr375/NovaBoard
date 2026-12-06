#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""NovaBoard privacy gate.

Fails (exit code 1) if the app could gain network access, telemetry or
analytics, or a permission that is not explicitly allowed in
privacy/policy.json.

Modes:
  source                 scan manifests and source files (no build needed)
  apk <file.apk>...      check the merged permissions of built APKs (needs aapt2)
  deps <file>...         scan `gradlew dependencies` output for forbidden libraries

Only the Python standard library is used, so it runs anywhere.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
PERMISSION_TAGS = ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m")


@dataclass
class Policy:
    allowed: dict[str, str]
    allowed_patterns: list[re.Pattern]
    forbidden: set[str]
    forbidden_deps: list[re.Pattern]
    forbidden_source: dict[str, re.Pattern]
    source_roots: list[str]
    source_extensions: tuple[str, ...]
    backup: dict

    @staticmethod
    def load(path: Path) -> "Policy":
        data = json.loads(path.read_text(encoding="utf-8"))
        return Policy(
            allowed=data["allowed_permissions"],
            allowed_patterns=[re.compile(p) for p in data.get("allowed_permission_patterns", {})],
            forbidden=set(data["forbidden_permissions"]),
            forbidden_deps=[re.compile(p) for p in data["forbidden_dependency_patterns"]],
            forbidden_source={k: re.compile(v) for k, v in data["forbidden_source_patterns"].items()},
            source_roots=data["source_roots"],
            source_extensions=tuple(data["source_extensions"]),
            backup=data["backup"],
        )

    def permission_problem(self, perm: str) -> str | None:
        if perm in self.forbidden:
            return f"forbidden permission {perm}"
        if perm in self.allowed or any(p.search(perm) for p in self.allowed_patterns):
            return None
        return f"permission {perm} is not in privacy/policy.json allowed_permissions"


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def note(self, msg: str) -> None:
        self.notes.append(msg)

    def finish(self, title: str) -> int:
        for n in self.notes:
            print(f"  ok: {n}")
        for e in self.errors:
            # GitHub Actions annotation format, readable in plain logs too
            print(f"::error title=Privacy check::{e}")
        status = "FAILED" if self.errors else "passed"
        print(f"Privacy check ({title}) {status}: {len(self.errors)} problem(s)")
        return 1 if self.errors else 0


# ---------- manifests and sources ----------

def manifest_permissions(path: Path) -> list[str]:
    tree = ET.parse(path)
    perms = []
    for tag in PERMISSION_TAGS:
        for el in tree.getroot().iter(tag):
            name = el.get(f"{ANDROID_NS}name")
            if name:
                perms.append(name)
    return perms


def check_manifests(policy: Policy, report: Report, root: Path) -> None:
    manifests = sorted(root.glob("app/src/*/AndroidManifest.xml"))
    if not manifests:
        report.error("no AndroidManifest.xml found under app/src")
    for m in manifests:
        perms = manifest_permissions(m)
        for perm in perms:
            problem = policy.permission_problem(perm)
            if problem:
                report.error(f"{m.relative_to(root)}: {problem}")
        report.note(f"{m.relative_to(root)} declares {len(perms)} allowed permission(s)")


def _resource_xml(root: Path, manifest: Path, ref: str | None) -> Path | None:
    if not ref or not ref.startswith("@xml/"):
        return None
    return manifest.parent / "res" / "xml" / (ref[len("@xml/"):] + ".xml")


def _excluded_domains(element) -> set[str]:
    return {e.get("domain") for e in element.iter("exclude") if e.get("path") == "."}


def check_backup(policy: Policy, report: Report, root: Path) -> None:
    """N02: allowBackup must be false, and both backup rule files must exclude every domain
    (Android 12+ ignores allowBackup for device-to-device transfer)."""
    manifest = root / policy.backup["manifest"]
    required = set(policy.backup["required_excluded_domains"])
    try:
        app = ET.parse(manifest).getroot().find("application")
    except (OSError, ET.ParseError) as e:
        report.error(f"cannot read {manifest}: {e}")
        return
    if app is None:
        report.error(f"{manifest.name}: no <application> element")
        return
    if app.get(f"{ANDROID_NS}allowBackup") != "false":
        report.error(f"{manifest.name}: android:allowBackup must be \"false\" (N02)")
    for attr, sections in (("dataExtractionRules", ("cloud-backup", "device-transfer")),
                           ("fullBackupContent", (None,))):
        xml = _resource_xml(root, manifest, app.get(f"{ANDROID_NS}{attr}"))
        if xml is None or not xml.is_file():
            report.error(f"{manifest.name}: android:{attr} must point to an @xml rules file that excludes all data (N02)")
            continue
        try:
            rules = ET.parse(xml).getroot()
        except ET.ParseError as e:
            report.error(f"{xml.name}: {e}")
            continue
        if rules.findall(".//include"):
            report.error(f"{xml.name}: <include> rules are not allowed; nothing may be backed up (N02)")
        for section in sections:
            element = rules if section is None else rules.find(section)
            if element is None:
                report.error(f"{xml.name}: missing <{section}> section (N02)")
                continue
            missing = required - _excluded_domains(element)
            if missing:
                report.error(f"{xml.name}: <{section or rules.tag}> doesn't exclude domain(s) {sorted(missing)} (N02)")
    report.note("system backup and device transfer are disabled for all storage domains")


def strip_line_comment(line: str) -> str:
    # good enough for a gate: ignore whole-line // and * comments, not code
    s = line.lstrip()
    if s.startswith("//") or s.startswith("*") or s.startswith("/*"):
        return ""
    return line


def check_sources(policy: Policy, report: Report, root: Path) -> None:
    scanned = 0
    for src_root in policy.source_roots:
        for dirpath, _, files in os.walk(root / src_root):
            for name in files:
                if not name.endswith(policy.source_extensions):
                    continue
                path = Path(dirpath) / name
                scanned += 1
                try:
                    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
                except OSError as e:
                    report.error(f"cannot read {path}: {e}")
                    continue
                for no, line in enumerate(lines, 1):
                    code = strip_line_comment(line)
                    if not code:
                        continue
                    for label, pattern in policy.forbidden_source.items():
                        if pattern.search(code):
                            report.error(f"{path.relative_to(root)}:{no}: {label}: {line.strip()[:160]}")
    report.note(f"scanned {scanned} source files for networking APIs")


def check_build_files(policy: Policy, report: Report, root: Path) -> None:
    skip = {".gradle", "build", ".git", ".idea", ".kotlin"}
    files = [p for p in root.rglob("*.gradle*")
             if p.is_file() and not skip.intersection(p.relative_to(root).parts[:-1]) and p.name != ".gradle"]
    files += list(root.glob("gradle/*.toml"))
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        for pattern in policy.forbidden_deps:
            for m in pattern.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                report.error(f"{f.relative_to(root)}:{line}: forbidden dependency {m.group(0)}")
    report.note(f"scanned {len(files)} Gradle build files for telemetry/network libraries")


# ---------- built APKs ----------

_PERM_LINE = re.compile(r"^\s*uses-permission(?:-sdk-23|-sdk-m)?:\s*(?:name=)?'([^']+)'")


def parse_aapt_permissions(output: str) -> list[str]:
    """Parse `aapt2 dump permissions` or `aapt2 dump badging` output."""
    return [m.group(1) for line in output.splitlines() if (m := _PERM_LINE.match(line))]


def analyze_aapt_output(output: str) -> tuple[list[str], list[str]]:
    """Return (permissions, problems). Fails closed: output we can't fully
    understand is a problem, never a pass."""
    problems = []
    if not any(line.startswith("package:") for line in output.splitlines()):
        problems.append("aapt2 output has no 'package:' line; can't trust the permission list")
    for line in output.splitlines():
        if line.lstrip().startswith("uses-permission") and not _PERM_LINE.match(line):
            problems.append(f"unrecognised aapt2 permission line: {line.strip()[:200]}")
    perms = parse_aapt_permissions(output)
    if not perms:
        # NovaBoard always declares permissions (e.g. VIBRATE), so an empty list means parsing failed
        problems.append("no permissions parsed from the APK; refusing to pass an empty result")
    return perms, problems


def find_aapt2() -> str | None:
    if found := shutil.which("aapt2"):
        return found
    for env in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        sdk = os.environ.get(env)
        if sdk:
            candidates = sorted(glob.glob(os.path.join(sdk, "build-tools", "*", "aapt2")))
            if candidates:
                return candidates[-1]
    return None


def check_apks(policy: Policy, report: Report, apks: list[str]) -> None:
    aapt2 = find_aapt2()
    if not aapt2:
        report.error("aapt2 not found (set ANDROID_HOME); cannot verify APK permissions")
        return
    if not apks:
        report.error("no APK given")
    for apk in apks:
        out = subprocess.run([aapt2, "dump", "permissions", apk], capture_output=True, text=True)
        if out.returncode != 0:
            report.error(f"aapt2 failed on {apk}: {out.stderr.strip()[:300]}")
            continue
        perms, problems = analyze_aapt_output(out.stdout)
        for problem in problems:
            report.error(f"{os.path.basename(apk)}: {problem}")
        for perm in perms:
            problem = policy.permission_problem(perm)
            if problem:
                report.error(f"{os.path.basename(apk)}: {problem}")
        report.note(f"{os.path.basename(apk)}: {len(perms)} permission(s) in merged manifest: {', '.join(perms)}")


# ---------- resolved dependencies ----------

def check_deps(policy: Policy, report: Report, files: list[str]) -> None:
    """Scan `gradlew :app:dependencies --configuration <variant>RuntimeClasspath` output.
    Fails closed on empty files, empty configurations and output with no dependency lines."""
    if not files:
        report.error("no dependency report given")
    for f in files:
        text = Path(f).read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            report.error(f"{f} is empty")
            continue
        if "No dependencies" in text:
            report.error(f"{f}: a configuration reports 'No dependencies'; wrong configuration name?")
        count = 0
        for line in text.splitlines():
            if "--- " not in line:
                continue
            count += 1
            for pattern in policy.forbidden_deps:
                if pattern.search(line):
                    report.error(f"{f}: forbidden resolved dependency: {line.strip()}")
        if count == 0:
            report.error(f"{f} has no resolved dependency lines; does not look like `gradlew dependencies` output")
            continue
        report.note(f"{f}: checked {count} resolved dependency lines")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--policy", default=str(ROOT / "privacy" / "policy.json"))
    parser.add_argument("--root", default=str(ROOT))
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("source")
    p_apk = sub.add_parser("apk")
    p_apk.add_argument("apks", nargs="+")
    p_deps = sub.add_parser("deps")
    p_deps.add_argument("files", nargs="+")
    args = parser.parse_args(argv)

    policy = Policy.load(Path(args.policy))
    root = Path(args.root)
    report = Report()
    if args.mode == "source":
        check_manifests(policy, report, root)
        check_backup(policy, report, root)
        check_build_files(policy, report, root)
        check_sources(policy, report, root)
    elif args.mode == "apk":
        check_apks(policy, report, args.apks)
    else:
        check_deps(policy, report, args.files)
    return report.finish(args.mode)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
