"""Draw box lines and block elements so they join from one terminal cell to the next."""
import unicodedata

from fontTools.pens.ttGlyphPen import TTGlyphPen

LIGHT, HEAVY = 130, 260
QUADRANTS = ("c", "d", "a", "acd", "ad", "abc", "abd", "b", "bc", "bcd")
SIDES = {"LEFT": "l", "RIGHT": "r", "UP": "u", "DOWN": "d", "HORIZONTAL": "lr", "VERTICAL": "ud"}


def bars(rectangles):
    """Turn rectangles into one glyph."""
    pen = TTGlyphPen(None)
    for x0, y0, x1, y1 in rectangles:
        pen.moveTo((round(x0), round(y0)))
        for point in ((x0, y1), (x1, y1), (x1, y0)):
            pen.lineTo(tuple(map(round, point)))
        pen.closePath()
    return pen.glyph()


def arms(name):
    """Read the weight of each arm from a character's Unicode name."""
    found, waiting, style = {}, [], None
    for word in name.removeprefix("BOX DRAWINGS ").replace(" AND ", " ").split():
        if word in ("LIGHT", "HEAVY", "SINGLE", "DOUBLE"):
            style = word
            for side in waiting:
                found[side] = word
            waiting = []
        elif word in SIDES:
            for side in SIDES[word]:
                if style:
                    found[side] = style
                else:
                    waiting.append(side)
    return found


def rail_offsets(style):
    """Place one rail for a single line and two for a double one."""
    return (-LIGHT, LIGHT) if style == "DOUBLE" else (0,)


def rail_start(side, offset, sides):
    """Say how far a rail runs past the centre so that corners meet squarely."""
    half = LIGHT / 2
    first, second = ("d", "u") if side in "lr" else ("l", "r")
    opposite = {"l": "r", "r": "l", "u": "d", "d": "u"}[side]
    crossing = [sides[s] for s in (first, second) if s in sides]
    if not crossing:
        return 0
    if "DOUBLE" not in crossing:
        return max(HEAVY / 2 if style == "HEAVY" else half for style in crossing)
    if not offset:
        if opposite in sides:
            return 0
        return half - LIGHT if len(crossing) == 2 else LIGHT + half
    near = first if offset < 0 else second
    if near in sides:
        return half - LIGHT
    return LIGHT + half


def line_glyph(name, width, top, foot):
    """Draw the arms of one line character from the centre to the cell edges."""
    cx, cy, sides, result = width / 2, (top + foot) / 2, arms(name), []
    for side, style in sides.items():
        thick = HEAVY / 2 if style == "HEAVY" else LIGHT / 2
        for offset in rail_offsets(style):
            back = rail_start(side, offset, sides)
            result.append({"l": (0, cy + offset - thick, cx + back, cy + offset + thick),
                           "r": (cx - back, cy + offset - thick, width, cy + offset + thick),
                           "u": (cx + offset - thick, cy - back, cx + offset + thick, top),
                           "d": (cx + offset - thick, foot, cx + offset + thick, cy + back)}[side])
    return bars(result)


def dashed_glyph(name, width, top, foot):
    """Draw dashes that repeat evenly across cells."""
    count = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[name.split()[3]]
    half = (HEAVY if "HEAVY" in name else LIGHT) / 2
    if "HORIZONTAL" in name:
        step, cy = width / count, (top + foot) / 2
        return bars([(i * step + step * .2, cy - half, (i + 1) * step - step * .2, cy + half) for i in range(count)])
    step, cx = (top - foot) / count, width / 2
    return bars([(cx - half, foot + i * step + step * .2, cx + half, foot + (i + 1) * step - step * .2)
                 for i in range(count)])


def arc_glyph(name, width, top, foot):
    """Draw a rounded corner with a quadratic curve."""
    x_side, y_side = (width if "RIGHT" in name else 0), (top if "UP" in name else foot)
    cx, cy, half = width / 2, (top + foot) / 2, LIGHT / 2
    sx, sy = (1 if x_side else -1), (1 if y_side == top else -1)
    radius = width / 2
    pen = TTGlyphPen(None)
    pen.moveTo((round(cx - sx * half), round(y_side)))
    pen.lineTo((round(cx - sx * half), round(cy + sy * radius)))
    pen.qCurveTo((round(cx - sx * half), round(cy - sy * half)), (round(x_side), round(cy - sy * half)))
    pen.lineTo((round(x_side), round(cy + sy * half)))
    pen.qCurveTo((round(cx + sx * half), round(cy + sy * half)), (round(cx + sx * half), round(cy + sy * radius)))
    pen.lineTo((round(cx + sx * half), round(y_side)))
    pen.closePath()
    return pen.glyph()


def diagonal_glyph(name, width, top, foot):
    """Draw one or both diagonals of the cell."""
    pen, half = TTGlyphPen(None), LIGHT / 2 * 1.2
    for rising in ([True, False] if "CROSS" in name else [name.startswith("BOX DRAWINGS LIGHT DIAGONAL UPPER RIGHT")]):
        y0, y1 = (foot, top) if rising else (top, foot)
        for index, point in enumerate(((-half, y0), (half, y0), (width + half, y1), (width - half, y1))):
            (pen.lineTo if index else pen.moveTo)(tuple(map(round, point)))
        pen.closePath()
    return pen.glyph()


def block_rectangles(code, width, top, foot):
    """Return the filled parts of a block element."""
    height, half, middle = top - foot, width / 2, (top + foot) / 2
    if code == 0x2580:
        return [(0, middle, width, top)]
    if 0x2581 <= code <= 0x2588:
        return [(0, foot, width, foot + height * (code - 0x2580) / 8)]
    if 0x2589 <= code <= 0x258F:
        return [(0, foot, width * (0x2590 - code) / 8, top)]
    if code in (0x2590, 0x2594, 0x2595):
        return [{0x2590: (half, foot, width, top), 0x2594: (0, top - height / 8, width, top),
                 0x2595: (width * 7 / 8, foot, width, top)}[code]]
    if code in (0x2591, 0x2592, 0x2593):
        side = {0x2591: .5, 0x2592: .7, 0x2593: .87}[code]
        w, h = width / 4, height / 8
        return [(i * w, foot + j * h, i * w + w * side, foot + j * h + h * side) for i in range(4) for j in range(8)]
    quarters = {"a": (0, middle, half, top), "b": (half, middle, width, top),
                "c": (0, foot, half, middle), "d": (half, foot, width, middle)}
    return [quarters[part] for part in QUADRANTS[code - 0x2596]]


def box_glyphs(width, top, foot):
    """Return every character from U+2500 to U+259F."""
    glyphs = {}
    for code in range(0x2500, 0x25A0):
        name = unicodedata.name(chr(code))
        if code >= 0x2580:
            glyphs[code] = bars(block_rectangles(code, width, top, foot))
        elif "DASH" in name:
            glyphs[code] = dashed_glyph(name, width, top, foot)
        elif "ARC" in name:
            glyphs[code] = arc_glyph(name, width, top, foot)
        elif "DIAGONAL" in name:
            glyphs[code] = diagonal_glyph(name, width, top, foot)
        else:
            glyphs[code] = line_glyph(name, width, top, foot)
    return glyphs
