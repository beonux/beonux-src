#!/usr/bin/env python3
"""Build the Beonux Sans text family from the OFL-licensed Inter 4.1 masters."""
import argparse
from hashlib import sha256
from copy import deepcopy

from type_proportions import script_metrics
from sans_outlines import complete_digraph, draw_variable, fit_companion, fit_print_crossings, preserve_script_forms
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SOURCES = {
    "Regular": ("InterVariable.woff2", "693b77d4f32ee9b8bfc995589b5fad5e99adf2832738661f5402f9978429a8e3"),
    "Italic": ("InterVariable-Italic.woff2", "e564f652916db6c139570fefb9524a77c4d48f30c92928de9db19b6b5c7a262a"),
}


def set_names(font, style, family="Beonux Sans"):
    """Keep upstream authorship, feature names and copyright alongside the new family identity."""
    full = family if style == "Regular" else f"{family} {style}"
    postscript = family.replace(" ", "") + "-" + style.replace(" ", "")
    labels = {1: family, 2: style, 3: postscript + "-0.0.1", 4: full, 5: "Version 0.0.1",
              6: postscript, 16: family, 17: style, 25: postscript.replace("-", "")}
    for record in font["name"].names:
        if record.nameID in labels:
            record.string = labels[record.nameID].encode(record.getEncoding())
        elif record.nameID >= 256 and "Inter" in record.toUnicode():
            record.string = record.toUnicode().replace("InterVariable", family.replace(" ", "")).encode(record.getEncoding())


def select_letterforms(font):
    """Use the master's tailed l and spurred G, including their accented forms."""
    substitutions = font["GSUB"].table
    alternates = {}
    for feature in substitutions.FeatureList.FeatureRecord:
        if feature.FeatureTag in {"cv05", "cv10"}:
            for index in feature.Feature.LookupListIndex:
                for table in substitutions.LookupList.Lookup[index].SubTable:
                    alternates.update(table.mapping)
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap = {code: alternates.get(name, name) for code, name in table.cmap.items()}


def build(masters, output):
    """Preserve both variable axes and issue optical-size-specific cuts for print."""
    output.mkdir(parents=True, exist_ok=True)
    for style, (filename, digest) in SOURCES.items():
        source = masters / filename
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Expected the pinned Inter 4.1 {style} master: {source}")
        font = TTFont(source, recalcTimestamp=False)
        font.flavor = None
        script_metrics(font)
        complete_digraph(font)
        preserve_script_forms(font)
        select_letterforms(font)
        caption = deepcopy(font)
        for face, small in ((font, False), (caption, True)):
            for glyph in ("X", "x", "R", "e", "a", "G.1", "one", "period"):
                draw_variable(face, glyph, small)
        for role in ("Caption", "Compact"):
            companion = instantiateVariableFont(caption, {"opsz": 14}, inplace=False)
            fit_companion(companion, role == "Compact")
            set_names(companion, style, "Beonux Sans " + role)
            suffix = "-italic" if style == "Italic" else ""
            stem = "beonux-sans-" + role.lower() + suffix
            companion.recalcTimestamp = False
            companion.save(output / (stem + ".ttf"))
            companion.flavor = "woff2"
            companion.save(output / (stem + ".woff2"))
        set_names(font, style)
        filename = "beonux-sans" if style == "Regular" else "beonux-sans-italic"
        font.save(output / (filename + ".ttf"))
        cuts = [(style, 400, 14), ("Bold " + style if style == "Italic" else "Bold", 700, 14)]
        if style == "Regular":
            cuts.append(("SemiBold", 600, 32))
        for name, weight, size in cuts:
            cut = instantiateVariableFont(font, {"wght": weight, "opsz": size}, inplace=False)
            fit_print_crossings(cut)
            cut.recalcTimestamp = False
            set_names(cut, name)
            cut.save(output / ("BeonuxSans-" + name.replace(" ", "") + ".ttf"))
        font.flavor = "woff2"
        font.save(output / (filename + ".woff2"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("masters", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.masters, args.output)
