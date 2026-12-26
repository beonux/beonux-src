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

    def test_our_packages_win_over_outside_ones(self) -> None:
        """pacman takes a package from the first repository that has the name.

        CachyOS also has a dux-greeter, and it replaced ours while the local
        repository came last.
        """
        configs = sorted(ROOT.glob("mkosi.profiles/*/sandbox/etc/pacman.conf"))
        self.assertTrue(configs)
        for config in configs:
            with self.subTest(profile=config.parts[-4]):
                text = config.read_text(encoding="utf-8")
                first = re.search(r"(?m)^(?:Include = (\S+)|\[(?!options\]).*\])$", text)
                self.assertEqual(first[1], "/etc/mkosi-local.conf")

    def test_image_leaves_out_claude_squad(self) -> None:
        """The owner removed it from the image (decision D38)."""
        packages = (ROOT / "mkosi.conf").read_text(encoding="utf-8").split()
        self.assertFalse("claude-squad" in packages, "it is listed in mkosi.conf")


if __name__ == "__main__":
    unittest.main()
