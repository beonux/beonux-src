"""Regression checks for update targeting and boot approval."""
import configparser
from pathlib import Path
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

    def test_boot_approval_waits_for_the_trial(self):
        """Approve a boot only through `beonux-upgrade health`, which may take a minute."""
        unit = (ROOT / "mkosi.extra/usr/lib/systemd/system/beonux-health.service").read_text(encoding="utf-8")
        settings = [line.split("=", 1) for line in unit.splitlines() if "=" in line and line[0] != "#"]
        self.assertEqual([v for k, v in settings if k == "ExecStart"], ["/usr/bin/beonux-upgrade health"])
        self.assertGreater(int(dict(settings)["TimeoutStartSec"]), 60)
        self.assertEqual(dict(settings)["RequiredBy"], "boot-complete.target")
