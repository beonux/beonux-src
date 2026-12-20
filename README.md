# Beonux

An immutable, atomic, Rust-first Linux workstation distribution based on [CachyOS](https://github.com/CachyOS) repositories and kernels, shipping solely [niri](https://github.com/niri-wm/niri), [beonux-shell](https://github.com/sebastienrousseau/beonux-shell) (customised from [dux-shell](https://github.com/duxlabs-dev/dux-shell)), [beonux-icons](https://github.com/sebastienrousseau/beonux-icons), `dux-greeter`, and `kitty`.

<p align="center">
  <img src="docs/assets/beonux-demo.gif" alt="Beonux OS demo: boot splash, greeter, Dusk desktop, launcher, control centre, notifications, overview, kitty, Files, and power menu" width="100%" />
</p>

## Design Goals

- **Speed & Minimal Footprint:** CachyOS `znver4` (Zen 4/5 reference tier), `x86-64-v3`, and `x86-64-v4` repositories; `linux-cachyos` (BORE scheduler, Clang ThinLTO); EROFS (LZ4HC) read-only `/usr`; `zram` swap; base image under 5 GiB uncompressed.
- **Stability on Latest Kernels:** Immutable A/B partitions updated atomically via `systemd-sysupdate` (`beonux-ctl update`) from GitHub Releases, with `systemd-boot` boot counting and automatic rollback (`systemd-bless-boot` + `beonux-health.service`).
- **Security:** UEFI Secure Boot + signed Unified Kernel Images (UKIs) + `dm-verity` block-level `/usr` verification + LUKS2/TPM2 encrypted user data + AppArmor/Landlock/Yama/Lockdown LSM stack + default-deny `nftables` + DNS-over-TLS + NTS (`ntpd-rs`) + `sudo-rs`. No default credentials or autologin (`beonux-create-account` provisions the first user at first boot).
- **Design System & Icons:** Complete Dusk and Porcelain surfaces powered by [beonux-icons](https://github.com/sebastienrousseau/beonux-icons) (all 20 Ceramic & Symbols themes), `beonux Display` + `Inter` + `JetBrains Mono` typography, and [beonux-shell](https://github.com/sebastienrousseau/beonux-shell) (`mkosi.extra/usr/share/beonux/shell`).
- **Apps & Runtimes:** Sandboxed GUI apps via Flatpak (including **Bazaar** `io.github.kolunmi.Bazaar` and Chrome on first login) and user developer runtimes via `mise` / `chezmoi` (`beonux-ctl dotfiles <repo>`).
- **Reference Hardware:** First-class out-of-the-box support for the **Geekom A9 (AMD)** (Zen 5, RDNA 3.5 Radeon 890M/8060S, XDNA2 NPU, Wi-Fi 7, Bluetooth 5.4, Dual 2.5GbE/10GbE, USB4, AMD fTPM 2.0).

## Profiles

| Profile | Target | Command |
| :--- | :--- | :--- |
| `znver4` (default) | AMD Zen 4 / Zen 5 (Geekom A9 Max / Mega) | `make build PROFILE=znver4` |
| `x86-64-v3` | Intel Haswell+ / AMD Zen 1-3 | `make build PROFILE=x86-64-v3` |
| `x86-64-v4` | Intel AVX-512 | `make build PROFILE=x86-64-v4` |
| `nvidia` | Optional NVIDIA open kernel modules (`linux-cachyos-nvidia-open`) | `make build PROFILE=znver4,nvidia` |

## Repository Structure

```text
beonux/
├── mkosi.conf                      # Base immutable Arch/CachyOS image config
├── mkosi.profiles/                 # CPU microarchitecture & optional NVIDIA profiles
├── mkosi.repart/                   # Discoverable GPT layout (ESP, dm-verity, EROFS, btrfs)
├── mkosi.extra/                    # Hardening, sysupdate.d, niri, beonux-shell, beonux-icons
├── mkosi.postinst                  # Image finalisation (services, sudo-rs, AppArmor)
├── packages/dux-greeter/           # Pinned-source reproducible PKGBUILD
├── scripts/                        # Local build, policy checks, and QEMU screenshot/VM scripts
├── docs/IMPLEMENTATION-PLAN.md     # Architecture & phased implementation plan
└── .github/workflows/              # Automated multi-profile builds & GitHub Releases OTA
```

## Quick Start

Building `mkosi` images requires Linux (on macOS, `scripts/build-local.sh` automatically delegates to a Lima or OrbStack Linux VM).

```bash
# 1. Validate configs, scripts, image policy, and unit tests
make test

# 2. Build the znver4 (Geekom A9) image
make build PROFILE=znver4

# 3. Boot and test the built image in QEMU (OVMF + swtpm + VirtIO-GPU)
make test-vm PROFILE=znver4
```

## Documentation

- [Architecture & Implementation Plan](docs/IMPLEMENTATION-PLAN.md)
- [Design System](docs/DESIGN-SYSTEM.md)

## Licence

MIT Licence. See [LICENSE](LICENSE).
