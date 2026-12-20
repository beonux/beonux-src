# Beonux Architecture

## Trust Chain

```
UEFI Secure Boot -> systemd-boot -> Signed UKI (linux-cachyos + mkosi-initrd + usrhash=)
                                       |
                                       +--> dm-verity (/usr EROFS, read-only)
                                       +--> LUKS2 + TPM2 (PCR 7 + signed PCR 11) -> Btrfs (@, @home, @var-log, @snapshots)
```

## Components
- **OS Image:** `mkosi` builds `v3`, `v4`, and `znver4` hermetic images (`mkosi.conf`, `mkosi.repart/`).
- **Desktop:** `greetd` -> `niri` (`v26.04`) + `beonux-shell` (`sebastienrousseau/beonux-shell`, `DMS_SHELL_DIR=/usr/share/beonux/shell`) + `kitty` + `Files` (`yazi`).
- **Control Plane:** `beonux-ctl` (Rust, zero dependencies, `#![forbid(unsafe_code)]`), `beonux-health.service` (gates `systemd-bless-boot.service`), `systemd-sysupdate` (`v0.0.N` A/B slots).
- **Extensions (`sysext/`):** Optional `beonux-craft` and `beonux-devtools` layers keep the core verified `/usr` image under the 2.2 GiB target.
