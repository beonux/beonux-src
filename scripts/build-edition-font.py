#!/usr/bin/env python3
"""Build the Beonux Edition display family from the packaged Beonux Display master."""
import argparse
import math
import unicodedata
from copy import deepcopy
from pathlib import Path

from type_proportions import script_metrics

from fontTools import agl, varLib
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, SourceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
FONT_ROOT = ROOT / "mkosi.extra/usr/share/fonts"
MASTER = FONT_ROOT / "beonux-display/beonux-display-variable.ttf"
FAMILY = "Beonux Edition"
STYLES = {300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}
ACCENTS = {"\u0300": "gravecomb", "\u0301": "acutecomb", "\u0302": "circumflexcomb",
           "\u0308": "dieresiscomb", "\u0327": "cedillacomb"}
LETTERS = "ÀÁÂÄÇÈÉÊËÌÍÎÏÒÓÔÖÙÚÛÜÝŸàáâäçèéêëìíîïòóôöùúûüýÿ"


def stroke(pen, start, end, radius):
    """A round-ended monoline, with quadratic quarter circles at both terminals."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    ux, uy = (dx / length, dy / length) if length else (1, 0)
    def point(origin, along, across):
        """Convert stroke-local coordinates to integral font units."""
        return (round(origin[0] + radius * (along * ux - across * uy)),
                round(origin[1] + radius * (along * uy + across * ux)))
    pen.moveTo(point(start, 0, 1))
    pen.lineTo(point(end, 0, 1))
    pen.qCurveTo(point(end, 1, 1), point(end, 1, 0))
    pen.qCurveTo(point(end, 1, -1), point(end, 0, -1))
    pen.lineTo(point(start, 0, -1))
    pen.qCurveTo(point(start, -1, -1), point(start, -1, 0))
    pen.qCurveTo(point(start, -1, 1), point(start, 0, 1))
    pen.closePath()


def edition_master(original, weight):
    """Construct one compatible master, retaining the original Latin outlines."""
    font = instantiateVariableFont(original, {"wght": weight}, inplace=False)
    glyphs, metrics = font["glyf"], font["hmtx"]
    cmap = font.getBestCmap().copy()
    radius = (glyphs["period"].xMax - glyphs["period"].xMin) / 2
    order = list(font.getGlyphOrder())

    def add(name, pen, advance, char=None):
        """Register the outline, horizontal metrics and optional Unicode mapping."""
        glyph = pen.glyph()
        glyphs[name] = glyph
        glyph.recalcBounds(glyphs)
        metrics[name] = (advance, getattr(glyph, "xMin", 0))
        if name not in order:
            order.append(name)
        if char:
            cmap[ord(char)] = name

    def component(pen, name, x=0, y=0, scale=1):
        """Reuse a master glyph with horizontal scaling and an accent offset."""
        pen.addComponent(name, (scale, 0, 0, 1, x, y))

    def lines(pen, vertices, rad):
        """Connect a sequence of optical drawing points with round terminals."""
        for a, b in zip(vertices, vertices[1:]):
            stroke(pen, a, b, rad)

    for char, name in ACCENTS.items():
        pen = TTGlyphPen(glyphs)
        if name == "dieresiscomb":
            for x in (-90, 90):
                stroke(pen, (x, 44), (x, 44), radius * .79)
        else:
            path = {"acutecomb": [(-52, 20), (49, 104)], "gravecomb": [(-49, 104), (52, 20)],
                    "circumflexcomb": [(-108, 18), (0, 100), (108, 18)],
                    "cedillacomb": [(13, 0), (-36, -60), (41, -79), (36, -125), (-43, -153)]}[name]
            lines(pen, path, radius * .70)
        add(name, pen, 0, char)

    # Keep the original i stem; an accent replaces its dot.
    dotless = deepcopy(glyphs["i"])
    stop = dotless.endPtsOfContours[0] + 1
    dotless.coordinates = GlyphCoordinates(dotless.coordinates[:stop])
    dotless.flags = dotless.flags[:stop]
    dotless.endPtsOfContours = [stop - 1]
    dotless.numberOfContours = 1
    glyphs["dotlessi"] = dotless
    metrics["dotlessi"] = metrics["i"]
    order.append("dotlessi")
    cmap[0x131] = "dotlessi"

    for char in LETTERS:
        letter, accent = unicodedata.normalize("NFD", char)
        base = "dotlessi" if letter == "i" else letter
        box = glyphs[base]
        box.recalcBounds(glyphs)
        x = round((box.xMin + box.xMax) / 2)
        y = box.yMin + 14 if accent == "\u0327" else box.yMax + 66
        pen = TTGlyphPen(glyphs)
        component(pen, base)
        component(pen, ACCENTS[accent], x, y)
        add(agl.UV2AGL[ord(char)], pen, metrics[letter][0], char)

    # Share a single upright between the bowl and the E in the French ligatures.
    for char, bowl, arm in [("Œ", "O", "E"), ("œ", "o", "e")]:
        pen = TTGlyphPen(glyphs)
        component(pen, bowl, scale=.76)
        offset = round(.76 * glyphs[bowl].xMax - .70 * glyphs[arm].xMin - radius)
        component(pen, arm, offset, scale=.70)
        add(agl.UV2AGL[ord(char)], pen, round(offset + .70 * metrics[arm][0]), char)

    # A short diagonal exit through the bowl distinguishes the Edition Q.
    pen = TTGlyphPen(glyphs)
    glyphs["O"].draw(pen, glyphs)
    stroke(pen, (515, 175), (777, -72), radius * .84)
    add("Q", pen, 876)
    for char, direction in [("«", -1), ("»", 1)]:
        pen = TTGlyphPen(glyphs)
        for x in (157, 321):
            lines(pen, [(x-direction*43, 402), (x+direction*55, 262),
                        (x-direction*43, 122)], radius * .78)
        add(agl.UV2AGL[ord(char)], pen, 476, char)
    for char, width in [("\u00a0", metrics["space"][0]), ("\u202f", 175)]:
        add("uni%04X" % ord(char), TTGlyphPen(glyphs), width, char)
    font.setGlyphOrder(order)
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap = dict(cmap)
    return font


def build(output):
    """Interpolate the five masters and write both release formats."""
    original = TTFont(MASTER, recalcTimestamp=False)
    script_metrics(original)
    design = DesignSpaceDocument()
    axis = AxisDescriptor()
    axis.name, axis.tag = "Weight", "wght"
    axis.minimum, axis.default, axis.maximum = 300, 400, 700
    design.addAxis(axis)
    for weight, style in STYLES.items():
        source = SourceDescriptor()
        source.name, source.familyName, source.styleName = style, FAMILY, style
        source.location = {"Weight": weight}
        source.font = edition_master(original, weight)
        design.addSource(source)
        design.addInstanceDescriptor(name=style, familyName=FAMILY, styleName=style, location={"Weight": weight})
    font, _, _ = varLib.build(design)
    font.recalcTimestamp = False
    names = font["name"]
    for record in names.names:
        if record.nameID in {1, 2, 3, 4, 6, 16, 17, 25}:
            value = {1: FAMILY, 2: "Regular", 3: "BeonuxEdition-Regular-0.0.1", 4: FAMILY,
                     6: "BeonuxEdition-Regular", 16: FAMILY, 17: "Regular", 25: "BeonuxEdition"}[record.nameID]
            record.string = value.encode(record.getEncoding())
    ccmp = []
    for char in LETTERS:
        letter, accent = unicodedata.normalize("NFD", char)
        ccmp.append(f"sub {letter} {ACCENTS[accent]} by {agl.UV2AGL[ord(char)]};")
    features = "languagesystem DFLT dflt; languagesystem latn dflt;\n"
    features += "feature ccmp { " + " ".join(ccmp) + " } ccmp;\n"
    features += """@A = [A Agrave Aacute Acircumflex Adieresis];
@round = [a agrave aacute acircumflex adieresis c ccedilla e egrave eacute ecircumflex edieresis o ograve oacute ocircumflex odieresis];
feature kern {
  pos @A [V W Y] -52; pos [V W Y] @A -50; pos [T V W Y] @round -38;
  pos F @round -22; pos L [T V W Y] -44; pos P @A -28;
  pos [T V W Y] [period comma] -50;
} kern;"""
    addOpenTypeFeaturesFromString(font, features)
    font["OS/2"].usWinAscent = max(1020, font["OS/2"].usWinAscent)
    font["OS/2"].usWinDescent = max(320, font["OS/2"].usWinDescent)
    output.mkdir(parents=True, exist_ok=True)
    font.save(output / "beonux-edition.ttf")
    print_face = instantiateVariableFont(font, {"wght": 600}, inplace=False, updateFontNames=False)
    print_face.recalcTimestamp = False
    for record in print_face["name"].names:
        value = {1: FAMILY + " SemiBold", 2: "Regular", 3: "BeonuxEdition-SemiBold-0.0.1", 4: FAMILY + " SemiBold",
                 6: "BeonuxEdition-SemiBold", 16: FAMILY, 17: "SemiBold"}.get(record.nameID)
        if value:
            record.string = value.encode(record.getEncoding())
    print_face.save(output / "BeonuxEdition-SemiBold.ttf")
    font.flavor = "woff2"
    font.save(output / "beonux-edition.woff2")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
