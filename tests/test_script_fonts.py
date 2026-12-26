"""Check the pinned list of language fonts and the fallback order that uses it."""

import csv
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestScriptFonts(unittest.TestCase):
    """Test suite `TestScriptFonts`."""

    def setUp(self):
        """Read the list once for each test."""
        with (ROOT / "scripts/script-fonts.tsv").open(encoding="utf-8", newline="") as table:
            self.rows = list(csv.reader(table, delimiter="\t"))

    def test_every_design_is_pinned(self):
        """Every address names a commit and every file a digest."""
        self.assertEqual(len({row[0] for row in self.rows}), len(self.rows))
        for family, address, digest in self.rows:
            self.assertRegex(family, r"^Beonux Sans [A-Z]")
            self.assertRegex(address, r"^https://raw\.githubusercontent\.com/google(fonts/noto-emoji|/fonts)/[0-9a-f]{40}/")
            self.assertRegex(digest, r"^[0-9a-f]{64}$")

    def test_fallback_only_names_beonux_fonts_that_exist(self):
        """A misspelt family would silently lose a language."""
        built = {row[0] for row in self.rows} | {"Beonux Sans", "Beonux Sans Mono", "Beonux Sans Caption", "Beonux Sans Compact"}
        tree = ET.parse(ROOT / "mkosi.extra/etc/fonts/conf.d/60-beonux.conf")
        named = {item.text for tag in ("accept", "prefer") for group in tree.iter(tag) for item in group}
        named |= {item.text for edit in tree.iter("edit") for item in edit.iter("string")}
        self.assertEqual({name for name in named if name.startswith("Beonux")} - built, set())
        self.assertIn("Beonux Sans Arabic", named)

    def test_the_image_installs_no_other_text_font(self):
        """Inter and Noto are replaced by the Beonux fonts package."""
        packages = set(re.findall(r"(?m)^ {4}([a-z0-9-]+)$", (ROOT / "mkosi.conf").read_text(encoding="utf-8")))
        self.assertIn("beonux-fonts", packages)
        self.assertEqual({p for p in packages if p.startswith(("noto-", "inter-"))}, set())


if __name__ == "__main__":
    unittest.main()
