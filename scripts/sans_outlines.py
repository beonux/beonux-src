"""Optical drawings for Beonux Sans, in the coordinate system of each Inter master."""
from copy import deepcopy
from math import sqrt

from fontTools.misc.roundTools import otRound
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.varLib.iup import iup_delta
from fontTools.varLib.models import VariationModel, supportScalar


def cut_width(height, small):
    """Set the horizontal design clearance before grid rounding."""
    inverse_phi = (sqrt(5) - 1) / 2
    return height * inverse_phi ** (5 if small else 6)


def fit_print_crossings(font):
    """Refit both inner terminals after interpolation onto a static print grid."""
    for name in ("X", "x"):
        glyph = font["glyf"][name]
        points = glyph.coordinates
        ux, height = points[3]
        lx, _ = points[4]
        for index in (-2, -1):
            _, y = points[index]
            edge = lx + (ux - lx) * y / height
            points[index] = otRound(edge + cut_width(height, False)), y
        glyph.recalcBounds(font["glyf"])


def signature(points, lower, caption):
    """Join three arms and cut the rising arm parallel to the descending stroke."""
    top, foot = (13, 17) if lower else (15, 19)
    height = points[3][1]
    # Each edge is x = origin + slope * y. Taking the terminals from the
    # current master retains the italic slant, the cap height and stroke contrast.
    def edge(bottom, upper):
        """Return the intercept and slope through two original stroke terminals."""
        x = points[bottom][0]
        return x, (points[upper][0] - x) / height

    fall_left, fall_right = edge(foot + 1, 3), edge(foot, 4)
    rise_left, rise_right = edge(0, top), edge(-1, top + 1)

    def meet(rise, fall, gap=0):
        """Find a junction between the two edges or a parallel cut at a given gap."""
        y = (fall[0] + gap - rise[0]) / (rise[1] - fall[1])
        return rise[0] + y * rise[1], y

    gap = cut_width(height, caption)
    # A slightly oblique finish repeats the angle at the crossing.
    y = height - .17 * (points[top + 1][0] - points[top][0])
    tip = (rise_left[0] + y * rise_left[1], y)
    return ([points[0], meet(rise_left, fall_left), points[3], points[4],
             points[foot], points[foot + 1], meet(rise_right, fall_left), points[-1]],
            [tip, points[top + 1], meet(rise_right, fall_right, gap),
             meet(rise_left, fall_right, gap)])


def optical_points(points, name, caption):
    """Refine apertures, the R leg, the numeral flag and the rounded-square dot."""
    points = list(points)
    xmin, xmax = min(x for x, y in points), max(x for x, y in points)
    ymin, ymax = min(y for x, y in points), max(y for x, y in points)
    width, height = xmax - xmin, ymax - ymin
    result = []
    for i, (x, y) in enumerate(points):
        u, v = (x - xmin) / width, (y - ymin) / height
        if name == "period":
            # Shift diagonal controls outwards while retaining four cardinal extrema.
            x += width * .12 * (u - .5) * (1 - abs(2*u - 1))
            y += height * .12 * (v - .5) * (1 - abs(2*v - 1))
        elif name == "e":
            aperture = max(0, 1 - abs(v - .25) / .20) * max(0, (u - .60) / .40)
            x -= width * (.10 if caption else .065) * aperture
            y -= height * .028 * aperture
        elif name == "a":
            terminal = max(0, 1 - abs(v - .73) / .20) * max(0, (.39 - u) / .39)
            x += width * (.066 if caption else .040) * terminal
        elif name == "R" and i == len(points) - 4:
            y += min(height * .055, .34 * abs(points[-1][0] - x))
        elif name == "G.1" and i == len(points) - 4:
            x += width * .032
        elif name == "one" and i == 5:
            y += .20 * abs(points[6][1] - y)
        result.append((x, y))
    return result


def draw_variable(font, name, caption=False):
    """Rebuild the changed outline at every gvar peak and interpolate matching points."""
    glyf = font["glyf"]
    source, control = glyf._getCoordinatesAndControls(name, font["hmtx"].metrics, None)
    tuples = font["gvar"].variations[name]
    locations = [{}] + [{axis: support[1] for axis, support in item.axes.items()} for item in tuples]
    supports = [(t.axes, GlyphCoordinates(iup_delta(t.coordinates, source, control.endPts)
                if None in t.coordinates else t.coordinates)) for t in tuples]
    masters = []
    for location in locations:
        coords = source.copy()
        for support, delta in supports:
            scalar = supportScalar(location, support)
            if scalar:
                coords += delta * scalar
        if name in {"X", "x"}:
            contours = signature(coords[:-4], name == "x", caption)
            new_points = [p for contour in contours for p in contour]
            if not location:
                pen = TTGlyphPen(None)
                for contour in contours:
                    pen.moveTo(contour[0])
                    for point in contour[1:]:
                        pen.lineTo(point)
                    pen.closePath()
                glyf[name] = pen.glyph()
        else:
            new_points = optical_points(coords[:-4], name, caption)
        drawn = GlyphCoordinates(new_points + list(coords[-4:]))
        drawn.toInt()
        masters.append(drawn)
    glyf[name].coordinates = GlyphCoordinates(masters[0][:-4])
    glyf[name].recalcBounds(glyf)
    model = VariationModel(locations)
    deltas = model.getDeltas(masters)
    font["gvar"].variations[name] = [TupleVariation(s, list(d)) for s, d in zip(model.supports[1:], deltas[1:])]


def preserve_script_forms(font):
    """Keep Greek, Cyrillic and Roman numeral composites on the original connected skeleton."""
    glyf, variations = font["glyf"], font["gvar"].variations
    backups = {"X": "Chi", "x": "uni0445"}
    for original, backup in backups.items():
        glyf[backup] = deepcopy(glyf[original])
        variations[backup] = deepcopy(variations[original])
    for name in font.getGlyphOrder():
        if name.startswith(("uni04", "roman", "uni217")):
            for component in getattr(glyf[name], "components", ()):
                component.glyphName = backups.get(component.glyphName, component.glyphName)


def complete_digraph(font):
    """Complete the Croatian uppercase/titlecase/lowercase DŽ family at U+01C4."""
    font.ensureDecompiled()
    base, new = "uni01F1", "uni01C4"
    glyf = font["glyf"]
    order = font.getGlyphOrder().copy()
    glyph = deepcopy(glyf[base])
    assert glyph.components[1].glyphName == "Z"
    glyph.components[1].glyphName = font.getBestCmap()[ord("Ž")]
    glyf[new] = glyph
    font.setGlyphOrder(order + [new])
    font["gvar"].variations[new] = deepcopy(font["gvar"].variations[base])
    font["hmtx"][new] = font["hmtx"][base]
    for field in ("AdvWidthMap", "LsbMap", "RsbMap"):
        mapping = getattr(font["HVAR"].table, field)
        if mapping:
            mapping.mapping[new] = mapping.mapping[base]
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[0x01C4] = new
    glyph.recalcBounds(glyf)


def fit_companion(font, compact):
    """Set script-specific sidebearings and shorten the interior spans of broad Latin letters."""
    from unicodedata import category, name as unicode_name
    glyf, metrics = font["glyf"], font["hmtx"]
    changes = {}
    for cp, glyph in font.getBestCmap().items():
        char = chr(cp)
        if "LATIN" not in unicode_name(char, "") or not category(char).startswith("L"):
            continue
        base = glyf[glyph]
        advance, lsb = metrics[glyph]
        # Preserve a right bearing even on the heaviest weights; omit negative bearings.
        room = max(0, advance - base.xMax)
        changes[glyph] = -min(otRound(room * .30), 42) if compact else 24
    for glyph in ("space", "uni00A0"):
        if glyph in metrics.metrics:
            changes[glyph] = -40 if compact else 12
    for glyph, delta in changes.items():
        advance, bearing = metrics[glyph]
        metrics[glyph] = advance + delta, bearing
    if compact:
        # Close space between uprights while preserving the outside stem widths.
        for glyph in ("M", "W", "m", "w"):
            g = glyf[glyph]
            advance, bearing = metrics[glyph]
            left, right = g.xMin, g.xMax
            inset = .21 * (right-left)
            reduction = otRound(.10 * (right-left))
            for i, (x, y) in enumerate(g.coordinates):
                fraction = min(1, max(0, (x-left-inset) / (right-left-2*inset)))
                g.coordinates[i] = x - otRound(reduction*fraction), y
            g.recalcBounds(glyf)
            metrics[glyph] = advance - reduction, bearing
            for composite in changes:
                parts = getattr(glyf[composite], "components", [])
                if parts and parts[0].glyphName == glyph:
                    metrics[composite] = metrics[glyph]
                    for mark in parts[1:]:
                        if hasattr(mark, "x"):
                            mark.x -= reduction // 2
