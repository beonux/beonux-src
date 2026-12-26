"""Check that the image takes all its text fonts from the beonux-fonts package."""

import hashlib
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILY = r"^Beonux Sans( [A-Z0-9]\w*)*$"


class TestFonts(unittest.TestCase):
    """Test suite `TestFonts`."""

    def test_the_package_is_pinned(self):
        """One full commit names the fonts, and the package checks every file."""
        recipe = (ROOT / "packages/beonux-fonts/PKGBUILD").read_text(encoding="utf-8")
        self.assertRegex(recipe, r"(?m)^_fonts=[0-9a-f]{40}$")
        self.assertIn("sha256sum --quiet -c SHA256SUMS", recipe)

    def test_fallback_only_names_beonux_fonts(self):
        """The fallback list reaches other languages through the same family."""
        tree = ET.parse(ROOT / "mkosi.extra/etc/fonts/conf.d/60-beonux.conf")
        lists = [group for tag in ("accept", "prefer") for group in tree.iter(tag)]
        named = {item.text for group in lists for item in group}
        self.assertIn("Beonux Sans Arabic", named)
        self.assertEqual({name for name in named if not re.match(FAMILY, name)}, set())

    def test_the_image_installs_no_other_text_font(self):
        """Every other text font is replaced by the Beonux fonts package."""
        packages = set(re.findall(r"(?m)^ {4}([a-z0-9-]+)$", (ROOT / "mkosi.conf").read_text(encoding="utf-8")))
        self.assertIn("beonux-fonts", packages)
        recipe = (ROOT / "packages/beonux-fonts/PKGBUILD").read_text(encoding="utf-8")
        self.assertIn("conflicts=('adwaita-fonts')", recipe)
        self.assertEqual({p for p in packages if p.startswith(("noto-", "inter-", "ttf-jetbrains"))}, set())
        self.assertFalse((ROOT / "mkosi.extra/usr/share/fonts").exists())

    def test_the_login_screen_uses_beonux_fonts(self):
        """The login screen's own typefaces are patched out of its package."""
        recipe = (ROOT / "packages/dux-greeter/PKGBUILD").read_text(encoding="utf-8")
        patch = (ROOT / "packages/dux-greeter/beonux-fonts.patch").read_bytes()
        self.assertIn(hashlib.sha256(patch).hexdigest(), recipe)
        self.assertIn("rm -r dux-qml-common/DCommon/assets/fonts/{google-sans-flex,dm-serif-display,notable,gochi-hand}", recipe)


if __name__ == "__main__":
    unittest.main()
