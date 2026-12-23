# Beonux Agent Instructions

This repository follows `sebastienrousseau/standards` (`AGENTS.md`, `REPO-STANDARD.md`, `IMPLEMENTATION-PLAN-TEMPLATE.md`).

- **Versioning:** Starts at `0.0.1` and increments by `0.0.1` (`0.0.999` -> `0.1.0`).
- **Branching:** Work on `feat/v<next-version>`; never commit directly to `main`.
- **Verification:** Always run `make test` after changes.
- **Principles:** Hermetic `/usr` (EROFS + dm-verity), fail safe (A/B automatic rollback via `beonux-health.service`), zero listening ports (`ss -tulnp`), and no unapproved dependencies.
