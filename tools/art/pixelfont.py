"""Build 'Fractured Pixel', an original 5x7 pixel TTF font, with fontTools.

Each glyph is a grid of pixels (rows top -> bottom). Every horizontal run of pixels becomes a
rectangle contour (vertically merged when possible), so FreeType renders crisp pixel edges.
Unit system: 1 pixel = 100 font units, upem = 1000 -> use font sizes 10/20/30/40 for 1x/2x/3x/4x.
"""
from __future__ import annotations

import os

GLYPHS: dict[str, str] = {
    " ": "",
    "!": "1/1/1/1/1/0/1",
    '"': "101/101",
    "#": "01010/01010/11111/01010/11111/01010/01010",
    "$": "00100/01111/10100/01110/00101/11110/00100",
    "%": "11001/11010/00010/00100/01000/01011/10011",
    "&": "01100/10010/10100/01000/10101/10010/01101",
    "'": "1/1",
    "(": "01/10/10/10/10/10/01",
    ")": "10/01/01/01/01/01/10",
    "*": "00000/10101/01110/11111/01110/10101/00000",
    "+": "00000/00100/00100/11111/00100/00100/00000",
    ",": "00000/00000/00000/00000/00000/00001/00001/00010",
    "-": "00000/00000/00000/11111/00000/00000/00000",
    ".": "0/0/0/0/0/0/1",
    "/": "00001/00001/00010/00100/01000/10000/10000",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00010/00100/01000/11111",
    "3": "11110/00001/00001/01110/00001/00001/11110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/11110/00001/00001/10001/01110",
    "6": "00110/01000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00010/01100",
    ":": "0/0/1/0/0/1/0",
    ";": "0/0/1/0/0/1/0/1",
    "<": "00010/00100/01000/10000/01000/00100/00010",
    "=": "00000/00000/11111/00000/11111/00000/00000",
    ">": "01000/00100/00010/00001/00010/00100/01000",
    "?": "01110/10001/00001/00010/00100/00000/00100",
    "@": "01110/10001/10111/10101/10111/10000/01110",
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01110/10001/10000/10000/10000/10001/01110",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01110/10001/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "11111/00100/00100/00100/00100/00100/11111",
    "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "[": "011/010/010/010/010/010/011",
    "\\": "10000/10000/01000/00100/00010/00001/00001",
    "]": "110/010/010/010/010/010/110",
    "^": "00100/01010/10001",
    "_": "00000/00000/00000/00000/00000/00000/00000/11111",
    "`": "10/01",
    "a": "00000/00000/01110/00001/01111/10001/01111",
    "b": "10000/10000/11110/10001/10001/10001/11110",
    "c": "00000/00000/01110/10000/10000/10001/01110",
    "d": "00001/00001/01111/10001/10001/10001/01111",
    "e": "00000/00000/01110/10001/11111/10000/01110",
    "f": "00110/01001/01000/11100/01000/01000/01000",
    "g": "00000/00000/01111/10001/10001/01111/00001/01110",
    "h": "10000/10000/11110/10001/10001/10001/10001",
    "i": "00100/00000/01100/00100/00100/00100/01110",
    "j": "00010/00000/00110/00010/00010/00010/00010/10010/01100",
    "k": "10000/10000/10010/10100/11000/10100/10010",
    "l": "01100/00100/00100/00100/00100/00100/01110",
    "m": "00000/00000/11010/10101/10101/10101/10101",
    "n": "00000/00000/11110/10001/10001/10001/10001",
    "o": "00000/00000/01110/10001/10001/10001/01110",
    "p": "00000/00000/11110/10001/10001/11110/10000/10000",
    "q": "00000/00000/01111/10001/10001/01111/00001/00001",
    "r": "00000/00000/10110/11001/10000/10000/10000",
    "s": "00000/00000/01111/10000/01110/00001/11110",
    "t": "01000/01000/11100/01000/01000/01001/00110",
    "u": "00000/00000/10001/10001/10001/10011/01101",
    "v": "00000/00000/10001/10001/10001/01010/00100",
    "w": "00000/00000/10001/10001/10101/10101/01010",
    "x": "00000/00000/10001/01010/00100/01010/10001",
    "y": "00000/00000/10001/10001/10001/01111/00001/01110",
    "z": "00000/00000/11111/00010/00100/01000/11111",
    "{": "001/010/010/100/010/010/001",
    "|": "1/1/1/1/1/1/1",
    "}": "100/010/010/001/010/010/100",
    "~": "00000/00000/01000/10101/00010/00000/00000",
    # a few useful extras
    "\u2022": "0/0/01110/01110/01110/0/0",      # bullet
    "\u25c6": "00100/01110/11111/01110/00100",   # diamond
    "\u2190": "00000/00100/01000/11111/01000/00100/00000",  # left arrow
    "\u2192": "00000/00100/00010/11111/00010/00100/00000",  # right arrow
    "\u2191": "00100/01110/10101/00100/00100/00100/00100",  # up arrow
    "\u2193": "00100/00100/00100/00100/10101/01110/00100",  # down arrow
    "\u2665": "00000/01010/11111/11111/01110/00100/00000",  # heart
    "\u2716": "00000/10001/01010/00100/01010/10001/00000",  # x
    "\u2713": "00000/00001/00011/10110/11100/01000/00000",  # check
    "\u00d7": "00000/00000/10001/01010/00100/01010/10001/00000",  # multiply
}

PX = 100  # font units per pixel


def _parse(rows: str) -> list[str]:
    if not rows:
        return []
    g = rows.split("/")
    wmax = max(len(r) for r in g)
    return [r.ljust(wmax, "0") for r in g]


def _runs(rows: list[str]):
    """Yield (x0, x1, r0, r1) rectangles for horizontal runs, vertically merged.

    Every run is kept: runs with the same column span that are not vertically
    contiguous (e.g. the top and bottom bars of 'E') become separate rectangles.
    """
    rects: list[list[int]] = []            # [x0, x1, r0, r1]
    open_by_key: dict[tuple[int, int], int] = {}
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            if row[c] == "1":
                c0 = c
                while c < len(row) and row[c] == "1":
                    c += 1
                key = (c0, c)
                idx = open_by_key.get(key)
                if idx is not None and rects[idx][3] == r - 1:
                    rects[idx][3] = r
                else:
                    open_by_key[key] = len(rects)
                    rects.append([c0, c, r, r])
            else:
                c += 1
    for x0, x1, r0, r1 in rects:
        yield x0, x1, r0, r1


def build_font(path: str) -> str:
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    fb = FontBuilder(1000, isTTF=True)
    glyph_order = [".notdef"]
    cmap: dict[int, str] = {}
    glyphs = {}
    metrics = {}

    # .notdef: hollow box
    pen = TTGlyphPen(None)
    for (x0, y0, x1, y1) in ((100, 0, 500, 700), (200, 100, 400, 600)):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if (x1 - x0) < 250:  # inner contour counter-clockwise
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()
    glyphs[".notdef"] = pen.glyph()
    metrics[".notdef"] = (600, 100)

    for ch, rows_s in GLYPHS.items():
        rows = _parse(rows_s)
        name = "uni%04X" % ord(ch)
        glyph_order.append(name)
        cmap[ord(ch)] = name
        pen = TTGlyphPen(None)
        if not rows or not any("1" in r for r in rows):
            glyphs[name] = pen.glyph()
            metrics[name] = (400 if ch == " " else 300, 0)
            continue
        wmax = len(rows[0])
        ink_cols = [c for c in range(wmax) if any(r[c] == "1" for r in rows)]
        cmin, cmax = min(ink_cols), max(ink_cols)
        for (x0, x1, r0, r1) in _runs(rows):
            X0 = (x0 - cmin + 1) * PX
            X1 = (x1 - cmin + 1) * PX
            Y1 = 700 - r0 * PX
            Y0 = 700 - (r1 + 1) * PX
            # clockwise outer contour (y up)
            pts = [(X0, Y0), (X0, Y1), (X1, Y1), (X1, Y0)]
            pen.moveTo(pts[0])
            for p in pts[1:]:
                pen.lineTo(p)
            pen.closePath()
        glyphs[name] = pen.glyph()
        adv = (cmax - cmin + 1 + 1) * PX
        metrics[name] = (adv, PX)

    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=800, descent=-200, lineGap=0)
    fb.setupNameTable({
        "familyName": "Fractured Pixel",
        "styleName": "Regular",
        "uniqueFontIdentifier": "FracturedPixel-Regular-1.0",
        "fullName": "Fractured Pixel Regular",
        "version": "Version 1.0",
        "psName": "FracturedPixel-Regular",
        "copyright": "Original pixel font generated procedurally for FRACTURED TIME.",
    })
    fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, sTypoLineGap=0, usWinAscent=800, usWinDescent=200,
                sxHeight=500, sCapHeight=700, usWeightClass=400, usWidthClass=5, fsType=0, achVendID="FRCT")
    fb.setupPost(isFixedPitch=0)
    fb.setupMaxp()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fb.save(path)
    return path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                       "art_library", "UI", "Fonts", "FracturedPixel.ttf")
    p = build_font(out)
    print("font written", p, os.path.getsize(p), "bytes")
