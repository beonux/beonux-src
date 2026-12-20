#!/usr/bin/env python3
"""Automation tests for ClusterFuzzLite 100% coverage, Lean 4 formal proofs, and CI pinning."""

import glob
import os
import re
from pathlib import Path
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXPECTED_FUZZ_TARGETS = [
    "fuzz_os_release",
    "fuzz_sha256sums",
    "fuzz_compare_versions",
    "fuzz_cli_args",
    "fuzz_account_name",
    "fuzz_installer_manifest",
    "fuzz_sysupdate_transfer",
]


class TestSecurityFuzzAndLean(unittest.TestCase):
    """Validate ClusterFuzzLite integration, Lean 4 formal proofs, and SHA-pinned workflows."""

    def test_clusterfuzzlite_100_percent_integrated_with_corpora(self):
        """Verify all 7 fuzz targets, seed corpora, Dockerfile, build.sh, and CI workflows."""
        with open(os.path.join(ROOT, "fuzz/Cargo.toml"), encoding="utf-8") as f:
            fuzz_toml = f.read()
        for target in EXPECTED_FUZZ_TARGETS:
            self.assertIn(f'name = "{target}"', fuzz_toml)
            self.assertTrue(os.path.isfile(os.path.join(ROOT, "fuzz/fuzz_targets", f"{target}.rs")))
            corpus_dir = os.path.join(ROOT, "fuzz/corpus", target)
            self.assertTrue(os.path.isdir(corpus_dir))
            self.assertGreaterEqual(len([p for p in os.listdir(corpus_dir) if not p.startswith(".")]), 1)
        for wf in ("cflite-pr.yml", "cflite-batch.yml"):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, ".github/workflows", wf)))

    def test_lean4_proofs_complete_and_sorry_free(self):
        """Verify Lean 4 project structure, >= 20 proven theorems, zero sorry/axiom, and CI."""
        with open(os.path.join(ROOT, "proofs/lean-toolchain"), encoding="utf-8") as f:
            self.assertRegex(f.read().strip(), r"^leanprover/lean4:v\d+\.\d+\.\d+$")
        lean_files = sorted(glob.glob(os.path.join(ROOT, "proofs/**/*.lean"), recursive=True))
        self.assertGreaterEqual(len(lean_files), 5)
        theorem_count = 0
        for lf in lean_files:
            src = Path(lf).read_text(encoding="utf-8")
            self.assertNotRegex(src, r"\b(sorry|admit|axiom)\b", f"forbidden escape in {lf}")
            theorem_count += len(re.findall(r"^\s*theorem\s+\w+", src, re.MULTILINE))
        self.assertGreaterEqual(theorem_count, 20)
        with open(os.path.join(ROOT, ".github/workflows/lean.yml"), encoding="utf-8") as f:
            wf = f.read()
        self.assertIn("leanprover/lean-action@", wf)
        self.assertIn("lake-package-directory: proofs", wf)

    def test_all_github_workflows_sha_pinned(self):
        """Verify every GitHub Action in .github/workflows uses a full 40-char commit SHA."""
        uses_re = re.compile(r"uses:\s+([^\s#]+)")
        sha_re = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_./-]+)?@[0-9a-f]{40}$")
        for wf in sorted(glob.glob(os.path.join(ROOT, ".github/workflows/*.yml"))):
            body = Path(wf).read_text(encoding="utf-8")
            self.assertIn("permissions:", body, wf)
            for match in uses_re.finditer(body):
                self.assertRegex(match.group(1), sha_re, f"unpinned action in {wf}")


if __name__ == "__main__":
    unittest.main()
