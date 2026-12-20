# beonux-src · verification notes

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| USB boot to a usable launcher | 60-second target, unverified | Measure the live ISO on named hardware |

Use `make bench` to measure the developer tools. For startup, record firmware, CPU, image hash and USB model. Time three cold boots from selecting the entry to typing in the launcher. Publish all runs with the median. Keep build times separate from startup and application latency.

Record the commit with `git rev-parse HEAD`, the environment and the complete output. A successful source check cannot establish desktop speed, hardware compatibility or recovery after a power loss.
