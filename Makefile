PROFILE ?= znver4
VERSION ?= 0.0.1

.PHONY: help check test coverage rustdoc bench docs build build-dux-greeter iso test-vm test-container clean

help:
	@echo "Beonux Engineering & Build Targets:"
	@echo "  make check              Validate shell scripts, PKGBUILD, and security invariants"
	@echo "  make test               Run full Rust + Python unit & regression test suites"
	@echo "  make bench              Run performance & generator latency benchmarks"
	@echo "  make test-container     Run fast OCI container smoke tests (Podman)"
	@echo "  make test-vm            Boot Beonux in QEMU + OVMF + swtpm (PROFILE=$(PROFILE))"
	@echo "  make test-vm CASE=...   Test signin, update, rollback or tamper on IMAGE=disk.raw (NEXT=folder)"
	@echo "  make build              Build mkosi image (PROFILE=$(PROFILE), VERSION=$(VERSION))"
	@echo "  make iso                Build Beonux Live/Install ISO (archiso, Desktop Edition)"
	@echo "  make build-dux-greeter  Build pinned-source dux-greeter into mkosi.localrepo/"
	@echo "  make clean              Remove build outputs and caches"

check:
	@python3 scripts/check-readme.py
	@bash scripts/check.sh

rustdoc:
	@RUSTDOCFLAGS="-D warnings" cargo doc --manifest-path cli/beonux-ctl/Cargo.toml --no-deps

coverage:
	@bash scripts/coverage.sh

test: check rustdoc
	@python3 -m unittest discover -s tests -v
	@cargo clippy --manifest-path cli/beonux-ctl/Cargo.toml --all-targets -- -D warnings
	@cargo test --manifest-path cli/beonux-ctl/Cargo.toml --all-targets

docs:
	@bash scripts/build-manual.sh

bench:
	@bash scripts/bench.sh

test-container:
	@bash scripts/test-container.sh

# With CASE, test one promise of the disk image IMAGE; NEXT is the folder of a newer build.
test-vm:
ifdef CASE
	@python3 scripts/test-vm.py "$(CASE)" "$(IMAGE)" build/test-vm $(if $(NEXT),--next "$(NEXT)")
else
	@bash scripts/test-vm.sh "$(PROFILE)" --gui
endif

build-dux-greeter:
	@bash scripts/build-dux-greeter.sh

build:
	@bash scripts/build-local.sh "$(PROFILE)" "$(VERSION)"

iso:
	@sudo bash scripts/buildiso.sh -p desktop -v -w /tmp/beonux-archiso-work

clean:
	@rm -rf mkosi.output mkosi.builddir mkosi.cache mkosi.localrepo

.PHONY: lean
lean:
	@PATH="$$HOME/.elan/bin:$$PATH" bash -c 'cd proofs && lake build'

.PHONY: telemetry
telemetry:
	@python3 scripts/observability.py

.PHONY: sbom
sbom:
	@python3 scripts/sbom.py --verify

.PHONY: release-image release-bundle
release-image:
	@bash scripts/build-release-image.sh "$(PROFILE)" "$(VERSION)" "$(OUTPUT)"

release-bundle:
	@bash scripts/sign-release-bundle.sh "$(VERSION)" "$(V3_OUTPUT)" "$(ZEN_OUTPUT)" "$(OUTPUT)"
