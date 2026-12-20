<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: MIT -->

# beonux - Plan

**Only beonux-icons meets the Design Guidelines and the Build Workbook in substance; the image ships a known root password with automatic sign-in, the shell is unrestyled upstream code, and every CI run on the lead repository is red.**

This plan re-audits the whole beonux family on 2026-12-19, one day after plan 1, which was written before any repository existed. It scores all four repositories on the five Engineering categories and the eight Repository Standard categories, and checks each against the beonux Design Guidelines 0.0.4 and the Build Workbook 0.0.2 (owner decision D20). The lead repository averages 2.2 on both scorecards, up from 1.5 and 0.0; beonux-icons averages 7.2 and 6.9. The gap to 10 is mostly security fixes in the image (P0.13, P0.14), green CI (P0.15) and the shell restyle (P1.1).

| Field | Value |
| --- | --- |
| Status | Draft |
| As of | 2026-12-19 |
| Baseline | `sebastienrousseau/beonux` at `e7f6b86` (feat/v0.0.1, PR #1; main `097d14a`), no release |
| Family | beonux (lead), beonux-builder, beonux-icons, beonux-shell |
| Owner | Sebastien Rousseau |
| Next review | 2027-01-18 |
| Plan version | 2 (history in section 14) |
| View | https://claude.ai/artifact/QtGXp9oGEUwFxFfvtLep5J |

**Key Figures:**

| Figure | Value | Source |
| --- | --- | --- |
| Engineering average (lead) | 2.2 / 10, up from 1.5 | section 5, scored 2026-12-19 |
| Repository Standard average (lead) | 2.2 / 10, up from 0.0 | section 5, scored 2026-12-19 |
| Design Guidelines and Workbook rules passed | beonux 5 of 56, beonux-shell 6 of 68, beonux-icons 90 of 162 | audits in section 11, 2026-12-19 |
| Critical findings open | 4, all in the image (F16 to F19) | section 6 |
| Releases across the family | 1 (beonux-icons v0.0.1); beonux-icons v0.0.2 merged, untagged | `gh release list`, 2026-12-19 |

**Engineering Scorecard:**

| Category | Score | Gap to 10 |
| --- | --- | --- |
| Architecture and Features | 3 | 7 |
| Performance and Resources | 3 | 7 |
| Security and Supply Chain | 1 | 9 |
| Verification and Reliability | 2 | 8 |
| Product, DX and Observability | 2 | 8 |
| **Average** | **2.2** | |

Scored by Claude on 2026-12-19 for `sebastienrousseau/beonux` at `e7f6b86` (was 2, n/a, 1, 0, 3 on 2026-12-18, inferred from designs); not re-scored by the maintainer. Every family member is scored in section 5.

## 1. Status

### Status on 2026-12-19

The family has four repositories and one release. beonux-icons shipped v0.0.1 and merged v0.0.2 (`96cc264`, CI green, tag pending); the lead repository has an image that builds for two of four profiles but ships default credentials and automatic sign-in, and the shell fork is upstream DankMaterialShell with branding edits only. Next is the lead repository's v0.0.1: remove the credentials, autologin and personal dotfiles, and make CI green.

| Measure | Value | How It Was Measured |
| --- | --- | --- |
| Release | none (lead); beonux-icons v0.0.1, 2026-12-19 | `gh release list -R sebastienrousseau/<repo>` |
| Default branch CI | red on beonux `097d14a` (7 of 7 runs failed); green on beonux-icons `96cc264`; none on beonux-shell and beonux-builder | `gh run list --branch main`, 2026-12-19 |
| Open alerts | 0 Dependabot, 0 secret scanning in all four; code scanning: beonux-icons 5 (Scorecard), others none configured or 0 | `gh api repos/sebastienrousseau/<repo>/{dependabot,code-scanning,secret-scanning}/alerts?state=open` |
| Open issues and PRs | beonux 0 and 1 (#1, release); beonux-builder 1 issue (#1); beonux-icons 0 and 0; beonux-shell 0 and 0 (release branch has no PR) | `gh issue list`, `gh pr list` |
| OpenSSF Scorecard | beonux-icons 7.3 at `96cc264`; none published for the other three | api.securityscorecards.dev, 2026-12-19 |
| Coverage | not measured in any repository | absence of a coverage job |

| Item | State | Evidence | What Is Left |
| --- | --- | --- | --- |
| P0.13 Remove default credentials and autologin | Partial | "fix(image): drop default credentials and autologin" (2026-12-20): root locked, no account, greeter as `greeter`, first-boot account prompt; `make check` asserts it | a QEMU boot showing the account prompt and then the greeter asking for a password |
| P0.14 Remove personal dotfiles from the image | Done | "fix(image): stop applying personal dotfiles" (2026-12-20): no sync service, first login downloads nothing; `make check` asserts it | none |
| P0.15 Green CI and a protected main on beonux | Partial | three commits on 2026-12-20: rustfmt, checksums, the v4 mesa conflict; AVX-512 builds moved to a self-hosted runner | PR #1 green on GitHub, the main ruleset applied, the avx512 runner registered |
| P0.17 Plan on the template | Done | "build: check the plan in make check" (2026-12-20): `make check` runs `check_plan.py` and it passes | `.compliance.yml` once D17 is decided |
| P1.3 Icon pipeline and Ceramic fixes | Partial | beonux-icons v0.0.1 released, v0.0.2 merged at `96cc264` | the conformance fixes in F57 to F63 |
| P1.1 Shell restyle | Next | F43, F44 | the whole item |

**Next:** beonux v0.0.1 on feat/v0.0.1 (PR #1): the QEMU check for P0.13, then PR #1 green and the ruleset for P0.15. In parallel, beonux-icons v0.0.2 is tagged (D22) and its conformance fixes start on feat/v0.0.3.

### Earlier Status

- 2026-12-18: planning stage; designs and an early architecture plan existed, no repository or image.

## 2. Decisions

### Open

| ID | Question | Options | Recommendation | Blocks |
| --- | --- | --- | --- | --- |
| D5 | Kernel scheduler for the default kernel | BORE (linux-cachyos-bore); default EEVDF | benchmark both in M5 on the certified hardware; no evidence yet | P0.5 |
| D12 | Domain, mail and update host | beonux.org (A records exist, null MX, no `updates` record); another domain | keep beonux.org; publish MX before any address is printed; host updates on GitHub Releases until R2 exists | P0.8, P0.16 |
| D13 | Repository layout | keep the `beonux` monorepo; split into the Workbook's ten repositories (WB p8) | split along WB p8 one repository at a time, starting with what already has a home (icons, shell); the monorepo becomes `beonux-image` in scope | P1.12, P1.13 |
| D14 | beonux-builder | archive with a superseded README; delete; keep | archive: empty files since 2022, superseded by mkosi (WB p99) | P0.18 |
| D15 | Family licence model | code MIT, MIT OR Apache-2.0, or all rights reserved; artwork all rights reserved (as beonux-icons) | code MIT OR Apache-2.0 as the standard sets, artwork and icons all rights reserved, upstream notices kept; one statement per repository | P1.8 |
| D16 | Security contact | GitHub private vulnerability reporting (on in all repositories); a working security@ mailbox | GitHub PVR now, a mailbox once D12 publishes MX | P0.16 |
| D17 | Criticality | core (boots machines, holds disk keys, signs updates); standard | core, declared in `.compliance.yml`; ADRs then become required for every decision made | P0.17 |

### Made

| ID | Decision | Date | Effect on the Plan |
| --- | --- | --- | --- |
| D1 | Hermetic `/usr` image (EROFS + dm-verity); writable state seeded from `/usr/share/factory` | 2026-12-18 | P0.4 ([docs/adr/README.md](https://github.com/sebastienrousseau/beonux/blob/feat/v0.0.1/docs/adr/README.md)) |
| D2 | Two `/usr` slots of 4 GiB, ESP 1 GiB (matches WB p99) | 2026-12-18 | P0.4 |
| D3 | TPM2 unlock bound to PCR 7 plus a signed PCR 11 policy | 2026-12-18 | P0.6 |
| D4 | A slot is blessed only after a health check of greeter and shell | 2026-12-18 | P0.9 |
| D6 | Three image variants: x86-64-v3, x86-64-v4, znver4 | 2026-12-18 | P0.3 |
| D7 | Desktop: niri, DankMaterialShell restyled by beonux-shell, its greeter | 2026-12-18 | P0.10, P1.1; WB p8 makes beonux-shell a rebased fork, not an overlay |
| D8 | NVIDIA only through a signed nvidia-open sysext | 2026-12-18 | P1.9 |
| D9 | Default terminal: kitty | 2026-12-18 | P1.2 |
| D10 | Updates on Cloudflare R2 behind updates.beonux.org, GitHub Releases as mirror | 2026-12-18 | P0.8; not built (D12) |
| D11 | Versioning per AGENTS.md section 3: v0.0.1, steps of 0.0.1 | 2026-12-18 | every release |
| D18 | Icon themes take the guide's lower-case names, `Inherits=Papirus,Adwaita,hicolor` | 2026-12-19 | P1.3, P1.12 |
| D19 | Ceramic glyph ink reaches 3:1 on both tile stops, against the guide's hue map | 2026-12-19 | P1.3; recorded in beonux-icons docs/DESIGN-DELTA.md |
| D20 | The Design Guidelines 0.0.4 and the Build Workbook 0.0.2 rule every beonux visual and how beonux is built | 2026-12-19 | every item; conformance audited in section 6 |
| D21 | The guide and workbook PDFs are published on cloudcdn.pro, not committed | 2026-12-19 | none |
| D22 | Tag beonux-icons v0.0.2 at `96cc264` now; the conformance fixes (F57 to F63) go in v0.0.3 | 2026-12-20 | P1.3 continues on feat/v0.0.3 |

## 3. Snapshot

**What it does.** beonux is a Linux workstation built as one signed, read-only image: CachyOS packages assembled by mkosi into an EROFS `/usr` under dm-verity, booted as a UKI, updated by systemd-sysupdate into an idle slot, with niri and a restyled DankMaterialShell as the desktop. Its design system (the Design Guidelines) and build manual (the Build Workbook) are the specification; D1 to D11 record the architecture.

**Stack.** beonux at `e7f6b86`: mkosi configuration, about 35,350 files (most of them vendored icon themes and the shell), a Rust `beonux-ctl` crate (5 tests, zero dependencies), 4 Python tests, 3 workflows (CI, Build and Release, ClusterFuzzLite), no required checks. beonux-icons at `96cc264`: 9,526 lines of Python, 60 tests, one runtime dependency (picosvg), 5 workflows, three required checks. beonux-shell at `76fda87`: about 1,863 files of QML copied from DankMaterialShell, no workflows. beonux-builder at `7a9f177`: empty files.

**Family.**

- beonux (lead): the image; no release.
- beonux-builder: a 2022 shell build system that was never written; no release.
- beonux-icons: the icon themes; v0.0.1, v0.0.2 merged.
- beonux-shell: the shell fork; no release.

**The plan.** Plan 1 (2026-12-18) set milestones M0 to M5 and items P0.1 to P2.5 before any code existed. M0 (scaffold) is partly shipped: the lead repository exists without a passing gate. The icon pipeline (P1.3) shipped in its own repository. Everything else is open.

### Drift Between the Plan and the Code

| Plan Says | Code or Repository Says | Action |
| --- | --- | --- |
| Plan 1: no repository exists | four repositories exist | Resolved by this plan |
| The repo file `docs/IMPLEMENTATION-PLAN.md`: Phase 0 and Phase 1 done, dm-verity active, 0 failed units | no CI run ever built a bootable znver4 image; no evidence committed | P0.17 replaces the file with this plan |
| LUKS2 and TPM2 encrypt user data (README, ADR D3, installer) | no `Encrypt=` anywhere (`usr/lib/repart.d/40-var-luks.conf`) | P0.6 |
| A/B partitions, atomic updates from GitHub Releases | one usr slot; transfers name `root` while the build makes `usr`; no releases | P0.8 |
| ESP 2 GiB, slots 6 GiB (repo plan); 4 GiB and 1 GiB (ADR D2) | ESP 512 MiB, usr `Minimize=best` | P0.4 |
| Signed UKIs and verity | `Sign=no`, a throwaway key per CI job | P0.7 |
| beonux-shell is an overlay of stock DMS | WB p8: a fork kept as a rebased series of one commit per screen card | P1.13 |
| PR #1 title: "green CI" | every run on PR #1 is red | P0.15 |
| Icons "100% original and MIT-licenced" (beonux DESIGN-SYSTEM.md) | beonux-icons is all rights reserved | P1.8 |

## 4. Commercial Lens

| Pillar | Answer |
| --- | --- |
| What | A Linux workstation that boots only verified code, rolls back a broken update by itself, runs CPU-tuned binaries, and looks and feels finished. Open core: the image and its tools. A paid tier could begin at managed fleet updates and enterprise key custody; nothing is built for it. |
| Why us | One owner who holds the design system, the build manual and the icon set; original artwork under all rights reserved (D15) is the moat. |
| Why now | systemd-sysupdate left experimental in systemd 261 and niri 26.04 added background blur (Read on 2026-12-18); the pieces for an image-based desktop with a finished look now exist. |
| Why this investment | P0 makes the image safe to hand to anyone; until F16 to F19 are fixed, any public build is a liability. P1 is what reviewers screenshot. |
| Expected returns | Adoption by developers and design-minded users on recent AMD and Intel hardware, measured by opt-in update counts (the only telemetry planned). No revenue planned in 2027. |

**Not in scope commercially:** telemetry beyond opt-in update counts, accounts, an app store, and anything that makes the owner's personal configuration part of the product (F19).

### The 2027 Horizon

- **Image-based desktops become mainstream.** Fedora Atomic and bootc deployments ship image updates today (Unverified, from general knowledge); beonux competes on a verified boot chain and finish, not on the update model alone.
- **Kernels move fast.** Linux 7.3 was the stable line and 6.18 the LTS on 2026-12-18 (Read); the rescue UKI pins the LTS line (P0.5).

### Competitors

Adoption figures were not gathered for this plan; the comparison is from general knowledge, Provenance Unverified.

| Tool | Adoption | Best At | Where beonux Stands |
| --- | --- | --- | --- |
| macOS | not measured | sealed system volume, finish | beonux aims at the same finish on open hardware; nothing shipped yet |
| Fedora Atomic and Bazzite | not measured | OSTree and bootc images, NVIDIA support | beonux adds verified boot to `/usr` and TPM unlock; NVIDIA is opt-in (D8) |
| Pop!_OS (COSMIC) | not measured | a new Rust desktop | beonux has no update model advantage there yet; design is the bet |

**Table stakes beonux lacks:** an installer that works (F23), signed updates (F20, F22), disk encryption (F21), a passing CI.

**Advantages beonux can own:** one specification for every visual, enforced by tests (beonux-icons shows the pattern); CPU-specific images; rollback that the user never sees.

### Research Baseline

| Work | Idea | Use in beonux | Mark |
| --- | --- | --- | --- |
| systemd Discoverable Partitions Specification (uapi-group.org) | self-describing partition types | partition layout, P0.4 | Kept |
| systemd-sysupdate and boot counting (systemd 262 documentation) | A/B transfers and automatic fallback | P0.8, P0.9 | Kept |

## 5. Scored Audit

### Engineering Scorecard

| Category | Score | Primary Bottleneck | Key Unlock to 10 |
| --- | --- | --- | --- |
| Architecture and Features | 3/10 | one usr slot, transfers aimed at the wrong partition, no encryption, vendored shell and icons (F21, F22, F25, F26) | P0.4, P0.6, P0.8, P1.12 |
| Performance and Resources | 3/10 | nothing measured; the default znver4 profile cannot build on hosted runners | P1.10, P0.3 |
| Security and Supply Chain | 1/10 | known root password, autologin, remote dotfiles, no signing (F16 to F20) | P0.13, P0.14, P0.7 |
| Verification and Reliability | 2/10 | every CI run red; the gate is `bash -n` and greps; no boot test in CI (F27) | P0.15, P0.11 |
| Product, DX and Observability | 2/10 | no installer that works, no first run, local build differs from CI (F23, F36) | P1.5, P1.6 |

#### Architecture and Features: 3 to 10

**Strong.** EROFS `/usr` under dm-verity builds (`mkosi.repart/30-root.conf`, `10-root-verity.conf`); the session starts only greetd and niri (`mkosi.conf:112-126`); 6 of 7 niri springs match WB p18.

**Blockers.**

- F21: no LUKS2 or TPM2 anywhere.
- F22: sysupdate transfers fetch `root` images while the build makes `usr`; no B slot.
- F25, F26: the image repository carries the icon themes, the shell, the artwork and the tokens that WB p8 places elsewhere.

**Plan blind spots.** Plan 1 assumed an overlay over stock DMS; WB p8 wants a rebased fork (F45).

**The 10/10 bar.** 1. Two usr slots and an update that lands in the idle one. 2. TPM2 unlock with a recovery key. 3. Every asset arrives as a package from its own repository. **Gate:** a QEMU update-and-rollback job (P0.11), required on main.

#### Performance and Resources: 3 to 10

**Strong.** Images build at 1.3 GB (x86-64-v3) and 1.6 GB (znver4 with NVIDIA) in CI run 50424216566.

**Blockers.**

- The znver4 image fails `depmod` with SIGILL on hosted runners, so the default profile never builds in CI.
- No boot-time, size or memory budget is measured.

**Plan blind spots.** Plan 1 budgeted sizes but named no runner able to build znver4.

**The 10/10 bar.** 1. Every profile builds in CI. 2. Size, boot time and idle memory have budgets that fail the build. **Gate:** a size and boot budget job (P1.10).

#### Security and Supply Chain: 1 to 10

**Strong.** Secret scanning with push protection, private vulnerability reporting and Dependabot security updates are on; CodeQL and fuzzing pass on PR #1.

**Blockers.**

- F16 to F18: root password `beonux`, a `beonux`/`beonux` user in wheel, greetd signs that user in with no prompt.
- F19: every login and update applies the owner's dotfiles with `chezmoi init --apply --force` and `mise trust --all`.
- F20: `Sign=no`; CI generates a throwaway key per job.
- F28: the greeter package builds from `main` with `sha256sums=('SKIP')`.

**Plan blind spots.** Plan 1 did not foresee development conveniences reaching the shipped image.

**The 10/10 bar.** 1. No default credentials, no autologin. 2. Signed UKIs and verity with keys outside CI. 3. Every source pinned by hash. 4. OpenSSF Scorecard 9 or more. **Gate:** a credentials and signature check in `make check` and a QEMU login test (P0.11).

#### Verification and Reliability: 2 to 10

**Strong.** clippy is clean; 5 Rust and 4 Python tests pass locally at `e7f6b86`.

**Blockers.**

- F27: CI red on main and on PR #1 (rustfmt, SHA256SUMS permissions, a mesa conflict on v4, SIGILL on znver4).
- F35: `|| true` hides failures in `mkosi.postinst`.
- F30: no required checks on main.

**Plan blind spots.** The repo plan reports Phase 1 done without a CI run to show it.

**The 10/10 bar.** 1. Green CI, required. 2. QEMU boot, update and rollback in CI. **Gate:** P0.11's jobs, required on main.

#### Product, DX and Observability: 2 to 10

**Strong.** `scripts/build-local.sh` builds on macOS through Lima; a `make check` exists.

**Blockers.**

- F23: the installer can never match a line of SHA256SUMS.
- F36: the local build injects things CI does not.
- F39: the product name is capitalised against the guide.

**Plan blind spots.** Plan 1 had no first-run account flow; the image filled the gap with a default user.

**The 10/10 bar.** 1. Install, first run and update work from a USB stick with no terminal. 2. One build path. **Gate:** screen tests in Dusk and Porcelain (P1.6).

### Repository Standard

| # | Category | Score | Evidence | Gate That Holds It |
| --- | --- | --- | --- | --- |
| C1 | Identity and README | 2 | 58-line README not on README-TEMPLATE.md; "Beonux" capitalised | none |
| C2 | Documentation | 3 | ARCHITECTURE.md 16 lines and contradicts the code; no DEVELOPMENT.md, no manual, no link check | none |
| C3 | Build and Install UX | 3 | `make check` and `make test` run; `make build` needs Linux and root and differs from CI | none |
| C4 | Releases and Pre-built Binaries | 1 | no tag, release or CHANGELOG; the release workflow never publishes | none |
| C5 | Packaging and Distribution | 2 | the image is the package; unpinned inputs, not reproducible | none |
| C6 | Quality Gates in CI | 2 | CI red everywhere; no coverage; nothing required | none |
| C7 | Supply Chain and Security | 2 | null-MX security contact; REUSE.toml relicenses others' work; actions partly unpinned; no Scorecard | none |
| C8 | Community and Governance | 3 | governance files only on the branch, as stubs; no templates, CITATION.cff or pre-commit | none |
| | **Average** | **2.2** | | |

### Member Scores

Every member, all thirteen categories, scored by Claude on 2026-12-19 from fresh clones (section 11). n/a is excluded from the average.

| Category | beonux | beonux-builder | beonux-icons | beonux-shell |
| --- | --- | --- | --- | --- |
| Architecture and Features | 3 | 0 | 7 | 2 |
| Performance and Resources | 3 | n/a | 7 | n/a |
| Security and Supply Chain | 1 | 2 | 8 | 2 |
| Verification and Reliability | 2 | 0 | 7 | 1 |
| Product, DX and Observability | 2 | 1 | 7 | 2 |
| Engineering average | 2.2 | 0.8 | 7.2 | 1.8 |
| C1 Identity and README | 2 | 2 | 8 | 1 |
| C2 Documentation | 3 | 1 | 7 | 1 |
| C3 Build and Install UX | 3 | 0 | 7 | 2 |
| C4 Releases and Pre-built Binaries | 1 | 0 | 9 | 0 |
| C5 Packaging and Distribution | 2 | 0 | 3 | 0 |
| C6 Quality Gates in CI | 2 | 0 | 7 | 0 |
| C7 Supply Chain and Security | 2 | 2 | 7 | 2 |
| C8 Community and Governance | 3 | 0 | 7 | 3 |
| Repository average | 2.2 | 0.6 | 6.9 | 1.1 |
| Guidelines and Workbook conformance | 5 of 56 pass | conflicts on builder, base, name, logo | icons 7/10 (64 of 110 pass, 4 owner deviations); demo 6/10 (26 of 52) | 6 of 68 pass |
| OpenSSF Scorecard | none | none | 7.3 | none |

beonux-icons lost a point each in Architecture, Verification and Product against its pre-audit score (8, 8, 8): the conformance audit found about 20 drawings, hues and status classes that drift from the guide's appendix, one build rule the output breaks (no drawing shipped twice) and two checks weaker than their rule (F57 to F63).

### Score History

| Date | Engineering | Repository | Change and Reason |
| --- | --- | --- | --- |
| 2026-12-19 | 2.2 | 2.2 | first audit of code: the lead repository exists with a red CI and critical security defects |
| 2026-12-18 | 1.5 | 0.0 | plan 1, inferred from designs; no repository |

### Ceilings Code Cannot Lift

| Item | Today | Ceiling Now | What Lifts It |
| --- | --- | --- | --- |
| Scorecard Code-Review (beonux-icons) | 0 | 0 with one maintainer | a second maintainer who approves pull requests |
| Scorecard Branch-Protection (beonux-icons) | 3 | 3 to 4 with one maintainer | required approvals from a second maintainer |
| Scorecard Maintained (beonux-icons) | 0 | 0 until 2027-03-18 | the repository turning 90 days old |
| Scorecard CII-Best-Practices (beonux-icons) | 0 | 0 | the owner registering the OpenSSF Best Practices badge |
| Scorecard Contributors (beonux-icons) | 0 | 0 | contributors from other organisations |
| Performance of znver4 images | not measured | n/a on hosted runners | a self-hosted Zen 4 or Zen 5 runner |

## 6. Findings

Plan 1's findings F1 to F15 keep their IDs; F16 to F63 come from the 2026-12-19 audits. Severity follows the audit; evidence is at the SHAs in section 11.

| ID | Severity | Category | Finding | Evidence | Provenance | Fixed By |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | Critical | Security and Supply Chain | No recovery-key handling at install; a TPM fault with a lost key means total data loss | plan 1 review of the early plan | Read | P0.6 |
| F2 | Critical | Security and Supply Chain | Sealing to raw PCR 11 breaks unlock after every UKI update | plan 1 | Inferred | P0.6 |
| F3 | Medium | Architecture and Features | 6 GiB slots and a 2 GiB ESP waste about 5 GiB | plan 1; still in the repo plan, lines 28 to 33 | Read | P0.4 |
| F4 | High | Verification and Reliability | Blessing on graphical.target passes when the greeter or shell crashes | plan 1 | Inferred | P0.9 |
| F5 | Low | Security and Supply Chain | `security=apparmor` is ignored when `lsm=` is set | plan 1 | Inferred | P0.5 |
| F6 | Medium | Architecture and Features | An EROFS root with an /etc overlay complicates factory reset | plan 1 | Inferred | P0.4 |
| F7 | Medium | Architecture and Features | systemd 262 renamed the sysupdate units | plan 1 | Read | P0.8 |
| F8 | Medium | Performance and Resources | Full-image updates are about 1.6 GiB each | CI run 50424216566: znver4 with NVIDIA 1.6 GB | Verified | P2.1 |
| F9 | Medium | Product, DX and Observability | Ceramic hues collided (Settings and Hardware, yazi and Updates, Apps and Power) | beonux-icons `tests/test_icons.py` now fails any two tiles closer than its threshold; see F60 | Verified | P1.3 |
| F10 | Medium | Product, DX and Observability | App glyphs were outline-only and blurred below 24 px | beonux-icons glazed glyphs and 65 hand-tuned small sizes | Verified | P1.3 |
| F11 | Medium | Supply Chain and Security | No licence chosen for original assets | beonux-icons chose all rights reserved; the image and shell did not | Verified | P1.8 |
| F12 | High | Product, DX and Observability | Control-centre tiles were div elements, not accessible; Power Mode binary | plan 1, showcase source; the shell still uses stock DMS tiles | Read | P1.4 |
| F13 | Medium | Product, DX and Observability | Off-state tiles at 8% white fail 3:1 | plan 1 | Inferred | P1.4 |
| F14 | Low | Product, DX and Observability | The showcase swapped icon paths in Mono mode | wrong premise now: the showcase was replaced by beonux-icons' generated themes | Verified | P1.3 |
| F15 | Low | Product, DX and Observability | A mock-up showed kernel 6.18.2 | plan 1 | Read | P0.5 |
| F16 | Critical | Security and Supply Chain | The image sets root's password to `beonux` | `mkosi.conf:31` `RootPassword=beonux` at `e7f6b86`; also on main | Verified | P0.13 |
| F17 | Critical | Security and Supply Chain | Every image has user `beonux` with password `beonux` in wheel, and wheel may run anything | `mkosi.postinst:35-50`; `etc/sudoers.d/10-wheel` | Verified | P0.13 |
| F18 | Critical | Security and Supply Chain | greetd's default session starts niri as `beonux` with no sign-in | `mkosi.extra/etc/greetd/config.toml`: `command = "niri-session"`, `user = "beonux"` | Verified | P0.13 |
| F19 | Critical | Security and Supply Chain | First login and every update apply the owner's dotfiles with `chezmoi init --apply --force` and run `mise trust --all`, for every user | `usr/libexec/beonux-first-login:51`; `usr/libexec/beonux-sync-dotfiles:84,114`; `usr/bin/beonux-ctl:38` | Verified | P0.14 |
| F20 | High | Security and Supply Chain | No signing: `Sign=no`, a new key per CI job, no verity signature partition | `mkosi.conf:180-182`; `build-release.yml:76` | Read | P0.7 |
| F21 | High | Architecture and Features | No LUKS2 or TPM2 although README, ADR D3 and the installer claim it | `usr/lib/repart.d/40-var-luks.conf:4-7` | Read | P0.6 |
| F22 | High | Architecture and Features | Updates cannot work: transfers fetch `root` images, the build makes `usr`; no second slot; no releases | `usr/lib/sysupdate.d/30-root.transfer:7,12`; CI artifact names `*.usr.raw.zst` | Verified | P0.8 |
| F23 | High | Product, DX and Observability | The installer's filter never matches the `./`-prefixed lines of SHA256SUMS | `beonux-install:51`; `build-release.yml:86`; reproduced with awk | Verified | P1.5 |
| F24 | High | Supply Chain and Security | REUSE.toml labels everything the owner's MIT, including all-rights-reserved icons and upstream DMS code shipped without its notice | `REUSE.toml:3-11` | Verified | P1.8 |
| F25 | High | Architecture and Features | The image repository carries a copy of the beonux-icons themes and its own 895-line icon generator | `scripts/generate-icons.py`; `diff -rq` against beonux-icons: 2 lines | Verified | P1.12 |
| F26 | High | Architecture and Features | The image repository holds the shell, wallpapers, Plymouth theme, fonts and tokens that WB p8 places in other repositories | `usr/share/beonux/shell/`, `scripts/generate-wallpapers.py`, `usr/share/beonux/theme/tokens.json` | Read | P1.13 |
| F27 | High | Verification and Reliability | CI red: all 7 runs on main and every run on PR #1; PR #1 says "green CI" | `gh run list -R sebastienrousseau/beonux`, 2026-12-19 | Verified | P0.15 |
| F28 | High | Security and Supply Chain | The dux-greeter PKGBUILD builds `#branch=main` with `sha256sums=('SKIP')` and hides its first build error | `packages/dux-greeter/PKGBUILD:14-15,28` | Read | P0.3 |
| F29 | High | Security and Supply Chain | `security@beonux.org` cannot receive mail: the domain publishes a null MX | `dig +short MX beonux.org` = `0 .`; beonux and beonux-shell SECURITY.md | Verified | P0.16 |
| F30 | High | Verification and Reliability | beonux main has no ruleset or branch protection | `gh api repos/sebastienrousseau/beonux/rulesets` = `[]` | Verified | P0.15 |
| F31 | High | Security and Supply Chain | The image ships pacman front ends and an update notifier on a read-only `/usr` | `mkosi.conf:120-121`; `mkosi.postinst:30-33` | Read | P0.12 |
| F32 | Medium | Architecture and Features | Partition sizes disagree across repart (ESP 512 MiB), ADR D2, the repo plan and WB p99 | `mkosi.repart/00-esp.conf:6-7` | Read | P0.4 |
| F33 | Medium | Architecture and Features | NVIDIA is baked into an image profile, not a sysext | `mkosi.profiles/nvidia/mkosi.conf` | Read | P1.9 |
| F34 | Medium | Verification and Reliability | The health check tests greetd and failed units only, not the shell | `beonux-health.service:10-11` | Read | P0.9 |
| F35 | Medium | Verification and Reliability | a trailing `or true` on enable and locale commands hides failures in the postinst | `mkosi.postinst:53-79` | Read | P0.11 |
| F36 | Medium | Product, DX and Observability | The local build injects Rust beonux-ctl, dotfiles and host pacman databases that CI does not | `scripts/build-local.sh:23-51` | Read | P0.3 |
| F37 | Medium | Architecture and Features | The image ships a bash beonux-ctl; the Rust crate is never built by CI or mkosi | `usr/bin/beonux-ctl:2` | Verified | P0.8 |
| F38 | Medium | Product, DX and Observability | The repo plan is not on the template and fails the checker | `check_plan.py docs/IMPLEMENTATION-PLAN.md`: 7 errors | Verified | P0.17 |
| F39 | Medium | Product, DX and Observability | "Beonux" is capitalised in os-release, Plymouth, desktop entries and 11 shell strings; the guide says always lower case and never "OS" | `mkosi.postinst:84-85`; beonux-shell strings; guide p143 | Verified | P1.14 |
| F40 | Medium | Product, DX and Observability | The Plymouth theme is a script whose progress callback does nothing; no logo or BGRT | `beonux.plymouth:4`; WB p24 | Read | P1.7 |
| F41 | Medium | Product, DX and Observability | niri input and shortcuts differ from WB p16 and p17 (layout us, Mod+D launcher, Mod+Q close) | `niri/config.kdl` | Read | P0.10 |
| F42 | Medium | Product, DX and Observability | GTK and kitty values differ from the guide (window background, palette, 11.5 pt font) | `~/.config/gtk-4.0` seed; kitty.conf; guide p120 | Read | P1.2 |
| F43 | High | Product, DX and Observability | beonux-shell: Porcelain never loads; the theme file has no light or dark keys, so light mode shows Dusk colours | beonux-shell `dms/settings.json:5`; `theme/dms-theme.json` keys | Verified | P1.1 |
| F44 | High | Product, DX and Observability | beonux-shell is not restyled: no glass, tokens, motion or type scale; 42 of 68 guide rules fail | beonux-shell audit at `76fda87` | Read | P1.1 |
| F45 | High | Architecture and Features | beonux-shell breaks WB p8's fork rule: no upstream history, upstream's 104 tests removed, older than upstream v2.2.1 | `7ab7e7c` imports 1,855 files in one commit | Verified | P1.13 |
| F46 | High | Supply Chain and Security | beonux-shell ships MIT code without the upstream notice (Avenge Media LLC) | beonux-shell LICENSE; upstream LICENSE | Verified | P1.8 |
| F47 | High | Verification and Reliability | beonux-shell has no CI, no branch protection, and its release branch has no pull request | `gh api repos/sebastienrousseau/beonux-shell/rulesets` = `[]`; no workflows | Verified | P1.15 |
| F48 | Medium | Product, DX and Observability | beonux-shell sets every corner radius to 14, so the bar is not a pill | `dms/settings.json:11-12` | Read | P1.1 |
| F49 | Medium | Product, DX and Observability | Status colours are the same in both appearances and reach 1.74 to 2.40:1 on Porcelain cards | beonux-shell `theme/tokens.json`; guide p212 | Verified | P1.4 |
| F50 | Medium | Product, DX and Observability | Shell durations of 450 to 1,500 ms break the 300 ms settle rule | beonux-shell `shell/Common/Anims.qml`; guide p40 | Verified | P1.1 |
| F51 | Medium | Architecture and Features | `updates.beonux.org` does not resolve, though the shell and ADR D10 use it | `dig +short updates.beonux.org` empty | Verified | P0.8 |
| F52 | High | Product, DX and Observability | beonux-builder advertises a build system that is empty files and conflicts with WB p99 | `builder.sh`, `Makefile`, `scripts/*.sh` are 0 bytes | Verified | P0.18 |
| F53 | Medium | Product, DX and Observability | beonux-builder issue #1 is open, against the zero-open-issues rule | `gh issue list -R sebastienrousseau/beonux-builder` | Verified | P0.18 |
| F54 | Medium | Supply Chain and Security | beonux-builder shows GPL-3 badges while LICENSE says MIT OR Apache-2.0 | README badges; LICENSE | Verified | P0.18 |
| F55 | Low | Security and Supply Chain | beonux-icons OpenSSF Scorecard is 7.3, below the 9 the standard asks | api.securityscorecards.dev at `96cc264` | Verified | P1.16 |
| F56 | Medium | Product, DX and Observability | beonux-icons has no package (AUR), no line coverage gate, no REUSE lint, no devcontainer | repository tree at `96cc264` | Verified | P1.16 |
| F57 | Medium | Product, DX and Observability | beonux-icons status colour classes disagree with the appendix: battery 10% is warning (guide: error), security-low warning (error), security-medium none (warning), camera, microphone and recording all critical | `beonux_icons/catalog/status.py:38,198-199,242-244`; guide line 2754 and appendix | Verified | P1.3 |
| F58 | Medium | Verification and Reliability | beonux-icons ships identical drawings under two names (8 groups in `symbolic/` by my count; the audit counted 39 across sizes), breaking the build rule; the test keys on catalogue fields, not file bytes | sha256 over `themes/beonux/symbolic`; `test_no_drawing_is_shipped_twice` | Verified | P1.3 |
| F59 | Medium | Product, DX and Observability | beonux-icons drawings and hues differ from the appendix: folder-projects, folder-remote, four category glyphs, two category hues, emblem-shared and emblem-synchronizing, document family hues | `catalog/apps.py:153,164`; `glyphs/places.py:39-41,68`; `catalog/status.py:352-353` | Read | P1.3 |
| F60 | Low | Verification and Reliability | beonux-icons codes the 30-degree hue rule as 18 OKLCH degrees; the guide's own hexes miss 30 | `tests/test_icons.py:62-69` | Read | P1.3 |
| F61 | Low | Product, DX and Observability | beonux-icons invents status names without the `beonux-` prefix (camera-in-use, update-available and about eleven more) | `catalog/status.py:241-256` | Read | P1.3 |
| F62 | Medium | Architecture and Features | beonux-icons: network-wireless and bluetooth have no device drawing; Tinted does not follow the accent preset; no blue preset theme | audit rows I-41, I-48, I-109 | Read | P1.3 |
| F63 | Low | Product, DX and Observability | beonux-icons demo: launcher opens from 96% (guide 98%), stale gate text, 16 px Symbols drawn from 24 px masters, type sizes outside the scale | `tools/panels.py:49-55`; `tools/apps.py:39-48` | Read | P1.3 |

## 7. The Plan

Every item is marked Kept, Modified, Added or Cut against plan 1. Each phase is shippable on its own. Milestones M0 to M5 from plan 1 stand: M0 scaffold (2027-01), M1 bootable base (2027-02 to 2027-03), M2 desktop (2027-04 to 2027-05), M3 secure and updatable (2027-06 to 2027-08), M4 design complete (2027-09 to 2027-10), M5 release candidate (2027-11 to 2027-12).

### P0: Critical Fixes and Live Obligations (beonux v0.0.1 to M3)

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P0.1 Repository with the canonical files, REUSE, KEYS.asc, SHA-pinned workflows, make check | Modified | Partial | the repository exists; governance files are stubs on the branch only | every REPO-STANDARD C8 file is full text on main and `make check` gates them |
| P0.2 Release machinery: feat/v<next> flow, signed tags, notes, preflight | Kept | Next | copy beonux-icons' `scripts/release.py` and release workflow | a dry-run release of beonux passes preflight |
| P0.3 mkosi image for v3, v4, znver4 from a frozen mirror, one build path | Modified | Partial | v3 and znver4 with NVIDIA build; v4 conflicts, znver4 SIGILLs; inputs unpinned | all three profiles build in CI from pinned inputs, and `build-local.sh` runs the same script |
| P0.4 Partition layout and hermetic `/usr` | Modified | Partial | EROFS `/usr` with verity builds; sizes and the B slot are missing | repart matches WB p99: ESP 1 GiB, two 4 GiB usr slots |
| P0.5 UKIs with a baked command line; kernel benchmark | Kept | Partial | four of five WB p24 arguments present | the command line matches WB p24 and D5 is decided |
| P0.6 LUKS2 and TPM2 with PCR 7 and a signed PCR 11 policy; recovery key | Kept | Next | nothing configured | a QEMU and swtpm test unlocks without a prompt and with the recovery key |
| P0.7 Signing keys outside CI; Secure Boot enrolment | Kept | Next | `Sign=no` today | UKIs and verity signatures verify against the release key |
| P0.8 sysupdate transfers, channels, beonux-ctl over Varlink | Modified | Next | transfers point at the wrong partition; Rust beonux-ctl unshipped | an A to B update over local HTTP lands in the idle slot |
| P0.9 Health check and boot blessing | Kept | Partial | the check ignores the shell | a crashed shell keeps the slot unblessed in QEMU |
| P0.10 niri, shell and greeter session to WB p16 and p17 | Modified | Partial | niri layout matches; input and shortcuts differ | `niri validate` passes and the binds match WB p17 |
| P0.11 CI: QEMU boot, update, rollback, reproducibility, version ordering | Kept | Next | no boot test in CI | the jobs run and are required on main |
| P0.12 Hardening: sysctl, nftables, AppArmor, no package front ends | Modified | Next | pacman front ends ship today | `systemd-analyze security` gate passes and no package front end is installed |
| P0.13 Remove default credentials and autologin; first run creates the account | Added | Partial | delete `RootPassword`, the default user and greetd's `beonux` session | QEMU boots to a greeter that asks for a password; `grep RootPassword mkosi.conf` is empty |
| P0.14 Remove the owner's dotfiles and apps from the image | Added | Done | delete the chezmoi and mise calls from first login, sync and update | no `chezmoi` or `mise trust` in `mkosi.extra`; dotfiles become an opt-in app |
| P0.15 Green CI and a protected main on beonux | Added | Partial | fix rustfmt, SHA256SUMS ownership, the v4 conflict, the znver4 runner; add a ruleset | every check on PR #1 passes and main requires them |
| P0.16 A working security contact in every repository | Added | Next | point SECURITY.md at GitHub private reporting (D16) | each SECURITY.md names a channel that accepts a report |
| P0.17 Plan on the template, checked in the gate | Added | Done | this plan | `python3 scripts/check_plan.py docs/IMPLEMENTATION-PLAN.md` passes in beonux's `make check` |
| P0.18 Retire beonux-builder | Added | Blocked | superseded README, close issue #1, archive (D14) | the repository is archived with a pointer to beonux |

### P1: Core Architecture and Design (M4 and M5)

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P1.1 beonux-shell restyled to the guide, screen card by screen card | Modified | Next | glass, tokens, motion, type scale, Porcelain, every surface | the shell's conformance audit passes 60 of 68 rules or more |
| P1.2 Token pipeline from one tokens.json to every target | Kept | Next | generator in beonux-design-tokens (WB p13) | no literal colour, radius, gap or spring outside it (WB p13 rule check) |
| P1.3 Icon pipeline and conformance with the appendix | Modified | Partial | beonux-icons shipped v0.0.1; v0.0.3 fixes F57 to F63 | the conformance audit has no Fail and tests pin the appendix's meanings |
| P1.4 Accessible control centre and status colours per appearance | Kept | Next | buttons, focus, three-state Power Mode, 3:1 status colours | keyboard and screen reader reach every tile; status colours reach 3:1 on both cards |
| P1.5 Installer | Modified | Partial | a `dd` script exists and cannot match its checksums | install from USB to a disk in QEMU, checksum verified |
| P1.6 First run and Settings | Kept | Next | nine screens (WB p28 to p31) | screen tests pass in Dusk and Porcelain |
| P1.7 Boot continuity, sound theme, wallpapers | Modified | Partial | wallpapers exist at 3840x2160; Plymouth and sounds missing | Plymouth two-step with BGRT, eight sounds, Fold at 5120x2880 |
| P1.8 Licences for code, artwork and upstream notices | Modified | Blocked | one statement per repository; upstream MIT notices kept (D15) | REUSE lint passes in every repository and matches its LICENSE |
| P1.9 Extensions: NVIDIA, developer tools, printing, CJK fonts | Kept | Next | NVIDIA moves from a profile to a signed sysext | the base image has no NVIDIA package |
| P1.10 Size and boot budget gate | Kept | Next | budgets from plan 1 section 7.7 | CI fails when a budget is exceeded |
| P1.11 Certified hardware rack | Kept | Next | Geekom A9 first | install, boot and health pass on each certified machine |
| P1.12 beonux installs beonux-icons as a package | Added | Next | delete `scripts/generate-icons.py` and the vendored themes | the image's icons are byte-identical to a beonux-icons release |
| P1.13 Repositories per WB p8 | Added | Blocked | split the monorepo; beonux-shell as a rebased fork (D13) | each WB p8 repository exists and the image collects their packages |
| P1.14 Lower-case product name everywhere, with a lint | Added | Next | os-release, Plymouth, desktop entries, shell strings | a lint fails on "Beonux" in shipped strings |
| P1.15 beonux-shell CI, release PR and protected main | Added | Next | open the release PR; CI with upstream tests and qmllint | CI green and required on beonux-shell main |
| P1.16 beonux-icons to 9: package, coverage, REUSE, devcontainer | Added | Next | AUR package, coverage floor, REUSE lint, devcontainer, CII badge | beonux-icons Repository average 8 or more |

### P2: Differentiators Backed by Research (2028)

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P2.1 Chunked updates (casync or desync) | Kept | Open | deltas instead of full images | an update transfers under 300 MB for a point release |
| P2.2 shim path for machines that cannot enter Setup Mode | Kept | Open | signed shim | boots with Secure Boot on such a machine |
| P2.3 systemd-homed accounts | Kept | Open | portable encrypted homes | first run creates a homed account |
| P2.4 ARM64 image | Kept | Open | a fourth profile | boots on one ARM64 board |
| P2.5 HDR once niri colour management is ready | Kept | Open | HDR output | an HDR display shows HDR content |

### Item Detail

#### P0.1. Repository With the Canonical Files

- **Problem:** F38; C8 scores 3 on the branch and 0 on main.
- **Change:** full CODE_OF_CONDUCT, CONTRIBUTING, GOVERNANCE, SUPPORT, AGENTS.md, issue and PR templates, CITATION.cff, KEYS.asc, .editorconfig, pre-commit.
- **Files:** repository root, `.github/`.
- **Interface:** none.
- **Test first:** a `make check` step that lists the required files fails today on main.
- **Done when:** the step passes on main.
- **Gate:** `make check` in CI.
- **Breaking:** none.
- **Rollback:** revert the commit.
- **Effort:** S · **Depends on:** P0.15 · **Owner:** Sebastien Rousseau

#### P0.2. Release Machinery

- **Problem:** C4 scores 1: no tag, release or CHANGELOG.
- **Change:** port beonux-icons' preflight and release workflow (signed tag, notes, checksums, SBOM, provenance).
- **Files:** `scripts/release.py`, `.github/workflows/release.yml`, `CHANGELOG.md`.
- **Interface:** tag `v0.0.N`, release title `beonux 0.0.N`.
- **Test first:** `release.py preflight v0.0.1` fails without a signed tag.
- **Done when:** a dry run composes notes with Highlights and Checksums.
- **Gate:** the release workflow's preflight job.
- **Breaking:** none.
- **Rollback:** delete the workflow.
- **Effort:** M · **Depends on:** P0.15 · **Owner:** Sebastien Rousseau

#### P0.3. Image Builds From Pinned Inputs

- **Problem:** F28, F36; v4 conflicts on mesa-git; znver4 SIGILLs on hosted runners.
- **Change:** pin the CachyOS snapshot and every PKGBUILD source by hash; one build script for CI and local; a runner able to run znver4 code.
- **Files:** `mkosi.conf`, `packages/*/PKGBUILD`, `scripts/build-local.sh`, `.github/workflows/build-release.yml`.
- **Interface:** `make build PROFILE=<name>`.
- **Test first:** CI's v4 and znver4 jobs fail today.
- **Done when:** all profiles build twice with identical `/usr` hashes.
- **Gate:** the build jobs, required.
- **Breaking:** none.
- **Rollback:** revert the pins.
- **Effort:** L · **Depends on:** P0.15 · **Owner:** Sebastien Rousseau

#### P0.4. Partition Layout

- **Problem:** F3, F6, F32.
- **Change:** ESP 1 GiB, two usr slots of 4 GiB with verity and signature partitions, writable state on encrypted btrfs (D1, D2).
- **Files:** `mkosi.repart/*.conf`, `usr/lib/repart.d/*.conf`.
- **Interface:** partition types per the Discoverable Partitions Specification.
- **Test first:** a test reading the built image's partition table fails on the missing B slot.
- **Done when:** `systemd-dissect` lists both slots.
- **Gate:** the QEMU job (P0.11).
- **Breaking:** yes for any installed test machine; reinstall.
- **Rollback:** previous repart files.
- **Effort:** M · **Depends on:** P0.3 · **Owner:** Sebastien Rousseau

#### P0.5. Kernel Command Line and Kernel Choice

- **Problem:** F5, F15; `vt.global_cursor_default=0` missing (WB p24).
- **Change:** the WB p24 command line in the UKI; benchmark for D5.
- **Files:** `mkosi.conf`.
- **Interface:** kernel command line.
- **Test first:** a config test asserts the five WB p24 arguments.
- **Done when:** the test passes and D5 is recorded.
- **Gate:** `make check`.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D5 · **Owner:** Sebastien Rousseau

#### P0.6. Disk Encryption and Recovery

- **Problem:** F1, F2, F21.
- **Change:** `Encrypt=tpm2` with PCR 7 and a signed PCR 11 policy; a recovery key shown once at first run (D3).
- **Files:** `usr/lib/repart.d/40-var-luks.conf`, first-run code.
- **Interface:** first-run recovery-key screen.
- **Test first:** a QEMU and swtpm test expecting an encrypted var partition fails today.
- **Done when:** unlock works after a UKI update without the recovery key.
- **Gate:** QEMU job.
- **Breaking:** yes, reinstall.
- **Rollback:** irreversible for installed data; keep the recovery key.
- **Effort:** L · **Depends on:** P0.4, P0.7 · **Owner:** Sebastien Rousseau

#### P0.7. Signing

- **Problem:** F20.
- **Change:** release keys in a hardware or secret store; signed UKIs and verity; Secure Boot enrolment in the installer.
- **Files:** `mkosi.conf`, release workflow.
- **Interface:** the release public key in `KEYS.asc`.
- **Test first:** a check that the built UKI is signed by the release key fails today.
- **Done when:** `sbverify` passes against the release certificate.
- **Gate:** release workflow.
- **Breaking:** none.
- **Rollback:** rotate keys.
- **Effort:** L · **Depends on:** P0.2 · **Owner:** Sebastien Rousseau

#### P0.8. Updates

- **Problem:** F7, F22, F37, F51.
- **Change:** transfers for `usr`, `usr-verity` and the signature matching the built names; GitHub Releases as the source until D12 settles the host; the Rust beonux-ctl built and shipped.
- **Files:** `usr/lib/sysupdate.d/*.transfer`, `cli/beonux-ctl`.
- **Interface:** `beonux-ctl update`.
- **Test first:** an update test from one build to the next over local HTTP fails today.
- **Done when:** the update lands in the idle slot and boots.
- **Gate:** QEMU update job.
- **Breaking:** none.
- **Rollback:** boot counting falls back.
- **Effort:** L · **Depends on:** P0.4, D12 · **Owner:** Sebastien Rousseau

#### P0.9. Health Check and Blessing

- **Problem:** F4, F34.
- **Change:** the check confirms greeter and shell processes and a named unit list (D4).
- **Files:** `beonux-health.service`.
- **Interface:** none.
- **Test first:** a QEMU test that kills the shell expects the slot unblessed.
- **Done when:** that test passes.
- **Gate:** QEMU job.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

#### P0.10. Session Defaults

- **Problem:** F41.
- **Change:** niri input, binds, cursor and environment per WB p16 and p17; greeter compositor config per WB p9.
- **Files:** `niri/config.kdl`, `/etc/greetd/niri.kdl`.
- **Interface:** keyboard shortcuts.
- **Test first:** a test comparing binds with the WB p17 table fails today.
- **Done when:** it passes.
- **Gate:** `make check`.
- **Breaking:** shortcuts change for testers.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** P0.13 · **Owner:** Sebastien Rousseau

#### P0.11. CI Boot, Update and Rollback

- **Problem:** F35; no boot test in CI.
- **Change:** QEMU with OVMF and swtpm in CI; build fails on any masked error.
- **Files:** `.github/workflows/`, `mkosi.postinst`, `scripts/test-vm.sh`.
- **Interface:** none.
- **Test first:** removing `|| true` makes today's postinst fail where it hides an error.
- **Done when:** boot, update, rollback and 0.0.999 to 0.1.0 ordering run per image.
- **Gate:** the jobs, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** L · **Depends on:** P0.15 · **Owner:** Sebastien Rousseau

#### P0.12. Hardening

- **Problem:** F31.
- **Change:** remove pacman front ends and the notifier; sysctl, nftables, AppArmor; `systemd-analyze security` gate.
- **Files:** `mkosi.conf`, `mkosi.postinst`.
- **Interface:** none.
- **Test first:** a package-list test fails on `cachy-update`.
- **Done when:** it passes and the security gate holds.
- **Gate:** `make check`, QEMU job.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P0.3 · **Owner:** Sebastien Rousseau

#### P0.13. No Default Credentials or Autologin

- **Problem:** F16, F17, F18.
- **Change:** delete `RootPassword`, the `beonux` user and the wheel rule for it; greetd runs the greeter as `greeter` under `niri -c /etc/greetd/niri.kdl` (WB p9); first run creates the admin account.
- **Files:** `mkosi.conf`, `mkosi.postinst`, `mkosi.extra/etc/greetd/config.toml`, `etc/sudoers.d/10-wheel`.
- **Interface:** first-run account screen.
- **Test first:** a `make check` assertion that no image config sets a password or a session user fails today.
- **Done when:** the assertion passes and QEMU shows the greeter asking for a password.
- **Gate:** `make check` and the QEMU job.
- **Breaking:** testers lose the default login; documented in the release notes.
- **Rollback:** none wanted; a development profile may add a user locally, never in a release image.
- **Effort:** M · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.14. No Personal Configuration in the Image

- **Problem:** F19.
- **Change:** remove `chezmoi init`, `mise trust --all` and the Craft and Chrome installs from first login, sync and update; offer dotfiles as an opt-in app (WB Apps).
- **Files:** `usr/libexec/beonux-first-login`, `usr/libexec/beonux-sync-dotfiles`, `usr/bin/beonux-ctl`, `usr/local/bin/beonux-update`.
- **Interface:** none in the image.
- **Test first:** `grep -r "chezmoi init" mkosi.extra` returns lines today.
- **Done when:** it returns nothing and `make check` asserts it.
- **Gate:** `make check`.
- **Breaking:** the owner's machines need their own dotfiles step.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.15. Green CI and Protected Main

- **Problem:** F27, F30.
- **Change:** `cargo fmt`; write SHA256SUMS as the build user; resolve the mesa conflict; a capable znver4 runner; a ruleset requiring the checks and signed commits.
- **Files:** `cli/beonux-ctl/src/*.rs`, `.github/workflows/*.yml`.
- **Interface:** none.
- **Test first:** the red runs listed in F27.
- **Done when:** PR #1 is green and main requires its checks.
- **Gate:** the ruleset.
- **Breaking:** none.
- **Rollback:** relax the ruleset.
- **Effort:** M · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.16. Security Contact

- **Problem:** F29.
- **Change:** SECURITY.md in every repository points at GitHub private vulnerability reporting until a mailbox works (D16).
- **Files:** `SECURITY.md`, `CODE_OF_CONDUCT.md` in beonux and beonux-shell.
- **Interface:** none.
- **Test first:** `dig +short MX beonux.org` returns `0 .` today.
- **Done when:** every SECURITY.md names a channel that accepts a report.
- **Gate:** none beyond review; a link check covers the URL.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D16 · **Owner:** Sebastien Rousseau

#### P0.17. Plan on the Template

- **Problem:** F38.
- **Change:** this plan replaces `docs/IMPLEMENTATION-PLAN.md`; the checker runs in the gate; criticality declared (D17).
- **Files:** `docs/IMPLEMENTATION-PLAN.md`, `scripts/check.sh`, `.compliance.yml`.
- **Interface:** none.
- **Test first:** the checker reports 7 errors on today's file.
- **Done when:** it passes in `make check`.
- **Gate:** `make check`.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D17 · **Owner:** Sebastien Rousseau

#### P0.18. Retire beonux-builder

- **Problem:** F52, F53, F54.
- **Change:** a README that says it is superseded by beonux, close issue #1, archive (D14).
- **Files:** beonux-builder `README.md`.
- **Interface:** none.
- **Test first:** `gh issue list -R sebastienrousseau/beonux-builder` shows #1 open.
- **Done when:** the repository is archived.
- **Gate:** none; archived repositories take no changes.
- **Breaking:** none (0 forks, 0 stars).
- **Rollback:** unarchive.
- **Effort:** S · **Depends on:** D14 · **Owner:** Sebastien Rousseau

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

- **Problem:** F23.
- **Change:** SHA256SUMS without `./`, signed; the installer verifies and writes the image, enrols keys.
- **Files:** `mkosi.profiles/installer/extra/usr/bin/beonux-install`, release workflow.
- **Interface:** installer screens.
- **Test first:** the awk filter run on CI's SHA256SUMS matches nothing today.
- **Done when:** a QEMU install from the installer image boots the installed disk.
- **Gate:** QEMU install job.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** L · **Depends on:** P0.7 · **Owner:** Sebastien Rousseau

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

- **Problem:** F40.
- **Change:** Plymouth two-step with BGRT and the WB p24 accent line; eight sounds; Fold at 5120x2880; Plymouth quits on the greeter's first frame.
- **Files:** beonux-artwork (D13); today `usr/share/plymouth/themes/beonux/`.
- **Interface:** none.
- **Test first:** a check that the Plymouth theme is two-step fails today.
- **Done when:** a QEMU recording shows logo, line and greeter with no flash.
- **Gate:** screen-test job.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** D13 · **Owner:** Sebastien Rousseau

#### P1.8. Licences and Notices

- **Problem:** F11, F24, F46.
- **Change:** one licence statement per repository (D15); upstream MIT notices kept; REUSE annotations for third-party paths.
- **Files:** `LICENSE*`, `REUSE.toml` in beonux and beonux-shell.
- **Interface:** none.
- **Test first:** `reuse lint` reports the icons as MIT today.
- **Done when:** `reuse lint` passes and matches each LICENSE.
- **Gate:** REUSE lint in CI.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D15 · **Owner:** Sebastien Rousseau

#### P1.9. Extensions

- **Problem:** F33.
- **Change:** NVIDIA, developer tools, printing and CJK fonts as signed sysexts (D8).
- **Files:** `sysext/`, `mkosi.profiles/nvidia/`.
- **Interface:** `beonux-ctl extension enable <name>`.
- **Test first:** the base package list contains nvidia today in the NVIDIA profile.
- **Done when:** the base image has no NVIDIA package and the sysext loads.
- **Gate:** QEMU job.
- **Breaking:** NVIDIA testers install the sysext.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P0.7 · **Owner:** Sebastien Rousseau

#### P1.10. Budget Gate

- **Problem:** nothing measured.
- **Change:** size, boot time and idle memory budgets from plan 1 section 7.7.
- **Files:** CI workflow, `scripts/`.
- **Interface:** none.
- **Test first:** a budget set below today's size fails.
- **Done when:** budgets hold on every image.
- **Gate:** the budget job, required.
- **Breaking:** none.
- **Rollback:** raise a budget with a recorded reason.
- **Effort:** M · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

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

- **Problem:** F25.
- **Change:** delete `scripts/generate-icons.py`, its test and the vendored themes; install a pinned beonux-icons release.
- **Files:** `scripts/generate-icons.py`, `tests/test_generators.py`, `mkosi.extra/usr/share/icons/`, `mkosi.conf`.
- **Interface:** theme names per D18.
- **Test first:** a check that `mkosi.extra/usr/share/icons` is absent fails today.
- **Done when:** the image's icon files match a beonux-icons release byte for byte.
- **Gate:** `make check`.
- **Breaking:** theme names change to lower case (D18).
- **Rollback:** pin the previous release.
- **Effort:** S · **Depends on:** D22 · **Owner:** Sebastien Rousseau

#### P1.13. Repository Layout

- **Problem:** F26, F45.
- **Change:** beonux-shell re-created as a fork with upstream history and one commit per screen card; tokens, artwork, settings and first run in their own repositories (D13).
- **Files:** new repositories; beonux becomes the image scope.
- **Interface:** packages the image collects.
- **Test first:** none; a structural change.
- **Done when:** each WB p8 repository exists and builds its package.
- **Gate:** the image build consumes only packages.
- **Breaking:** paths move.
- **Rollback:** keep the monorepo.
- **Effort:** L · **Depends on:** D13 · **Owner:** Sebastien Rousseau

#### P1.14. Lower-Case Product Name

- **Problem:** F39.
- **Change:** `beonux` in every shipped string; os-release per WB p99.
- **Files:** `mkosi.postinst`, Plymouth theme, desktop entries, beonux-shell strings.
- **Interface:** `PRETTY_NAME="beonux 0.0.N"`.
- **Test first:** a lint for "Beonux" in shipped files finds matches today.
- **Done when:** it finds none.
- **Gate:** `make check` in beonux and beonux-shell.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.15. beonux-shell CI

- **Problem:** F47.
- **Change:** open the release PR; CI running upstream's tests, qmllint and token checks; a ruleset.
- **Files:** beonux-shell `.github/workflows/`.
- **Interface:** none.
- **Test first:** the PR does not exist today.
- **Done when:** CI is green and required on main.
- **Gate:** the ruleset.
- **Breaking:** none.
- **Rollback:** relax the ruleset.
- **Effort:** M · **Depends on:** none · **Owner:** Sebastien Rousseau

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

### Release Map

| Release | Phase | Items | Breaking | Categories Lifted | Target |
| --- | --- | --- | --- | --- | --- |
| beonux-icons 0.0.2 | P1 | tag only (D22) | No | none | next |
| beonux 0.0.1 | P0 | P0.13, P0.14, P0.15, P0.16, P0.17, P0.1 | Yes (no default login) | Security and Supply Chain; Verification and Reliability | 2027-01 |
| beonux-icons 0.0.3 | P1 | P1.3, P1.16 | No | Product, DX and Observability | 2027-01 |
| beonux-shell 0.0.1 | P1 | P1.15, P1.14, P0.16 | No | Verification and Reliability | 2027-01 |
| beonux 0.0.2 to 0.0.4 (M1) | P0 | P0.2, P0.3, P0.4, P0.5, P0.12, P1.12, P0.18 | Yes (layout) | Architecture and Features | 2027-02 to 2027-03 |
| beonux M2 | P0 | P0.10, P0.11, P0.9 | No | Verification and Reliability | 2027-04 to 2027-05 |
| beonux M3 | P0 | P0.6, P0.7, P0.8, P1.5 | Yes (reinstall) | Security and Supply Chain | 2027-06 to 2027-08 |
| family M4 | P1 | P1.1, P1.2, P1.4, P1.6, P1.7, P1.8, P1.13, P1.14 | No | Product, DX and Observability | 2027-09 to 2027-10 |
| beonux M5 | P1 | P1.9, P1.10, P1.11 | No | Performance and Resources | 2027-11 to 2027-12 |
| 2028 | P2 | P2.1, P2.2, P2.3, P2.4, P2.5 | No | Performance and Resources | 2028 |

**This week:** boot P0.13 in QEMU; P0.15: PR #1 green, the main ruleset and the avx512 runner; tag beonux-icons v0.0.2 (D22).

### Architecture Reference

Plan 1's architecture chapters (principles, partition layout, build system, performance, security, updates, size, desktop, design language, installer, hardware, CI and roadmap) stay in the rendered plan (View, above) until P0.1 moves them into `docs/ARCHITECTURE.md` and ADRs. Where they disagree with the Build Workbook 0.0.2, the Workbook wins (D20).

## 8. Risks and Trade-offs

| Risk or Trade-off | Likelihood | Impact | Mitigation | Trigger to Act |
| --- | --- | --- | --- | --- |
| A test image with default credentials reaches someone outside the owner | Medium | High | P0.13 before any image is attached to a release | any release or shared download |
| DMS changes its QML structure and breaks the fork | High | High | one commit per screen card on upstream history (P1.13); pin per release | an upstream release |
| TPM policy mistakes lock users out | Medium | High | mandatory recovery key; swtpm tests (P0.6) | any change to the PCR policy |
| Secure Boot enrolment fails on some firmware | Medium | Medium | vendor guides; shim later (P2.2) | a certified machine fails enrolment |
| CachyOS renames repositories or kernel defaults | Medium | Medium | release-frozen mirror (P0.3) | a build breaks on a package |
| znver4 cannot be built or tested on hosted runners | High | Medium | a self-hosted Zen runner | every znver4 CI run |
| One maintainer (bus factor); Scorecard Code-Review stays 0 | High | High | everything reproducible from the repositories; a second key holder | before M3 |
| The design reads as an imitation of macOS | Medium | Medium | original metaphors, no Apple names or fonts | review feedback |
| Splitting the monorepo stalls feature work | Medium | Medium | split one repository at a time, starting with icons and shell (D13) | a split taking more than one release |

**Trade-offs taken on purpose:** full images over deltas in 2027 (simpler, verifiable, larger downloads); curated hardware over breadth.

## 9. Not to Build

- **Cut** the bash beonux-ctl: the Rust crate replaces it (P0.8).
- **Cut** package-manager front ends and update notifiers in the image: `/usr` is read-only (P0.12).
- **Cut** a second icon generator in the image repository: beonux-icons owns icons (P1.12).
- **Cut** the owner's dotfiles and apps as defaults: opt-in only (P0.14).

- **Cut** "a fork of DMS or niri" from plan 1's out-of-scope list: WB p8 makes beonux-shell a fork of DMS (P1.13); niri stays unforked.

**Unchanged and still out of scope** (each needs a new decision to come back in): 32-bit and pre-x86-64-v3 CPUs (ARM64 is P2.4); host changes with `pacman -Syu`; a bundled browser, office suite or IDE; Xorg sessions, GNOME or KDE desktops, other display managers; dual boot on one disk in the installer; gaming-specific tuning; telemetry beyond opt-in update counts; package formats for the OS itself (deb, rpm, Homebrew, Nix).

## 10. Definition of Done

The plan is complete when:

- every Engineering Scorecard category and every Repository Standard category meets its 10/10 bar on the default branch, in every family member;
- every bar's gate is a required status check;
- the last two releases kept every category (no waivers);
- every claim in the README and docs points to the test or benchmark that proves it;
- every repository passes its Design Guidelines and Workbook conformance audit with no Fail, deviations recorded as owner decisions;
- the ceilings in section 5 are lifted or still recorded with their reason.

The image's release budgets, kept from plan 1 and measured on the reference machine (Geekom A9 Max, 32 GB, PCIe 4.0 NVMe, 4K at 60 Hz, firmware time excluded). They are design goals until M1 measures a baseline (Provenance: Inferred); P1.10 makes them gates.

| Metric | Target | Gate (blocks release) | Measured By |
| --- | --- | --- | --- |
| Kernel, initrd and userspace to greeter | 3.0 s or less | 4.5 s | `systemd-analyze` plus a greeter-ready marker |
| Login to usable desktop | 0.6 s or less | 1.0 s | greeter submit to first shell frame |
| Idle RAM after login, no apps | 650 MB or less | 900 MB | `smem` PSS total, 60 s after login |
| Compressed OS image, per variant | 2.2 GiB or less | 3.0 GiB | EROFS partition payload |
| Full update download | 1.6 GiB or less | 2.2 GiB | zstd transfer size |
| Processes after login | 90 or fewer | 120 | `ps -e` count |
| Listening TCP and UDP sockets | 0 | 0 | `ss -tulpn` |
| Idle package power, desktop idle | 4 W or less | 6 W | RAPL over 5 minutes |
| Dropped frames (scroll, overview, blur on) | 0 at 60 Hz | 0.5% | niri frame statistics |
| `systemd-analyze security`, enabled services | 3.0 or less on average | 4.5 for any unit | CI |
| Rollback after a broken update | automatic | automatic, within 3 boots | QEMU broken-UKI test |
| OpenSSF Scorecard | 9 or more | 8 | Scorecard workflow |
| Open Dependabot alerts and open issues | 0 | 0 | release preflight |
| Complexity ceilings (cyclomatic 10, cognitive 15, 60 lines per function, 500 per file) | no offenders | baseline only shrinks | linters in `make check` |

## 11. Method and Evidence

- **Read:** the four repositories from fresh clones on 2026-12-19: beonux at `e7f6b86` (feat/v0.0.1) and `097d14a` (main); beonux-builder at `7a9f177`; beonux-icons at `96cc264`; beonux-shell at `76fda87` (feat/v0.0.1) and `65b1f04` (main). The beonux Design Guidelines 0.0.4 and Build Workbook 0.0.2, REPO-STANDARD.md, README-TEMPLATE.md, IMPLEMENTATION-PLAN-TEMPLATE.md. Plan 1 (the rendered plan, rev 65).
- **Not done:** no image was built or booted (Linux, root and QEMU needed); the shell was not run (macOS host); `make gtk` and `make demo` in beonux-icons did not run (no PyGObject, no Fold wallpapers on the host); `cargo audit` and complexity on beonux not run; competitor adoption not gathered.

| Command | Result | Date |
| --- | --- | --- |
| `make check` (beonux-icons `96cc264`) | pass: lint, complexity, 60 tests, reproducible build, no known vulnerabilities | 2026-12-19 |
| `gh run list -R sebastienrousseau/beonux --branch main` | 7 runs, 7 failures | 2026-12-19 |
| `make check`, `cargo test`, `cargo clippy` (beonux `e7f6b86`) | pass, 5 tests, clean; `cargo fmt --check` fails with 5 diffs | 2026-12-19 |
| `make check` (beonux-shell `76fda87`) | pass; it parses 4 JSON files | 2026-12-19 |
| `curl https://api.securityscorecards.dev/projects/github.com/sebastienrousseau/beonux-icons` | 7.3 | 2026-12-19 |
| `dig +short MX beonux.org` | `0 .` (null MX) | 2026-12-19 |
| conformance audit, beonux-icons | 162 rules: 90 pass, 51 partial, 14 fail, 4 owner deviations, 3 n/a | 2026-12-19 |
| conformance audit, beonux | 56 rules: 5 pass, 21 partial, 30 fail | 2026-12-19 |
| conformance audit, beonux-shell | 68 rules: 6 pass, 16 partial, 42 fail, 4 n/a | 2026-12-19 |
| `python3 scripts/check_plan.py` on this plan | follows the template | 2026-12-19 |

## 12. Family Members

| Repository | Role | Latest Release | Plan Coverage |
| --- | --- | --- | --- |
| `sebastienrousseau/beonux` | lead: the image (WB p8's beonux-image, plus vendored assets) | none | this plan |
| `sebastienrousseau/beonux-builder` | legacy shell build system, empty; to archive (D14) | none | this plan |
| `sebastienrousseau/beonux-icons` | icon themes (WB p8) | v0.0.1; v0.0.2 merged | this plan |
| `sebastienrousseau/beonux-shell` | the DankMaterialShell fork (WB p8) | none | this plan |

The Build Workbook p8 also names beonux-apps, beonux-artwork, beonux-controls, beonux-design-tokens, beonux-firstrun, beonux-image, beonux-services and beonux-settings; none exists (D13).

## 13. Sources

Repository facts read on 2026-12-19 at the SHAs in section 11 with git, gh, dig and the repositories' own gates.

- Verified beonux Design Guidelines 0.0.4, https://cloudcdn.pro/beonux-icons/v1/documents/beonux-design-guidelines-0.0.4.pdf
- Verified beonux Build Workbook 0.0.2, https://cloudcdn.pro/beonux-icons/v1/documents/beonux-build-workbook-0.0.2.pdf
- Verified OpenSSF Scorecard API, https://api.securityscorecards.dev/projects/github.com/sebastienrousseau/beonux-icons
- Read upstream dux-shell v2.2.1, https://github.com/duxlabs-dev/dux-shell
- Unverified competitor adoption figures: not gathered for this plan.

Upstream sources read for plan 1 on 2026-12-18, not re-checked for this plan:

- Read DankMaterialShell, https://github.com/AvengeMedia/DankMaterialShell
- Read DMS greeter configuration, https://danklinux.com/docs/1.6/dankgreeter/configuration
- Read niri Window Effects, https://niri-wm.github.io/niri/Window-Effects.html
- Read niri 26.04 release coverage, https://linuxiac.com/niri-26-04-brings-long-awaited-blur-support-to-the-wayland-compositor/
- Read linux-cachyos README, https://cdn.jsdelivr.net/gh/cachyos/linux-cachyos@master/README.md
- Read CachyOS kernel AutoFDO, https://www.cachyos.org/blog/2411-kernel-autofdo
- Read systemd-sysupdate manual, https://man.archlinux.org/man/core/systemd/systemd-sysupdate-reboot.service.8.en
- Read systemd 262 sysupdate unit rename, https://www.linuxcompatible.org/story/systemd-262-release-hardwarerooted-security-and-live-updates/
- Read systemd 261 release coverage, https://helpnetsecurity.com/2026/06/22/systemd-261-released/
- Read kernel 7.3.9 and LTS releases, https://www.linuxcompatible.org/story/linux-kernel-739-and-four-lts-releases-drop-in-sevenminute-window/
- Read Linux 6.18 LTS lifetime, https://heise.de/-11104286
- Read Geekom A9 Max specifications, https://www.guru3d.com/review/geekom-a9-max-review-amd-ryzen-ai-9-hx-370-and-radeon-890m-in-a-mini/

## 14. Plan History

| Plan Version | Date | Change |
| --- | --- | --- |
| 2 | 2026-12-19 | first audit of code across the four repositories; both scorecards for every member; Guidelines and Workbook conformance; F16 to F63, P0.13 to P0.18, P1.12 to P1.16, D12 to D22 |
| 1 | 2026-12-18 | first plan, from the early architecture plan and two design rounds; no repository |
