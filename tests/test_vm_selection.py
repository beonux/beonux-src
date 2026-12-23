"""Automated module for `tests/test_vm_selection.py`."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/select-vm-image.py"


class VmSelectionTests(unittest.TestCase):
    """Test suite `VmSelectionTests`."""
    def test_split_payloads_cannot_be_selected_as_a_disk(self):
        """Run `test_split_payloads_cannot_be_selected_as_a_disk`."""
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            stem = "beonux-v3_0.0.1-dev.17"
            config = {"name": "beonux-v3", "output_format": "disk"}
            (directory / (stem + ".manifest")).write_text(json.dumps({"config": config}))
            (directory / (stem + ".usr.raw.zst")).touch()
            cmd = [sys.executable, SCRIPT, directory, "beonux-v3"]
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            full = directory / (stem + ".raw.zst")
            full.touch()
            self.assertEqual(subprocess.check_output(cmd, text=True).strip(), str(full))
