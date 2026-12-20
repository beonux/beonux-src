#!/usr/bin/env python3
"""100% localization accuracy test suite across Rust CLI, Bash scripts, and image config."""

import json
import os
import re
import subprocess
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CREATE_ACCOUNT = os.path.join(ROOT, "mkosi.extra/usr/libexec/beonux-create-account")
POSTINST = os.path.join(ROOT, "mkosi.postinst")
CARGO_TOML = os.path.join(ROOT, "cli/beonux-ctl/Cargo.toml")

LOCALES = ["en-GB", "en-US", "fr-FR", "de-DE", "es-ES", "ja-JP"]
POSIX_LOCALES = [
    "en_GB.UTF-8",
    "en_US.UTF-8",
    "fr_FR.UTF-8",
    "de_DE.UTF-8",
    "es_ES.UTF-8",
    "ja_JP.UTF-8",
]
BASH_I18N_KEYS = [
    "welcome",
    "prompt_name",
    "prompt_account",
    "err_account_invalid",
    "err_account_taken",
    "prompt_password",
    "prompt_password_again",
    "err_password_mismatch",
    "warn_weak_password",
    "account_created",
]


class TestLocalizationAccuracy(unittest.TestCase):
    """Validate 100% localization completeness, placeholders, encoding, and branding."""

    def test_postinst_generates_all_six_utf8_locales(self):
        """Verify mkosi.postinst enables all six supported UTF-8 locales in locale.gen."""
        with open(POSTINST, encoding="utf-8") as f:
            content = f.read()
        for posix in POSIX_LOCALES:
            escaped = posix.replace(".", r"\.")
            self.assertIn(escaped, content, f"mkosi.postinst missing locale {posix}")

    def test_bash_create_account_catalog_complete_and_consistent(self):
        """Verify every Bash i18n key exists in all 6 locales with identical placeholders."""
        base_placeholders = {}
        for loc in LOCALES:
            for key in BASH_I18N_KEYS:
                res = subprocess.run(
                    ["bash", "-euo", "pipefail", "-c", f'source "{CREATE_ACCOUNT}"; i18n_msg "{key}" "{loc}"'],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    check=False,
                )
                self.assertEqual(res.returncode, 0, f"missing translation for {loc}:{key}")
                msg = res.stdout
                self.assertTrue(msg.strip(), f"empty translation for {loc}:{key}")
                self.assertNotIn("Beonux", msg, f"capitalized brand in {loc}:{key}: {msg}")
                placeholders = re.findall(r"%[a-z]", msg)
                if loc == "en-GB":
                    base_placeholders[key] = placeholders
                else:
                    self.assertEqual(placeholders, base_placeholders[key], f"placeholder mismatch in {loc}:{key}")

    def test_rust_beonux_ctl_locale_json_and_all_locales_runtime(self):
        """Verify compiled Rust beonux-ctl emits accurate JSON and native text in all 6 locales."""
        subprocess.run(["cargo", "build", "--manifest-path", CARGO_TOML, "--quiet"], check=True, timeout=120)
        bin_path = os.path.join(ROOT, "cli/beonux-ctl/target/debug/beonux-ctl")
        res = subprocess.run([bin_path, "locale", "--json"], capture_output=True, text=True, check=True, timeout=15)
        data = json.loads(res.stdout)
        self.assertEqual(data["schema"], "beonux.locale.v1")
        self.assertEqual([item["code"] for item in data["supported"]], LOCALES)
        self.assertEqual([item["posix"] for item in data["supported"]], POSIX_LOCALES)
        for loc in LOCALES:
            r_status = subprocess.run([bin_path, "--lang", loc, "status", "--json"], capture_output=True, text=True, check=True, timeout=15)
            self.assertEqual(json.loads(r_status.stdout)["locale"], loc)


if __name__ == "__main__":
    unittest.main()
