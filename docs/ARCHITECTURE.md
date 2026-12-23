# How Beonux fits together

The [image recipe](../mkosi.conf) selects an Arch userspace and the CachyOS kernel. Separate [CPU profiles](../mkosi.profiles/) select repositories and hardware packages. The installed system image and the live USB have different package lists.

## Files and startup

[Partition recipes](../mkosi.repart/) describe an EFI system partition, EROFS for /usr, a matching dm-verity hash partition and a writable Btrfs root that includes /home and /var. Verification depends on a trustworthy root hash. Check the active mappings before making claims about integrity or encryption.

[Image finalisation](../mkosi.postinst) configures the graphical greeter when installed. A text sign-in is available as a fallback. Niri arranges the windows. [Beonux Shell](https://github.com/beonux/beonux-shell/tree/feat/v0.0.1) supplies the bar, dock, launcher and controls. Kitty hosts the terminal and Yazi file manager.

## Updates

The installed [shell wrapper](../mkosi.extra/usr/bin/beonux-ctl) delegates to systemd-sysupdate. The [Rust utility](../cli/beonux-ctl/src/main.rs) currently provides diagnostics. The [health service](../mkosi.extra/usr/lib/systemd/system/beonux-health.service) is intended to gate boot approval. See [release checks](RELEASE-CHECKS.md) for the separate evidence needed for automatic recovery.

The update rules select the usr data, hash and signature partition types. The writable root partition holds persistent state. The preview image currently provisions one data/hash pair. Completing an A/B update requires a provisioned spare set, authenticated release inputs, matching boot metadata and a tested fallback. The development build does not produce a root-hash signature payload. Keep the signature rule in place until a signed release is available.
