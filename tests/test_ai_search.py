"""Automated module for `tests/test_ai_search.py`."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEARCH_BIN = ROOT / "mkosi.extra" / "usr" / "bin" / "beonux-search"
ASSIST_BIN = ROOT / "mkosi.extra" / "usr" / "bin" / "beonux-assist"
ZSH_WIDGET = ROOT / "mkosi.extra" / "etc" / "zsh" / "beonux-shift-tab.zsh"


class TestBeonuxAISearch(unittest.TestCase):
    """Test suite `TestBeonuxAISearch`."""
    def setUp(self):
        """Run `setUp`."""
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        (self.home / "notes").mkdir()
        (self.home / "notes" / "roadmap.md").write_text("Beonux AI notes", encoding="utf-8")
        (self.home / ".ssh").mkdir()
        (self.home / ".ssh" / "id_ed25519").write_text("PRIVATE", encoding="utf-8")
        (self.home / "secret.key").write_text("KEY", encoding="utf-8")
        (self.home / ".aiignore").write_text("ignored_dir/\n", encoding="utf-8")
        (self.home / "ignored_dir").mkdir()
        (self.home / "ignored_dir" / "roadmap_secret.md").write_text("hidden", encoding="utf-8")

    def tearDown(self):
        """Run `tearDown`."""
        self.tmp.cleanup()

    def env(self):
        """Run `env`."""
        return dict(
            os.environ,
            HOME=str(self.home),
            XDG_CONFIG_HOME=str(self.home / ".config"),
            XDG_DATA_HOME=str(self.home / ".local" / "share"),
        )

    def test_search_respects_exclusions_and_aiignore(self):
        """Run `test_search_respects_exclusions_and_aiignore`."""
        out = subprocess.check_output(
            ["python3", str(SEARCH_BIN), "roadmap", "--scope", "files", "--root", str(self.home), "--json"],
            text=True,
            env=self.env(),
        )
        data = json.loads(out)
        self.assertTrue(Path(data["db"]).name == "search.db" and Path(data["db"]).exists())
        paths = [r["rel"] for r in data["results"]]
        self.assertIn("notes/roadmap.md", paths)
        self.assertNotIn("ignored_dir/roadmap_secret.md", paths)

    def test_search_blocks_keys_and_ssh(self):
        """Run `test_search_blocks_keys_and_ssh`."""
        out = subprocess.check_output(
            ["python3", str(SEARCH_BIN), "secret", "--scope", "files", "--root", str(self.home), "--json"],
            text=True,
            env=self.env(),
        )
        self.assertEqual(json.loads(out)["count"], 0)

    def test_assist_suggest_and_policy_gating(self):
        """Run `test_assist_suggest_and_policy_gating`."""
        out = subprocess.check_output(
            ["python3", str(ASSIST_BIN), "suggest", "beonux-ctl", "--json"],
            text=True,
            env=self.env(),
        )
        sug = json.loads(out)
        self.assertTrue(any("beonux-ctl status" in s["command"] for s in sug["suggestions"]))

        # Disable file read via policy and confirm search returns empty
        subprocess.check_call(
            ["python3", str(ASSIST_BIN), "policy", "--allow-read", "false"],
            stdout=subprocess.DEVNULL,
            env=self.env(),
        )
        out2 = subprocess.check_output(
            ["python3", str(SEARCH_BIN), "roadmap", "--scope", "files", "--root", str(self.home), "--json"],
            text=True,
            env=self.env(),
        )
        self.assertEqual(json.loads(out2)["count"], 0)

    def test_shift_tab_zsh_syntax(self):
        """Run `test_shift_tab_zsh_syntax`."""
        res = subprocess.run(["zsh", "-n", str(ZSH_WIDGET)], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_assist_setup_sha256_verification(self):
        """Run `test_assist_setup_sha256_verification`."""
        import hashlib
        # Capture the activation request without changing the host user session.
        manager = self.home / "systemctl"
        manager.write_text('#!/bin/sh\necho "$@" >> "$HOME/activation"\n')
        manager.chmod(0o755)
        env = self.env()
        env["PATH"] = str(self.home) + os.pathsep + env["PATH"]
        src = self.home / "mock.gguf"
        src.write_bytes(b"beonux-mock-gguf")
        good_sha = hashlib.sha256(b"beonux-mock-gguf").hexdigest()
        res = subprocess.run(
            ["python3", str(ASSIST_BIN), "setup", "--url", src.as_uri(), "--sha256", good_sha],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue((self.home / ".local" / "share" / "beonux" / "models" / "default.gguf").exists())

        bad = subprocess.run(
            ["python3", str(ASSIST_BIN), "setup", "--url", src.as_uri(), "--sha256", "0" * 64, "--force"],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("SHA-256 mismatch", bad.stderr)
        self.assertEqual((self.home / "activation").read_text().splitlines(),
                         ["--user enable --now beonux-ai.service"])


if __name__ == "__main__":
    unittest.main()
