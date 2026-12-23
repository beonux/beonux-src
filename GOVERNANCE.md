# Maintaining Beonux Core

The maintainer named in [.github/CODEOWNERS](.github/CODEOWNERS) reviews changes to the system image and decides when a preview is ready for release. Contributors can propose an image change in a pull request. Include the affected CPU profiles, the user-visible effect and how you tested it.

Record decisions that change disk compatibility, update trust or recovery behaviour in the [implementation plan](docs/IMPLEMENTATION-PLAN.md). Keep the release branch, image recipe and test results together in one pull request to main. A published image should identify its source commit and verification instructions. The [release checks](docs/RELEASE-CHECKS.md) describe the evidence for hardware, boot and recovery claims.

Core integrates independent projects. Changes to a shared component belong with its upstream maintainers. The Core review covers the pinned revision, how it enters the image and how the assembled system behaves.
