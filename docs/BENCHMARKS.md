# beonux-core · verification notes

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| USB boot to a usable launcher | 60-second target, unverified | Measure the live ISO on named hardware |

Use `make bench` to measure the developer tools. For startup, record firmware, CPU, image hash and USB model. Time three cold boots from selecting the entry to typing in the launcher. Publish all runs with the median. Keep build times separate from startup and application latency.

Record the commit with `git rev-parse HEAD`, the environment and the complete output. A successful source check cannot establish desktop speed, hardware compatibility or recovery after a power loss.

## Initial v3 image baseline

The GitHub x86-64 runner built `beonux-v3_0.0.1-dev.17` on 20 December 2026. systemd-repart reported a minimum 3.1 GiB EROFS filesystem, 25 MiB verity hash partition and 3.9 GiB disk image. The compressed image occupied 1.2 GiB and the generated UKI occupied 174.2 MiB. These are rounded build-log measurements. The source revision was `7db0143`. [Build log and artefact](https://github.com/beonux/beonux-core/actions/runs/50675353247/job/156368595153).
