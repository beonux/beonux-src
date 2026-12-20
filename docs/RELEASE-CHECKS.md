# What to verify before recommending an install

Version 0.0.1 is a source preview. These checks distinguish settings visible in the source from observations on a running image. Record the commit, profile, image digest, firmware, hardware and date with every result.

| User question | Evidence in this branch | Test still required |
| --- | --- | --- |
| Can I try it in a minute? | The [live project](https://github.com/beonux/beonux-iso/tree/feat/v0.0.1) defines a desktop session. | Record three cold starts from menu selection to typing in the launcher. Report each time, median and USB model against the 60-second target. |
| Will it leave my drive alone? | The installer requests confirmation before flashing. | Start with an isolated VM. Compare the digest of a disposable secondary disk before and after a live session. Confirm there are no automounts or swap writes. |
| Can the base system change? | [EROFS data](../mkosi.repart/30-root.conf) and [verity metadata](../mkosi.repart/10-root-verity.conf) are paired for /usr. | Check the live mapping and authenticated root hash. Verify that a damaged test image is rejected. |
| Are my files encrypted? | [The writable root](../mkosi.repart/40-root-rw.conf) uses Btrfs. | Inspect the block-device chain and recovery key process. A filesystem name or a file named luks cannot prove encryption. |
| Will a bad boot recover? | The [UKI transfer](../mkosi.extra/usr/lib/sysupdate.d/90-uki.transfer) has three tries. The [health unit](../mkosi.extra/usr/lib/systemd/system/beonux-health.service) checks greetd and failed units. | CI checks the GPT labels, sizes and three UUID-named payloads. Install the signed payload set into the second slot and prove fallback in a VM. Test a failed greeter and a desktop that never starts. Verify the previous image and user data on return. |
| Is the network quiet? | [nftables](../mkosi.extra/etc/nftables.conf) filters incoming connections. | Record ss -tulnp before sign-in, after sign-in and after joining Wi-Fi. Audit outbound requests separately, including the conditional Flathub bootstrap. |
| Does SSH use post-quantum key exchange? | [The client policy](../mkosi.extra/etc/ssh/ssh_config.d/10-beonux-pqc.conf) prefers mlkem768x25519-sha256 with fallbacks. | Inspect the negotiated algorithm with a server you administer. Record the server and client versions. Do not publish personal connection logs. |
| Does this build suit my CPU? | The [profiles](../mkosi.profiles/) select CachyOS package sources. | Test input, storage, graphics, Wi-Fi, suspend and audio on each named model. Compare workloads against the same hardware and power settings. |

## How to read the results

A passing source test establishes only what it exercises. Keep the original results, including failures. Report build times separately from startup and interaction latency. Treat a missing tool or unavailable counter as an unknown result.

Read [the kernel’s dm-verity guide](https://docs.kernel.org/admin-guide/device-mapper/verity.html), [systemd boot assessment](https://systemd.io/AUTOMATIC_BOOT_ASSESSMENT/) and [OpenSSH’s post-quantum guidance](https://www.openssh.com/pq.html) for the limits of each mechanism.
