"""Tests for scripts/privacy_scan.py."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import privacy_scan  # noqa: E402


class PrivacyScanTests(unittest.TestCase):
    def test_catches_real_home_paths_and_allows_placeholders(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "ok.md").write_text(
                "Use /home/user/project, /Users/alice/app, /home/<user>/bin, C:\\Users\\example\\work.\n",
                encoding="utf-8",
            )
            self.assertEqual(privacy_scan.scan_repo(root), [])
            fake_linux = "/" + "home/" + "realperson42/.config/app"
            fake_win = "C:" + "\\Users\\" + "realperson42\\docs"
            (root / "bad.md").write_text(f"Config at {fake_linux} and {fake_win}\n", encoding="utf-8")
            hits = privacy_scan.scan_repo(root)
            self.assertEqual(len(hits), 2)
            self.assertTrue(any("linux-home-path" in h for h in hits))
            self.assertTrue(any("windows-home-path" in h for h in hits))

    def test_catches_scratch_tokens_cgnat_and_binary_paths(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            scratch = ".t3" + "/scratch/run-1"
            cgnat = "100." + "88.12.34"
            tok = "ghp_" + "A" * 36
            (root / "leak.txt").write_text(f"dir={scratch}\nip={cgnat}\ntok={tok}\n", encoding="utf-8")
            bin_path = ("/" + "home/" + "realperson42/src/main.go").encode("ascii")
            (root / "tool.bin").write_bytes(b"\x7fELF\x00\x00" + bin_path + b"\x00")
            hits = privacy_scan.scan_repo(root)
            labels = " ".join(hits)
            self.assertIn("scratch-session-path", labels)
            self.assertIn("tailscale-cgnat-ip", labels)
            self.assertIn("github-token", labels)
            self.assertIn("binary-home-path", labels)

    def test_respects_privacy_allowlist(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ip = "100." + "64.77.1"
            (root / "net_test.py").write_text(f"TEST_IP = '{ip}'\n", encoding="utf-8")
            (root / ".privacy-allow").write_text("net_test.py:100\\.64\\.77\\.1\n", encoding="utf-8")
            self.assertEqual(privacy_scan.scan_repo(root), [])


if __name__ == "__main__":
    unittest.main()
