# Developing the system image

Clone the release branch using the [README](README.md#install). The image workflow pins the mkosi revision and defines the build host packages. The Arch userspace and CachyOS package selection live in mkosi.conf and the CPU profile directories.

## Run the source checks

Use Python 3 with NumPy and Pillow, Bash, Zsh, Make, Rust and Clippy. From the repository root run

```sh
make test
make bench
```

The tests validate the recipe, artwork generation, account setup, CLI and update targets. The benchmark measures build tools. Record its output with the commit and environment. For the image size and hardware test method see [benchmarks](docs/BENCHMARKS.md).

## Inspect an image build

Open the Build & Release Beonux check on the pull request and download the profile artefact. Extract it in an empty directory, then run `sha256sum -c SHA256SUMS`. The mkosi manifest and CycloneDX SBOM record installed packages. Files added by the Beonux overlay are tracked in Git. The checksum checks the downloaded files against that build. The production signing and recovery checks are in [release verification](docs/RELEASE-CHECKS.md).

The v3 profile is built on a hosted x86-64 runner. The znver4 and v4 recipes require a compatible machine. Use [architecture](docs/ARCHITECTURE.md) to review the partition layout before running the image in a disposable VM.

## Review changes

Include the image ID, profile, package or service changed and the output from the relevant test. An update test also records the previous and selected boot entry, the health result and a digest of a test file in the writable home directory.

## Render the user manual

Install Pandoc and run `make docs`. Open `build/manual/index.html` or download the `beonux-core-manual` artefact from the CI run.

### Desktop inputs

The local and CI image builders both run `scripts/build-image-packages.sh`. The Shell recipe pins the Shell and Icons commits, checks that every Shell symbol resolves in the selected theme and builds the session executable with the assembled QML. The image ships the unmodified icon themes and their licence. At sign-in, niri-session starts the graphical session and the user service opens the packaged interface in `/usr/lib/beonux-shell`. To review a desktop update, update the source pins in `packages/beonux-shell/PKGBUILD` together, rebuild and verify the launcher and panel in a disposable guest.

The image workflow boots a disposable snapshot through UEFI. The check succeeds when the first-account prompt appears. The `boot-<profile>` artefact holds the screen, recognised text and serial log. To repeat the check on Linux, decompress the full disk and run `python3 scripts/check-first-boot.py disk.raw build/boot-check` with QEMU, OVMF and Tesseract installed.

CI uses Zstandard level 3 for development images. Tagged builds use the repository setting of 19. The level affects download size and build time. The same checks run against the resulting disk.
