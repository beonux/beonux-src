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

    def test_first_boot_entry_has_the_name_updates_use(self):
        """mkosi expands %i in mkosi.conf before a profile sets its own ImageId.

        The entry was then beonux_<version>.efi, which neither an update nor a
        rollback counts as a copy of beonux-v3.
        """
        for profile in ("x86-64-v3", "x86-64-v4", "znver4", "installer"):
            with self.subTest(profile=profile):
                text = (ROOT / f"mkosi.profiles/{profile}/mkosi.conf").read_text(encoding="utf-8")
                self.assertRegex(text, r"(?ms)^ImageId=.*^UnifiedKernelImageFormat=%i_%v$")

    def test_efi_leads_to_the_mounted_partition(self):
        """systemd mounts the EFI partition at /boot; our tools look in /efi."""
        root = (ROOT / "mkosi.repart/40-root-rw.conf").read_text(encoding="utf-8")
        self.assertNotRegex(root, r"(?m)^MakeDirectories=.*/efi")
        links = (ROOT / "mkosi.extra/usr/lib/tmpfiles.d/beonux-efi.conf")
        self.assertTrue(links.is_file(), "nothing creates the /efi link")
        self.assertRegex(links.read_text(encoding="utf-8"), r"(?m)^L /efi - - - - boot$")

    def test_no_model_server_starts_by_itself(self):
        """Its package enables a web server for every account, open to any web page."""
        script = (ROOT / "mkosi.postinst").read_text(encoding="utf-8")
        self.assertRegex(script, r'(?m)^systemctl --root="\$\{ROOT\}" --global disable llama-server\.service$')

    def test_boot_approval_waits_for_the_trial(self):
        """Approve a boot only through `beonux-upgrade health`, which may take a minute."""
        unit = (ROOT / "mkosi.extra/usr/lib/systemd/system/beonux-health.service").read_text(encoding="utf-8")
        settings = [line.split("=", 1) for line in unit.splitlines() if "=" in line and line[0] != "#"]
        self.assertEqual([v for k, v in settings if k == "ExecStart"], ["/usr/bin/beonux-upgrade health"])
        self.assertGreater(int(dict(settings)["TimeoutStartSec"]), 60)
        self.assertEqual(dict(settings)["RequiredBy"], "boot-complete.target")
