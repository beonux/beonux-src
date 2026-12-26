# Product Experience Specification: Try, Install Offline, Update with a Visible Way Back

Beonux unites an immutable `/usr` core (`beonux-core`), a self-contained live
USB (`beonux-iso`), atomic A/B updates (`beonux-upgrade`), offline recovery
(`beonux-recovery`), and the Wayland desktop (`beonux-shell`) around one
promise a first-time user can verify directly.

## 1. Try It on This Mac / Try It on This PC (`beonux-hwcheck`)

- Offered directly from the live session before touching any internal drive.
- Probes CPU tier (`x86-64-v3` minimum), audio output, microphone capture,
  Wi-Fi hardware, display backlight control, and suspend readiness.
- Explicitly distinguishes `passed`, `failed`, and `untested` for every probe.
- Results remain 100% local with zero network upload and zero internal drive
  mounts (`beonux.hwcheck.v1`).

## 2. Install the System I Just Tried (`beonux-install --offline-dir`)

- The live USB carries the verified image and `SHA256SUMS` for its CPU tier
  under `/run/archiso/bootmnt/beonux-images` (or explicit `--offline-dir`).
- Works completely offline in airplane mode without contacting GitHub.
- Rejects unsupported CPUs below `x86-64-v3` and rejects any partition,
  undersized disk (< 30 GB), mounted disk, or live USB medium before writing.

## 3. Try This Update Once (`beonux-update --try-once` / `--return-previous`)

- Stages a verified `/usr` EROFS + dm-verity slot with 3 systemd-boot tries.
- If the desktop fails to start, `beonux-health.service` and systemd-boot
  automatically revert without requiring the desktop shell.
- Users can also return explicitly via `beonux-update --return-previous` or
  `beonux-recovery rollback`.
- Personal files under `/home` remain intact; application data format
  compatibility is explicitly documented for separate verification.

## 4. First-Minute Workspace Introduction and Visible Trust

- After boot and the Dusk greeter, a skippable, keyboard-accessible tour lets
  first-time users open Files and Terminal side-by-side, switch focus, toggle
  Dusk and Porcelain, and keep their chosen theme.
- **About this build (`beonux-update --about` / `beonux-ctl status`):** exposes
  build ID, CPU tier, verified `/usr` dm-verity state, and available recovery
  version wherever a user makes an install or update decision.
- **Privacy by Default:** First login makes third-party Flathub app installs
  (`com.google.Chrome`, `io.github.kolunmi.Bazaar`) strictly opt-in via
  `BEONUX_INSTALL_DEFAULT_FLATPAKS=1` or `~/.config/beonux/enable-flathub-apps`,
  ensuring zero unsolicited outbound traffic on first sign-in.
- **Precise SSH Post-Quantum Policy:** OpenSSH client configuration prefers
  `mlkem768x25519-sha256` with standard fallback when negotiating with peers
  that do not yet support hybrid post-quantum key exchange.
