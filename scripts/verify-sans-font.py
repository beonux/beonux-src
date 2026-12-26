#!/usr/bin/env python3
"""Check Beonux's case drawings, interpolation and shaping against the pinned masters."""
import argparse
import csv
import json
import subprocess
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen


def shape(path, text, axes, features="kern"):
    """Shape real text with the requested user coordinates, ignoring source cluster numbering."""
    return json.loads(subprocess.check_output(["hb-shape", str(path), text, "--no-clusters",
                      "--output-format=json", "--variations=" + axes, "--features=" + features], text=True))


def verify(masters, built):
    """Test both cases and accents at all weight extremes and optical endpoints."""
    cases = ("BEONUX", "Beonux", "beonux", "XENON", "Xenon", "xenon", "LINUX", "Linux", "linux",
             "ẊÉNON", "Ẋénon", "ẋénon", "Ẍ", "ẍ", "Ǆ", "ǅ", "ǆ", "Ǉǈǉ", "Ǌǋǌ", "Ǳǲǳ",
             "AXA", "Xe", "xylophone", "IJsselmeer", "İstanbul")
    checks = 0
    for italic in (False, True):
        source_file = masters / ("InterVariable-Italic.woff2" if italic else "InterVariable.woff2")
        source = TTFont(source_file)
        for role in ("", "-caption", "-compact"):
            path = built / ("beonux-sans" + role + ("-italic" if italic else "") + ".ttf")
            font = TTFont(path)
            assert font.getBestCmap()[ord("×")] == "multiply"
            for weight in (100, 400, 600, 900):
                for size in ((14,) if role else (14, 23, 32)):
                    axes = f"wght={weight},opsz={size}"
                    gs = font.getGlyphSet(location={"wght": weight, **({} if role else {"opsz": size})})
                    for glyph in ("X", "x"):
                        pen = RecordingPen()
                        gs[glyph].draw(pen)
                        contours = []
                        for op, args in pen.value:
                            if op == "moveTo":
                                contours.append([])
                            if op in ("moveTo", "lineTo"):
                                contours[-1].append(args[0])
                        assert [len(c) for c in contours] == [8, 4], (path, axes, glyph)
                        # Both ends of the lifted arm must clear the right edge of the diagonal.
                        main, arm = contours
                        upper, lower = main[3], main[4]
                        for x, y in arm[-2:]:
                            edge = lower[0] + (upper[0]-lower[0]) * y/upper[1]
                            assert x - edge > 30, (path, axes, glyph, x-edge)
                    for word in cases:
                        normal = shape(path, word, axes)
                        assert normal == shape(path, unicodedata.normalize("NFD", word), axes), (path, axes, word)
                        assert all(g["g"] != ".notdef" for g in normal)
                    widths = {sum(g["ax"] for g in shape(path, s, axes, "tnum")) for s in ("11:11", "20:08", "88:88")}
                    assert len(widths) == 1, (path, axes, widths)
                    # Shared components must not turn a Greek or Cyrillic letter into the Latin signature.
                    ref = source.getGlyphSet(location={"wght": weight, "opsz": size})
                    for char in "ΧХх×":
                        glyph = font.getBestCmap()[ord(char)]
                        a, b = DecomposingRecordingPen(gs), DecomposingRecordingPen(ref)
                        gs[glyph].draw(a)
                        ref[glyph].draw(b)
                        assert len(a.value) == len(b.value)
                        for (u, pa), (v, pb) in zip(a.value, b.value):
                            assert u == v and len(pa) == len(pb)
                            assert all(abs(i-j) <= 1.1 for aa,bb in zip(pa,pb) for i,j in zip(aa,bb)), (path, char, axes)
                    checks += 1
    print(f"{checks} style, weight and optical-size combinations passed")
    standard = built / "beonux-sans.ttf"
    compact = built / "beonux-sans-compact.ttf"
    units = TTFont(standard)["head"].unitsPerEm
    fits = [0, 0]
    labels = Path(__file__).resolve().parents[1] / "docs/typography-labels.tsv"
    with labels.open() as source:
        for row in csv.DictReader(source, delimiter="\t"):
            widths = [sum(g["ax"] for g in shape(face, row["label"], "wght=500,opsz=14"))
                      * 14 / units for face in (standard, compact)]
            assert widths[1] < widths[0], (row, widths)
            for index, width in enumerate(widths):
                fits[index] += width <= 144
            print(f"{row['locale']} {row['label']}: {widths[0]:.1f} → {widths[1]:.1f} px")
    print(f"Single-line fit at 144 px: Sans {fits[0]}, Compact {fits[1]}")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("masters", type=Path)
    parser.add_argument("built", type=Path)
    args = parser.parse_args()
    verify(args.masters, args.built)
