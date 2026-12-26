# What to verify before recommending an install

Version 0.0.1 is a source preview. These checks distinguish settings visible in the source from observations on a running image. Record the commit, profile, image digest, firmware, hardware and date with every result.

| User question | Evidence in this branch | Test still required |
| --- | --- | --- |
| Can I try it in a minute? | The [live project](https://github.com/beonux/beonux-iso/tree/feat/v0.0.1) defines a desktop session. | Record three cold starts from menu selection to typing in the launcher. Report each time, median and USB model against the 60-second target. |
| Will it leave my drive alone? | The installer requests confirmation before flashing. | Start with an isolated VM. Compare the digest of a disposable secondary disk before and after a live session. Confirm there are no automounts or swap writes. |
| Can the base system change? | [EROFS data](../mkosi.repart/30-root.conf) and [verity metadata](../mkosi.repart/10-root-verity.conf) are paired for /usr. | Check the live mapping and authenticated root hash. Verify that a damaged test image is rejected. |
| Are my files encrypted? | [The writable root](../mkosi.repart/40-root-rw.conf) uses Btrfs. | Inspect the block-device chain and recovery key process. A filesystem name or a file named luks cannot prove encryption. |
| Will a bad boot recover? | The [UKI transfer](../mkosi.extra/usr/lib/sysupdate.d/90-uki.transfer) has three tries. The [health unit](../mkosi.extra/usr/lib/systemd/system/beonux-health.service) runs `beonux-upgrade health`: the login screen must run for ten seconds without a restart, with no failed unit. | CI checks the GPT labels, sizes and three UUID-named payloads. Install the signed payload set into the second slot and prove fallback in a VM. Test a failed greeter and a desktop that never starts. Verify the previous image and user data on return. |
| Is the network quiet? | [nftables](../mkosi.extra/etc/nftables.conf) filters incoming connections. | Record ss -tulnp before sign-in, after sign-in and after joining Wi-Fi. Audit outbound requests separately, including the conditional Flathub bootstrap. |
| Does SSH use post-quantum key exchange? | [The client policy](../mkosi.extra/etc/ssh/ssh_config.d/10-beonux-pqc.conf) prefers mlkem768x25519-sha256 with fallbacks. | Inspect the negotiated algorithm with a server you administer. Record the server and client versions. Do not publish personal connection logs. |
| Does this build suit my CPU? | The [profiles](../mkosi.profiles/) select CachyOS package sources. | Test input, storage, graphics, Wi-Fi, suspend and audio on each named model. Compare workloads against the same hardware and power settings. |

## How to read the results

A passing source test establishes only what it exercises. Keep the original results, including failures. Report build times separately from startup and interaction latency. Treat a missing tool or unavailable counter as an unknown result.

Read [the kernel’s dm-verity guide](https://docs.kernel.org/admin-guide/device-mapper/verity.html), [systemd boot assessment](https://systemd.io/AUTOMATIC_BOOT_ASSESSMENT/) and [OpenSSH’s post-quantum guidance](https://www.openssh.com/pq.html) for the limits of each mechanism.


## Produce an authenticated candidate

Run `make release-image PROFILE=x86-64-v3 VERSION=0.0.1 OUTPUT=/path/to/new-v3` on a compatible x86-64 Linux builder. Repeat with `PROFILE=znver4` on a Zen 4 or later builder. Both builders use the same approved boot certificate, verity certificate and OpenPGP release fingerprint. Supply absolute credential paths in `BEONUX_BOOT_KEY`, `BEONUX_BOOT_CERT`, `BEONUX_VERITY_KEY` and `BEONUX_VERITY_CERT`. Set `BEONUX_RELEASE_FINGERPRINT` to the full primary fingerprint obtained from the release owner. The build needs the public OpenPGP key. The manifest signer holds the signing key. Keep private material outside the source tree and build artifacts.

Each build emits a first-account boot capture, package SBOM and disk layout. On the signer, run `make release-bundle VERSION=0.0.1 V3_OUTPUT=/path/to/new-v3 ZEN_OUTPUT=/path/to/new-zen OUTPUT=/path/to/new-bundle`. Publish SHA256SUMS.gpg for systemd-sysupdate and SHA256SUMS.asc for the installer alongside the manifest. This creates one signed SHA256SUMS covering both tiers and their matching update payloads. Export the approved public key separately for the ISO builder. Build one USB per tier using the [live build guide](https://github.com/beonux/beonux-iso/blob/main/docs/LIVE-ISO.md). Sign each final ISO with the same release identity and publish verification instructions including the full fingerprint. Use a detached GPG signature over the ISO for `scripts/verify-iso.sh`.

Qualify the exact bytes on supported hardware before public promotion. Preserve prior signed builds, publish the contents of the tested Core bundle as versioned release assets and verify that the installer's stable URL serves those bytes. Record release notes, runner identity, both build commits and the resulting digests. The hosted PR workflow produces expiring development artifacts with disposable signing keys.
