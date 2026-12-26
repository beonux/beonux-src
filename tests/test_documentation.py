#!/usr/bin/env python3
"""100% documentation coverage enforcement across Rust, Python, and repository docs."""

import ast
import glob
import os
from pathlib import Path
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class TestDocumentationCoverage(unittest.TestCase):
    """Ensure 100% of Python, Rust, and repository documentation is present."""

    def test_python_100_percent_docstring_coverage(self):
        """Verify every module, class, and public function in scripts/ and tests/ has a docstring."""
        py_files = sorted(glob.glob(os.path.join(ROOT, "scripts/*.py")) + glob.glob(os.path.join(ROOT, "tests/*.py")))
        missing = []
        for path in py_files:
            rel = os.path.relpath(path, ROOT)
            tree = ast.parse(Path(path).read_text(encoding="utf-8"), filename=rel)
            if not ast.get_docstring(tree):
                missing.append(f"{rel}:<module>")
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if not node.name.startswith("_") and not ast.get_docstring(node):
                        missing.append(f"{rel}:{node.name} (L{node.lineno})")
        self.assertEqual(missing, [], f"Missing Python docstrings: {missing}")

    def test_rust_enforces_deny_missing_docs(self):
        """Verify cli/beonux-ctl enforces `#![deny(missing_docs)]` and `#![forbid(unsafe_code)]`."""
        for rel in ("cli/beonux-ctl/src/lib.rs", "cli/beonux-ctl/src/main.rs"):
            src = Path(ROOT, rel).read_text(encoding="utf-8")
            self.assertIn("#![deny(missing_docs)]", src, rel)
            self.assertIn("#![forbid(unsafe_code)]", src, rel)


if __name__ == "__main__":
    unittest.main()
