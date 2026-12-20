"""Automated module for `tests/test_image_sbom.py`."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/image-sbom.py"


class ImageInventoryTests(unittest.TestCase):
    """Test suite `ImageInventoryTests`."""
    def test_published_inventory_matches_package_manifest(self):
        """Run `test_published_inventory_matches_package_manifest`."""
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp, "image.manifest")
            output = Path(tmp, "image.cdx.json")
            record = {"name": "niri", "version": "26.04", "type": "pkg", "architecture": "x86_64"}
            data = {"manifest_version": 1, "config": {"name": "beonux-v3", "version": "0.0.1"},
                    "packages": [record]}
            manifest.write_text(json.dumps(data))
            subprocess.run([sys.executable, SCRIPT, manifest, output], check=True)
            bom = json.loads(output.read_text())
            self.assertEqual(bom["metadata"]["component"]["name"], "beonux-v3")
            self.assertEqual([(p["name"], p["version"]) for p in bom["components"]],
                             [("niri", "26.04")])
            manifest.write_text(json.dumps({**data, "packages": []}))
            failure = subprocess.run([sys.executable, SCRIPT, manifest, output], capture_output=True)
            self.assertNotEqual(failure.returncode, 0)
