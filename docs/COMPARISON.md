# beonux-core · choosing where to start

| Project | Start here for | What you get | What you need |
| :--- | :---: | :---: | :---: |
| x86-64-v3 | A compatible Intel or AMD PC | A broader CPU baseline | Full v3 support |
| znver4 | A Zen 4 or Zen 5 PC | AMD-tuned packages | Compatible AMD hardware |

Start with [mkosi.conf](../mkosi.conf) for the package list, [profiles](../mkosi.profiles/) for CPU selection and [partition recipes](../mkosi.repart/) for storage. Read the [release checks](../docs/RELEASE-CHECKS.md) before building. The installer and update definitions still need matching assets and a recovery test.

- [Architecture](../docs/ARCHITECTURE.md) and [decision records](../docs/adr/README.md)
- [Release verification](../docs/RELEASE-CHECKS.md)
- [Implementation plan](../docs/IMPLEMENTATION-PLAN.md) and [design system](../docs/DESIGN-SYSTEM.md)
