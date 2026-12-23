"""Regression checks for update targeting and boot approval."""
import configparser
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BootPolicyTests(unittest.TestCase):
    """Test suite `BootPolicyTests`."""
    def test_transfer_payloads_only_write_usr_slots(self):
        """Run `test_transfer_payloads_only_write_usr_slots`."""
        found = {}
        for path in (ROOT / "mkosi.extra/usr/lib/sysupdate.d").glob("*.transfer"):
            transfer = configparser.ConfigParser(interpolation=None)
            transfer.read(path)
            target = transfer["Target"]
            if target["Type"] == "partition":
                kind = target["MatchPartitionType"]
                self.assertNotIn(kind, found)
                found[kind] = transfer["Source"]["MatchPattern"]
        self.assertEqual(found, {
            kind: f"%M_@v.{kind}.@u.raw.zst"
            for kind in ("usr", "usr-verity", "usr-verity-sig")
        })

    def test_update_exposes_boot_entry_after_partitions(self):
        """Run `test_update_exposes_boot_entry_after_partitions`."""
        transfers = sorted((ROOT / "mkosi.extra/usr/lib/sysupdate.d").glob("*.transfer"))
        uki = configparser.ConfigParser(interpolation=None)
        uki.read(transfers[-1])
        self.assertEqual(uki["Target"]["Type"], "regular-file")
        self.assertEqual(uki["Target"]["PathRelativeTo"], "boot")
        self.assertEqual(uki["Target"]["Path"], "/EFI/Linux")

    def test_failed_unit_probe(self):
        """Run `test_failed_unit_probe`."""
        with tempfile.TemporaryDirectory() as directory:
            systemctl = Path(directory, "systemctl")
            for probe, expected in [("exit 0", 0), ("echo failed.service", 1), ("exit 7", 7)]:
                with self.subTest(probe=probe):
                    systemctl.write_text("#!/bin/sh\n" + probe + "\n")
                    systemctl.chmod(0o755)
                    result = subprocess.run(
                        [ROOT / "mkosi.extra/usr/libexec/beonux-check-failed-units"],
                        env={**os.environ, "PATH": directory + os.pathsep + os.environ["PATH"]},
                        capture_output=True,
                    )
                    self.assertEqual(result.returncode, expected)
