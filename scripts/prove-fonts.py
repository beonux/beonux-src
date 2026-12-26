#!/usr/bin/env python3
"""Extract OpenType facts from release binaries and check them in the pinned Lean kernel."""
import argparse
import hashlib
import itertools
import re
import string
import subprocess
import tempfile
from pathlib import Path

from fontTools.misc.roundTools import otRound
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "mkosi.extra/usr/share/fonts"
FORMATS = {".otf", ".ttf", ".woff2", ".woff"}


def cut_points(font, name):
    """Measure both ends of the raised arm on the default and every outline variation peak."""
    locations = {()}
    if "gvar" in font:
        for item in font["gvar"].variations[name]:
            locations.add(tuple(sorted((axis, support[1]) for axis, support in item.axes.items())))
    for location in sorted(locations):
        glyphs = font.getGlyphSet(location=dict(location), normalized=True)
        pen = RecordingPen()
        glyphs[name].draw(pen)
        operations = [op for op, args in pen.value]
        if operations != ["moveTo"] + ["lineTo"]*7 + ["closePath", "moveTo"] + ["lineTo"]*3 + ["closePath"]:
            raise ValueError(f"Unexpected {name} contour topology at {location}")
        pts = [(otRound(args[0][0]), otRound(args[0][1])) for op, args in pen.value if args]
        ux, height = pts[3]
        lx, baseline = pts[4]
        if baseline != 0:
            raise ValueError(f"Unexpected {name} baseline at {location}")
        for x, y in pts[-2:]:
            # Signed horizontal clearance from the descending edge, multiplied by height.
            yield height, (x-lx)*height - (ux-lx)*y


def statements(path):
    """Read the actual script metrics, variation tags and Latin crossing geometry."""
    with TTFont(path, checkChecksums=2) as font:
        metrics = font["OS/2"]
        em = font["head"].unitsPerEm
        if "MVAR" in font:
            tags = {r.ValueTag for r in font["MVAR"].table.ValueRecord}
            if tags.intersection({"sbxs", "sbys", "spxs", "spys"}):
                raise ValueError(f"{path} varies the certified script size")
        values = [getattr(metrics, "y" + role + axis + "Size")
                  for role in ("Subscript", "Superscript") for axis in ("X", "Y")]
        for value in values:
            yield f"nearestGoldenMinor {em} {value}"
        cmap = font.getBestCmap()
        glyphs = font.getGlyphSet()
        names = [cmap[ord(c)] for c in string.ascii_letters]
        extents = []
        for name in names:
            pen = BoundsPen(glyphs)
            glyphs[name].draw(pen)
            x0, y0, x1, y1 = pen.bounds or (0, 0, 0, 0)
            extents.append((int(x1-x0), int(y1-y0), int(glyphs[name].width)))
        minima = [min(axis) for axis in zip(*extents)]
        yield f"latinCaseMetrics {len(set(names))} " + " ".join(map(str, minima))
        if "sans" in path.stem.lower():
            small = str(any(cut in path.stem.lower() for cut in ("caption", "compact"))).lower()
            for name in ("X", "x"):
                for height, numerator in cut_points(font, name):
                    if numerator <= 0:
                        raise ValueError(f"{path}: closed {name} crossing")
                    yield f"goldenCut {small} {height} {numerator}"


def prove(directories, certificate=None):
    """Require the core inventory, reject divergent copies and kernel-check the extracted examples."""
    required = {"beonux-edition.ttf", "beonux-display-variable.ttf"}
    required.update("beonux-display-" + w + ext for w, ext in itertools.product(
        ("light", "regular", "medium", "semibold", "bold"), (".otf", ".ttf")))
    required.update("beonux-sans" + role + slant + ".ttf" for role, slant in itertools.product(
        ("", "-caption", "-compact"), ("", "-italic")))
    paths = sorted({path for folder in directories for path in folder.rglob("*")
                    if path.name.lower().startswith("beonux") and path.suffix.lower() in FORMATS})
    missing = required - {p.name for p in paths}
    if missing:
        raise ValueError(f"Missing required release files: {sorted(missing)}")
    by_name, checks = {}, {}
    for path in paths:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if path.name in by_name and by_name[path.name] != digest:
            raise ValueError(f"Different bytes for the same release filename: {path}")
        by_name[path.name] = digest
        if digest in checks:
            continue
        checks[digest] = sorted(set(statements(path)))
    subprocess.run(["lake", "build", "BeonuxProofs.Typography"], cwd=ROOT/"proofs", check=True)
    with tempfile.TemporaryDirectory() as tmp:
        proof = Path(tmp)/"FontMeasurements.lean"
        lines = ["import BeonuxProofs.Typography", "open BeonuxProofs.Typography"]
        for filename, digest in sorted(by_name.items()):
            lines.append("-- " + re.sub(r"[^a-zA-Z0-9_.-]", "_", filename) + " " + digest)
            lines.extend("example : " + statement + " = true := by decide" for statement in checks[digest])
        proof.write_text("\n".join(lines) + "\n")
        subprocess.run(["lake", "env", "lean", str(proof)], cwd=ROOT/"proofs", check=True)
        if certificate:
            certificate.write_bytes(proof.read_bytes())
    print(f"Lean verified {len(paths)} distributed files, {len(checks)} distinct binaries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extra_font_directories", type=Path, nargs="*")
    parser.add_argument("--certificate", type=Path, help="Retain the kernel-checked Lean source with release-file digests.")
    args = parser.parse_args()
    prove([FONTS, *args.extra_font_directories], args.certificate)
