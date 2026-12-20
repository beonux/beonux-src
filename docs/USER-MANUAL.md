# Beonux Core user manual

## Choose a build

Start with x86-64-v3 on a compatible Intel or AMD PC. Choose znver4 for the AMD Zen 4 and Zen 5 reference tier. An Intel Mac also needs model-specific keyboard, graphics, storage and wireless testing. Apple silicon can emulate an x86 guest for development.

The Core artefact is a system disk image. For a live desktop on USB, follow the [Beonux ISO guide](https://github.com/beonux/beonux-iso/blob/feat/v0.0.1/docs/LIVE-ISO.md). Confirming installation replaces the selected drive.

## Verify a development build

Open the image workflow for the revision you want to test. Download the profile artefact and extract it in an empty directory. Run

```sh
sha256sum -c SHA256SUMS
```

Keep the full disk image and its matching manifest together. The three files with a partition UUID in their names contain the system, its verity hash tree and its verity signature. The full disk ends in `.raw.zst` immediately after the version. The GPT report lists the two system slots and the CycloneDX inventory lists installed packages for this build. A release signature and a trusted public key establish publisher identity independently of archive checksums.

## Start a disposable session

From a Linux checkout, place the extracted files in `mkosi.output/` and run

```sh
make test-vm PROFILE=x86-64-v3
```

Install QEMU with an x86 system emulator, OVMF firmware, Zstandard and Python first. The harness selects the full disk through its manifest. It creates a temporary writable guest disk and firmware state. Work saved in this VM is discarded when the harness exits. Emulation on ARM has different performance from native hardware.

## Check what started

Run these commands in the guest and save the output with the image checksum.

```sh
beonux-ctl status
findmnt -T /usr -o TARGET,SOURCE,FSTYPE,OPTIONS
lsblk -o NAME,PARTLABEL,PARTTYPE,FSTYPE,MOUNTPOINTS
bootctl list
systemctl status beonux-health.service
ss -tulnp
```

The expected system filesystem is EROFS. The writable root uses Btrfs. Inspect the active device mapping and kernel command line to confirm verity on this boot. Record loopback listeners separately from sockets bound to a network interface. Enabling the optional local AI server can add a loopback listener.

## Evaluate updates

Use a disposable guest with persistent test data for recovery trials. Record the active boot entry, installed image version and a digest of a test file before and after the trial. Preserve the serial log if the system fails to boot. The preview still requires a verified signed payload set, available slots and a successful fallback trial before you can rely on automatic recovery.

## Get help

Include the commit, image ID, CPU model, firmware version, observed behaviour and reproduction steps in an [issue](https://github.com/beonux/beonux-src/issues). Keep credentials and private keys out of logs. Use the [private reporting guidance](https://github.com/beonux/beonux-src/blob/feat/v0.0.1/SECURITY.md) for a security concern.
