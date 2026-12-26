#!/usr/bin/env python3
"""Every package we build must come from one fixed commit."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestPackageSources(unittest.TestCase):
    """A source without a commit can change between two builds."""

    def test_every_git_source_names_a_full_commit(self) -> None:
        """Follow the variable a recipe uses and check that it is a commit."""
        recipes = sorted(ROOT.glob("packages/*/PKGBUILD"))
        self.assertTrue(recipes)
        for recipe in recipes:
            text = recipe.read_text(encoding="utf-8")
            for source in re.findall(r'git\+[^"\s]+', text):
                with self.subTest(recipe=recipe.parent.name, source=source):
                    pin = re.search(r"#commit=\$\{(\w+)\}$", source)
                    self.assertIsNotNone(pin, "no commit is named")
                    self.assertRegex(text, rf"(?m)^{pin[1]}=[0-9a-f]{{40}}$")

    def test_image_leaves_out_claude_squad(self) -> None:
        """The owner removed it from the image (decision D38)."""
        packages = (ROOT / "mkosi.conf").read_text(encoding="utf-8").split()
        self.assertFalse("claude-squad" in packages, "it is listed in mkosi.conf")


if __name__ == "__main__":
    unittest.main()
