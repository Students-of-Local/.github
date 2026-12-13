#!/usr/bin/env python3
"""Generic zero-PII and secret scanner for public Students-of-Local repositories.

Contains zero personal names, private hostnames, or organization-private literals.
Detects structural leaks across tracked text files (and compiled binary path leaks):
  1. Hardcoded local OS home paths (/Users/<name>/, /home/<name>/, C:\\Users\\<name>\\)
     excluding standard documentation/CI placeholders.
  2. Agent scratch / private harness session paths (.t3/scratch, .t3/userdata, /tmp/claude-).
  3. High-confidence credentials, tokens, and private keys.
  4. Tailscale CGNAT IPs (100.64.0.0/10) unless explicitly allowlisted for network-isolation tests.

Per-repository allowlist (optional): `.privacy-allow` at repo root, one glob or
`path:regex` per line (`#` comments ignored).
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

SAFE_USERS = (
    r"user|username|yourname|your-name|you|me|name|alice|bob|charlie|jane|john|jdoe|alex|"
    r"runner|ubuntu|vscode|codespace|example|demo|student|learner|dev|app|ci|root|admin|"
    r"linuxbrew|x|u|d|test|tester|<[^>]+>|\$[A-Za-z_][A-Za-z0-9_]*|\{[A-Za-z0-9_.-]+\}"
)

TEXT_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("macos-home-path", re.compile(rf"/Users/(?!(?:{SAFE_USERS})(?:/|$))[A-Za-z0-9._-]+/")),
    ("linux-home-path", re.compile(rf"/home/(?!(?:{SAFE_USERS})(?:/|$))[A-Za-z0-9._-]+/")),
    ("windows-home-path", re.compile(rf"[A-Za-z]:\\Users\\(?!(?:{SAFE_USERS})(?:\\|$))[A-Za-z0-9._-]+\\")),
    ("scratch-session-path", re.compile(r"(?:\.t3/(?:scratch|userdata)/|/tmp/claude-\d+/-home-)"),),
    ("private-key-header", re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA |PGP )?PRIVATE KEY-----")),
    ("github-token", re.compile(r"\b(?:ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,})\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("tailscale-cgnat-ip", re.compile(r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b(?!/\d)")),
)

BINARY_PATH_RE = re.compile(
    rf"(?:/home/(?!(?:{SAFE_USERS})/)[A-Za-z0-9._-]+/|/Users/(?!(?:{SAFE_USERS})/)[A-Za-z0-9._-]+/)".encode("ascii")
)

SKIP_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf",
    ".woff", ".woff2", ".ttf", ".otf", ".mp3", ".mp4", ".wav", ".ogg", ".zip", ".gz", ".tar",
}


def load_allowlist(root: Path) -> list[tuple[str, re.Pattern[str] | None]]:
    allow_file = root / ".privacy-allow"
    if not allow_file.is_file():
        return []
    entries: list[tuple[str, re.Pattern[str] | None]] = []
    for raw in allow_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            glob_part, regex_part = line.split(":", 1)
            entries.append((glob_part.strip(), re.compile(regex_part.strip())))
        else:
            entries.append((line, None))
    return entries


def is_allowed(rel: str, line: str, allowlist: list[tuple[str, re.Pattern[str] | None]]) -> bool:
    for glob_pat, line_re in allowlist:
        if fnmatch.fnmatch(rel, glob_pat):
            if line_re is None or line_re.search(line):
                return True
    return False


def tracked_files(root: Path) -> list[Path]:
    try:
        done = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            capture_output=True, check=True, timeout=30,
        )
        items = [p for p in done.stdout.decode("utf-8", errors="replace").split("\0") if p]
        return [root / p for p in items if (root / p).is_file()]
    except (OSError, subprocess.SubprocessError):
        return [p for p in sorted(root.rglob("*")) if ".git" not in p.parts and p.is_file()]


def scan_repo(root: Path) -> list[str]:
    root = root.resolve()
    allowlist = load_allowlist(root)
    findings: list[str] = []
    for path in tracked_files(root):
        rel = path.relative_to(root).as_posix()
        if path.suffix.lower() in SKIP_EXTS or rel == ".privacy-allow":
            continue
        if is_allowed(rel, "", [(g, r) for g, r in allowlist if r is None]):
            continue
        try:
            raw = path.read_bytes()
        except OSError:
            continue
        if b"\x00" in raw[:4096]:
            m = BINARY_PATH_RE.search(raw)
            if m:
                findings.append(f"{rel}: [binary-home-path] compiled binary contains local path {m.group(0).decode('ascii', 'replace')!r}")
            continue
        text = raw.decode("utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), 1):
            for label, pattern in TEXT_RULES:
                m = pattern.search(line)
                if m and not is_allowed(rel, line, allowlist):
                    findings.append(f"{rel}:{lineno}: [{label}] matched {m.group(0)!r}")
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generic zero-PII and secret scanner for public repos.")
    parser.add_argument("root", nargs="?", default=".", help="repository root to scan (default: .)")
    args = parser.parse_args(argv)
    findings = scan_repo(Path(args.root))
    if findings:
        for item in findings:
            print(f"FAIL {item}", file=sys.stderr)
        print(f"privacy_scan: {len(findings)} finding(s) in {args.root}", file=sys.stderr)
        return 1
    print(f"privacy_scan: ok (0 findings in {args.root})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
