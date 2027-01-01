"""Name every music character by the outline drawn in its embedded font, never by its code."""
from __future__ import annotations

import io
from dataclasses import dataclass

#: name -> outline bounds (x0, y0, x1, y1) in 1/1000 em about the character's origin, and ink area
#: in 1/1000 em^2. The area is needed: a 3 and an 8 have the same bounds (the 6/8 of Mozart 29).
#: Read from the embedded Maestro / MaestroWide fonts and named by looking at each one drawn.
BANK: dict[str, tuple] = {
    "head_black": ((-0.1, -130, 342, 131, 67), (1, -132, 320, 126, 62), (0, -133, 358, 133, 74)),
    "head_half": ((0.2, -137, 353, 135, 35), (1, -134, 328, 132, 40), (0, -134, 358, 134, 39)),
    "head_whole": ((0, -137, 466, 137, 57), (1, -132, 421, 134, 60), (0, -134, 450, 134, 61)),
    "dot": ((31, -31, 135, 70, 8),),
    "flat": ((0, -158, 210, 433, 38),),
    "natural": ((-1, -375, 164, 381, 51),),
    "sharp": ((0, -338, 238, 344, 75),),
    "rest_whole": ((1, 107, 319, 251, 46),),
    "rest_half": ((0, 0, 318, 128, 41),),
    "rest_quarter": ((8, -359, 259, 387, 68),),
    "rest_8": ((0, -248, 265, 216, 37),),
    "rest_16": ((-2, -510, 329, 214, 69),),
    "rest_32": ((0, -506, 398, 467, 97),),
    "clef_g": ((-1, -690, 682, 1170, 347),),
    "clef_f": ((5, -586, 714, 250, 165),),
    "clef_f8": ((5, -916, 714, 250, 194),),
    "clef_c": ((1, -510, 655, 510, 335),),
    "flag8_down": ((0, -290, 284, 534, 35),),
    "flag8_up": ((1, -499, 259, 287, 32),),
    "flag16_down": ((0, -308, 321, 626, 60),),
    "flag16_up": ((0, -596, 295, 297, 62),),
    "flag_more_down": ((0, -388, 322, 167, 29),),
    "flag_more_up": ((0, -220, 296, 348, 30),),
    "tremolo1": ((-1, -1, 278, 276, 33),),
    "tremolo2": ((-1, -1, 278, 454, 67),),
    "digit2": ((-1, -247, 389, 249, 103),),
    "digit3": ((-1, -246, 373, 246, 102),),
    "digit4": ((8, -241, 405, 250, 85),),
    "time_common": ((4, -249, 418, 247, 82),),
    "dyn_f": ((-150, -193, 386, 450, 83),),
    "dyn_p": ((-126, -168, 380, 273, 81),),
    "dyn_sf": ((2, -193, 621, 450, 114),),
    "dyn_fp": ((-150, -193, 660, 450, 165),),
    "dyn_ff": ((-150, -193, 645, 450, 166),),
    "dyn_mfp": ((0, -195, 864, 451, 150),),
    "dyn_s": ((6, -25, 220, 282, 31),),
    "trill": ((6, -126, 491, 258, 64),),
    "trill_line": ((-62, 20, 334, 167, 27),),
    "heads_whole_pair": ((-442, -134, 450, 134, 122),),
    "brace": ((4, -834, 1785, 834, 1247),),
    "double_sharp": ((0, -124, 252, 129, 35),),
    "trill_natural": ((0, -247, 119, 253, 29),),
    "dyn_pp": ((-126, -168, 754, 273, 162),),
    "paren_open": ((0, -131, 94, 294, 10),),
    "paren_close": ((35, -131, 130, 294, 10),),
    "digit6": ((-2, -255, 375, 237, 102),),
    "digit8": ((1, -250, 376, 245, 93),),
    "time_cut": ((4, -412, 418, 375, 102),),
    "fermata": ((2, -22, 664, 377, 89),),
    "tenuto": ((0, 15, 286, 47, 9),),
}
TOLERANCE, AREA_TOLERANCE = 4.0, 2.5  # no two banked shapes are this close in both (tested)
MUSIC_FONTS = ("maestro", "engraver")


@dataclass(frozen=True)
class Glyph:
    name: str
    x: float
    y: float
    size: float
    font: str
    code: int
    bounds: tuple[float, float, float, float]

    @property
    def left(self) -> float:
        return self.x + self.bounds[0] * self.size / 1000

    @property
    def right(self) -> float:
        return self.x + self.bounds[2] * self.size / 1000

    @property
    def cy(self) -> float:
        return self.y - (self.bounds[1] + self.bounds[3]) / 2 * self.size / 1000


def name_of(bounds, area) -> str:
    """The banked name of an outline, or `unknown`: a shape nobody has named is never guessed."""
    best, gap = "unknown", TOLERANCE
    for name, shapes in BANK.items():
        for s in shapes:
            d = max(abs(a - b) for a, b in zip(bounds, s))
            if d <= gap and abs(area - s[4]) <= AREA_TOLERANCE:
                best, gap = name, d
    return best


class Fonts:
    """The embedded fonts of one document, and the outline of each character drawn."""

    def __init__(self, doc):
        self.doc, self._font, self._shape = doc, {}, {}

    def shape(self, xref: int, gid: int):
        key = (xref, gid)
        if key not in self._shape:
            from fontTools.pens.areaPen import AreaPen
            from fontTools.pens.boundsPen import BoundsPen
            if xref not in self._font:
                self._font[xref] = self._load(xref)
            glyphs, order, upem = self._font[xref]
            pen, ink = BoundsPen(glyphs), AreaPen(glyphs)
            glyphs[order[gid]].draw(pen)
            glyphs[order[gid]].draw(ink)
            self._shape[key] = pen.bounds and (tuple(v * 1000 / upem for v in pen.bounds),
                                               abs(ink.value) * 1000 / upem ** 2)
        return self._shape[key]

    def _load(self, xref: int):
        from fontTools.ttLib import TTFont, TTLibError
        font = TTFont(io.BytesIO(self.doc.extract_font(xref)[3]))
        try:
            glyphs = font.getGlyphSet()
        except TTLibError:  # a subset with a cut-short width table still holds whole outlines
            glyphs = _Outlines(font["glyf"])
        return glyphs, font.getGlyphOrder(), font["head"].unitsPerEm


class _Outlines:
    """The outlines of a font straight from its `glyf` table."""

    def __init__(self, glyf):
        self.glyf = glyf

    def __getitem__(self, name):
        glyf = self.glyf

        class One:
            def draw(self, pen):
                glyf[name].draw(pen, glyf)
        return One()


def read_glyphs(page, fonts: Fonts) -> list[Glyph]:
    xref = {f[3]: f[0] for f in page.get_fonts()}
    out = []
    for span in page.get_texttrace():
        if not any(m in span["font"].lower() for m in MUSIC_FONTS):
            continue
        for code, gid, origin, _ in span["chars"]:
            shape = fonts.shape(xref[span["font"]], gid)
            if shape is None:  # a space: nothing is drawn
                continue
            b, area = shape
            out.append(Glyph(name_of(b, area), origin[0], origin[1], span["size"], span["font"], code, b))
    return out
