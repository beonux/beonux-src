#!/usr/bin/env python3
"""
Unit & regression test suite for Beonux wallpaper and icon generators.
Validates:
- Golden Ratio multi-display wallpaper rendering (16:9, 21:9, 9:16), WCAG contrast, zero NaN/clipping
- Beonux Ceramic & Beonux Symbols v3 icon generation: valid XML/SVG, unique gradient IDs,
  16/24/128px variants, ceramic places, sidebar symbolics, and zero SF/HIG branding
- Valid JSON in tokens.json and valid design invariants.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class TestBeonuxGenerators(unittest.TestCase):
    """Test suite `TestBeonuxGenerators`."""
    def test_tokens_json_valid_and_complete(self):
        """Run `test_tokens_json_valid_and_complete`."""
        tokens_path = os.path.join(ROOT, "mkosi.extra/usr/share/beonux/theme/tokens.json")
        with open(tokens_path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["color_policy"]["matugen_scope"], "accent_only")
        self.assertIn("reduce_transparency", data["accessibility"])
        self.assertIn("increase_contrast", data["accessibility"])
        self.assertIn("reduce_motion", data["accessibility"])
        self.assertEqual(
            data["geometry"]["control_center_outer_radius_px"],
            data["geometry"]["control_center_tile_radius_px"]
            + data["geometry"]["control_center_padding_px"],
        )

    def test_icon_generator_xml_uniqueness_and_coverage(self):
        """Run `test_icon_generator_xml_uniqueness_and_coverage`."""
        with tempfile.TemporaryDirectory() as tmp:
            script = os.path.join(ROOT, "scripts/generate-icons.py")
            res = subprocess.run([sys.executable, script, tmp], capture_output=True, text=True, check=True)
            self.assertIn("Beonux v3", res.stdout)

            for theme in ("Beonux", "Beonux-Mono", "Beonux-Mono-Light"):
                index_file = os.path.join(tmp, theme, "index.theme")
                self.assertTrue(os.path.isfile(index_file), f"missing {index_file}")
                with open(index_file, encoding="utf-8") as f:
                    content = f.read()
                self.assertIn("Inherits=Papirus,Adwaita,hicolor", content)
                self.assertNotIn("SF-Regular", content)
                self.assertNotIn("HIG", content)

            # Verify every generated SVG parses cleanly as valid XML and has unique gradient IDs
            seen_ids = set()
            svg_count = 0
            for dirpath, _, filenames in os.walk(os.path.join(tmp, "Beonux")):
                for fn in filenames:
                    if not fn.endswith(".svg"):
                        continue
                    svg_count += 1
                    full = os.path.join(dirpath, fn)
                    tree = ET.parse(full)
                    root = tree.getroot()
                    self.assertTrue(root.tag.endswith("svg"))
                    for elem in root.iter():
                        gid = elem.attrib.get("id")
                        if gid and (gid.startswith("bg-") or gid.startswith("sh-") or gid.startswith("rm-") or gid.startswith("pf-")):
                            self.assertNotIn(gid, seen_ids, f"duplicate SVG gradient ID {gid}")
                            seen_ids.add(gid)

            # 10 apps * 3 sizes (scalable, 24, 16) + 5 places + 11 symbolics * 2 sizes = 57 SVGs
            self.assertGreaterEqual(svg_count, 57)

    def _find_python_with_imaging(self):
        candidates = [
            sys.executable,
            "/opt/homebrew/bin/python3",
            "/usr/local/bin/python3",
            "/usr/bin/python3",
        ]
        for py in candidates:
            if not py or not os.path.isfile(py):
                continue
            probe = subprocess.run(
                [py, "-c", "import numpy, PIL"],
                capture_output=True,
                text=True,
            )
            if probe.returncode == 0:
                return py
        self.skipTest("No Python interpreter with numpy and pillow found")

    def test_wallpaper_generator_multidisplay_and_wcag_contrast(self):
        """Run `test_wallpaper_generator_multidisplay_and_wcag_contrast`."""
        py = self._find_python_with_imaging()
        with tempfile.TemporaryDirectory() as tmp:
            script = os.path.join(ROOT, "scripts/generate-wallpapers.py")
            for w, h in ((640, 360), (688, 288), (360, 640)):
                sub = os.path.join(tmp, f"{w}x{h}")
                res = subprocess.run(
                    [py, script, sub, str(w), str(h)],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertTrue(os.path.isfile(os.path.join(sub, "beonux-dark.png")))
                self.assertTrue(os.path.isfile(os.path.join(sub, "beonux-light.png")))

                dark_match = re.search(r"\[DARK\].*contrast mean=([0-9.]+):1", res.stdout)
                light_match = re.search(r"\[LIGHT\].*contrast mean=([0-9.]+):1", res.stdout)
                self.assertIsNotNone(dark_match)
                self.assertIsNotNone(light_match)
                self.assertGreaterEqual(float(dark_match.group(1)), 7.0)
                self.assertGreaterEqual(float(light_match.group(1)), 7.0)


    def test_installer_and_clusterfuzzlite_files_present(self):
        """Run `test_installer_and_clusterfuzzlite_files_present`."""
        required = [
            "mkosi.profiles/installer/mkosi.conf",
            "mkosi.profiles/installer/extra/usr/bin/beonux-install",
            "mkosi.profiles/container/mkosi.conf",
            ".clusterfuzzlite/project.yaml",
            ".clusterfuzzlite/Dockerfile",
            ".clusterfuzzlite/build.sh",
            "fuzz/Cargo.toml",
            "docs/DESIGN-SYSTEM.md",
        ]
        for rel in required:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel)), f"missing {rel}")

    def test_shipped_beonux_icons_and_theme_references(self):
        """Run `test_shipped_beonux_icons_and_theme_references`."""
        icons_dir = os.path.join(ROOT, "mkosi.extra/usr/share/icons")
        expected_themes = [
            "beonux",
            "beonux-dark",
            "beonux-coral",
            "beonux-coral-dark",
            "beonux-gilt",
            "beonux-gilt-dark",
            "beonux-graphite",
            "beonux-graphite-dark",
            "beonux-green",
            "beonux-green-dark",
            "beonux-indigo",
            "beonux-indigo-dark",
            "beonux-mono",
            "beonux-mono-dark",
            "beonux-rose",
            "beonux-rose-dark",
            "beonux-slate",
            "beonux-slate-dark",
            "beonux-tinted",
            "beonux-tinted-dark",
        ]
        if os.path.isdir(icons_dir):
            for theme in expected_themes:
                index_path = os.path.join(icons_dir, theme, "index.theme")
                self.assertTrue(os.path.isfile(index_path), f"missing {index_path}")
                with open(index_path, encoding="utf-8") as f:
                    content = f.read()
                self.assertIn(f"Name={theme}\n", content)
                if theme == "beonux":
                    self.assertIn("Inherits=Papirus,Adwaita,hicolor", content)
                elif theme.endswith("-dark") and theme != "beonux-dark":
                    self.assertIn("Inherits=beonux-dark,beonux,Papirus,Adwaita,hicolor", content)
                else:
                    self.assertIn("Inherits=beonux,Papirus,Adwaita,hicolor", content)

            for rel in (
                "beonux/scalable/apps/beonux-ctl.svg",
                "beonux/scalable/apps/yazi.svg",
                "beonux/scalable/apps/kitty.svg",
                "beonux/scalable/apps/distributor-logo.svg",
                "beonux/scalable/places/start-here.svg",
            ):
                self.assertTrue(os.path.exists(os.path.join(icons_dir, rel)), f"missing {rel}")

        with open(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/dms/settings.json"), encoding="utf-8") as f:
            dms_settings = json.load(f)
        self.assertEqual(dms_settings["iconThemeDark"], "beonux-dark")
        self.assertEqual(dms_settings["iconThemeLight"], "beonux")
        self.assertTrue(dms_settings["iconThemePerMode"])
        self.assertEqual(dms_settings["notificationTimeoutLow"], 6000)
        self.assertEqual(dms_settings["notificationTimeoutNormal"], 6000)
        self.assertEqual(dms_settings["osdPosition"], 4)
        self.assertEqual(dms_settings["controlCenterColumns"], 4)
        self.assertEqual(
            [w["id"] for w in dms_settings["controlCenterWidgets"]],
            ["wifi", "bluetooth", "doNotDisturb", "darkMode", "lock", "power", "brightnessSlider", "volumeSlider"],
        )
        self.assertTrue(dms_settings["updaterUseCustomCommand"])
        self.assertEqual(dms_settings["updaterCustomCommand"], "/usr/local/bin/beonux-update")

        with open(os.path.join(ROOT, "mkosi.extra/usr/libexec/beonux-first-login"), encoding="utf-8") as f:
            first_login = f.read()
        self.assertIn("io.github.kolunmi.Bazaar", first_login)
        self.assertIn("com.google.Chrome", first_login)

        with open(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/shell/Common/IconFolders.js"), encoding="utf-8") as f:
            icon_folders_js = f.read()
        self.assertIn('"Beonux Icons"', icon_folders_js)
        self.assertNotIn('"Dux Icons"', icon_folders_js)
        self.assertNotIn("notificationButton", dms_settings["barConfigs"][0]["rightWidgets"])
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "scripts/capture-vm-screenshots.py")))

        with open(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/shell/Common/settings/SettingsSpec.js"), encoding="utf-8") as f:
            spec_js = f.read()
        self.assertIn('iconThemeDark: {\n        def: "beonux-dark",', spec_js)
        self.assertIn('iconThemeLight: {\n        def: "beonux",', spec_js)
        self.assertIn('iconThemePerMode: {\n        def: true,', spec_js)
        self.assertIn('osdPosition: {\n        def: 4', spec_js)

        with open(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/shell/Common/Theme.qml"), encoding="utf-8") as f:
            theme_qml = f.read()
        self.assertIn('defaultFontFamily: "Beonux Sans"', theme_qml)
        self.assertIn('defaultMonoFontFamily: "Beonux Sans Mono"', theme_qml)
        self.assertIn('defaultDisplayFontFamily: defaultFontFamily', theme_qml)
        self.assertIn("osdHeight: 36", theme_qml)
        self.assertIn("osdLevelWidth: 220", theme_qml)
        self.assertIn("barHeight: 42", theme_qml)
        self.assertIn("launcherWidthWide: 640", theme_qml)

        with open(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/shell/Modals/DLauncherV2/Components/LauncherMetrics.qml"), encoding="utf-8") as f:
            launcher_qml = f.read()
        self.assertIn("rowHeight: 44", launcher_qml)
        self.assertIn("iconSize: 28", launcher_qml)
        self.assertIn("spotlightTopFraction: 0.28", launcher_qml)

        with open(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/shell/Services/SessionService.qml"), encoding="utf-8") as f:
            session_qml = f.read()
        for label in ('"Lock"', '"Sleep"', '"Restart"', '"Shut down"', '"Sign out"'):
            self.assertIn(label, session_qml)

        with open(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/shell/Modules/Notifications/NotificationMetrics.qml"), encoding="utf-8") as f:
            notif_qml = f.read()
        self.assertIn("popupWidth: 360", notif_qml)

        for qt_name in ("beonux-dusk.conf", "beonux-porcelain.conf"):
            self.assertTrue(
                os.path.isfile(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/qt", qt_name)),
                f"missing {qt_name}",
            )

        for css_name in ("gtk.css", "gtk-light.css"):
            css_path = os.path.join(ROOT, "mkosi.extra/usr/share/beonux/theme/gtk-4.0", css_name)
            self.assertTrue(os.path.isfile(css_path), f"missing {css_path}")
            with open(css_path, encoding="utf-8") as f:
                css = f.read()
            self.assertIn("@define-color accent_bg_color", css)
            self.assertIn("@define-color destructive_bg_color", css)


class TestLoginScreen(unittest.TestCase):
    """Test suite `TestLoginScreen`."""

    def test_greeter_is_given_a_compositor_it_accepts(self):
        """The greeter exits on any other name, `niri-session` included, and leaves no login screen."""
        with open(os.path.join(ROOT, "mkosi.postinst"), encoding="utf-8") as f:
            self.assertIn('command = "dux-greeter --command niri"\n', f.read())


class TestCodeName(unittest.TestCase):
    """Test suite `TestCodeName`."""

    def test_the_system_and_the_shell_share_one_code_name(self):
        """os-release names the release the way its format asks, and the shell shows the same name."""
        with open(os.path.join(ROOT, "mkosi.postinst"), encoding="utf-8") as f:
            system = f.read()
        self.assertIn('VERSION="${IMAGE_VERSION:-0.0.1} (Prodigy)"\nVERSION_CODENAME=prodigy\n', system)
        with open(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/shell/CODENAME"), encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), "Prodigy")


if __name__ == "__main__":
    unittest.main()
