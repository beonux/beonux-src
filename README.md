<!-- SPDX-License-Identifier: MIT -->

<p align="center">
  <img src="https://cloudcdn.pro/beonux-icons/v1/logos/beonux-icons.svg" alt="Beonux b logo" width="128" />
</p>

<h1 align="center">beonux-core</h1>

<p align="center">
  A Linux desktop with room for your work, a read-only home for system software and a choice of CachyOS builds.
</p>

<p align="center">
  <a href="https://github.com/beonux/beonux-core/actions"><img src="https://img.shields.io/github/actions/workflow/status/beonux/beonux-core/ci.yml?event=pull_request&amp;style=for-the-badge&amp;logo=github" alt="Build" height="28" /></a>
  <a href="https://github.com/beonux/beonux-core/tree/main"><img src="https://img.shields.io/badge/source-v0.0.1-fc8d62?style=for-the-badge&amp;logo=github" alt="Source v0.0.1" height="28" /></a>
  <a href="docs/ARCHITECTURE.md"><img src="https://img.shields.io/badge/docs-guide-4349C8?style=for-the-badge&amp;labelColor=555555&amp;logo=readthedocs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/beonux/beonux-core"><img src="https://img.shields.io/ossf-scorecard/github.com/beonux/beonux-core?style=for-the-badge&amp;label=OpenSSF%20Scorecard&amp;logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue.svg?style=for-the-badge" alt="Original code licence: MIT OR Apache-2.0" height="28" /></a>
  <a href="#requirements"><img src="https://img.shields.io/badge/Linux-93450a.svg?style=for-the-badge&amp;logo=linux" alt="Linux" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/beonux-shell/v1/images/demo-0.0.1.gif" alt="Beonux Shell on niri. Open the launcher and control centre, then switch from Dusk to Porcelain." width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install)
- [Requirements](#requirements)
- [Quick Start](#quick-start)

**The beonux-core ecosystem**

- [The beonux-core ecosystem](#the-beonux-core-ecosystem)

**Desktop reference**

- [Capabilities at a glance](#capabilities-at-a-glance)
- [Ecosystem comparison](#ecosystem-comparison)
- [Benchmarks](#benchmarks)
- [Features](#features)
- [Configuration](#configuration)
- [Examples](#examples)

**Operational**

- [When not to use beonux-core](#when-not-to-use-beonux-core)
- [Development](#development)
- [Security](#security)
- [Documentation](#documentation)
- [Stability guarantees](#stability-guarantees)
- [License](#license)

---

## Install

**New to Beonux?** [See the workspace](https://github.com/beonux/beonux-shell/tree/main#see-it-in-action) or [read the live USB guide](https://github.com/beonux/beonux-iso/tree/main). This repository builds the installed system. Version 0.0.1 is a source preview.

**Try the installed system in a VM.** Open a successful [v3 image build](https://github.com/beonux/beonux-core/actions/workflows/build-release.yml?query=branch%3Afeat%2Fv0.0.1) and download the `beonux-x86-64-v3` artefact. The [user manual](docs/USER-MANUAL.md) takes you from verifying the download to creating your first account on a disposable disk.

**Building your own image?** Start with a clean checkout.

```sh
git clone --branch feat/v0.0.1 https://github.com/beonux/beonux-core.git
cd beonux-core
```

---

## Requirements

Use a Linux build host with Make, Bash, Zsh, Python, NumPy, Pillow, Rust, Clippy and mkosi. The [image workflow](.github/workflows/build-release.yml) lists the packaging tools and mkosi revision. Use a disposable build environment. The wrapper can delegate to a Linux VM from macOS.

| Start with | Intended hardware | Check before booting |
| :--- | :--- | :--- |
| `x86-64-v3` | Compatible Intel and AMD PCs, including some Intel Macs | Check the full v3 instruction set, UEFI, Wi-Fi, keyboard and storage support. Apple silicon uses a different architecture. |
| `znver4` | AMD Zen 4 and Zen 5 | Check the processor model and firmware settings. |

These are the two starting points. The source also contains an x86-64-v4 profile and an optional NVIDIA configuration.

---

## Quick Start

```sh
make help
make test
```

Start with the policy checks and tests. They inspect the recipe without installing an image. On Linux, select a profile when you are ready to build. The default is `znver4`.

---

## The beonux-core ecosystem

Start with the [Beonux website](https://beonux.github.io/) for a desktop tour, or read the [live USB guide](https://github.com/beonux/beonux-iso/blob/main/docs/LIVE-ISO.md) to try it on your hardware.

| Area | Repository | What you’ll find |
| --- | --- | --- |
| Discover | [beonux.github.io](https://github.com/beonux/beonux.github.io) | Explore the website and see how the desktop works. |
| Discover | [beonux-wiki](https://github.com/beonux/beonux-wiki) | Read the handbook, from the first boot to troubleshooting. |
| Install | [beonux-iso](https://github.com/beonux/beonux-iso) | Build live USB media and try the desktop. |
| Install | [beonux-core](https://github.com/beonux/beonux-core) | Inspect the CachyOS image, CPU profiles and verified system files. |
| Install | [beonux-calamares](https://github.com/beonux/beonux-calamares) | Find the configuration and themes for the graphical installer. |
| Desktop | [beonux-plymouth](https://github.com/beonux/beonux-plymouth) | See the Beonux boot splash. |
| Desktop | [beonux-shell](https://github.com/beonux/beonux-shell) | Explore the panel, launcher and controls for the niri desktop. |
| Desktop | [beonux-icons](https://github.com/beonux/beonux-icons) | Browse the icons for the Dusk and Porcelain themes. |
| Desktop | [beonux-fonts](https://github.com/beonux/beonux-fonts) | Get Beonux Sans, its terminal cut and the language fonts. |
| Desktop | [beonux-settings](https://github.com/beonux/beonux-settings) | Find the default shortcuts, terminal settings and session configuration. |
| System | [beonux-decisions](https://github.com/beonux/beonux-decisions) | Read the yes-or-no rules for updates and rollback, and their proofs. |
| Maintenance | [beonux-upgrade](https://github.com/beonux/beonux-upgrade) | Check for an update, try it once and choose which system to keep. |
| Maintenance | [beonux-recovery](https://github.com/beonux/beonux-recovery) | Inspect the EFI recovery tools for boot slots and Btrfs snapshots. |
| Project | [beonux-press](https://github.com/beonux/beonux-press) | Find screenshots, artwork and notes for reviewers. |
| Project | [.github](https://github.com/beonux/.github) | Visit the organization profile and find the community guidelines. |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| System image | Choose a CPU profile and inspect the protected system files | Build recipe |
| Live USB | Try the desktop before choosing a disk | Preview |
| Updates | Check the running version and the next boot | Integration testing |
| First login | Start with familiar shortcuts and keep your own changes | Default files |
| Desktop | Find an app or switch between Dusk and Porcelain | Recorded on niri |
| Icons | Recognise the same controls in either palette | Separate artwork licence |

---

## Ecosystem comparison

| Project | Start here for | What you get | What you need |
| :--- | :---: | :---: | :---: |
| x86-64-v3 | A compatible Intel or AMD PC | A broader CPU baseline | Full v3 support |
| znver4 | A Zen 4 or Zen 5 PC | AMD-tuned packages | Compatible AMD hardware |

See [the comparison](docs/COMPARISON.md) for the evidence and limits.

---

## Benchmarks

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| USB boot to a usable launcher | 60-second target, unverified | Measure the live ISO on named hardware |

See [how to measure it](docs/BENCHMARKS.md).

---

## Features

### A core that stays in place

An editor, a browser and a terminal can change every day. Your system files have a different job. Beonux builds them into a read-only EROFS image at `/usr`. The dm-verity recipe pairs that image with integrity data so the kernel can check blocks as it reads them. Btrfs keeps your documents in `/home` and changing state in `/var` writable.

The CachyOS kernel and CPU-specific repositories give you a build for your processor. Compare the same workload on the same hardware before drawing conclusions about speed.

A/B recovery is a design goal for this preview. The boot entry allows three tries. Before a boot is approved, the health service checks that the login screen has run for ten seconds without a restart and that no units have failed. A working desktop, two suitable slots and successful fallback still need a test on the target image. Keep a separate backup of your files.

### Give your windows room

Open a terminal with **Super + Enter** and your files with **Super + E**. Niri places Kitty and Yazi in neighbouring columns. Open another app and the strip extends sideways. Your first two windows keep their width. Move left with **Super + H**, right with **Super + L**, or take in the whole workspace with **Super + Tab**.

Use **Super + A** for the control centre. In **Settings → Appearance → Theme & colors**, choose Dusk for a dark room or Porcelain for daylight. Contrast, transparency and motion have separate switches.

### Keep the tools you like

Save a trusted AppImage in `~/Applications`. Check the publisher’s signature or checksum, give the file permission to run and open it. Apps that follow XDG conventions keep preferences in `~/.config` and data in `~/.local/share`. Each app decides which paths it uses. An AppImage runs with your permissions.

For development, the image recipe includes Distrobox and Podman. Create an Arch environment, then use pacman inside it. You can also review and build AUR packages there. The container shares your home directory by default. Treat its packages as software with access to your files.

### Post-quantum protection for SSH

When you connect to a compatible server, the SSH client prefers `mlkem768x25519-sha256`. It combines ML-KEM-768 with X25519 to help protect recorded sessions against future decryption. Older servers can negotiate a fallback, including a classical exchange. Check the negotiated algorithm on a real connection before relying on it. This policy covers SSH key exchange. It makes no promise about disk encryption, web traffic or every app.

[How OpenSSH handles post-quantum key agreement](https://www.openssh.com/pq.html)

---

## Configuration

**Search and local answers.** The search tool uses a SQLite FTS5 index at `~/.local/share/beonux/search.db`. Review `.aiignore` and your policy before indexing personal documents. In a configured Zsh session, **Shift + Tab** suggests a command. Read it before pressing Enter. The optional `beonux-assist setup` downloads a Qwen2.5 model and checks its SHA-256 digest. Check `systemctl --user status beonux-ai.service` separately to confirm that the local server started.

Start with [mkosi.conf](mkosi.conf) for the package list, [profiles](mkosi.profiles/) for CPU selection and [partition recipes](mkosi.repart/) for storage. Read the [release checks](docs/RELEASE-CHECKS.md) before building. The installer and update definitions still need matching assets and a recovery test.

---

## Examples

**On a disposable build host**, build a v3 image and start the virtual machine test.

```sh
make build PROFILE=x86-64-v3
make test-vm PROFILE=x86-64-v3
```

**Inside the guest**, inspect what actually booted.

```sh
findmnt -T /usr -o TARGET,SOURCE,FSTYPE,OPTIONS
findmnt -T /home
findmnt -T /var
lsblk -o NAME,TYPE,FSTYPE,MOUNTPOINTS
bootctl list
systemctl status beonux-health.service
ss -tulnp
```

Look for a read-only EROFS mount at `/usr` and confirm the verity mapping separately. Check the boot entries and service result. The network goal is zero listening ports on a fresh system. Review every socket, including loopback and UDP. An inbound firewall rule alone cannot establish that result.

**For a development project**, create a user container on an installed image with Podman and Distrobox. This downloads the Arch image.

```sh
distrobox create --name work --image docker.io/library/archlinux:latest
distrobox enter work
```

Inside the container, `pacman -Q` lists its packages. Type `exit` to return. Review any AUR build instructions before running them.

---

## When not to use beonux-core

Keep a working system and an independent backup. The preview is unsuitable as your only recovery environment. Do not assume that encryption, a second bootable slot or a signed chain of trust is active on any particular build.

---

## Development

```sh
make test
```

Use `make bench` to measure the developer tools. For startup, record firmware, CPU, image hash and USB model. Time three cold boots from selecting the entry to typing in the launcher. Publish all runs with the median. Keep build times separate from startup and application latency.

---

## Security

The optional [AI service](mkosi.extra/usr/lib/systemd/user/beonux-ai.service) looks for a model at `~/.local/share/beonux/models/default.gguf`. When running, it listens on `127.0.0.1:11434`. Check the endpoint in `~/.config/beonux/ai-policy.json` before sharing any text. A loopback listener still appears in a socket inventory.

The default firewall drops unsolicited inbound traffic with explicit exceptions. Verify the live sockets and the trusted source of the verity root hash. The [first-login script](mkosi.extra/usr/libexec/beonux-first-login) may fetch Chrome and Bazaar if Flatpak and Flathub are available. See [the SSH preferences](mkosi.extra/etc/ssh/ssh_config.d/10-beonux-pqc.conf).

Use [private security reporting](https://github.com/beonux/beonux-core/security) for vulnerability reports. Keep sensitive findings out of public issues.

---

## Documentation

- [Core user manual](docs/USER-MANUAL.md)
- [Developer setup](DEVELOPMENT.md) and [contributor guidance](CONTRIBUTING.md)
- [Architecture](docs/ARCHITECTURE.md) and [decision records](docs/adr/README.md)
- [Release verification](docs/RELEASE-CHECKS.md)
- [Implementation plan](docs/IMPLEMENTATION-PLAN.md) and [design system](docs/DESIGN-SYSTEM.md)
- [Desktop tour and full-size screenshots](https://github.com/beonux/beonux-shell/tree/main#see-it-in-action)
- [Beonux organisation](https://github.com/beonux)

---

## Stability guarantees

The image layout, update format and toolchain can change before release. Do not mix an installer, checksums and disk image from different builds.

---

## License

Choose the [MIT License](LICENSE-MIT) or [Apache License 2.0](LICENSE-APACHE) for original Beonux code. Bundled software and artwork have their own terms. See the [licence scope](LICENSE).
