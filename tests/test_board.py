#!/usr/bin/env python3
"""Validate the published cheongyak-board static page without unlocking it."""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
README = ROOT / "README.md"
NOJEKYLL = ROOT / ".nojekyll"

ENC_RE = re.compile(r"const ENC = (\{.*?\});", re.S)
SCRIPT_RE = re.compile(r"<script>(.*)</script>", re.S)
ID_RE = re.compile(r'\bid="([^"]+)"')
SECRET_RE = re.compile(
    r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|"
    r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----)"
)


class BoardPublishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = INDEX.read_text(encoding="utf-8")
        cls.readme = README.read_text(encoding="utf-8")

    def test_required_files_exist(self) -> None:
        self.assertTrue(INDEX.is_file())
        self.assertTrue(README.is_file())
        self.assertTrue(NOJEKYLL.is_file())

    def test_html_shell(self) -> None:
        self.assertTrue(self.html.lstrip().lower().startswith("<!doctype html>"))
        self.assertIn('<html lang="ko">', self.html)
        self.assertIn('name="viewport"', self.html)
        self.assertIn("우리 청약 상황판", self.html)
        self.assertIn("</html>", self.html)

    def test_payload_stays_encrypted(self) -> None:
        self.assertIn("let DATA = /*__DATA__*/null;", self.html)
        self.assertNotRegex(self.html, r"let DATA = /\*__DATA__\*/\{")
        match = ENC_RE.search(self.html)
        self.assertIsNotNone(match, "encrypted payload ENC is missing")
        enc = json.loads(match.group(1))
        self.assertEqual(set(enc), {"salt", "iv", "ct", "iter"})
        self.assertGreaterEqual(int(enc["iter"]), 100_000)
        self.assertGreaterEqual(len(enc["salt"]), 16)
        self.assertGreaterEqual(len(enc["iv"]), 12)
        self.assertGreater(len(enc["ct"]), 1000)

    def test_lock_screen_without_login(self) -> None:
        self.assertIn('id="lock"', self.html)
        self.assertIn('id="lockForm"', self.html)
        self.assertIn('id="pass"', self.html)
        self.assertIn('type="password"', self.html)
        self.assertIn("crypto.subtle", self.html)
        self.assertIn("PBKDF2", self.html)
        self.assertIn("AES-GCM", self.html)

    def test_unique_static_ids(self) -> None:
        ids = [value for value in ID_RE.findall(self.html) if " " not in value and "+" not in value]
        dupes = [item for item, count in Counter(ids).items() if count > 1]
        self.assertEqual(dupes, [])
        for required in ("lock", "app", "theme", "grid", "stamp"):
            self.assertIn(required, ids)

    def test_script_syntax(self) -> None:
        match = SCRIPT_RE.search(self.html)
        self.assertIsNotNone(match, "inline script is missing")
        script = match.group(1)
        self.assertIn("function decrypt", script)
        self.assertIn("function tryUnlock", script)
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
            handle.write(script)
            path = handle.name
        try:
            result = subprocess.run(
                ["node", "--check", path],
                capture_output=True,
                text=True,
                check=False,
            )
        finally:
            Path(path).unlink(missing_ok=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_no_committed_secrets(self) -> None:
        for path in (INDEX, README):
            text = path.read_text(encoding="utf-8")
            found = SECRET_RE.search(text)
            self.assertIsNone(found, f"possible secret material in {path.name}")

    def test_readme_describes_generated_board(self) -> None:
        self.assertIn("cheongyak-watch", self.readme)
        self.assertIn("index.html", self.readme)
        self.assertIn("암호", self.readme)
        self.assertRegex(self.readme, r"python3 -m unittest")


if __name__ == "__main__":
    unittest.main()
