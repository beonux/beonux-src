<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: MIT -->

# beonux-core - Plan

**The image builds, verifies its own `/usr` and boots to the account prompt, but the Rust `beonux-ctl` that is tested, fuzzed and modelled in Lean never ships: users get a bash one, among 1,836 lines of first-party shell and Python.**

This plan audits `feat/v0.0.1` on 2026-12-26 with the other 12 repositories of the beonux organisation. The lead repository averages 4.2 on Engineering and 5.1 on the Repository Standard, up from 2.2 on both on 2026-12-19. The route to 10 has four parts: ship one tested Rust code path (P0.20, P1.17), close the security gaps (P0.6, P0.7, P0.19, P0.21), prove update and rollback in a virtual machine (P0.11), and cut the package set (P1.24), where 978 MB of 3,229 MB installed is a candidate to leave the base image. It also covers five outside projects reviewed for ideas: Herizon Linux, PureDarwin, uutils, niri and petitcarnets (section 7, External Projects).

| Field | Value |
| --- | --- |
| Status | Draft |
| As of | 2026-12-26 |
| Baseline | `beonux/beonux-core` at `498263d` (feat/v0.0.1, PR #8; main `48fdd03`, empty), no release |
| Family | beonux-core (lead) and 14 members, section 12 |
| Owner | Sebastien Rousseau |
| Next review | 2027-01-25 |
| Plan version | 3 (history in section 14) |
| View | https://claude.ai/artifact/M2oS1ZRR8dDEC4hP1sWNFZ |

**Key Figures:**

| Figure | Value | Source |
| --- | --- | --- |
| Engineering average (lead) | 4.2 / 10, up from 2.2 | section 5, scored 2026-12-26 |
| Repository Standard average (lead) | 5.1 / 10, up from 2.2 | section 5, scored 2026-12-26 |
| Packages in the image | 584 (574 with a known size: 3,229 MB installed) | CI run 51947762946 manifest; Arch package databases, 2026-12-26 |
| Download, x86-64-v3 | 1,717,519,607 bytes (`raw.zst`) | same CI run |
| First-party shell and Python that ships | 1,836 lines, 11 programs (1,523 here, 313 in beonux-recovery) | `wc -l`, 2026-12-26 |
| Profiles built in CI | 1 of 4 (x86-64-v3) | `gh run list`; 0 registered runners |

**Engineering Scorecard:**

| Category | Score | Gap to 10 |
| --- | --- | --- |
| Architecture and Features | 5 | 5 |
| Performance and Resources | 3 | 7 |
| Security and Supply Chain | 4 | 6 |
| Verification and Reliability | 5 | 5 |
| Product, DX and Observability | 4 | 6 |
| **Average** | **4.2** | |

Scored by Claude on 2026-12-26 for `beonux/beonux-core` at `498263d`; not re-scored by the maintainer.

## 1. Status

### Status on 2026-12-26

The critical findings of plan version 2 (default root password, default user, autologin, personal dotfiles) are fixed in the code. CI on PR #8 is green. No image has been shown to install, update, roll back or reach the desktop in an automated test, and nothing is released. Six days remain before the 2027-01-01 launch merge set in `AGENTS.md`; the release map separates what fits before it from what does not.

| Measure | Value | How It Was Measured |
| --- | --- | --- |
| Release | none in any repository | `gh release list` |
| CI | PR #8 all green; one 24-hour image run on main cancelled for want of a runner | `gh pr checks 8`, `gh run list` |
| Open alerts | 0 Dependabot, 0 secret scanning, 7 code scanning (all Scorecard rules) | `gh api`, after the scanners were enabled on beonux-core on 2026-12-26 |
| Open issues and PRs | 0 issues; 1 PR per repository (the release PR) | `gh issue list`, `gh pr list` |
| OpenSSF Scorecard | 6.8 | Scorecard workflow |
| Rust | 12 tests pass, clippy and rustdoc clean, `cargo audit` clean, 0 dependencies | local runs, section 11 |
| Python | 40 tests pass | `python3 -m unittest discover -s tests` |

**Hygiene.** Dependabot alerts, secret scanning and push protection were off on beonux-core and were turned on during this audit; both show 0 alerts. Since 2026-12-26 they are on for every member except beonux-iso (P0.19). No repository except beonux-icons has a ruleset.

| Item | State | Evidence | What Is Left |
| --- | --- | --- | --- |
| P0.4 Partition layout | Done | ESP 1 GiB, two 4 GiB usr slots, verity and signature partitions; `check-image-layout.py` runs in CI | none |
| P0.13 No default credentials | Partial | CI boots the image to the first-account prompt | the greeter asking that account for a password |
| P0.14 No personal dotfiles | Done | `make check` asserts it | none |
| P0.15 Green CI, protected main | Partial | PR #8 green | the ruleset |
| P0.8 Updates | Partial | transfers now name usr, usr-verity and usr-verity-sig | an update that has been run |
| P0.7 Signing | Partial | `build-release-image.sh` and `sign-release-bundle.sh` exist, run by hand | a tag-triggered release; Secure Boot enrolment |
| P0.24 Rust core | Partial | `beonux-decisions` at `66e9335` holds version order, rollback choice and the trial decision; beonux-upgrade calls all three | image match, disk and policy decisions |
| P1.31 Anneal | Partial | Anneal reports `CRATE VERIFIED (3/3)` for `beonux-decisions` ([CI run](https://github.com/beonux/beonux-decisions/actions/runs/51966291233), 2026-12-26) | the same for each new decision |

**Next:** two lines of work that do not wait for each other: the rest of the Rust core (P0.24), each decision proved as it is added (P1.31); and the virtual machine (P0.11), then encryption (P0.6), updates (P0.8) and rollback (P0.9). P0.19, P0.21, P0.16, P0.22 and P0.10 are small and run beside it.

### Earlier Status

- 2026-12-19: first code audit of `sebastienrousseau/beonux` at `e7f6b86`; 2.2 and 2.2, four critical findings.
- 2026-12-18: planning stage; no repository or image.

## 2. Decisions

### Open

| ID | Question | Options | Recommendation | Blocks |
| --- | --- | --- | --- | --- |
| D25 | Local search storage | no index, scan on demand with the shipped `fd` and `ripgrep`; an in-house index; `rusqlite` (new dependency, C code) | scan on demand; it stores no copy of anyone's files. Add an in-house index only if P1.10's search budget is missed | P0.21, P1.17 |
| D27 | Which tools leave the base image? | keep all; move mise, chezmoi, fish, podman, distrobox and llama-cpp to signed extensions; drop cachy-update and the CachyOS keyring and mirrorlists | move the first group (23 packages, 462 MB) and drop the second. claude-squad is already decided (D38) | P1.24, P1.9 |
| D30 | Lean in the sibling repositories | keep the template proofs in 10 repositories; keep Lean only where it models shipped code | the second. D35 asks for validated code, and a copied proof about version strings in a website repository validates none. A member that gains code with decisions gains proofs of that code | P1.18 |
| D31 | Screencast portal | xdg-desktop-portal-gnome as now; xdg-desktop-portal-wlr with the gtk portal (new package) | trial wlr. The GNOME portal pulls Nautilus and, with it, 141 packages and 516 MB. niri's documentation recommends the GNOME one for screencasting, so test screen sharing before switching | P1.24 |
| D32 | Create `beonux-workspace`, an own version of niri? | no fork, configuration only; a small patch series on upstream; a hard fork or rewrite | not yet, then a patch series. Everything the design system asks of the compositor is an upstream setting today. Create the repository with its first patch, when a need is written down that configuration cannot meet. Never a rewrite: about 91,000 lines outside tests | P1.29 |
| D5 | Kernel scheduler | BORE; EEVDF | benchmark both on the certified hardware; no evidence yet | P0.5 |
| D12 | Domain, mail and update host | beonux.org (null MX, no `updates` record); beonux.com (has mail) | use one domain in every file; update from GitHub Releases until a host exists | P0.8, P0.16 |
| D13 | Repository layout | one repository; split | record the split as made: 15 repositories exist. What remains is removing the copies (P1.20) | P1.13, P1.2, P1.6, P1.7 |
| D14 | beonux-builder | archive; delete; keep | archive | P0.18 |
| D17 | Criticality | core; standard | core, in `.compliance.yml`; every decision made then needs its own ADR | P0.1 |

### Made

| ID | Decision | Date | Effect on the Plan |
| --- | --- | --- | --- |
| D1 | Hermetic `/usr` image (EROFS + dm-verity); writable state seeded from `/usr/share/factory` | 2026-12-18 | P0.4 ([docs/adr/README.md](https://github.com/beonux/beonux-core/blob/feat/v0.0.1/docs/adr/README.md)) |
| D2 | Two `/usr` slots of 4 GiB, ESP 1 GiB (matches WB p99) | 2026-12-18 | P0.4 |
| D3 | TPM2 unlock bound to PCR 7 plus a signed PCR 11 policy | 2026-12-18 | P0.23; the preview uses a passphrase and recovery key first (D34) |
| D4 | A slot is blessed only after a health check of greeter and shell | 2026-12-18 | P0.9 |
| D6 | Three image variants: x86-64-v3, x86-64-v4, znver4 | 2026-12-18 | P0.3 |
| D7 | Desktop: niri, DankMaterialShell restyled by beonux-shell, its greeter | 2026-12-18 | P0.10, P1.1; WB p8 makes beonux-shell a rebased fork, not an overlay |
| D8 | NVIDIA only through a signed nvidia-open sysext | 2026-12-18 | P1.9 |
| D9 | Default terminal: kitty | 2026-12-18 | P1.2 |
| D10 | Updates on Cloudflare R2 behind updates.beonux.org, GitHub Releases as mirror | 2026-12-18 | P0.8; not built (D12) |
| D11 | Versioning per AGENTS.md section 3: v0.0.1, steps of 0.0.1 | 2026-12-18 | every release |
| D15 | Original Beonux code uses MIT OR Apache-2.0. Artwork and third-party components retain their own terms. | 2026-12-20 | P1.8 implementation starts in beonux-core |
| D18 | Icon themes take the guide's lower-case names, `Inherits=Papirus,Adwaita,hicolor` | 2026-12-19 | P1.3, P1.12 |
| D19 | Ceramic glyph ink reaches 3:1 on both tile stops, against the guide's hue map | 2026-12-19 | P1.3; recorded in beonux-icons docs/DESIGN-DELTA.md |
| D20 | The Design Guidelines 0.0.4 and the Build Workbook 0.0.2 rule every beonux visual and how beonux is built | 2026-12-19 | every item; conformance audited in section 6 |
| D21 | The guide and workbook PDFs are published on cloudcdn.pro, not committed | 2026-12-19 | none |
| D22 | Tag beonux-icons v0.0.2 at `96cc264` now; the conformance fixes (F57 to F63) go in v0.0.3 | 2026-12-20 | P1.3 continues on feat/v0.0.3 |
| D23 | The installer writes the verified disk image. Calamares is archived, or kept only as a front end that calls it | 2026-12-26 | P1.5, P1.22 |
| D29 | x86-64-v3 is the default build | 2026-12-26 | P0.22; znver4 returns when a runner builds and boots it |
| D33 | petitcarnets is the terminal interface of every beonux tool, and the one third-party crate allowed | 2026-12-26 | P1.28; exact version, never in `core` |
| D34 | 0.0.1 is a preview, and it has disk encryption and tested rollback | 2026-12-26 | P0.6, P0.8, P0.9 and P0.11 move into 0.0.1 |
| D35 | First-party Rust is validated in Lean and must be green in [google/anneal](https://github.com/google/anneal) | 2026-12-26 | P1.31; approves `cargo-anneal` as a check tool, not a dependency of any program |
| D28 | The product name is "beonux", in lower case, everywhere | 2026-12-26 | P1.14, moved into 0.0.1 so that no release carries the other spelling |
| D24 | The Rust core lives in its own repository, `beonux-decisions` | 2026-12-26 | P0.24, P0.20, P1.17. Programs pin it by commit, so a change to the core needs one more commit in each repository that uses it (P1.21) |
| D16 | Security problems are reported through GitHub's private form | 2026-12-26 | P0.16; on for all 15 repositories; SECURITY.md here names only the form |
| D26 | The local model listens on a private Unix socket, never a port | 2026-12-26 | P0.21; whether the packaged `llama-server` supports one is its first test |
| D38 | claude-squad leaves the image | 2026-12-26 | done under P0.3: the package and its line in `mkosi.conf` are gone |
| D39 | A rollback never moves to a newer version | 2026-12-26 | P0.24; done in beonux-upgrade `0d32a0d` (F109) |
| D40 | Each release series is named after a band, in alphabetical order from Prodigy: `beonux-core 0.0.1 (Prodigy)`. No adjective. Tags and branches keep the version number | 2026-12-26 | the rule is in `AGENTS.md`; the name changes with each minor or major version, so 0.0.1 to 0.0.999 are all Prodigy |
| D41 | The image repository is called `beonux-core`, and the library of proved decisions `beonux-decisions` | 2026-12-26 | renamed from `beonux-src` and `beonux-core` on that day, before any release; commit hashes are unchanged. This plan uses the new names throughout |
| D37 | Anneal is required for the preview, and the Rust core must exist first | 2026-12-26 | P0.24 and P1.31 move into 0.0.1; the image waits for both |
| D36 | One design, one written language and one programming language across the family | 2026-12-26 | P1.32, P1.2, P1.14, P1.17 |

## 3. Snapshot

**What it does.** beonux-core builds a Linux workstation as one read-only disk image: Arch and CachyOS packages assembled by mkosi 27.1 into an EROFS `/usr` under dm-verity, booted as a unified kernel image, with two slots for systemd-sysupdate and niri with a fork of DankMaterialShell as the desktop.

**Data model.** One release is a set of files that share a version: the usr image, its verity tree, its signature and a UKI carrying the root hash. A machine holds two such sets, one booted and one idle, plus one writable `/var`. An update writes the idle set and changes nothing else.

**Stack at `498263d`.** mkosi configuration with 6 profile directories; 5 local packages; a Rust crate `beonux-ctl` (`lib.rs` 1,618 lines, `i18n.rs` 622); 7 fuzz targets; 5 Lean modules; 40 Python tests; build scripts in shell and Python. No third-party Rust dependency.

### What Runs and What Is Tested

| Job | Runs in the image | Tested, fuzzed or modelled | Same code? |
| --- | --- | --- | --- |
| Applying updates | `beonux-update` (bash), which calls the Rust `beonux-upgrade` | beonux-upgrade has its own tests; the wrapper has unit tests only | Partly |
| System status, power mode | `usr/bin/beonux-ctl`, 61 lines of bash | Rust `beonux-ctl`: 100% coverage, fuzzed, Lean models | No |
| Version comparison | systemd-sysupdate and shell | Rust `compare_versions`, Lean `Version` | No |
| Account names | `beonux-create-account`, 209 lines of bash | Rust `derive_account_name`, fuzzed | No |
| Installer image selection | awk inside `beonux-install`, 455 lines | Rust `select_installer_image`, fuzzed | No, and the rules differ |
| Health check | a systemd unit: greetd active, no failed unit | Lean `BootHealth`, which also requires the shell | No |
| Search and assistant policy | Python, 211 and 265 lines | unit tests only | Not fuzzed |

### Drift Between the Plan and the Code

| Plan or Document Says | Code or Repository Says | Action |
| --- | --- | --- |
| Plan 2: lead is `sebastienrousseau/beonux`, four repositories | `beonux/beonux-core`, 15 repositories | Resolved by this plan |
| THREAT_MODEL.md names five Lean theorems as evidence | none is in this repository; all five are in 10 siblings | P1.18 |
| README and AGENTS.md: zero listening ports | `beonux-ai.service`, when enabled, listens on 127.0.0.1:11434 | P0.21 |
| `offline_only: true` in the assistant's policy | the value is never read | P0.21 |
| `make iso` builds an ISO | `scripts/buildiso.sh` needs an `archiso/` directory that moved to beonux-iso | P1.25 |
| CI job "Container Smoke" | no container runs | P0.11 |
| znver4 is the default | CI has never built it | P0.22 |
| `scripts/check.sh` requires `uutils-coreutils` as a Rust-first rule | installed beside GNU coreutils; no file in this repository calls it | P2.6 |
| Six interface languages | one keyboard layout, `us`, written into niri's configuration | P0.10 |

## 4. Commercial Lens

| Pillar | Answer |
| --- | --- |
| What | A Linux workstation that boots only verified code and undoes a broken update by itself. Free core: image, tools, shell. A paid tier could start at fleet update channels and enterprise key custody; nothing is built for it. |
| Why us | One owner holds the design system, the icons and the build. The moat is the finish and a boot chain anyone can check, not the package set. |
| Why now | KDE Linux already ships an image-based, Arch-derived desktop with atomic updates (Read, 2026-12-26). The update model alone no longer sets beonux apart; a verified boot chain with proof behind it still can. |
| Why this investment | P0 decides whether the product's main claim is true. The Rust work is justified by one tested code path and fewer places to fail, not by speed. |
| Expected returns | Adoption among developers on recent AMD and Intel machines. No revenue planned in 2027. |

**Advice against scope.** Rewriting working third-party tools in Rust does not win users. The plan replaces first-party shell and Python, removes what nobody needs, and leaves the rest to P2.6, where a benchmark decides.

### The 2027 Horizon

- **Image-based desktops are now ordinary.** beonux has to be judged on verified boot, rollback and finish.
- **Rust core tools are in mainstream distributions.** Ubuntu ships uutils as its default and kept GNU cp, mv and rm in 26.04 (search results, 2026-12-26, not opened). beonux installs both `uutils-coreutils` and `coreutils`; `base`, `pacman`, `util-linux` and others need the GNU package, so it cannot simply be removed.

### Competitors

Adoption was not measured.

| Tool | Adoption | Best At | Where beonux Stands |
| --- | --- | --- | --- |
| KDE Linux | not measured | Arch packages, read-only `/usr`, atomic updates with cached older images | closest rival; its site makes no Secure Boot or verified-boot claim, which is beonux's opening |
| Fedora Atomic, Bazzite | not measured | container-built images, hardware support, NVIDIA | ahead on installation and users; Unverified, general knowledge |
| Herizon Linux | 7 GitHub stars on 2026-12-26 | an offline assistant in the terminal, search and forms; manuals in many languages | Debian packages, no image or verified `/usr`; ahead of beonux on the assistant and on offline help |
| macOS | not measured | sealed system volume, finish | the reference for finish; Unverified, general knowledge |

**Table stakes beonux lacks:** disk encryption (F21), an installation proven end to end, a release, an update that has been run.

**Advantages beonux can own:** a public test that breaks an update and shows the rollback; an SBOM that accounts for every megabyte; no listening socket, checked on every build.

### Research Baseline

| Work | Idea | Use in beonux | Mark |
| --- | --- | --- | --- |
| Discoverable Partitions Specification | self-describing partitions | the layout (P0.4) | Kept |
| systemd boot counting | fall back after failed boots | P0.9 | Kept |
| Anneal (Google) | checks a Lean proof against the compiler's own form of a Rust function | P1.31, the decision code only; alpha, x86-64 Linux, a subset of Rust | Added |
| Aeneas and Charon | translate safe Rust to Lean 4 | none; Anneal does this job (D35) | Cut |
| Differential testing | run model and code on the same inputs | P1.18 | Added |

## 5. Scored Audit

### Engineering Scorecard

| Category | Score | Primary Bottleneck | Key Unlock to 10 |
| --- | --- | --- | --- |
| Architecture and Features | 5/10 | two implementations of every tool; no encryption; two installers | P0.6, P0.20, P1.17, P1.20, P1.22, P1.32 |
| Performance and Resources | 3/10 | one profile built; no budget; no size attribution | P0.22, P1.10, P1.24, P1.26 |
| Security and Supply Chain | 4/10 | policy fails open; inputs not frozen; releases not signed by a pipeline | P0.3, P0.7, P0.19, P0.21 |
| Verification and Reliability | 5/10 | tests stop at the account prompt; proofs and fuzzing miss shipped code | P0.11, P1.18, P1.19, P1.31 |
| Product, DX and Observability | 4/10 | no proven install, first run or accessible control centre | P0.10, P1.4, P1.5, P1.6, P1.25, P1.28 |

#### Architecture and Features: 5 to 10

**Strong.** EROFS `/usr` under dm-verity with two slots, checked in CI. Transfers match the partitions. The shell and icons arrive as commit-pinned packages.

**Blockers.**

- F21: no disk encryption.
- F64: `beonux-ctl` exists twice, and the tested one does not ship.
- F104: defaults are copied into each home once, so no update can improve them.
- F82, F83: a second copy of the shell, and files copied to siblings that have already drifted.
- F85: Calamares installs a different system.

**Plan blind spots.** Version 2 planned to ship the Rust CLI but did not see that most of its commands only print a message.

**The 10/10 bar.** 1. One implementation per job, in one Rust workspace. 2. LUKS2 with TPM2 and a recovery key. 3. Every first-party file in the image comes from a package at a pinned commit. 4. One installer. **Gate:** the virtual machine job (P0.11) and `check-image-origin` (P1.20), both required.

#### Performance and Resources: 3 to 10

**Strong.** A recorded baseline exists (`docs/BENCHMARKS.md`, 2026-12-20). niri, sudo, NTP, Xwayland support and most command-line tools are already Rust.

**Blockers.**

- F72: znver4, the default, has never been built by CI.
- F86: package sizes in the manifest are all 0, so growth cannot be traced.
- F87, F88: 978 MB of installed packages serve a file chooser's dependencies and developer tools.
- F89: the UKI grew from 174.2 MiB to 205.7 MiB in six days with nothing to stop it.

**Plan blind spots.** Version 2 set budgets but no way to see which package spends them.

**The 10/10 bar.** 1. Every published profile is built and booted in CI. 2. Size, boot, memory, process and socket budgets fail the build. 3. Every megabyte is attributed to a package. 4. Each tuning choice has a before and after measurement. **Gate:** the budget job (P1.10), required.

#### Security and Supply Chain: 4 to 10

**Strong.** No default credentials. The installer requires a signature by default. Actions are pinned by commit. The Rust crate has no dependencies.

**Blockers.**

- F66: a policy file with a syntax error is replaced by permissive defaults.
- F20, F21: no pipeline-signed release, no encryption.
- F70: scanners are off on beonux-iso, and nothing checks that they stay on elsewhere.

**Plan blind spots.** Version 2 did not review the search and assistant programs.

**The 10/10 bar.** 1. Every security decision fails closed, with a test. 2. All inputs come from a dated snapshot and hashes. 3. Images, UKI and verity are signed with keys CI cannot read. 4. Scorecard 9, or the ceiling recorded below. **Gate:** `make check`, the release preflight and an organisation settings audit (P0.19).

#### Verification and Reliability: 5 to 10

**Strong.** CI is green: Rust, Python, Lean, CodeQL, fuzzing and an image build with a boot test. `prove-fonts.py` ties a Lean statement to measured font files, the pattern the other proofs should follow.

**Blockers.**

- F73: no test signs in, updates, rolls back or checks the shell.
- F75, F76: Lean proves facts about hand-written models that no test compares with the code.
- F78, F79: fuzzing covers unshipped functions and keeps no corpus.
- F35: `|| true` still hides failures in `mkosi.postinst`.

**Plan blind spots.** Version 2 counted tests and proofs without asking which program they exercise.

**The 10/10 bar.** 1. Install, sign in, update, break, roll back, all in a virtual machine on every PR. 2. Each proof names the function it models, and a differential test compares the two. 3. Each parser of untrusted input that ships has a fuzz target and a replayed corpus. 4. Mutation testing holds a threshold. **Gate:** required checks on main.

#### Product, DX and Observability: 4 to 10

**Strong.** README, user manual, runbook and six interface languages exist. The local build script works through Lima on macOS.

**Blockers.**

- F103: anyone without a US keyboard cannot type reliably from the first screen.
- F23: the installer's selection code was fixed but no installation has been tested.
- F90, F91, F95: `make iso` cannot work, the container test passes without running, and formatting depends on the developer's own settings.
- F43, F44, F49: shell conformance findings carried from version 2.

**Plan blind spots.** First run is still a text prompt.

**The 10/10 bar.** 1. USB stick to desktop with no terminal. 2. Every `make` target works or does not exist. 3. `beonux-ctl doctor` reports what it could not check. 4. Keyboard and screen reader reach every control. **Gate:** screen tests (P1.6) and a target smoke test (P1.25).

### Repository Standard

| # | Category | Score | Evidence | Path to 10 | Gate That Holds It |
| --- | --- | --- | --- | --- | --- |
| C1 | Identity and README | 7 | structure and links checked by `check-readme.py`; name to be changed to lower case (D28) | P1.14; run the install snippets in CI | `make check` |
| C2 | Documentation | 6 | 13 documents; one ADR page for all decisions; false theorem references | P0.1, P1.18, P1.30; one ADR per decision | link check |
| C3 | Build and Install UX | 5 | `make check` and `make test` pass; `make iso` broken; no man page or completions | P1.25, P1.17 | none for targets |
| C4 | Releases and Pre-built Binaries | 3 | signing scripts exist; no release, CHANGELOG or tag workflow | P0.2, P0.7 | none |
| C5 | Packaging and Distribution | 3 | five local packages; inputs not frozen; build not reproducible | P0.3, P1.21 | none |
| C6 | Quality Gates in CI | 6 | broad and green, none required; boot test ends early | P0.11, P0.15 | none required |
| C7 | Supply Chain and Security | 4 | scanners off until this audit; `reuse lint` fails (58 of 2,319 files with copyright information) | P0.19, P1.8, P1.23 | Scorecard, not required |
| C8 | Community and Governance | 7 | governance files and templates present; no CITATION.cff, KEYS.asc, devcontainer or `.compliance.yml` | P0.1 | none |
| | **Average** | **5.1** | | | |

The 12 other members were checked for dependencies, duplication, proofs, fuzzing and settings (section 12). They were not re-scored in all thirteen categories, so version 2's member scores are withdrawn, not repeated.

### Score History

| Date | Engineering | Repository | Change and Reason |
| --- | --- | --- | --- |
| 2026-12-26 | 4.2 | 5.1 | critical credential findings fixed, CI green, two-slot layout; Rust, Lean and fuzzing found not to cover shipped code |
| 2026-12-19 | 2.2 | 2.2 | first audit of code |
| 2026-12-18 | 1.5 | 0.0 | plan 1, inferred from designs |

### Ceilings Code Cannot Lift

| Item | Today | Ceiling Now | What Lifts It |
| --- | --- | --- | --- |
| Scorecard Code-Review | 0 | 0 with one maintainer | a second maintainer who approves pull requests |
| Scorecard Maintained | 0 | 0 until the repository is 90 days old | time |
| Scorecard CII-Best-Practices | 0 | 0 | the owner registering the badge |
| Scorecard Branch-Protection | 0 | partial with one maintainer | P0.15, then required approvals |
| znver4 image | never built in CI | n/a on hosted runners | a self-hosted Zen 4 or Zen 5 machine |
| Certified hardware results | none | n/a | physical machines (P1.11) |

A literal 10 in Security and in C7 therefore needs a second maintainer. No code change replaces that.

## 6. Findings

F1 to F63 keep their IDs. "State" is the finding's state on 2026-12-26. Findings F9 to F15 and F40 to F63 were not rechecked, except F47 and F51; their state is carried from version 2. F64 onwards are new.

| ID | Severity | Category | Finding | Evidence | Provenance | State | Fixed By |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | Critical | Security and Supply Chain | No recovery-key handling at install; a TPM fault with a lost key means total data loss | plan 1 review of the early plan | Read | Open | P0.6 |
| F2 | Critical | Security and Supply Chain | Sealing to raw PCR 11 breaks unlock after every UKI update | plan 1 | Inferred | Open | P0.23 |
| F3 | Medium | Architecture and Features | 6 GiB slots and a 2 GiB ESP waste about 5 GiB | plan 1; still in the repo plan, lines 28 to 33 | Read | Done | P0.4 |
| F4 | High | Verification and Reliability | Blessing on graphical.target passes when the greeter or shell crashes | reproduced 2026-12-26 in a container with systemd 262: the old service approved a login screen that crashed at once; `beonux-upgrade health` refuses it | Verified | Partial | P0.9 |
| F5 | Low | Security and Supply Chain | `security=apparmor` is ignored when `lsm=` is set | plan 1 | Inferred | Open | P0.5 |
| F6 | Medium | Architecture and Features | An EROFS root with an /etc overlay complicates factory reset | plan 1 | Inferred | Open | P0.4 |
| F7 | Medium | Architecture and Features | systemd 262 renamed the sysupdate units | plan 1 | Read | Open | P0.8 |
| F8 | Medium | Performance and Resources | Full-image updates are about 1.6 GiB each | CI run 50424216566: znver4 with NVIDIA 1.6 GB | Verified | Open | P2.1 |
| F9 | Medium | Product, DX and Observability | Ceramic hues collided (Settings and Hardware, yazi and Updates, Apps and Power) | beonux-icons `tests/test_icons.py` now fails any two tiles closer than its threshold; see F60 | Verified | Partial | P1.3 |
| F10 | Medium | Product, DX and Observability | App glyphs were outline-only and blurred below 24 px | beonux-icons glazed glyphs and 65 hand-tuned small sizes | Verified | Partial | P1.3 |
| F11 | Medium | Security and Supply Chain | No licence chosen for original assets | beonux-icons chose all rights reserved; the image and shell did not | Verified | Open | P1.8 |
| F12 | High | Product, DX and Observability | Control-centre tiles were div elements, not accessible; Power Mode binary | plan 1, showcase source; the shell still uses stock DMS tiles | Read | Open | P1.4 |
| F13 | Medium | Product, DX and Observability | Off-state tiles at 8% white fail 3:1 | plan 1 | Inferred | Open | P1.4 |
| F14 | Low | Product, DX and Observability | The showcase swapped icon paths in Mono mode | wrong premise now: the showcase was replaced by beonux-icons' generated themes | Verified | Dropped | P1.3 |
| F15 | Low | Product, DX and Observability | A mock-up showed kernel 6.18.2 | plan 1 | Read | Open | P0.5 |
| F16 | Critical | Security and Supply Chain | The image sets root's password to `beonux` | `mkosi.conf:31` `RootPassword=beonux` at `e7f6b86`; also on main | Verified | Done | P0.13 |
| F17 | Critical | Security and Supply Chain | Every image has user `beonux` with password `beonux` in wheel, and wheel may run anything | `mkosi.postinst:35-50`; `etc/sudoers.d/10-wheel` | Verified | Done | P0.13 |
| F18 | Critical | Security and Supply Chain | greetd's default session starts niri as `beonux` with no sign-in | `mkosi.extra/etc/greetd/config.toml`: `command = "niri-session"`, `user = "beonux"` | Verified | Done | P0.13 |
| F19 | Critical | Security and Supply Chain | First login and every update apply the owner's dotfiles with `chezmoi init --apply --force` and run `mise trust --all`, for every user | `usr/libexec/beonux-first-login:51`; `usr/libexec/beonux-sync-dotfiles:84,114`; `usr/bin/beonux-ctl:38` | Verified | Done | P0.14 |
| F20 | High | Security and Supply Chain | No signing: `Sign=no`, a new key per CI job, no verity signature partition | `mkosi.conf:180-182`; `build-release.yml:76` | Read | Partial | P0.7 |
| F21 | High | Architecture and Features | No LUKS2 or TPM2 although README, ADR D3 and the installer claim it | `usr/lib/repart.d/40-var-luks.conf:4-7` | Read | Open | P0.6 |
| F22 | High | Architecture and Features | Updates cannot work: transfers fetch `root` images, the build makes `usr`; no second slot; no releases | `usr/lib/sysupdate.d/30-root.transfer:7,12`; CI artifact names `*.usr.raw.zst` | Verified | Partial | P0.8 |
| F23 | High | Product, DX and Observability | The installer's filter never matches the `./`-prefixed lines of SHA256SUMS | `beonux-install:51`; `build-release.yml:86`; reproduced with awk | Verified | Partial | P1.5 |
| F24 | High | Security and Supply Chain | REUSE.toml labels everything the owner's MIT, including all-rights-reserved icons and upstream DMS code shipped without its notice | `REUSE.toml:3-11` | Verified | Partial | P1.8 |
| F25 | High | Architecture and Features | The image repository carries a copy of the beonux-icons themes and its own 895-line icon generator | `scripts/generate-icons.py`; `diff -rq` against beonux-icons: 2 lines | Verified | Partial | P1.12 |
| F26 | High | Architecture and Features | The image repository holds the shell, wallpapers, Plymouth theme, fonts and tokens that WB p8 places in other repositories | `usr/share/beonux/shell/`, `scripts/generate-wallpapers.py`, `usr/share/beonux/theme/tokens.json` | Read | Partial | P1.13 |
| F27 | High | Verification and Reliability | CI red: all 7 runs on main and every run on PR #1; PR #1 says "green CI" | `gh run list -R sebastienrousseau/beonux`, 2026-12-19 | Verified | Done | P0.15 |
| F28 | High | Security and Supply Chain | The dux-greeter PKGBUILD builds `#branch=main` with `sha256sums=('SKIP')` and hides its first build error | `packages/dux-greeter/PKGBUILD:14-15,28` | Read | Done | P0.3 |
| F29 | High | Security and Supply Chain | `security@beonux.org` cannot receive mail: the domain publishes a null MX | `dig +short MX beonux.org` = `0 .`; beonux and beonux-shell SECURITY.md | Verified | Done | P0.16 |
| F30 | High | Verification and Reliability | beonux main has no ruleset or branch protection | `gh api repos/sebastienrousseau/beonux/rulesets` = `[]` | Verified | Open | P0.15 |
| F31 | High | Security and Supply Chain | The image ships pacman front ends and an update notifier on a read-only `/usr` | `mkosi.conf:120-121`; `mkosi.postinst:30-33` | Read | Open | P0.12 |
| F32 | Medium | Architecture and Features | Partition sizes disagree across repart (ESP 512 MiB), ADR D2, the repo plan and WB p99 | `mkosi.repart/00-esp.conf:6-7` | Read | Done | P0.4 |
| F33 | Medium | Architecture and Features | NVIDIA is baked into an image profile, not a sysext | `mkosi.profiles/nvidia/mkosi.conf` | Read | Open | P1.9 |
| F34 | Medium | Verification and Reliability | The health check tests greetd and failed units only, not the shell | `beonux-health.service:10-11` | Read | Open | P0.9 |
| F35 | Medium | Verification and Reliability | a trailing `or true` on enable and locale commands hides failures in the postinst | `mkosi.postinst:53-79` | Read | Open | P0.11 |
| F36 | Medium | Product, DX and Observability | The local build injects Rust beonux-ctl, dotfiles and host pacman databases that CI does not | `scripts/build-local.sh:23-51` | Read | Partial | P0.3 |
| F37 | Medium | Architecture and Features | The image ships a bash beonux-ctl; the Rust crate is never built by CI or mkosi | `usr/bin/beonux-ctl:2` | Verified | Open | P0.20 |
| F38 | Medium | Product, DX and Observability | The repo plan is not on the template and fails the checker | `check_plan.py docs/IMPLEMENTATION-PLAN.md`: 7 errors | Verified | Done | P0.17 |
| F39 | Medium | Product, DX and Observability | "Beonux" is capitalised in os-release, Plymouth, desktop entries and 11 shell strings; the guide says always lower case and never "OS" | `mkosi.postinst:84-85`; beonux-shell strings; guide p143 | Verified | Open | P1.14 |
| F40 | Medium | Product, DX and Observability | The Plymouth theme is a script whose progress callback does nothing; no logo or BGRT | `beonux.plymouth:4`; WB p24 | Read | Open | P1.7 |
| F41 | Medium | Product, DX and Observability | niri input and shortcuts differ from WB p16 and p17 (layout us, Mod+D launcher, Mod+Q close) | `niri/config.kdl` | Read | Open | P0.10 |
| F42 | Medium | Product, DX and Observability | GTK and kitty values differ from the guide (window background, palette, 11.5 pt font) | `~/.config/gtk-4.0` seed; kitty.conf; guide p120 | Read | Open | P1.2 |
| F43 | High | Product, DX and Observability | beonux-shell: Porcelain never loads; the theme file has no light or dark keys, so light mode shows Dusk colours | beonux-shell `dms/settings.json:5`; `theme/dms-theme.json` keys | Verified | Open | P1.1 |
| F44 | High | Product, DX and Observability | beonux-shell is not restyled: no glass, tokens, motion or type scale; 42 of 68 guide rules fail | beonux-shell audit at `76fda87` | Read | Open | P1.1 |
| F45 | High | Architecture and Features | beonux-shell breaks WB p8's fork rule: no upstream history, upstream's 104 tests removed, older than upstream v2.2.1 | `7ab7e7c` imports 1,855 files in one commit | Verified | Open | P1.13 |
| F46 | High | Security and Supply Chain | beonux-shell ships MIT code without the upstream notice (Avenge Media LLC) | beonux-shell LICENSE; upstream LICENSE | Verified | Open | P1.8 |
| F47 | High | Verification and Reliability | beonux-shell has no CI, no branch protection, and its release branch has no pull request | `gh api repos/sebastienrousseau/beonux-shell/rulesets` = `[]`; no workflows | Verified | Partial | P1.15 |
| F48 | Medium | Product, DX and Observability | beonux-shell sets every corner radius to 14, so the bar is not a pill | `dms/settings.json:11-12` | Read | Open | P1.1 |
| F49 | Medium | Product, DX and Observability | Status colours are the same in both appearances and reach 1.74 to 2.40:1 on Porcelain cards | beonux-shell `theme/tokens.json`; guide p212 | Verified | Open | P1.4 |
| F50 | Medium | Product, DX and Observability | Shell durations of 450 to 1,500 ms break the 300 ms settle rule | beonux-shell `shell/Common/Anims.qml`; guide p40 | Verified | Open | P1.1 |
| F51 | Medium | Architecture and Features | `updates.beonux.org` does not resolve, though the shell and ADR D10 use it | `dig +short updates.beonux.org` empty | Verified | Open | P0.8 |
| F52 | High | Product, DX and Observability | beonux-builder advertises a build system that is empty files and conflicts with WB p99 | `builder.sh`, `Makefile`, `scripts/*.sh` are 0 bytes | Verified | Open | P0.18 |
| F53 | Medium | Product, DX and Observability | beonux-builder issue #1 is open, against the zero-open-issues rule | `gh issue list -R sebastienrousseau/beonux-builder` | Verified | Open | P0.18 |
| F54 | Medium | Security and Supply Chain | beonux-builder shows GPL-3 badges while LICENSE says MIT OR Apache-2.0 | README badges; LICENSE | Verified | Open | P0.18 |
| F55 | Low | Security and Supply Chain | beonux-icons OpenSSF Scorecard is 7.3, below the 9 the standard asks | api.securityscorecards.dev at `96cc264` | Verified | Open | P1.16 |
| F56 | Medium | Product, DX and Observability | beonux-icons has no package (AUR), no line coverage gate, no REUSE lint, no devcontainer | repository tree at `96cc264` | Verified | Open | P1.16 |
| F57 | Medium | Product, DX and Observability | beonux-icons status colour classes disagree with the appendix: battery 10% is warning (guide: error), security-low warning (error), security-medium none (warning), camera, microphone and recording all critical | `beonux_icons/catalog/status.py:38,198-199,242-244`; guide line 2754 and appendix | Verified | Open | P1.3 |
| F58 | Medium | Verification and Reliability | beonux-icons ships identical drawings under two names (8 groups in `symbolic/` by my count; the audit counted 39 across sizes), breaking the build rule; the test keys on catalogue fields, not file bytes | sha256 over `themes/beonux/symbolic`; `test_no_drawing_is_shipped_twice` | Verified | Open | P1.3 |
| F59 | Medium | Product, DX and Observability | beonux-icons drawings and hues differ from the appendix: folder-projects, folder-remote, four category glyphs, two category hues, emblem-shared and emblem-synchronizing, document family hues | `catalog/apps.py:153,164`; `glyphs/places.py:39-41,68`; `catalog/status.py:352-353` | Read | Open | P1.3 |
| F60 | Low | Verification and Reliability | beonux-icons codes the 30-degree hue rule as 18 OKLCH degrees; the guide's own hexes miss 30 | `tests/test_icons.py:62-69` | Read | Open | P1.3 |
| F61 | Low | Product, DX and Observability | beonux-icons invents status names without the `beonux-` prefix (camera-in-use, update-available and about eleven more) | `catalog/status.py:241-256` | Read | Open | P1.3 |
| F62 | Medium | Architecture and Features | beonux-icons: network-wireless and bluetooth have no device drawing; Tinted does not follow the accent preset; no blue preset theme | audit rows I-41, I-48, I-109 | Read | Open | P1.3 |
| F63 | Low | Product, DX and Observability | beonux-icons demo: launcher opens from 96% (guide 98%), stale gate text, 16 px Symbols drawn from 24 px masters, type sizes outside the scale | `tools/panels.py:49-55`; `tools/apps.py:39-48` | Read | Open | P1.3 |
| F64 | High | Architecture and Features | The image ships a bash `beonux-ctl`; the tested Rust one is packaged by no recipe. Rust `update`, `check-update` and `dotfiles` only print "ready", and `power-mode` prints a mode without setting it, all with exit status 0 | ran the Rust binary, 2026-12-26; `mkosi.extra/usr/bin/beonux-ctl` | Verified | Open | P0.20 |
| F65 | High | Security and Supply Chain | Rust `doctor` reports `listening_sockets: 0` when `ss` cannot run; the bash version and beonux-upgrade fail closed | `env PATH=/nonexistent beonux-ctl doctor --json` | Verified | Open | P0.20 |
| F66 | High | Security and Supply Chain | A malformed `ai-policy.json` is ignored and defaults apply, including `allow_file_read: true`. With a policy that said false plus a trailing comma, `beonux-search` still indexed and returned a private file | reproduced 2026-12-26 | Verified | Open | P0.21 |
| F67 | High | Security and Supply Chain | `offline_only` is never read, and `local_endpoint` may be any URL, so a policy file can send prompts and file content off the machine | `beonux-assist:49,53,103,124` | Read | Open | P0.21 |
| F68 | Medium | Security and Supply Chain | The search index keeps up to 4,096 bytes of each text file, in a database created with mode 0644 under the usual umask | `beonux-search`; `ls -l search.db` | Verified | Open | P0.21 |
| F69 | High | Security and Supply Chain | claude-squad is in the image from an unpinned source with `SKIP`, under a "Pinned-source" comment | `packages/claude-squad/PKGBUILD` and `mkosi.conf:191` at `546cce3`; removed, and `tests/test_package_sources.py` now rejects a source without a commit | Verified | Done | P0.3 |
| F70 | High | Security and Supply Chain | Dependabot alerts and secret scanning were off on 10 of 13 repositories (only beonux-iso since 2026-12-26); 12 have no ruleset | `gh api repos/beonux/<repo>` | Verified | Partial | P0.19 |
| F71 | High | Security and Supply Chain | Private vulnerability reporting is off on beonux-core and beonux-iso, though their SECURITY.md sends reporters there | `gh api .../private-vulnerability-reporting`; on for all 15 repositories since 2026-12-26; some SECURITY.md files still name a mailbox | Verified | Partial | P0.16 |
| F72 | High | Performance and Resources | The default profile is znver4, which no CI run has built; 0 runners are registered | `gh run list`; runners API | Verified | Open | P0.22 |
| F73 | High | Verification and Reliability | The boot test ends at the account prompt, read by OCR; no sign-in, shell, update or rollback is tested | `build-release.yml` | Read | Open | P0.11 |
| F74 | Medium | Verification and Reliability | Lean `BootHealth.isHealthy` requires the shell; the real unit checks greetd and failed units only | `beonux-health.service`; `Security.lean` | Read | Open | P1.18 |
| F75 | High | Verification and Reliability | No extraction or differential test links any Lean model to the Rust or shell code, except the font proof. Version ordering proves reflexivity and examples, not antisymmetry or transitivity | `proofs/BeonuxProofs/` | Read | Open | P1.18 |
| F76 | High | Verification and Reliability | THREAT_MODEL.md cites five theorems this repository does not contain | `grep` in `proofs`: 0 of 5 here, all five in 10 siblings | Verified | Open | P1.18 |
| F77 | Medium | Architecture and Features | 10 siblings, including the wiki, website and press kit, carry Lean files of equal length (Security 125, Version 49, I18n 37 lines) | `wc -l` across the family | Verified | Open | P1.18 |
| F78 | High | Verification and Reliability | All 7 fuzz targets exercise the unshipped Rust crate; the installer, account, update and policy parsers that ship have none | `fuzz/fuzz_targets`, `.clusterfuzzlite` | Read | Open | P1.19 |
| F79 | Medium | Verification and Reliability | ClusterFuzzLite has no storage repository, prune or coverage job; one seed per target; no corpus replay in `make check`; `fuzz/Cargo.lock` is not committed and `libfuzzer-sys` floats | workflows; `fuzz/` | Read | Open | P1.19 |
| F80 | Medium | Verification and Reliability | 10 siblings fuzz the same helper scripts with one copied Atheris harness, not their own parsers | sibling `.clusterfuzzlite` | Read | Open | P1.19 |
| F81 | Medium | Product, DX and Observability | Suggested account names can be invalid or empty: "3D Ana" gives `3d`; a Chinese name gives nothing | `derive_account_name` run from the shipped script | Verified | Open | P1.17 |
| F82 | Medium | Architecture and Features | `/usr/share/beonux/shell` holds a second copy of the shell: 2,064 files, 51.6 MB. The session uses `/usr/lib/beonux-shell` | file count; `DMS_SHELL_DIR` | Verified | Open | P1.20 |
| F83 | Medium | Architecture and Features | beonux-settings duplicates at least 11 files of beonux-core; `beonux-create-account`, its unit and the preset have drifted (209 lines here, 115 there). The image does not use the package | `diff` | Verified | Open | P1.20 |
| F84 | High | Architecture and Features | Pins trail their branches by 3 to 8 commits; the beonux-upgrade pin is only on a feature branch; beonux-iso builds from whatever sibling checkouts are on disk | PKGBUILDs; `stage-desktop.sh` | Verified | Open | P1.21 |
| F85 | High | Architecture and Features | beonux-calamares installs a mutable system with pacstrap, a 2 GiB ESP and no verity or slots | its configuration | Read | Open | P1.22 |
| F86 | Medium | Performance and Resources | Manifest package sizes are all 0, and the CycloneDX SBOM has no package URLs, licences or hashes | CI artefacts, run 51947762946 | Verified | Open | P1.23 |
| F87 | Medium | Performance and Resources | xdg-desktop-portal-gnome requires Nautilus, which brings localsearch, FFmpeg, Ghostscript, Graphviz and more: 141 packages, 516 MB, if niri's portal dependency is met by the gtk portal instead | dependency closure over the manifest | Inferred | Open | P1.24 |
| F88 | Medium | Performance and Resources | Developer and AI tools take 462 MB in 23 packages; mise alone is 201 MB | same closure | Inferred | Open | P1.24 |
| F89 | Medium | Performance and Resources | The UKI grew from 174.2 MiB (2026-12-20) to 205.7 MiB (2026-12-26), 18% | BENCHMARKS.md; CI artefact | Verified | Open | P1.10 |
| F90 | Medium | Product, DX and Observability | `make iso` cannot work: `scripts/buildiso.sh` uses a directory that is not here | `scripts/buildiso.sh` | Read | Open | P1.25 |
| F91 | Medium | Verification and Reliability | `test-container.sh` exits 0 without podman and looks for an old path; the "Container Smoke" workflow runs no container | `ci.yml`; `scripts/test-container.sh` | Read | Open | P0.11 |
| F92 | Medium | Architecture and Features | `lib.rs` is 1,618 lines (ceiling 500); `execute_cli` is 226 lines and `parse_owned` 83 (ceiling 60) | line count script | Verified | Open | P0.20 |
| F93 | Medium | Architecture and Features | 1,523 lines of first-party shell and Python here and 313 in beonux-recovery, many run as root; two `beonux-search` functions exceed the complexity ceiling (12 and 15, limit 10) | `wc -l`; `ruff` C901 | Verified | Open | P1.17 |
| F94 | Medium | Security and Supply Chain | `reuse lint` fails: 58 of 2,319 files carry copyright information | `reuse lint` | Verified | Open | P1.8 |
| F95 | Low | Product, DX and Observability | No `rustfmt.toml`, so `cargo fmt --check` fails or passes by the developer's own settings | run with and without a user config | Verified | Open | P1.25 |
| F96 | Medium | Security and Supply Chain | `build-release.yml` checkouts keep credentials; `ci.yml` installs with pip without hashes; `cflite-pr.yml` grants `security-events: write` to every job | workflows; Scorecard alerts | Verified | Open | P1.25 |
| F97 | Medium | Security and Supply Chain | `beonux-ai.service` opens a TCP port on loopback when enabled, against the zero-ports rule; any local user can reach it | the unit | Read | Open | P0.21 |
| F98 | Medium | Architecture and Features | All decisions share one ADR page; a core plan needs one per decision | `docs/adr/README.md` | Verified | Open | P0.1 |
| F99 | Medium | Architecture and Features | The committed `/etc/pacman.conf` names znver4 repositories in every profile | `mkosi.extra/etc/pacman.conf` | Read | Open | P0.12 |
| F100 | Low | Verification and Reliability | Four build scripts have functions above the complexity ceiling, up to 17 | `ruff` C901 | Verified | Open | P1.25 |
| F101 | Medium | Verification and Reliability | The Rust installer selector takes the first match; the shipped shell requires exactly one | `lib.rs`; `beonux-install` | Read | Open | P1.5 |
| F102 | Low | Performance and Resources | `uutils-coreutils` (17 MB) is installed beside GNU coreutils and nothing in this repository calls it, so the Rust tools people are told about are not the ones that run | `mkosi.conf:173`; repository search. Whether the package's names are prefixed was not checked in a running image | Inferred | Open | P2.6 |
| F103 | High | Product, DX and Observability | The keyboard layout is fixed to `us` in niri's configuration, and nothing sets one for the console, where the first account's password is typed. niri would read the system's layout if the line were absent | `usr/share/beonux/niri/config.kdl`; repository search; niri, Integrating niri | Verified | Open | P0.10 |
| F104 | High | Architecture and Features | First login copies ten default files into the home folder. Later images cannot change them, so a fix to niri's or the shell's defaults never reaches an existing account. `/etc` has no way to show what an update changed | `usr/libexec/beonux-first-login` | Read | Open | P1.27 |
| F105 | Low | Architecture and Features | niri's configuration starts `xwayland-satellite` by hand; niri has started it itself since 25.08 and asks for such lines to be removed | `config.kdl`; niri, Integrating niri | Read | Open | P0.10 |
| F106 | Medium | Verification and Reliability | In the installed niri 26.04 the quit action works while the screen is locked, and the image binds it to Mod+Shift+E. That is safe only if greetd then shows its greeter; no test proves it | niri, Security Model; `config.kdl` | Read | Open | P0.11 |
| F107 | Medium | Verification and Reliability | The Rust that makes decisions cannot be checked by Anneal as written: it uses `String`, maps, closures and formatted errors, which Anneal's documents do not list as supported | `beonux-upgrade/src/version.rs`, `cli/beonux-ctl/src/lib.rs`; Anneal alpha guide | Read | Open | P1.31 |
| F108 | Low | Product, DX and Observability | The installer holds six colours typed by hand instead of taken from `tokens.json`, and no glossary fixes the words used across six languages | `beonux-install:29`; repository search | Verified | Open | P1.32 |
| F109 | High | Verification and Reliability | A second rollback moved forward to the version just left, because beonux-upgrade took any other good copy | `src/slots.rs` at `6f2834f`; four tests failed on that code and pass at `0d32a0d` | Verified | Done | P0.24 |
| F110 | High | Security and Supply Chain | CachyOS's `dux-greeter` 2.2.1 replaced our pinned one, because every profile listed the local repository last and pacman takes the first match. It has no `dux-greeter` command, so the image also fell back to greetd's text login | `pacman -Q` and a screenshot in the image of CI run 51982432509, 2026-12-26; `tests/test_package_sources.py` failed on all three profiles before the fix | Verified | Partial | P0.3 |
| F111 | High | Architecture and Features | Update pinning, rollback, status and recovery found no boot entry on a real image: systemd mounts the EFI partition at `/boot`, and the tools look in `/efi`, which was an empty folder | `beonux-upgrade status` said `Boot Slots: 0` in the image of CI run 51982432509; with `/efi` linked to `/boot` it listed the entry | Verified | Partial | P0.11 |
| F112 | High | Architecture and Features | The first boot entry was named `beonux_<version>.efi`, because mkosi expands `%i` in `mkosi.conf` before a profile sets its own `ImageId`. Updates and rollback only count `beonux-v3_<version>.efi`, so the installed version could never be the one to go back to | the boot partition of the same image; `mkosi summary` before and after | Verified | Partial | P0.11 |
| F113 | Medium | Architecture and Features | `Profiles=znver4` in `mkosi.conf` is added to every build instead of being a default. The other processor profiles override its repositories; the installer does not, so its packages come from the Zen 4 repositories and may not run on other processors | `mkosi --profile installer summary` lists both profiles, 2026-12-26 | Verified | Open | P0.11 |
| F114 | High | Security and Supply Chain | llama.cpp's package starts `llama-server` for every account at sign-in. It listens on `127.0.0.1:9931` with no key and accepts requests from any web origin, against the zero-ports rule | `ss -tlnp` and the program's own log in the image of CI run 51982432509, 2026-12-26 | Verified | Partial | P0.11 |

## 7. The Plan

Marks compare with plan version 2. Items that depend on an open decision say so. No new package or crate is added without the owner's approval of it by name.

### P0: Critical Fixes and Live Obligations

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P0.1 Canonical files, ADRs, `.compliance.yml` | Modified | Partial | CITATION.cff, KEYS.asc, CHANGELOG, devcontainer; one ADR per decision | a file list check passes in `make check` |
| P0.2 Release machinery | Kept | Partial | a tag-triggered workflow around the two existing scripts | a dry run produces signed notes and checksums |
| P0.3 Frozen, reproducible inputs | Modified | Partial | dated package snapshot; every source by commit and hash | two builds give the same `/usr` root hash |
| P0.4 Partition layout | Kept | Done | two slots, verity, signatures | `check-image-layout.py` passes in CI |
| P0.5 Kernel command line and scheduler | Kept | Partial | benchmark for D5 | D5 recorded with numbers |
| P0.6 Disk encryption and recovery key | Modified | Next | LUKS2 with a passphrase and a recovery key, made by the installer (D34) | the installed disk opens with either and with nothing else |
| P0.7 Signing and Secure Boot | Modified | Partial | keys outside CI; enrolment | the released UKI verifies against the release certificate |
| P0.8 Updates | Modified | Partial | run a real A to B update; settle the host | the new version boots from the idle slot |
| P0.9 Health check and blessing | Modified | Partial | the virtual machine test; report a shell crash loop; name the failed version | a crashed greeter leaves the slot unblessed |
| P0.10 Session defaults and keyboard | Modified | Partial | the person's own keyboard layout, everywhere; binds per the Workbook | a French layout works at the console, greeter and desktop |
| P0.11 Virtual machine tests | Modified | Partial | sign-in, shell, update, rollback, tampering | five jobs required on main |
| P0.12 Hardening | Modified | Partial | drop package front ends; per-profile pacman.conf | the denied-package list is empty |
| P0.13 No default credentials | Kept | Partial | the last test | the greeter asks the new account for its password |
| P0.14 No personal dotfiles | Kept | Done | none | asserted by `make check` |
| P0.15 Protected main | Modified | Partial | the ruleset | main refuses a PR with a red check |
| P0.16 Security contact | Modified | Next | turn on private reporting; one domain | every advertised channel accepts a report |
| P0.17 Plan on the template | Kept | Done | none | `check_plan.py` passes |
| P0.18 Retire beonux-builder | Kept | Blocked | archive (D14) | archived with a pointer here |
| P0.19 Organisation settings as code | Added | Partial | scanners, rulesets, reporting on in all 13; a script that checks them | the audit reports 0 differences |
| P0.20 One `beonux-ctl`, in Rust | Added | Next | finish it, ship it, delete the bash | the image holds one, and every command acts or fails |
| P0.21 Search and assistant fail closed | Added | Next | strict policy, loopback enforced, private storage | a broken policy stops the program |
| P0.22 Publish only what CI boots | Added | Next | default to x86-64-v3 (D29) | the default profile equals a built and booted one |
| P0.24 Rust core | Added | Partial | one crate with every decision the preview makes, written for Anneal (D37) | the installer and updater call it and decide nothing themselves |
| P0.23 Unlock with the TPM | Added | Open | TPM2 as a third way to open the disk, once Secure Boot is enrolled | unlock survives a UKI update; an unsigned boot gets the passphrase prompt |

### P1: One Codebase, Smaller Image, Finished Product

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P1.1 Shell restyle | Kept | Next | guide's glass, tokens, motion, Porcelain | 60 of 68 rules pass |
| P1.2 Token pipeline | Kept | Next | one source for every colour and radius | no literal outside it |
| P1.3 Icon conformance | Kept | Partial | F57 to F63 in beonux-icons | the audit has no Fail |
| P1.4 Accessible control centre | Kept | Next | focus, names, contrast | keyboard reaches every tile |
| P1.5 Installer | Modified | Partial | the Rust selector and writer, tested end to end | a virtual disk installed from USB boots |
| P1.6 First run and Settings | Kept | Next | graphical first run | screen tests pass in both appearances |
| P1.7 Boot continuity, sound, wallpapers | Kept | Partial | use beonux-plymouth as a package | no flash from logo to greeter |
| P1.8 Licences and notices | Modified | Partial | REUSE for all files | `reuse lint` passes |
| P1.9 Extensions | Modified | Next | NVIDIA, developer and AI sets as signed sysexts | each loads on the base image |
| P1.10 Budget gate | Modified | Next | size, boot, memory, processes, sockets, UKI | a regression fails the build |
| P1.11 Certified hardware | Kept | Open | first machine | install, boot, update and health pass |
| P1.12 Icons as a package | Modified | Partial | delete the 900-line generator | one source of icons |
| P1.13 Repository layout | Modified | Partial | the split exists; restore beonux-shell's upstream history | upstream changes can be merged |
| P1.14 One product name | Modified | Next | lower case everywhere (D28), with a lint | the lint finds no other spelling |
| P1.15 beonux-shell CI and protected main | Modified | Partial | CI exists; add the ruleset and fix the failures on main | main green and protected |
| P1.16 beonux-icons to 9 | Kept | Partial | package, coverage, REUSE | Scorecard at its ceiling |
| P1.17 Rust workspace for all first-party tools | Added | Next | port the 10 programs, delete them one by one | no first-party shell or Python program in the image |
| P1.18 Lean tied to shipped code | Added | Next | model, differential test, honest threat model; remove templates | every theorem cited exists and names its function |
| P1.19 ClusterFuzzLite on shipped code | Added | Next | new targets, corpus, prune, coverage, replay | every shipped parser has a target |
| P1.20 Remove copies | Added | Next | vendored shell, duplicated settings | every first-party file has one owner |
| P1.21 Family lock file | Added | Next | one file pins all members | image and ISO build from the same commits |
| P1.22 One installer path | Added | Next | apply D23 | one documented way to install |
| P1.23 Useful SBOM and size report | Added | Next | sizes, licences, package URLs | each megabyte has an owner |
| P1.24 Package diet | Added | Next | apply D27 and D31 | the base is under its budget |
| P1.25 Working tools and tidy CI | Added | Next | targets, formatting, permissions, complexity | every `make` target runs |
| P1.27 Defaults that updates can change | Added | Next | include system files instead of copying them; report drift in `/etc` | a new default reaches an existing account |
| P1.28 petitcarnets for every terminal screen | Added | Next | one look for first run, installer, updates and recovery (D33) | each screen has a golden test |
| P1.29 `beonux-workspace` | Added | Blocked | a patch series on niri, if a need appears (D32) | a patch exists that configuration cannot replace |
| P1.30 Offline manual in six languages | Added | Next | ship the user manual in the image | `beonux-ctl help` opens it with no network |
| P1.31 Lean and Anneal on every decision | Added | Partial | put all decisions in one crate Anneal can check (D35) | the whole crate verifies with a clean receipt |
| P1.32 One design, one language | Added | Next | one glossary, one token file, Rust for our programs (D36) | one check fails on any other colour, term or language |
| P1.26 Tune and measure | Added | Next | compression, initrd, services, Rust build profile | each change kept has a measured gain |

### P2: Differentiators

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P2.1 Delta updates | Kept | Open | chunked transfer | a point release moves under 300 MB |
| P2.2 shim path | Kept | Open | signed shim | boots on firmware without Setup Mode |
| P2.3 systemd-homed | Kept | Open | portable encrypted homes | a homed account signs in |
| P2.4 ARM64 | Kept | Open | another profile | boots on one board |
| P2.5 HDR | Kept | Open | when niri supports it | HDR content shows |
| P2.6 Third-party replacements by benchmark | Added | Open | the table below | each swap has numbers and approval |
| P2.8 Terminal suggestions | Added | Open | a key that suggests a command and never runs it | works with no network and no model |
| P2.7 Lean from Rust source | Cut | Dropped | replaced by P1.31 | none |

### Rust Programme

What Rust buys here is one tested code path, typed errors and no interpreter start-up for these tools. Whether anything gets faster is unmeasured; P1.26 measures before and after. Python stays in the image after the port, because kitty, AppArmor, criu (through podman) and systemd-ukify need it.

**First-party code: replace.** Order is by risk removed per line.

| Program today | Lines | Becomes | Why this order | Dependencies needed |
| --- | --- | --- | --- | --- |
| `beonux-ctl` (bash) | 61 | `beonux-ctl` | the tested version exists | none |
| `beonux-search`, `beonux-assist` (Python) | 476 | `beonux-ctl search`, `beonux-ctl assist` | fail open today | none if D25 and D26 are accepted; policy needs a small JSON reader |
| `beonux-update` (bash and inline Python) | 242 | `beonux-upgrade` | the crate exists; one shared parser | none |
| `beonux-create-account` (bash) | 209 | `beonux-firstrun account` | runs as root on typed input; calls `useradd` and `chpasswd` | none |
| `beonux-install` (bash, awk, Python) | 455 | `beonux-install` | erases disks; needs P0.11 first. Keeps calling `gpgv`, `zstd`, `systemd-repart` | none |
| `beonux-first-login`, `beonux-check-failed-units` | 70 | `beonux-firstrun login`, `beonux-upgrade health` | small | none |
| `dot`, `hostname` shims | 10 | deleted, or a symlink | not worth a binary | none |
| beonux-recovery (bash) | 313 | `beonux-recovery` | used when all else fails; last, after real use | none |
| beonux-iso `beonux-hwcheck` (bash) | 167 | `beonux-install check` | shares hardware detection | none |

**Stay as they are.** `mkosi.postinst` and the build scripts: they run on the build host, not on users' machines. systemd units, QML and the font and wallpaper generators: a rewrite changes nothing for users. The shell's Go core (dms) and dux-greeter: 818 Go files inherited from upstream; rewriting them would end the ability to merge upstream fixes. Cryptography stays with systemd, cryptsetup, OpenSSL and GnuPG.

**Third-party: already Rust.** niri, sudo-rs, ntpd-rs, xwayland-satellite, uutils, ripgrep, fd, eza, bat, zoxide, starship, yazi, fish, mise, netavark, aardvark-dns, zram-generator.

**Third-party: candidates (P2.6).** Every swap needs approval by name.

| Today | Candidate | Verdict |
| --- | --- | --- |
| jq (C) | jaq | test: output must match on every filter the image uses |
| fzf (Go) | skim | test: key bindings differ |
| grim and slurp (C) | niri's own screenshot action | remove rather than replace; check that the shell does not call them |
| swaybg (C) | the shell's wallpaper surface | remove if the shell already draws it |
| GNU coreutils beside unused uutils | uutils first in the person's PATH, GNU kept for the system | decide one way: 0.13.0 is installed and unused. Run the image's own scripts and uutils' comparison tests against it, then make it the interactive default or remove it |
| kitty (C, Python, Go; 86 MB) | a Rust terminal | keep: D9 chose it; reopen only if the memory budget fails |
| cliphist, chezmoi (Go) | none proposed | keep, or move with D27 |
| ananicy-cpp (C++) | none | remove unless P1.26 shows a gain |

**Workspace rules.** Zero third-party crates except petitcarnets (D33), and none at all in `core`, because Anneal refuses a crate that has dependencies. One multi-call binary with a link per command, as uutils builds its own, so shared code is stored once. Tools that run as root open paths relative to a directory handle and refuse symbolic links; a trace test proves it, modelled on uutils' `check-toctou.sh`. `#![forbid(unsafe_code)]` in our crates. Every system call behind the `SystemOps` trait, so tests can make each one fail. No function above cyclomatic 10 or 60 lines, no file above 500. Exit statuses: 0 done, 1 failed, 2 usage, 3 could not check.

### What "100% Lean and Anneal" Means Here

Anneal was read at `67c96c4` on 2026-12-26, not run. It takes a Rust function, a Lean specification and a Lean proof, and checks them against the compiler's intermediate form. Its README says it is alpha and "not yet a trustworthy oracle for program correctness". The guarantee it can support is narrower than "the system is proven", and the plan states it in full.

| Part | How It Is Checked | Target |
| --- | --- | --- |
| Decisions: version order, slot choice, blessing, policy, manifest match, account names, disk choice | Lean specification and proof, checked by Anneal over the whole crate | 100% of functions in `core`, no exclusions, receipt not tainted |
| Reading files, running `systemd` and `cryptsetup`, writing disks | kept free of decisions; unit tests, fuzzing, virtual machine jobs | 100% of these functions listed as assumptions |
| Terminal screens on petitcarnets | golden screen tests | every screen |
| Shell in QML, its Go core, niri, systemd, cryptsetup, the kernel | upstream tests and our virtual machine jobs; Anneal reads only Rust, and these are not our Rust | named on the assurance page as not proven |

**What it asks of the code.** `core` has no dependencies, no `String` or maps, and works on bytes, numbers, enums and fixed arrays. Borrowed slices need Anneal's experimental second profile, which its receipt records as an assumption. Its Cargo shortcut also refuses a workspace that sets release profiles or lints, so each check uses a written request file.

### External Projects

Read from source on 2026-12-26. Ideas are taken, not code, unless a row says otherwise.

| Project | What It Is | Take | Leave |
| --- | --- | --- | --- |
| [Herizon Linux](https://github.com/jarvist0254/herizon-linux) at `63fe8ae`, MIT | Debian 13 desktop with an offline assistant; about 81,000 lines in the Python runtime's top folder | never store the contents of files that look like credentials, though their names stay findable (P0.21); open every path without following links (P0.21, P1.17); an assistant worker with networking denied by systemd (P0.21); suggestions that are inserted and never run (P2.8); manuals installed on the machine in many languages (P1.30) | the Python stack; a search service that can read every file; diskless roles; bundled marketing and old build trees |
| [PureDarwin](https://github.com/PureDarwin/PureDarwin) at `bc192982`, mixed licences | a Darwin system from Apple's open source, built with Nix | remember a version that failed to start and say so (P0.9); check signature, size and availability before erasing anything (P1.5); keep a person's `/etc` file and put the new one beside it (P1.27); signing by a key on hardware, with a private draft before publishing (P0.7); a check that only the maintainer changes signing files (P0.15) | the kernel, drivers and macOS frameworks: a different operating system. Its updater cannot detect a system that starts but offers no login; P0.9 must |
| [uutils/coreutils](https://github.com/uutils/coreutils) at `662e479`, 0.13.0 released, MIT | Rust version of GNU coreutils; already in the image | the multi-call layout and the path-race tests (P1.17); its build guided by recorded profiles as an experiment (P1.26); its method of comparing with GNU (P2.6) | replacing GNU coreutils for the system today; its 464 locked packages are why nothing of it is linked into our tools |
| [niri](https://github.com/niri-wm/niri) at `d6754e6`, GPL-3.0 | the compositor; 26.04 is in the image | layout from the system, includes, built-in Xwayland start, the filtered socket for sandboxed programs in its next release (P0.10, P1.27) | a fork or rewrite now (D32) |
| [petitcarnets](https://github.com/sebastienrousseau/petitcarnets) at `229b97e`, 0.0.12, MIT or Apache-2.0 | your terminal interface library: no dependencies, plain-line mode for screen readers, tests on a virtual clock | the interface of every beonux terminal screen (P1.28) | its own release may break the API at 0.0.x, so pin an exact version |

**Why not fork niri now.** Beonux sets blur, corners, shadow, focus ring, springs, overview and key binds, and all of them are niri settings. A fork would take on about 91,000 lines outside tests, 461 locked packages and every upstream fix, for no change a person would see. It would be GPL-3.0, and niri's contribution rules refuse code written with an LLM, so patches made with one could never go upstream and would have to be carried for good. A faster build for one processor needs only a PKGBUILD, not a fork.

**What would justify `beonux-workspace`:** a written need that settings, the IPC socket, a layer-shell client and an upstream request have each failed to meet. Then it holds `upstream.lock`, a `patches/` folder and a package, at most ten patches and 1,000 changed lines, and rebases on each niri release. The repository has not been created.

### Size and Package Plan

Installed sizes come from the Arch package databases on 2026-12-26, joined to the CI manifest. They are uncompressed, exclude 10 packages without a known size (the kernel among them), and are not download savings. Rows overlap, so they do not add up.

| Change | Packages removed | Installed MB | Decision |
| --- | --- | --- | --- |
| GNOME portal and Nautilus out, gtk portal kept | 141 | 516 | D31 |
| Developer and AI tools to extensions | 23 | 462 | D27 |
| Package front ends | 4 | not known | D27 |
| `systemd-ukify` and its Python modules | 5 | 10 | none; confirm nothing builds a UKI on the machine |
| All of the above | 176 | 989 | |
| Vendored shell copy (files, not packages) | none | 52 | none |

Screen sharing needs a replacement portal, whose size is not subtracted. Intel graphics, firmware and microcode are 229 MB; keep them in x86-64-v3 and test leaving them out of znver4, which only runs on AMD.

### Item Detail

#### P0.1. Canonical Files and Decision Records

- **Problem:** F98; C2 and C8 lack files the standard asks for.
- **Change:** Add CITATION.cff, KEYS.asc, CHANGELOG.md, `.editorconfig`, a devcontainer and `.compliance.yml`; split `docs/adr/README.md` into one file per decision, using the existing text.
- **Files:** repository root, `docs/adr/`.
- **Interface:** none.
- **Test first:** A file list check in `scripts/check.sh` fails today on six names.
- **Done when:** The check passes and `check_plan.py` passes at `core`.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** revert the commit.
- **Effort:** S · **Depends on:** D17 · **Owner:** Sebastien Rousseau

#### P0.2. Release Machinery

- **Problem:** C4: the scripts exist but only a person runs them.
- **Change:** A workflow on signed tags that runs preflight, builds, waits for the signing step, writes notes and attests provenance. The title is `beonux-core <version>`.
- **Files:** `.github/workflows/release.yml`, `scripts/release.py`, `CHANGELOG.md`.
- **Interface:** tag `v0.0.N`.
- **Test first:** Preflight on an unsigned tag must fail.
- **Done when:** A dry run attaches the image, SBOM, checksums and signature.
- **Gate:** release preflight.
- **Breaking:** none.
- **Rollback:** delete the draft release; published tags are never rewritten.
- **Effort:** M · **Depends on:** P0.7, P0.15 · **Owner:** Sebastien Rousseau

#### P0.3. Frozen, Reproducible Inputs

- **Problem:** F28 and F69 are fixed; F36 remains, and F110 until an image is seen to hold our greeter. Packages come from rolling mirrors, so two builds a day apart differ.
- **Change:** Set mkosi's `Snapshot=` for Arch, which its manual documents. CachyOS repositories need their own dated copy or must be dropped for that build: whether they publish snapshots is Unverified. claude-squad is gone (D38). Set `SourceDateEpoch=` from the commit and a fixed `Seed=`.
- **Files:** `mkosi.conf`, `mkosi.profiles/*/sandbox/etc/pacman.conf`, `packages/*/PKGBUILD`, `scripts/build-local.sh`.
- **Interface:**

```text
[Distribution]
Snapshot=<YYYY/MM/DD>

[Output]
Seed=<uuid>
```

- **Test first:** `check-sources.py` rejects any git source without a 40-character commit; done on 2026-12-26 as `tests/test_package_sources.py`, which failed on claude-squad.
- **Done when:** Two clean builds of one commit give the same usr root hash.
- **Gate:** weekly rebuild comparison; `check-sources.py` in `make check`.
- **Breaking:** none.
- **Rollback:** return to the previous snapshot date.
- **Effort:** L · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.5. Kernel Command Line and Scheduler

- **Problem:** F5, F15; D5 has no evidence.
- **Change:** Keep the present hardening arguments; compare BORE and EEVDF on one machine with the same image.
- **Files:** `mkosi.conf`, `docs/BENCHMARKS.md`.
- **Interface:** kernel command line.
- **Test first:** A check that reads the command line out of the built UKI and compares it with the declared list.
- **Done when:** D5 is recorded with medians and spread from at least 10 runs.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** D5, P1.11 · **Owner:** Sebastien Rousseau

#### P0.6. Disk Encryption and Recovery

- **Problem:** F1, F2, F21: a stolen disk is readable. `beonux-install` writes the image as it is, and nothing in this repository encrypts.
- **Change:** The installer copies the verified ESP, `/usr`, verity and signature partitions, then creates the root partition as LUKS2 with Btrfs inside and fills it from the image. It never writes personal data to an unencrypted partition. It asks for a passphrase twice, creates a recovery key, shows it once and asks for it back. The TPM is not used yet: with Secure Boot off, a TPM would open the disk for someone who starts the machine from another system (P0.23). `beonux-recovery` learns to open the disk with the recovery key. The key must never reach a log.
- **Files:** `beonux-install`, `mkosi.repart/40-root-rw.conf`, `usr/lib/repart.d/40-var-luks.conf`, `mkosi.conf` (initrd), beonux-recovery.
- **Interface:**

```text
# installer, root partition
[Partition]
Type=root
Format=btrfs
Encrypt=key-file
CopyFiles=/
systemd-cryptenroll --recovery-key <partition>
```

- **Test first:** Install in QEMU, then run `cryptsetup isLuks` on the root partition: it fails today.
- **Done when:** The system starts with the passphrase; the recovery key opens the disk from recovery media; a wrong one does not; a marker file written after install is absent from the raw disk; no `--unencrypted` option exists.
- **Gate:** the virtual machine job, required.
- **Breaking:** none: nothing is released.
- **Rollback:** none for an encrypted disk; the recovery key is the way back.
- **Effort:** L · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

#### P0.7. Signing and Secure Boot

- **Problem:** F20: pull request builds use throwaway keys, which is right for tests; releases are signed by hand.
- **Change:** Keep the release key on hardware the owner holds. CI builds unsigned parts, the owner signs, CI verifies, uploads a private draft and publishes only after that. The installer offers Secure Boot enrolment.
- **Files:** `scripts/build-release-image.sh`, `scripts/sign-release-bundle.sh`, `mkosi.conf`.
- **Interface:** `KEYS.asc` and the Secure Boot certificate, both in the repository.
- **Test first:** Verify a CI image against the release certificate: it must fail.
- **Done when:** `sbverify` passes on the released UKI, and a tampered `/usr` does not boot.
- **Gate:** release preflight; tamper test in P0.11.
- **Breaking:** none.
- **Rollback:** publish a new key and revoke the old one.
- **Effort:** L · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.8. Updates

- **Problem:** F7, F22, F51: the transfers now match, but no update has been run.
- **Change:** Serve version B over HTTP inside the test network and update from A. Publish from GitHub Releases until D12 names a host. Remove `updates.beonux.org` from shipped files until it resolves.
- **Files:** `usr/lib/sysupdate.d/*.transfer`, beonux-upgrade.
- **Interface:** `beonux-ctl update [--check]`.
- **Test first:** The A to B job fails today because it does not exist; it must also fail with a wrong signature.
- **Done when:** B boots from the idle slot and A stays bootable.
- **Gate:** the virtual machine job, required.
- **Breaking:** none.
- **Rollback:** boot the previous entry.
- **Effort:** M · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

#### P0.9. Health Check and Blessing

- **Problem:** F4, F34: greetd being active does not mean a person can sign in.
- **Change:** Done: before a start is approved, `beonux-upgrade health` checks that greetd, which exits when its greeter does, has run for 10 seconds without a restart and that no unit failed. Left: the user session reports a shell crash loop separately; it cannot block blessing, because nobody may have signed in yet.
- **Files:** `beonux-health.service`, beonux-upgrade `src/trial.rs`.
- **Interface:** `beonux-upgrade health`, with no options: exit status 0 keeps the system.
- **Test first:** Replace the greeter with `/bin/false`: the old service approved it in a container; the same test on a beonux image is P0.11's.
- **Done when:** That slot is not blessed, the machine returns to the old one, and `beonux-ctl update` names the failed version and does not offer it again.
- **Gate:** the virtual machine job, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

#### P0.10. Session Defaults and Keyboard

- **Problem:** F103, F105; F41, not rechecked.
- **Change:** Delete the fixed layout from niri's configuration, so niri takes the system's. Ask for the layout on the first screen, before any password, and set it for console and desktop with systemd-localed. Remove the hand-started `xwayland-satellite`. Compare the binds with the Workbook table.
- **Files:** `niri/config.kdl`, `beonux-create-account`, greeter configuration.
- **Interface:** `localectl set-x11-keymap <layout>`, which also sets the console.
- **Test first:** In a virtual machine choose French and press the key marked A on that layout: `q` appears today.
- **Done when:** The same password works at the console, greeter and lock screen with a French and a German layout; the binds test and `niri validate` pass.
- **Gate:** sign-in job; `make check`.
- **Breaking:** shortcuts may change.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.11. Virtual Machine Tests

- **Problem:** F35, F73, F91. The first runs of the harness found F110 to F114. F110, F111, F112 and F114 are fixed in the source and wait for the jobs to pass on an image.
- **Change:** One QEMU harness with OVMF and swtpm, driven over a serial console and QMP instead of OCR. Five independent jobs: sign-in and shell; install; update; rollback; tamper. The sign-in job also locks the screen, quits niri and expects the greeter (F106). Remove `|| true` from `mkosi.postinst`. Delete the container script or run it for real.
- **Files:** `scripts/test-vm.py`, `.github/workflows/build-release.yml`, `mkosi.postinst`.
- **Interface:** `make test-vm CASE=<signin|install|update|rollback|tamper>`.
- **Test first:** Each case is first run against an image broken on purpose and must fail.
- **Done when:** All five pass on x86-64-v3 for every PR, run in parallel, each under 15 minutes.
- **Gate:** the five jobs, required.
- **Breaking:** none.
- **Rollback:** a case can be reverted alone.
- **Effort:** L · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.12. Hardening

- **Problem:** F31, F99.
- **Change:** Remove `cachy-update`, `pacman-contrib`, `fakeroot`, the CachyOS keyring and mirrorlists; write `pacman.conf` per profile or not at all. Set a ceiling on `systemd-analyze security` per enabled service.
- **Files:** `mkosi.conf`, `mkosi.postinst`, `mkosi.extra/etc/pacman.conf`.
- **Interface:** none.
- **Test first:** A denied-package check on the manifest fails today on `cachy-update`.
- **Done when:** The denied list is empty and every service is under its ceiling.
- **Gate:** manifest check in the image job; P0.11.
- **Breaking:** no package front end on the machine.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D27 · **Owner:** Sebastien Rousseau

#### P0.13. No Default Credentials

- **Problem:** F16, F17 and F18 are fixed in the code; the final step is untested.
- **Change:** Extend the boot test past the account prompt.
- **Files:** `scripts/test-vm.py`.
- **Interface:** none.
- **Test first:** Sign in with a wrong password and expect refusal.
- **Done when:** The greeter refuses the wrong password and accepts the right one.
- **Gate:** sign-in job, required.
- **Breaking:** none.
- **Rollback:** none wanted.
- **Effort:** S · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

#### P0.15. Protected Main

- **Problem:** F27 is fixed; F30 remains.
- **Change:** A ruleset on main: pull request, signed commits, required checks, no force push, and a check that signing keys, workflows and `family.lock` change only with the owner's approval. The owner applies it after the launch merge or with a bypass for it.
- **Files:** ruleset JSON in `.github/rulesets/`.
- **Interface:** none.
- **Test first:** `gh api repos/beonux/beonux-core/rulesets` lists none today.
- **Done when:** A PR with a failing check cannot be merged.
- **Gate:** the ruleset, watched by P0.19.
- **Breaking:** none.
- **Rollback:** disable the ruleset.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.16. Security Contact

- **Problem:** F29 is fixed; F71 remains.
- **Change:** Turn on private vulnerability reporting in every repository. Use one domain: SECURITY.md here now names the form and no mailbox; other members still need the same edit.
- **Files:** `SECURITY.md`; repository settings.
- **Interface:** none.
- **Test first:** The API returned `false` for beonux-core and beonux-iso until 2026-12-26. It now returns `true` for all 15; a SECURITY.md that names a mailbox still fails.
- **Done when:** It returns `true` for all 15 and no SECURITY.md names a mailbox.
- **Gate:** P0.19's audit.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D16, D12 · **Owner:** Sebastien Rousseau

#### P0.18. Retire beonux-builder

- **Problem:** F52, F53, F54, not rechecked.
- **Change:** A README that points here, close the issue, archive.
- **Files:** beonux-builder `README.md`.
- **Interface:** none.
- **Test first:** The repository is not archived.
- **Done when:** It is archived.
- **Gate:** none; an archive cannot change.
- **Breaking:** none.
- **Rollback:** unarchive.
- **Effort:** S · **Depends on:** D14 · **Owner:** Sebastien Rousseau

#### P0.19. Organisation Settings as Code

- **Problem:** F70. On 2026-12-26 the scanners were enabled everywhere except beonux-iso, by hand. Nothing would notice if one were switched off.
- **Change:** One file states the wanted settings; one script compares and, when the owner runs it with `--apply`, corrects them.
- **Files:** `beonux/.github`: `settings.json`, `scripts/audit-org.sh`.
- **Interface:** `audit-org.sh [--apply]`.
- **Test first:** The audit lists the differences today.
- **Done when:** It reports none across all repositories.
- **Gate:** weekly workflow in `beonux/.github`.
- **Breaking:** none.
- **Rollback:** apply the previous file.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.20. One beonux-ctl, in Rust

- **Problem:** F37, F64, F65, F92.
- **Change:** Make each command act or return an error; report an unavailable probe as unknown, never as 0; split `lib.rs` by command; package the binary; delete the bash version in the same commit.
- **Files:** `cli/beonux-ctl/src/`, a new `packages/beonux-tools/PKGBUILD`, `mkosi.extra/usr/bin/beonux-ctl`.
- **Interface:**

```text
enum Probe<T> { Known(T), Unavailable(String) }
// doctor exits 3 when any required probe is Unavailable
```

- **Test first:** `PATH=/nonexistent beonux-ctl doctor` must exit 3; today it exits 0 with 0 sockets. `power-mode performance` must change the system's profile.
- **Done when:** The bash and Rust versions give the same answers on a recorded set of inputs, then the bash one is gone.
- **Gate:** unit tests, sign-in job, and a check that the image has one `beonux-ctl`.
- **Breaking:** output text may change; JSON gains `unknown`.
- **Rollback:** restore the bash file.
- **Effort:** M · **Depends on:** P0.24 · **Owner:** Sebastien Rousseau

#### P0.21. Search and Assistant Fail Closed

- **Problem:** F66, F67, F68, F97.
- **Change:** If a policy file exists and cannot be read in full, stop with a message naming the file and line. Refuse any endpoint that is not loopback or a Unix socket when `offline_only` is set. Create storage as 0600 inside a 0700 directory. Never store the contents of files that look like credentials. Open files without following links. Run the model server with `IPAddressDeny=any`, so systemd enforces offline whatever the program does. Move the model server to a Unix socket (D26). Fix the Python now; P1.17 ports the fixed behaviour.
- **Files:** `usr/bin/beonux-search`, `usr/bin/beonux-assist`, `beonux-ai.service`, the same files in beonux-settings.
- **Interface:** exit status 3: policy unreadable.
- **Test first:** The malformed policy from F66: today the private file is returned.
- **Done when:** That run exits 3 and reads nothing; an outside endpoint is refused; `ss -tuln` stays empty with the model running.
- **Gate:** `make check`, required.
- **Breaking:** a broken policy file now stops the tool.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D25, D26 · **Owner:** Sebastien Rousseau

#### P0.22. Publish Only What CI Boots

- **Problem:** F72.
- **Change:** Make x86-64-v3 the default in the build scripts, README and installer. Keep znver4 buildable and marked experimental. A scheduled 24-hour wait for a missing runner becomes an immediate skip that says so.
- **Files:** `mkosi.conf`, `scripts/build-local.sh`, `README.md`, `build-release.yml`.
- **Interface:** `PROFILE=x86-64-v3` by default.
- **Test first:** A check that the default profile is in the CI matrix fails today.
- **Done when:** It passes.
- **Gate:** `make check`, required.
- **Breaking:** the default download changes; nothing is released yet.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D29 · **Owner:** Sebastien Rousseau

#### P0.24. Rust Core

- **Problem:** F93, F107; D37. The decisions are spread over bash, Python and two Rust crates.
- **Change:** Create `core` with no dependencies, no unsafe code, no `String`, no maps and no input or output. It takes numbers, flags and byte slices and returns a number or yes or no: Anneal's strictest profile cannot check code that builds an enum. It holds what the preview needs: version order, choice of slot, whether to bless or fall back, match of one image to the signed manifest, whether a disk may be erased, and whether the search policy allows a file. beonux-upgrade calls it directly. The bash installer calls it through `beonux-upgrade` subcommands until its own port (P1.5). Delete each old decision in the commit that replaces it.
- **Files:** beonux-decisions: `src/lib.rs`, `tests/`, `proofs/anneal/`; beonux-upgrade, `beonux-install`, `beonux-search`.
- **Interface:**

```text
pub fn version_rank(major: u32, minor: u32, patch: u32, build: u32) -> u128
pub fn is_fallback(running: u128, candidate: u128, candidate_good: bool, other: u128, other_good: bool) -> bool
pub fn has_passed_trial(failures_known: bool, failed_services: u32, login_running: bool, login_seconds: u32) -> bool
// to come: may_erase, image match, search policy; each returns bool
```

- **Test first:** Two images that match one manifest entry must be refused; the Rust selector takes the first today (F101).
- **Done when:** Every function gives the recorded answer of the code it replaces, except where a finding says that answer was wrong; no caller compares versions, slots or disks itself.
- **Gate:** unit tests, the comparison run and P1.31's job, required.
- **Breaking:** none: nothing is released.
- **Rollback:** each decision is one commit.
- **Effort:** M · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.23. Unlock With the TPM

- **Problem:** F1; D3 is only half met by P0.6.
- **Change:** After Secure Boot is enrolled (P0.7), offer TPM2 unlock bound to PCR 7 and a signed PCR 11 policy, with an optional PIN. Keep the passphrase and recovery key.
- **Files:** beonux-upgrade, `mkosi.conf`.
- **Interface:** `systemd-cryptenroll --tpm2-device=auto --tpm2-pcrs=7 --tpm2-public-key=<key> --tpm2-public-key-pcrs=11 <partition>`.
- **Test first:** With swtpm, start an unsigned image: the disk must stay shut.
- **Done when:** Unlock works across a UKI update with no prompt; a changed key set or a cleared TPM brings back the passphrase prompt.
- **Gate:** the virtual machine job, required.
- **Breaking:** none.
- **Rollback:** remove the TPM slot; the passphrase still works.
- **Effort:** M · **Depends on:** P0.6, P0.7 · **Owner:** Sebastien Rousseau

#### P1.1. Shell Restyle

- **Problem:** F43, F44, F48, F50.
- **Change:** per WB screen cards: a theme file with light and dark keys, glass component, token singleton, motion singleton with the guide's springs, type scale, radii per surface.
- **Files:** beonux-shell `dms/settings.json`, `theme/`, `shell/Common/`.
- **Interface:** the shell's theme file format.
- **Test first:** a QML test that loads light mode and expects Porcelain's surface colour fails today.
- **Done when:** the shell conformance audit passes 60 of 68 rules or more.
- **Gate:** beonux-shell CI (P1.15) with screen tests.
- **Breaking:** none for users; settings keys change.
- **Rollback:** revert per card.
- **Effort:** L · **Depends on:** P1.13, P1.15 · **Owner:** Sebastien Rousseau

#### P1.2. Token Pipeline

- **Problem:** F42; shell `tokens.json` is a hand-written partial copy.
- **Change:** beonux-design-tokens generates niri, shell, GTK, Qt, kitty, helix, fontconfig and Plymouth values from one tokens.json (WB p13).
- **Files:** new repository beonux-design-tokens.
- **Interface:** generated config files.
- **Test first:** a scan for literal colours in other repositories finds them today.
- **Done when:** the scan finds none.
- **Gate:** the scan in each repository's CI.
- **Breaking:** none.
- **Rollback:** revert to literals.
- **Effort:** L · **Depends on:** D13 · **Owner:** Sebastien Rousseau

#### P1.3. Icon Conformance

- **Problem:** F57 to F63 (F9, F10, F14 fixed in v0.0.1).
- **Change:** beonux-icons v0.0.3: status colour classes, device drawings, folder and category glyphs and hues, emblem fills, aliases for duplicate drawings, `beonux-` prefixes, tests that pin the appendix's meanings and hash the output; the demo's type, scale and gate text.
- **Files:** beonux-icons `beonux_icons/catalog/*.py`, `beonux_icons/glyphs/places.py`, `tests/`, `tools/panels.py`, `tools/apps.py`.
- **Interface:** icon names: added `beonux-*` names; old invented names kept as aliases for one release.
- **Test first:** a test reading the guide's appendix classes fails on battery 10% and security-low.
- **Done when:** the conformance audit reports no Fail.
- **Gate:** beonux-icons `make check`.
- **Breaking:** none while aliases stay.
- **Rollback:** revert the release.
- **Effort:** M · **Depends on:** D22 · **Owner:** Sebastien Rousseau

#### P1.4. Control Centre and Status Colours

- **Problem:** F12, F13, F49.
- **Change:** focusable tiles with accessible names, a three-state Power Mode, status colours per appearance from the token reference.
- **Files:** beonux-shell control centre modules, theme file.
- **Interface:** none.
- **Test first:** a contrast test of the Porcelain status colours fails today (1.74:1).
- **Done when:** every status colour reaches 3:1 on both cards and tiles take keyboard focus.
- **Gate:** beonux-shell CI.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.1 · **Owner:** Sebastien Rousseau

#### P1.5. Installer

- **Problem:** F23, F101; no installation has been tested.
- **Change:** Port to Rust in the workspace: list disks, verify the signature, select exactly one image, confirm that it is complete and fits, and only then write, grow, enrol, encrypt. Show the disk's model and size before erasing. Refuse a mounted disk.
- **Files:** `mkosi.profiles/installer/extra/usr/bin/beonux-install`, beonux-iso `bin/beonux-install`.
- **Interface:** `beonux-install --disk /dev/X --image-dir DIR [--dry-run]`.
- **Test first:** A manifest with two matching images: Rust accepts it today and must refuse.
- **Done when:** USB image to installed disk to desktop in QEMU; a corrupt image and a wrong signature are refused before the disk is touched.
- **Gate:** install job, required.
- **Breaking:** none before a release.
- **Rollback:** ship the shell version.
- **Effort:** L · **Depends on:** P0.11, D23 · **Owner:** Sebastien Rousseau

#### P1.6. First Run and Settings

- **Problem:** no account flow exists (the gap F17 filled).
- **Change:** the nine first-run screens of WB p28 to p31 in beonux-firstrun; Settings in beonux-settings.
- **Files:** new repositories per D13.
- **Interface:** first-run and Settings screens.
- **Test first:** a screen test for the account screen fails today.
- **Done when:** screen tests pass in Dusk and Porcelain.
- **Gate:** screen-test job.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** L · **Depends on:** P0.13, D13 · **Owner:** Sebastien Rousseau

#### P1.7. Boot Continuity, Sound and Wallpapers

- **Problem:** F40, not rechecked in full; the theme here still uses the script module.
- **Change:** Install beonux-plymouth as a package and delete the local theme.
- **Files:** `mkosi.extra/usr/share/plymouth/`, `packages/`.
- **Interface:** none.
- **Test first:** The origin check (P1.20) reports the theme as unowned.
- **Done when:** One theme, from the package; a recording shows no flash.
- **Gate:** P1.20's check; screen tests.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.21 · **Owner:** Sebastien Rousseau

#### P1.8. Licences and Notices

- **Problem:** F11, F24, F46, F94.
- **Change:** Annotate every path in `REUSE.toml` with its real owner and licence. Third-party files are never marked as the owner's.
- **Files:** `REUSE.toml` in each repository.
- **Interface:** none.
- **Test first:** `reuse lint` fails today.
- **Done when:** It passes in every repository.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** P1.20 removes 2,064 of the files first · **Owner:** Sebastien Rousseau

#### P1.9. Extensions

- **Problem:** F33.
- **Change:** Three signed system extensions: NVIDIA, developer tools, local AI. Built from the same snapshot as the base and versioned with it.
- **Files:** `sysext/`, `mkosi.profiles/nvidia/`.
- **Interface:** `beonux-ctl extension enable <nvidia|developer|ai>`.
- **Test first:** Enable an extension of another version: it must be refused.
- **Done when:** Each loads, and an update moves base and extensions together.
- **Gate:** the virtual machine job, required.
- **Breaking:** tools move out of the base.
- **Rollback:** keep them in the base.
- **Effort:** L · **Depends on:** P0.7, D27 · **Owner:** Sebastien Rousseau

#### P1.10. Budget Gate

- **Problem:** F89; nothing stops growth.
- **Change:** Record size, UKI, packages, boot time, memory, processes and sockets per build; compare with `budgets.toml`. Timing uses the median of 5 boots and a tolerance taken from the measured spread.
- **Files:** `budgets.toml`, `scripts/check-budgets.py`, workflow.
- **Interface:**

```text
[uki]
max_mib = 210
```

- **Test first:** Set the UKI limit to 180: the job must fail.
- **Done when:** Every budget in section 10 is measured and enforced.
- **Gate:** the budget job, required.
- **Breaking:** none.
- **Rollback:** raise a budget in a commit that says why.
- **Effort:** M · **Depends on:** P0.11, P1.23 · **Owner:** Sebastien Rousseau

#### P1.11. Certified Hardware

- **Problem:** no hardware run.
- **Change:** a test rack starting with the Geekom A9.
- **Files:** `docs/`, hardware runner.
- **Interface:** none.
- **Test first:** none possible before the rack exists.
- **Done when:** install, boot and health pass on each certified machine per release.
- **Gate:** release preflight.
- **Breaking:** none.
- **Rollback:** decertify a machine.
- **Effort:** L · **Depends on:** P1.5 · **Owner:** Sebastien Rousseau

#### P1.12. Icons as a Package

- **Problem:** F25: the themes are gone from the tree, the generator is not.
- **Change:** Delete `scripts/generate-icons.py`, its tests and its benchmark.
- **Files:** `scripts/generate-icons.py`, `tests/test_generators.py`, `docs/BENCHMARKS.md`.
- **Interface:** none.
- **Test first:** A check that no icon generator exists here.
- **Done when:** Image icons match the pinned beonux-icons commit byte for byte.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.13. Repository Layout

- **Problem:** F26, F45.
- **Change:** Record the split as D13. Reconnect beonux-shell to upstream's history through `upstream.lock` or a merge base, so fixes can be taken.
- **Files:** beonux-shell.
- **Interface:** none.
- **Test first:** Merge one upstream fix today and count the conflicts.
- **Done when:** An upstream release merges with conflicts only in files beonux changed.
- **Gate:** a monthly upstream merge check.
- **Breaking:** none.
- **Rollback:** keep the present history.
- **Effort:** L · **Depends on:** D13 · **Owner:** Sebastien Rousseau

#### P1.14. One Product Name

- **Problem:** F39.
- **Change:** Write "beonux" in lower case, also at the start of a sentence, in os-release, Plymouth, desktop entries, shell strings and documents.
- **Files:** `mkosi.postinst` and all members.
- **Interface:** none.
- **Test first:** A lint for any other spelling fails today on every README. Font and icon family names follow the guide; package, file and command names are already lower case.
- **Done when:** It finds none in any repository.
- **Gate:** `make check`, required.
- **Breaking:** the visible name changes.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.15. beonux-shell CI and Protected Main

- **Problem:** F47: CI exists; 2 of the last 8 runs on main failed.
- **Change:** Fix the failures, then the ruleset.
- **Files:** beonux-shell `.github/workflows/`.
- **Interface:** none.
- **Test first:** `gh run list --branch main` shows the failures.
- **Done when:** 10 green runs in a row, and main is protected.
- **Gate:** the ruleset.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P0.19 · **Owner:** Sebastien Rousseau

#### P1.16. beonux-icons to 9

- **Problem:** F55, F56.
- **Change:** an AUR package, a coverage floor with a stated reason, REUSE lint, a devcontainer, codespell, the CII badge.
- **Files:** beonux-icons `pkg/`, `Makefile`, `.devcontainer/`.
- **Interface:** `pacman -S beonux-icons` once in the AUR.
- **Test first:** `make check` has no coverage step today.
- **Done when:** the Repository average is 8 or more and Scorecard reaches the ceiling in section 5.
- **Gate:** `make check`.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.17. Rust Workspace for All First-Party Tools

- **Problem:** F81, F93.
- **Change:** The programme above. For each program: record what the old one does on a fixed input set, port it, compare, delete the old one in the same commit. Merge the parsers, versions and translations that beonux-ctl and beonux-upgrade both hold.
- **Files:** beonux-upgrade as a workspace: `ctl`, `upgrade`, `firstrun`, `install`; decisions come from beonux-decisions, pinned by commit.
- **Interface:**

```text
beonux-decisions   version, slot, health, disk and policy decisions; its own repository
crates/system  manifest reading, account, i18n, SystemOps
crates/ctl    beonux-ctl
crates/upgrade, crates/firstrun, crates/install
```

- **Test first:** Derived account names are valid or empty for every input: "3D Ana" fails today. An empty result asks the person to type one.
- **Done when:** No first-party file in the image starts with a shell or Python shebang, except those listed with a reason.
- **Gate:** a shebang check on the built image; coverage and mutation thresholds in the workspace.
- **Breaking:** commands keep their names; old paths become symlinks for one release.
- **Rollback:** each port is one commit.
- **Effort:** L · **Depends on:** P0.24, D25, P0.11 · **Owner:** Sebastien Rousseau

#### P1.18. Lean Tied to Shipped Code

- **Problem:** F74, F75, F76, F77.
- **Change:** Keep a model only when it guards behaviour. Version: prove a total order, including `-dev.N` and the parse limits. Updates: prove that no sequence of update, failure and reboot loses the last blessed slot. Policy: prove that unreadable means denied. For each, print cases from Lean and run them through the Rust function. Correct THREAT_MODEL.md. Remove template proofs from the siblings (D30).
- **Files:** `proofs/`, `docs/THREAT_MODEL.md`, `scripts/check-proofs.py`, the 10 siblings.
- **Interface:**

```text
-- models: beonux_decisions::version::compare
theorem cmp_trans (a b c : Version) :
    a ≤ b → b ≤ c → a ≤ c
```

- **Test first:** `check-proofs.py` looks up each theorem the documents cite: 5 are missing today. Change one comparison in Rust: the differential test must fail.
- **Done when:** Every cited theorem exists, names a function that exists, and has a differential test over at least 10,000 cases.
- **Gate:** the Lean job and `check-proofs.py`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.17, D30 · **Owner:** Sebastien Rousseau

#### P1.19. ClusterFuzzLite on Shipped Code

- **Problem:** F78, F79, F80.
- **Change:** Targets for the release manifest, policy file, account name, `/proc` and `lsblk` parsers, version strings and command line, all in the workspace. Assert properties, not only absence of crashes: a derived name is valid; a selected image is the only match; parse then print returns the input. Commit the lock file. Add a storage repository, a daily prune and a weekly coverage run; the ClusterFuzzLite guide requires pruning when batch fuzzing runs. Replace the copied harness in siblings with their own parsers, or remove it where they parse nothing.
- **Files:** `fuzz/`, `.clusterfuzzlite/`, `.github/workflows/cflite-*.yml`, siblings.
- **Interface:** `make fuzz-replay`.
- **Test first:** The account target with "3D Ana" as a seed fails today once it asserts validity.
- **Done when:** Each shipped parser has a target, at least 80% line coverage from its corpus, and past crashes replay in `make check` in under 10 seconds.
- **Gate:** the PR fuzzing job and `make check`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.17; a repository and token from the owner · **Owner:** Sebastien Rousseau

#### P1.20. Remove Copies

- **Problem:** F82, F83.
- **Change:** Delete the vendored shell after moving beonux-iso to the package. Make beonux-settings the owner of shared configuration and install it as a package. Reconcile `beonux-create-account` first: this repository's version is the newer and has the six languages.
- **Files:** `mkosi.extra/usr/share/beonux/shell/`, `mkosi.extra/etc/`, beonux-settings, beonux-iso `scripts/stage-desktop.sh`.
- **Interface:** none.
- **Test first:** `check-image-origin.py` lists files in the image owned by no package or by two sources; it lists 2,064 shell files today.
- **Done when:** The list holds only files named in a short allowlist with reasons.
- **Gate:** `check-image-origin.py` in the image job, required.
- **Breaking:** paths under `/usr/share/beonux/shell` go.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.21 · **Owner:** Sebastien Rousseau

#### P1.21. Family Lock File

- **Problem:** F84.
- **Change:** One `family.lock` names a commit for each member. PKGBUILDs, the ISO build and CI read it. A pinned commit must be on the member's main once the launch merge is done.
- **Files:** `family.lock`, `packages/*/PKGBUILD`, beonux-iso scripts.
- **Interface:**

```text
beonux-shell   <40-character commit>
beonux-upgrade <40-character commit>
```

- **Test first:** A check that every pin is reachable from main fails today for beonux-upgrade.
- **Done when:** The image and the ISO report the same commits in os-release.
- **Gate:** `check-family.py` in `make check` of beonux-core and beonux-iso.
- **Breaking:** none.
- **Rollback:** previous lock file.
- **Effort:** M · **Depends on:** the launch merge · **Owner:** Sebastien Rousseau

#### P1.22. One Installer Path

- **Problem:** F85.
- **Change:** Apply D23. If Calamares stays, it calls `beonux-install` and its pacstrap modules go. If not, archive it with a pointer.
- **Files:** beonux-calamares.
- **Interface:** none.
- **Test first:** Install with Calamares and look for a verity partition: there is none in its configuration today.
- **Done when:** Every documented installation ends with the same partition table.
- **Gate:** install job.
- **Breaking:** none.
- **Rollback:** unarchive.
- **Effort:** M · **Depends on:** D23, P1.5 · **Owner:** Sebastien Rousseau

#### P1.23. Useful SBOM and Size Report

- **Problem:** F86.
- **Change:** Join the manifest with the package database inside the build root: installed size, licence, package URL, hash. Add first-party packages with their commits. Print the 20 largest and the change since the last release.
- **Files:** `scripts/generate-sbom.py`, workflow.
- **Interface:** `sizes.json`: package, bytes, required by.
- **Test first:** A test that rejects a component without licence or package URL; every one fails today.
- **Done when:** Sizes in the report add up to the `/usr` tree within 2%.
- **Gate:** SBOM check in the image job, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.24. Package Diet

- **Problem:** F87, F88.
- **Change:** Apply D27, then D31, one change per commit, measured by P1.23. Move the file chooser to the gtk portal. Try screen sharing in a browser and a meeting before the GNOME portal goes.
- **Files:** `mkosi.conf`, `niri-portals.conf`, `sysext/`.
- **Interface:** none.
- **Test first:** The denied-package check extended with `nautilus` and `mise`.
- **Done when:** The base has 420 packages or fewer, and the sign-in, file chooser and screen sharing checks pass.
- **Gate:** P1.10's package budget; denied list.
- **Breaking:** moved tools need their extension; no file manager window unless one is chosen.
- **Rollback:** put a package back.
- **Effort:** M · **Depends on:** D27, D31, P1.9, P1.23 · **Owner:** Sebastien Rousseau

#### P1.25. Working Tools and Tidy CI

- **Problem:** F90, F95, F96, F100.
- **Change:** Remove `make iso` or have it call beonux-iso. Commit `rustfmt.toml`. Set `persist-credentials: false`, hash-pinned pip and per-job permissions. Rename the container workflow. Bring the four build scripts under the complexity ceiling and check it.
- **Files:** `Makefile`, `scripts/`, `.github/workflows/`, `rustfmt.toml`.
- **Interface:** none.
- **Test first:** A smoke test that runs each `make` target with `--dry-run` and checks the files it names; `iso` fails today.
- **Done when:** It passes, and Scorecard's Pinned-Dependencies and Token-Permissions alerts close.
- **Gate:** `make check`, required.
- **Breaking:** `make iso` changes.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.27. Defaults That Updates Can Change

- **Problem:** F104.
- **Change:** Give each home a three-line file that includes the system's, where the program allows it: niri has had `include` since 25.11, and kitty and GTK's CSS have their own. Where it does not, record the hash of the copy, replace it on update if the person never changed it, and leave it alone if they did. For `/etc`, compare with the image's version and list the differences.
- **Files:** `beonux-first-login`, `usr/share/beonux/`, beonux-upgrade.
- **Interface:**

```text
// ~/.config/niri/config.kdl
include "/usr/share/beonux/niri/config.kdl"
// your changes below
beonux-ctl config diff
```

- **Test first:** Create an account on image A, change a default in image B, update: the account keeps the old default today.
- **Done when:** An untouched account gets the new default; a changed file is kept, and `config diff` shows both.
- **Gate:** update job, required.
- **Breaking:** existing test accounts need one migration.
- **Rollback:** copy as before.
- **Effort:** M · **Depends on:** P0.8 · **Owner:** Sebastien Rousseau

#### P1.28. petitcarnets for Every Terminal Screen

- **Problem:** First run, installer, update and recovery each draw their own prompts, and none is tested as a screen.
- **Change:** Build them on petitcarnets: list and text input for the account and keyboard, a progress bar for writing and updating, a table for `doctor`. `beonux-ctl` with no argument opens a small dashboard. `ACCESSIBLE=1` gives plain lines for screen readers. Every command keeps a non-interactive form. Ship the library's example programs in the developer extension, not the base.
- **Files:** workspace `Cargo.toml`, `crates/ctl`, `crates/firstrun`, `crates/install`, beonux-recovery.
- **Interface:**

```text
[dependencies]
petitcarnets = "=0.0.12"
```

- **Test first:** Run the `textinput`, `list-default` and `progress-animated` examples on the Linux console (`TERM=linux`), where first run happens. Its tests and documents do not mention that terminal. Fix what fails in petitcarnets first.
- **Done when:** Each screen has golden tests at 80x24 in six languages, and the first-run screen works on the console and in kitty.
- **Gate:** workspace tests; sign-in and install jobs.
- **Breaking:** prompts look different; options do not change.
- **Rollback:** plain prompts, kept as the fallback.
- **Effort:** M · **Depends on:** D33, P1.17 · **Owner:** Sebastien Rousseau

#### P1.29. beonux-workspace

- **Problem:** No finding needs it today; this item sets the bar.
- **Change:** When a need meets the bar in External Projects: create the repository with `upstream.lock`, `patches/`, a PKGBUILD, niri's own test suite in CI and GPL-3.0-or-later. Name every patch after the need it meets, and drop it when upstream provides the same.
- **Files:** new repository; `packages/`, `family.lock`.
- **Interface:** `patches/0001-<need>.patch`.
- **Test first:** A screen or behaviour test that fails on unpatched niri with any configuration.
- **Done when:** That test passes, upstream's tests pass, and a new niri release is taken within 14 days.
- **Gate:** its CI, required; a weekly rebase check.
- **Breaking:** none: same configuration format.
- **Rollback:** install the distribution's niri.
- **Effort:** L · **Depends on:** D32, P1.21 · **Owner:** Sebastien Rousseau

#### P1.30. Offline Manual in Six Languages

- **Problem:** The manual is a file in the repository; a person whose network or update fails cannot read it.
- **Change:** Convert `docs/USER-MANUAL.md` and its translations at build time to plain pages in the image, with a troubleshooting page for updates, rollback and the recovery key.
- **Files:** `docs/USER-MANUAL.md`, `usr/share/doc/beonux/`.
- **Interface:** `beonux-ctl help [topic]`.
- **Test first:** With networking off, open the rollback page: there is none today.
- **Done when:** Every topic opens in each language, and each command in it runs in the smoke test.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** remove the pages.
- **Effort:** M · **Depends on:** P1.28 · **Owner:** Sebastien Rousseau

#### P1.31. Lean and Anneal on Every Decision

- **Problem:** F107, F74 to F77; D35.
- **Change:** Verify `core` (P0.24) one function at a time, and the whole crate each time. Version order, rollback choice and the trial decision are done. Split parsing into a thin reader that finds byte ranges and a decision that takes numbers and slices. For each function write the specification first, then the proof. Remaining programs may call `core` but may not decide anything themselves. Pin the Anneal version and the hash of its toolchain. Keep the comparison tests too, because Anneal is alpha.
- **Files:** beonux-decisions: `proofs/anneal/{request.json,*.lean}`, `Makefile`, `.github/workflows/ci.yml`, `docs/ASSURANCE.md`.
- **Interface:** `cargo anneal verify --request proofs/anneal/request.json --receipt-out target/anneal-receipt.json`.
- **Test first:** Change `<` to `<=` in the version order: the check must fail. Eleven such mistakes were tried and refused on 2026-12-26: three in version order, four in rollback choice, four in the trial decision.
- **Done when:** The receipt reads `crate_verified`, with no taint, no excluded item and no `sorry`; `docs/ASSURANCE.md` lists each assumption and everything that is not proven.
- **Gate:** the Lean and Anneal jobs, required from 0.0.1; the receipt is attached to each release.
- **Breaking:** none.
- **Rollback:** none for a release: the image waits (D37).
- **Effort:** L · **Depends on:** P0.24 · **Owner:** Sebastien Rousseau

#### P1.32. One Design, One Language

- **Problem:** F108, F39; D36.
- **Change:** Design: every colour, radius, duration and font in shell, installer, greeter, boot and icons is generated from `tokens.json` (P1.2). Words: one `docs/GLOSSARY.md` with British spelling and one name for each thing (slot, update, recovery key), the same terms in all six languages, and one message catalogue shared by the Rust tools and the shell. Code: Rust for every program we write, QML for desktop screens, POSIX or bash only in build files, Go only inside the upstream shell. One lint, format and commit setup, taken by siblings through P1.20.
- **Files:** `docs/GLOSSARY.md`, `scripts/check-cohesion.py`, `family.lock`, all members.
- **Interface:** `python3 scripts/check-cohesion.py [--repo PATH]`.
- **Test first:** A colour outside the tokens fails: `beonux-install` holds six typed by hand today.
- **Done when:** The check passes in every member; the same six screens (boot, greeter, first run, desktop, installer, recovery) are reviewed side by side against the Design Guidelines.
- **Gate:** `make check` in every member.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.2, P1.14, P1.17 · **Owner:** Sebastien Rousseau

#### P1.26. Tune and Measure

- **Problem:** No tuning choice has a measurement.
- **Change:** Try one change at a time: EROFS compression and cluster size; UKI and initrd contents; firmware left out per profile; service start order; `ananicy-cpp` on and off; Rust release profile. Keep a change only when the gain is larger than the measured spread.
- **Files:** `mkosi.conf`, `mkosi.repart/`, workspace `Cargo.toml`, `docs/BENCHMARKS.md`.
- **Interface:**

```text
[profile.release]
lto = "fat"
codegen-units = 1
panic = "abort"
strip = true
```

- **Test first:** `make bench-image` prints the median and spread of 5 boots; no such target exists today.
- **Done when:** Each kept change has before, after and spread in BENCHMARKS.md.
- **Gate:** P1.10.
- **Breaking:** none.
- **Rollback:** revert the single change.
- **Effort:** M · **Depends on:** P1.10, P1.11 · **Owner:** Sebastien Rousseau

#### P2.1. Chunked Updates

- **Problem:** F8.
- **Change:** casync or desync chunk stores.
- **Files:** sysupdate transfers.
- **Interface:** none.
- **Test first:** measure a point-release update today (about 1.6 GB).
- **Done when:** under 300 MB.
- **Gate:** update job.
- **Breaking:** none.
- **Rollback:** full images.
- **Effort:** L · **Depends on:** P0.8 · **Owner:** Sebastien Rousseau

#### P2.2. shim Path

- **Problem:** some firmware cannot enter Setup Mode.
- **Change:** a signed shim.
- **Files:** boot chain.
- **Interface:** none.
- **Test first:** none until such a machine is certified.
- **Done when:** one such machine boots with Secure Boot on.
- **Gate:** hardware rack.
- **Breaking:** none.
- **Rollback:** drop shim.
- **Effort:** L · **Depends on:** P0.7 · **Owner:** Sebastien Rousseau

#### P2.3. systemd-homed Accounts

- **Problem:** homes are not portable.
- **Change:** first run creates homed accounts.
- **Files:** first run.
- **Interface:** account creation.
- **Test first:** none yet.
- **Done when:** a homed account logs in on QEMU.
- **Gate:** QEMU job.
- **Breaking:** account format changes.
- **Rollback:** classic accounts.
- **Effort:** M · **Depends on:** P1.6 · **Owner:** Sebastien Rousseau

#### P2.4. ARM64 Image

- **Problem:** x86 only.
- **Change:** an ARM64 profile.
- **Files:** `mkosi.profiles/`.
- **Interface:** a fourth image.
- **Test first:** none yet.
- **Done when:** boots on one ARM64 board.
- **Gate:** build job.
- **Breaking:** none.
- **Rollback:** drop the profile.
- **Effort:** L · **Depends on:** P0.3 · **Owner:** Sebastien Rousseau

#### P2.5. HDR

- **Problem:** no HDR output.
- **Change:** enable once niri's colour management lands.
- **Files:** niri config.
- **Interface:** a Settings switch.
- **Test first:** none yet.
- **Done when:** HDR content shows on an HDR display.
- **Gate:** hardware rack.
- **Breaking:** none.
- **Rollback:** switch off.
- **Effort:** M · **Depends on:** upstream niri · **Owner:** Sebastien Rousseau

#### P2.6. Third-Party Replacements by Benchmark

- **Problem:** C and Go tools with Rust alternatives.
- **Change:** Work through the candidate table; prefer removal to replacement.
- **Files:** `mkosi.conf`.
- **Interface:** none.
- **Test first:** Record the old tool's output on the image's real uses.
- **Done when:** Same output, a measured gain or a smaller closure, and the owner's approval by name.
- **Gate:** P1.10.
- **Breaking:** tool names may change.
- **Rollback:** put the old package back.
- **Effort:** M · **Depends on:** P1.10 · **Owner:** Sebastien Rousseau

#### P2.8. Terminal Suggestions

- **Problem:** People new to the shell need help at the prompt, and the assistant is a separate program.
- **Change:** A fish and zsh key that sends the typed line to `beonux-ctl suggest` and inserts the answer. It never adds a line end or a control character, marks destructive commands, and works from a built-in table when no model is installed.
- **Files:** `crates/ctl`, shell configuration.
- **Interface:** `beonux-ctl suggest --line <text>`.
- **Test first:** An answer containing a newline or an escape character must be refused.
- **Done when:** 10,000 fuzzed answers insert only printable text, and nothing runs without Enter.
- **Gate:** fuzz target; unit tests.
- **Breaking:** none.
- **Rollback:** remove the key.
- **Effort:** M · **Depends on:** P0.21, P1.17 · **Owner:** Sebastien Rousseau

### Release Map

The launch date is fixed by `AGENTS.md`; targets after it are proposals. Versions step by 0.0.1.

| Release | Phase | Items | Breaking | Categories Lifted | Target |
| --- | --- | --- | --- | --- | --- |
| 0.0.1, the preview | P0 | P0.24, P1.31, P0.11, P0.6, P0.8, P0.9, P0.10, P0.16, P0.19, P0.21, P0.22, P1.14, P1.25 | No | Security and Supply Chain; Verification and Reliability | source 2027-01-01; image when its gates are green |
| 0.0.2 | P0 | P0.1, P0.12, P0.13, P0.15, P0.18, P1.15 | No | Verification and Reliability; C6; C8 | 2027-01 |
| 0.0.3 | P0 | P0.3, P0.20, P1.12, P1.20, P1.21, P1.23 | No | Architecture and Features; C5 | 2027-02 |
| 0.0.4 | P0 | P0.2, P0.7, P0.23 | No | Security and Supply Chain; C4 | 2027-03 |
| 0.0.5 | P1 | P1.17, P1.18, P1.19, P1.27, P1.28, P1.32, P1.2, P1.8 | No | Architecture and Features; Verification and Reliability; C7 | 2027-04 to 2027-05 |
| 0.0.6 | P1 | P1.5, P1.22 | No | Security and Supply Chain; Product, DX and Observability | 2027-06 |
| 0.0.7 | P1 | P1.9, P1.10, P1.24, P1.26, P0.5 | Yes (tools move) | Performance and Resources | 2027-07 to 2027-08 |
| 0.0.8 | P1 | P1.29, P1.30, P1.1, P1.3, P1.4, P1.6, P1.7, P1.13, P1.16 | No | Product, DX and Observability; C1 | 2027-09 to 2027-10 |
| 0.0.9 | P1 | P1.11 | No | Performance and Resources | 2027-11 to 2027-12 |
| 2028 | P2 | P2.1, P2.2, P2.3, P2.4, P2.5, P2.6, P2.8 | No | all | 2028 |

**Preview gates (D34, D37).** An image is published only when all six are green, the first five on the exact file being published:

1. Install: the disk has a LUKS2 header, and opens with the passphrase and with the recovery key.
2. Update: A to B, and an update with a wrong signature is refused.
3. Rollback: a broken B returns to A without help, and files in the home folder are unchanged.
4. Sign-in: the first account reaches the desktop, and the lock screen holds.
5. Tamper: a changed byte in `/usr` stops the start or is refused on reading.
6. Core: Anneal verifies the whole `core` crate, with no taint and nothing excluded, at the commit the image was built from.

**If a gate is red on 2027-01-01,** launch the source that day and publish the image when the gate is green. Do not weaken a gate to meet the date. None of the six passes today, the core holds three decisions of six and six days remain, so plan for the image to follow the source. Anneal has now verified one real function, but a simple one: choosing a slot and permitting a disk to be erased will take more. No image date is given until those are proved and one update has been undone in a virtual machine. The preview's bundle is signed by hand with the existing script; the signing pipeline and Secure Boot follow in 0.0.4, and the release page says so.

**This week:** version order, rollback choice and the trial decision are done and in use; next in P0.24, image match and permission to erase a disk; P0.11, then P0.6, P0.8 and P0.9 on top of it; beside them P0.22, P1.14, P0.10's keyboard fix, P0.21, P0.16, P0.19 and P1.25. No answer is needed from the owner for these.

## 8. Risks and Trade-offs

| Risk or Trade-off | Likelihood | Impact | Mitigation | Trigger to Act |
| --- | --- | --- | --- | --- |
| The preview gates are not green by 2027-01-01 | High | High | source on the day, image when green | any gate red on 2026-12-31 |
| Anneal refuses our code, or a fault in the alpha blocks the preview | Medium | High | one function end to end first; pin one version; simplify the code to what it accepts; if it still refuses, the owner decides again on D37 | a decision cannot be proved within three days of being specified |
| A person loses both passphrase and recovery key | Medium | High | the installer asks for the recovery key back before it finishes; the files cannot be recovered otherwise | a support report |
| A port changes behaviour nobody wrote down | High | Medium | record the old program's output first (P1.17) | a comparison fails |
| The installer port erases the wrong disk | Low | High | install job, mounted-disk refusal, shell version kept until proven | any change to disk selection |
| TPM policy locks people out | Medium | High | recovery key typed back at install; swtpm tests | any PCR change |
| Removing the GNOME portal breaks screen sharing | Medium | Medium | trial before removal (D31) | a failed meeting test |
| Upstream shell fixes become hard to take | High | High | P1.13; no rewrite of the Go core | an upstream release |
| CachyOS packages cannot be frozen | Medium | High | own dated copy, or Arch only | P0.3's first rebuild |
| One maintainer holds every key and review | High | High | written recovery steps; a second key holder | before signed updates (0.0.4) |
| Thirteen repositories cost more than they give | Medium | Medium | P1.20, P1.21; fold a member back if it has one consumer and no release of its own | a second drift finding |

**Trade-offs taken on purpose:** whole images over deltas until P2.1; zero crates, at the price of small in-house parsers that must be fuzzed; hand-written Lean models with differential tests over a full extraction toolchain.

## 9. Not to Build

- **Cut** the bash `beonux-ctl` (P0.20) and every other first-party shell program in the image (P1.17).
- **Cut** the icon generator (P1.12) and the vendored shell (P1.20) in this repository.
- **Cut** Lean and fuzzing templates in repositories that parse nothing (P1.18, P1.19).
- **Not a Rust rewrite of** niri (already Rust; D32), the shell's Go core, the QML, mkosi scripts, systemd, cryptography or the kernel.
- **Not a new** search engine, JSON library or TLS client: scan on demand, read one small policy format, let systemd-sysupdate download.

**Unchanged and still out of scope:** CPUs below x86-64-v3; host changes with `pacman -Syu`; a bundled browser, office suite or IDE; Xorg, GNOME or KDE sessions; dual boot in the installer; gaming-specific tuning; telemetry beyond opt-in update counts.

## 10. Definition of Done

The plan is complete when:

- every category in both scorecards meets its 10/10 bar on main, or its ceiling in section 5 is still recorded with the reason;
- every gate named in section 7 is a required check;
- the last two releases kept every category without a waiver;
- every claim in README, THREAT_MODEL.md and the manual points at a test, proof or benchmark that exists;
- installation, update and rollback pass on a certified machine as well as in QEMU.

Budgets. The first three rows have measurements; the others are goals from version 2 with no measurement yet, and P1.10 replaces them with measured limits.

| Metric | Today | Target | Fails the Build At |
| --- | --- | --- | --- |
| Download, x86-64-v3 (`raw.zst`) | 1.72 GB | 1.2 GB or less | 1.75 GB |
| UKI | 205.7 MiB | 150 MiB or less | 210 MiB |
| Packages in the base | 584 | 420 or fewer | 590, then lowered with each cut |
| Kernel, initrd and userspace to greeter | not measured | 3.0 s or less | 4.5 s |
| Idle memory after sign-in | not measured | 650 MB or less | 900 MB |
| Processes after sign-in | not measured | 90 or fewer | 120 |
| Listening TCP and UDP sockets | not measured in the image | 0 | 1 |
| Rollback after a broken update | not tested | automatic | more than 3 boots |
| First-party shell and Python in the image | 1,836 lines | 0 | any growth |
| OpenSSF Scorecard | 6.8 | 9, or the recorded ceiling | below the last release |
| Open alerts and issues | 7 Scorecard alerts, 0 issues | 0 | 1 |

## 11. Method and Evidence

- **Read:** beonux-core at `498263d`: configuration, shipped programs, Rust, Lean, fuzz targets, workflows, scripts, tests and documents. The other 12 repositories: packaging, proofs, fuzzing, duplicated files and settings, from local checkouts; 10 of the 11 member folders checked had uncommitted changes, which were left alone, so some comparisons may include unpublished edits.
- **Image evidence:** manifest, SBOM, partition table and checksums of CI run 51947762946 (`beonux-v3_0.0.1-dev.51`). No image was built or booted for this audit.
- **Package sizes:** dependency closure over that manifest with the Arch `core` and `extra` databases of 2026-12-26. Dependencies of five local packages were entered by hand. Five packages were explained by no root.
- **External projects:** shallow clones of the five repositories in section 7 and of google/anneal, read, not built or run. petitcarnets was not tried on the Linux console.
- **Changed during the audit:** Dependabot alerts, secret scanning and push protection were enabled on beonux-core. `tests/test_check_plan.py` was changed to take its dates and average from the plan; it had fixed ones that any newer plan would fail. `beonux-decisions` was created on the owner's decision (D24). Nothing was merged or released, and no other repository was committed to.
- **Not done:** `lake build` locally (no `lake`; CI's Lean job is green), coverage, mutation testing, `make bench`, sibling test suites, any measurement on hardware, a new design conformance audit, member scores.

| Command | Result | Date |
| --- | --- | --- |
| `bash scripts/check.sh` | pass | 2026-12-26 |
| `python3 -m unittest discover -s tests` | pass, 40 tests | 2026-12-26 |
| `cargo test --all-targets` | pass in a fresh target directory, 12 tests; 2 failed first in a stale one with an old path compiled in | 2026-12-26 |
| `cargo clippy --all-targets -- -D warnings`, rustdoc | pass | 2026-12-26 |
| `cargo fmt --check` | passes with default settings, fails with the developer's own (F95) | 2026-12-26 |
| `cargo audit` | no advisory; the crate has no dependency | 2026-12-26 |
| `reuse lint` | fails (F94) | 2026-12-26 |
| `beonux-search` with a malformed policy | returned a file the policy meant to deny (F66) | 2026-12-26 |
| `beonux-ctl doctor --json` with no `ss` | reported 0 sockets (F65) | 2026-12-26 |
| `gh pr checks 8` | all successful | 2026-12-26 |
| `make anneal` in beonux-decisions at `de3f13a` | crate verified, 1 of 1 bodies, no `sorry`; 2 min 22 s for the whole job ([CI run](https://github.com/beonux/beonux-decisions/actions/runs/51959967160)) | 2026-12-26 |
| the same proof after three deliberate mistakes in the code | refused each time, by Lean on a transcription of the compiler's output | 2026-12-26 |
| Anneal on Apple silicon | refuses to run under Rosetta; use CI | 2026-12-26 |

## 12. Family Members

`beonux-fonts` and `beonux-decisions` were created on 2026-12-26, during this audit, and are not scored yet. No member has a release. "Behind" counts commits between the pin in beonux-core and the member's `feat/v0.0.1`.

| Repository | Role | How beonux-core Uses It | Problem Found | Action |
| --- | --- | --- | --- | --- |
| `beonux-core` | lead: the image | itself | sections 5 and 6 | this plan |
| `beonux-shell` | desktop shell, fork of DankMaterialShell | package at `e2c4522`, 6 behind; plus a vendored copy | two copies; 2 of the last 8 main runs failed | P1.13, P1.15, P1.20 |
| `beonux-icons` | icon themes | package at `3fd23ae`, 3 behind | old generator still here | P1.12, P1.16 |
| `beonux-decisions` | every decision, in Rust, with proofs | beonux-upgrade, by commit | holds version order, rollback choice and the trial decision | P0.24, P1.31 |
| `beonux-fonts` | all fonts | the image takes its fonts from it since `a2f7f71` | not audited | P1.21 |
| `beonux-upgrade` | update tool, Rust, 2,691 lines, no dependencies | package at `5dfb88c`, 8 behind, not on main | overlaps beonux-ctl; duplicates transfers and the health unit | P1.17, P1.21 |
| `beonux-recovery` | recovery tool, bash | package at `b72c56a`, 5 behind | 313 lines of untyped shell for the worst moment | P1.17 |
| `beonux-settings` | system configuration | not used | duplicated files, three drifted | P1.20 |
| `beonux-plymouth` | boot splash | not used; a theme is kept here | two themes | P1.7 |
| `beonux-iso` | live and installer ISO | none; it reads this and four siblings from disk | no pins; a copy of `beonux-install` | P1.5, P1.21 |
| `beonux-calamares` | graphical installer | none | installs a different system | P1.22 |
| `beonux-wiki` | documentation | none | template proofs and fuzzing | P1.18, P1.19 |
| `beonux-press` | press kit | none | template proofs and fuzzing | P1.18, P1.19 |
| `beonux.github.io` | website | none | template proofs and fuzzing | P1.18, P1.19 |
| `.github` | organisation defaults | none | no settings file | P0.19 |

**Order of dependency:** beonux-decisions feeds beonux-upgrade. beonux-fonts, beonux-icons, beonux-shell, beonux-settings, beonux-plymouth, beonux-upgrade and beonux-recovery feed beonux-core; beonux-core feeds beonux-iso; the wiki, press kit and website describe the result. Release in that order.

## 13. Sources

Opened on 2026-12-26:

- Read mkosi manual (`Snapshot=`, `Verity=`), https://man.archlinux.org/man/mkosi.1.en
- Read ClusterFuzzLite on GitHub Actions (storage, pruning, coverage), https://google.github.io/clusterfuzzlite/running-clusterfuzzlite/github-actions/
- Read niri, Important Software (portals, Nautilus), https://niri-wm.github.io/niri/Important-Software.html
- Read KDE Linux, https://linux.kde.org/
- Read niri, Integrating niri, Packaging niri, Security Model and contribution rules, https://github.com/niri-wm/niri
- Read Herizon Linux, https://github.com/jarvist0254/herizon-linux
- Read PureDarwin, https://github.com/PureDarwin/PureDarwin
- Read uutils coreutils, https://github.com/uutils/coreutils
- Read Anneal: README, alpha guide and skill, https://github.com/google/anneal
- Read petitcarnets, https://github.com/sebastienrousseau/petitcarnets
- Verified Arch package databases, https://geo.mirror.pkgbuild.com/

Found by search and not opened, so Unverified:

- Ubuntu's Rust coreutils, https://discourse.ubuntu.com/t/an-update-on-rust-coreutils/80773
- Aeneas, https://github.com/AeneasVerif/aeneas
- Rust-to-Lean experience report, https://arxiv.org/abs/2605.30106

Carried from version 2, not reopened:

- beonux Design Guidelines 0.0.4, https://cloudcdn.pro/beonux-icons/v1/documents/beonux-design-guidelines-0.0.4.pdf
- beonux Build Workbook 0.0.2, https://cloudcdn.pro/beonux-icons/v1/documents/beonux-build-workbook-0.0.2.pdf

## 14. Plan History

| Plan Version | Date | Change |
| --- | --- | --- |
| 3 | 2026-12-26 | lead moves to `beonux/beonux-core`; 15 repositories, 13 of them audited; Rust, Lean, ClusterFuzzLite, image contents, family pins and five outside projects reviewed; F64 to F114, P0.19 to P0.24, P1.17 to P1.32, P2.6 to P2.8, D23 to D41; the owner made D23, D24, D28, D29 and D33 to D37, which put encryption, rollback, the Rust core and Anneal into 0.0.1 |
| 2 | 2026-12-19 | first audit of code across four repositories; F16 to F63, P0.13 to P0.18, P1.12 to P1.16, D12 to D22 |
| 1 | 2026-12-18 | first plan, from designs; no repository |
