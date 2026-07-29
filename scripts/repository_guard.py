from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_PARTS = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache"}
SECRET_PATTERNS = {
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "API key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b"),
    "Git token": re.compile(r"\b(?:ghp|gho|ghu|ghs|github_pat)_[A-Za-z0-9_]{20,}\b"),
    "cloud access key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "JWT": re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
}
EMAIL = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
PHONE = re.compile(r"(?<!\d)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)")
PUBLIC_IP = re.compile(
    r"(?<![\d.])(?:[1-9]\d?|1\d\d|2[0-4]\d|25[0-5])"
    r"(?:\.(?:\d|[1-9]\d|1\d\d|2[0-4]\d|25[0-5])){3}(?![\d.])"
)
URL = re.compile(r"https?://[^\s\"')>]+")
MARKDOWN_LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)]+)\)")
REQUIRED_ASSETS = {
    "docs/assets/diagrams/conceptual-agent-blueprint.png",
    "docs/assets/diagrams/overall-system.png",
    "docs/assets/readme-hero.png",
    "docs/assets/social-preview.png",
    "docs/assets/repository-languages.png",
    "docs/assets/screenshots/directory-overview.png",
    "docs/assets/screenshots/regression-summary.png",
    "docs/assets/screenshots/sample-conversation.png",
    "docs/assets/screenshots/swagger.png",
}
MIT_LICENSE = """MIT License

Copyright (c) 2026 Siddharth Khandelwal

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def files() -> list[Path]:
    return [
        path
        for path in ROOT.rglob("*")
        if path.is_file() and not any(part in EXCLUDED_PARTS for part in path.parts)
    ]


def text_files() -> list[tuple[Path, str]]:
    output = []
    for path in files():
        try:
            if path.stat().st_size > 2_000_000:
                continue
            output.append((path, path.read_text(encoding="utf-8")))
        except (OSError, UnicodeDecodeError):
            continue
    return output


def secret_findings() -> list[str]:
    findings = []
    for path, text in text_files():
        relative = path.relative_to(ROOT).as_posix()
        for line_number, line in enumerate(text.splitlines(), 1):
            for category, pattern in SECRET_PATTERNS.items():
                if pattern.search(line):
                    findings.append(f"{category}: {relative}:{line_number}")
    return findings


def privacy_findings() -> list[str]:
    findings = []
    for path, text in text_files():
        relative = path.relative_to(ROOT).as_posix()
        for line_number, line in enumerate(text.splitlines(), 1):
            for email in EMAIL.findall(line):
                if not email.lower().endswith("@example.com"):
                    findings.append(f"non-example email: {relative}:{line_number}")
            for phone in PHONE.findall(line):
                digits = re.sub(r"\D", "", phone)
                if digits.startswith("91") and len(digits) == 12:
                    digits = digits[2:]
                if not digits.startswith("90000000"):
                    findings.append(f"non-synthetic phone: {relative}:{line_number}")
            for ip in PUBLIC_IP.findall(line):
                if not ip.startswith(("127.", "0.", "192.0.2.", "198.51.100.", "203.0.113.")):
                    findings.append(f"public IP: {relative}:{line_number}")
            for url in URL.findall(line):
                if not any(
                    allowed in url
                    for allowed in (
                        "example.com",
                        "127.0.0.1",
                        "localhost",
                        "github.com/actions/",
                        "github.com/dependabot",
                        "docs.github.com",
                        "www.w3.org/2000/svg",
                    )
                ):
                    findings.append(f"non-demo URL: {relative}:{line_number}")
            unix_user_path = "/" + "Users" + "/"
            windows_user_path = "\\" + "Users" + "\\"
            if unix_user_path in line or windows_user_path in line:
                findings.append(f"local user path: {relative}:{line_number}")
    return findings


def history_findings() -> list[str]:
    if not (ROOT / ".git").exists():
        return ["Git history is unavailable"]
    history = subprocess.run(
        ["git", "log", "-p", "--all", "--no-color"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    findings = []
    for category, pattern in SECRET_PATTERNS.items():
        if pattern.search(history):
            findings.append(f"{category} pattern in Git history")
    unix_user_path = "/" + "Users" + "/"
    windows_user_path = "\\" + "Users" + "\\"
    if unix_user_path in history or windows_user_path in history:
        findings.append("local user path in Git history")
    return findings


def test_manifest_findings() -> list[str]:
    artifact = ROOT / "artifacts" / "test-portfolio-final.json"
    if not artifact.exists():
        return ["public test manifest is missing"]
    expected = set(json.loads(artifact.read_text(encoding="utf-8"))["test_ids"])
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    current = {line.strip() for line in result.stdout.splitlines() if "::" in line}
    missing = expected - current
    if missing:
        return [f"authoritative public tests missing: {len(missing)}"]
    return []


def documentation_findings() -> list[str]:
    findings = []
    for path, text in text_files():
        if path.suffix.lower() != ".md":
            continue
        relative = path.relative_to(ROOT).as_posix()
        for image_marker, label, target in MARKDOWN_LINK.findall(text):
            if image_marker and not label.strip():
                findings.append(f"empty image alt text: {relative}")
            target = target.strip().split(' "', 1)[0].strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            local_target = unquote(target.split("#", 1)[0])
            if local_target and not (path.parent / local_target).resolve().exists():
                findings.append(f"broken documentation link: {relative}")
    return findings


def asset_findings() -> list[str]:
    findings = []
    for relative in sorted(REQUIRED_ASSETS):
        path = ROOT / relative
        if not path.is_file() or path.stat().st_size == 0:
            findings.append(f"required asset missing or empty: {relative}")
    private_markers = (
        b"/" + b"Users" + b"/",
        b"\\" + b"Users" + b"\\",
        b"siddkh10",
        b"freemyip.com",
    )
    for path in files():
        if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            continue
        content = path.read_bytes()
        if any(marker.lower() in content.lower() for marker in private_markers):
            findings.append(f"private metadata marker in asset: {path.relative_to(ROOT)}")
    return findings


def license_findings() -> list[str]:
    path = ROOT / "LICENSE"
    if not path.is_file():
        return ["MIT LICENSE file is missing"]
    if path.read_text(encoding="utf-8") != MIT_LICENSE:
        return ["LICENSE does not match the approved canonical MIT text"]
    return []


def run(command: str) -> int:
    checks = []
    if command in {"secrets", "all"}:
        checks.extend(secret_findings())
    if command in {"privacy", "all"}:
        checks.extend(privacy_findings())
    if command in {"history", "all"}:
        checks.extend(history_findings())
    if command in {"tests", "all"}:
        checks.extend(test_manifest_findings())
    if command in {"docs", "all"}:
        checks.extend(documentation_findings())
    if command in {"assets", "all"}:
        checks.extend(asset_findings())
    if command in {"license", "all"}:
        checks.extend(license_findings())
    if checks:
        print("\n".join(checks))
        return 1
    print(f"Repository guard passed: {command}.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command",
        choices=["secrets", "privacy", "history", "tests", "docs", "assets", "license", "all"],
    )
    return run(parser.parse_args().command)


if __name__ == "__main__":
    raise SystemExit(main())
