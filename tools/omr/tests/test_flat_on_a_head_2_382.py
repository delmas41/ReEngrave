"""ROADMAP 2.382 -- A FLAT NEVER CARRIES A NOTEHEAD (Sean 2026-12-02). STAGED ADJUDICATE `stroke_owner.flat_on_a_head`, flag `OMR_FLAT_ON_A_HEAD_IS_ITS_STEM`.

The controls are the REAL rows of two cells of the 20261127-night gather (Brahms p10), cut by `out/print/flat-stem-2382/make_fixture.py`, nothing drawn:
  * cell 10/0/6/2 -- size-rules tile 9, an eighth note (head, down stem, flag) the detector boxed `accidentalFlat` (Sean: "most of an eighth note:
    the head and stem, and most of the flag"). The flat's claim must let go of the stem and the flag and keep nothing a head's body is joined to.
  * cell 10/1/2/3 -- a real flat standing free (its own ink, no head's ink touching it). It must stay a flat.
Each control can fail: flag OFF, the flat owns the tile's stem and flag; the free flat is the same flag ON and OFF.
"""
import json
import pathlib

from tools.omr.staged import stroke_owner as SO

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "flat_on_a_head_2382.json").read_text())
BASE = 375_000


def _cell(cell):
    inks, boxes, gs = [], {}, {}
    for r in FIX[cell]:
        if r["quantity"] == "stroke":
            d = r["detail"]
            sp = float(d.get("staff_space_local_px") or 0.0)
            box = d["stroke_box"]
            w, h = float(box[2]), float(box[3])
            area = float(d.get("fill") or 0.0) * w * h / (sp * sp) if sp > 0 else 0.0
            inks.append(SO.Ink(int(r["subject"].split("/")[-1]) - BASE, str(r["value"]), tuple(float(v) for v in box[:4]), float(d.get("length_spaces") or 0),
                               float(d.get("thickness_spaces") or 0), area, sp, tuple((int(a), float(b)) for a, b in (d.get("touches") or ())), r["id"],
                               float(d.get("angle_deg") or 0), str(d.get("cut") or "")))
        elif r["quantity"] == "glyph_box":
            boxes[r["subject"]] = r
        else:
            gs[r["subject"]] = r
    claims = []
    for k, b in boxes.items():
        fam = SO.family_of(str(b["value"][0]), (b.get("detail") or {}).get("category"))
        g = gs.get(k)
        if fam is None or fam == "clef" or g is None:
            continue
        part = tuple((int(a), float(s)) for a, s in ((g.get("detail") or {}).get("partial") or ()))
        claims.append(SO.Claim(k, fam, str(b["value"][0]), tuple(int(o) for o in g["value"]), part, g["id"]))
    return inks, claims


NAT = "6/1/6/2"            # Brahms p6: a natural sign standing against its head (the detector's `accidentalFlat` box over both): a real accidental
TILE = "10/0/6/2"
TILE_FLAT = "glyph/10/0/6/2/4"
FREE = "10/1/2/3"
FREE_FLAT = "glyph/10/1/2/3/5"


def _owners(cell, monkeypatch, on):
    if on:
        monkeypatch.setenv(SO.ENV_FLAT_ON_HEAD, "1")
    else:
        monkeypatch.setenv(SO.ENV_FLAT_ON_HEAD, "0")
    inks, claims = _cell(cell)
    return SO.own_strokes(inks, claims)


def test_the_rule_names_the_tiles_stem_and_flag_and_not_the_head():
    inks, claims = _cell(TILE)
    r = SO.flat_on_a_head(inks, claims)
    assert {o for (k, o) in r if k == TILE_FLAT} == {20, 22, 23}     # the stem, the flag's body, the thin stroke the head's right edge carries
    assert all(k == TILE_FLAT for (k, _o) in r)                       # never another box; the head's own blob (21) is not released


def test_the_tiles_stem_and_flag_are_the_flats_off_and_the_notes_on(monkeypatch):
    off = _owners(TILE, monkeypatch, on=False)
    assert all(off[o].family == "accidental" for o in (20, 22, 23))   # the cause: the flat owns the stem and the flag (the control fails OFF)
    on = _owners(TILE, monkeypatch, on=True)
    for o in (20, 22, 23):
        assert on[o].family != "accidental" and not on[o].claimed     # released to the consumers: the stem and flag readers
    assert on[21].family == "head"


def test_a_free_standing_flat_stays_a_flat(monkeypatch):
    inks, claims = _cell(FREE)
    assert SO.flat_on_a_head(inks, claims) == {}
    off = _owners(FREE, monkeypatch, on=False)
    on = _owners(FREE, monkeypatch, on=True)
    assert {o: (w.state, w.family) for o, w in off.items()} == {o: (w.state, w.family) for o, w in on.items()}
    assert any(w.family == "accidental" for w in on.values())


def test_only_a_flat_is_asked(monkeypatch):
    inks, claims = _cell(TILE)
    relabelled = [SO.Claim(c.key, c.family, "accidentalSharp" if c.key == TILE_FLAT else c.cls, c.covers, c.partial, c.row_id, c.area, c.members)
                  for c in claims]
    assert SO.flat_on_a_head(inks, relabelled) == {}


def test_the_flag_is_on_by_default(monkeypatch):
    monkeypatch.delenv(SO.ENV_FLAT_ON_HEAD, raising=False)
    assert SO.flat_on_a_head_enabled()
    for off in ("0", "false", "no", "off"):
        monkeypatch.setenv(SO.ENV_FLAT_ON_HEAD, off)
        assert not SO.flat_on_a_head_enabled()


def test_a_natural_against_its_head_is_not_released(monkeypatch):
    inks, claims = _cell(NAT)
    boxes = [c for c in claims if c.family == "accidental" and c.cls == "accidentalFlat"]
    assert boxes                                                   # the control stands on a real flat-classed box ...
    assert SO.flat_on_a_head(inks, claims) == {}                   # ... whose strokes carry bars: not asked
    monkeypatch.setattr(SO, "FLAT_BAR_MIN_THICK_SP", 99.0)
    assert SO.flat_on_a_head(inks, claims) != {}                  # the control can fail: without the bar guard the rule would have released it
