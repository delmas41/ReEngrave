"""Dev only (ROADMAP 2.423): real-pixel controls for `tools/omr/tests/test_beam_joins_stems_2_423.py`.

Crops of the band-ink inputs as the page beam pass saw them (`dump_2423.py`: a one-page `--through adjudicate` on main a70db3fa4 -- canvas, render,
every earlier claim's ink, letters, slashes) round a note's stem tip end, with the stem's stroke geometry, the page's notehead boxes in the crop, the
page's beam measure and the full page's own reading at that end (the dump's record: the crop must read as the page did with the rule off).

usage: python3 make_fixture_2423.py DUMP_DIR
"""
import json
import pathlib
import sys

import numpy as np

OUT = pathlib.Path("tools/omr/tests/fixtures/beam_joins_stems_2_423")
SLASHED = "a dotted quarter, two tremolo slashes across its stem, no beam (agent's look at the render: out/print/2423-beam-joins-stems/)"
# (case, plate, page, note, end, who says, truth beams at that end, or None: the reading must not move)
CASES = [
    ("fix_ff_lit_4_1_5_4_3", "litolff", 4, "glyph/4/1/5/4/3", "bottom",
     "Litolff p4 F5 half note (2.421: written 12-08, unwritten since 12-10): its stem runs into an ff the detector boxed (dynamicF) but no claim holds; "
     "the f's hook joins the f's own upright and was read 'cannot tell' (crop out/print/2421-arcs/lit_p4_F5_half_note_two_ties_lost_in_2407.png)", 0),
    ("fix_slur_15_1_12_9_3", "brahms", 15, "glyph/15/1/12/9/3", "top",
     "Brahms p15 dotted quarter: a slur no claim holds crosses the stem's tip, a band joining one stem (2.407 r6 crop r6_notback_15_1_12_9.png)", 0),
    ("fix_slur_15_1_12_11_1", "brahms", 15, "glyph/15/1/12/11/1", "top", "Brahms p15, the same slur at the next dotted quarter", 0),
    ("fix_slash_11_1_9_3_3", "brahms", 11, "glyph/11/1/9/3/3", "bottom",
     "Brahms p11: " + SLASHED + "; written today as a dotted sixteenth (two slashes read as two beams: the kind of 2.407 r6's P11 b25 red bar)", 0),
    ("fix_slash_11_1_10_6_3", "brahms", 11, "glyph/11/1/10/6/3", "top", "Brahms p11: " + SLASHED + "; written today as a dotted sixteenth", 0),
    ("fix_slash_11_1_10_3_1", "brahms", 11, "glyph/11/1/10/3/1", "top", "Brahms p11: " + SLASHED + "; written today as a dotted eighth", 0),
    ("keep_seans_eighth_lit_2_1_7_13_0", "litolff", 2, "glyph/2/1/7/13/0", "top",
     "Litolff p2 bar cell 2/1/7/13: the beamed group holding Sean's judged eighth (2.402 round 5, a stem a hair short of its beam): one beam", 1),
    ("keep_seans_eighth_lit_2_1_7_13_3", "litolff", 2, "glyph/2/1/7/13/3", "top", "the same group, last stem: one beam", 1),
    ("keep_beam_lit_2_1_9_4_5", "litolff", 2, "glyph/2/1/9/4/5", "bottom", "Litolff p2 a four-note beamed group, stem down: one beam", 1),
    ("keep_two_beams_11_0_9_6_1", "brahms", 11, "glyph/11/0/9/6/1", "bottom", "Brahms p11 sixteenths, stems down: two beams (agent's look)", 2),
    ("keep_beam_15_0_6_0_1", "brahms", 15, "glyph/15/0/6/0/1", "top", "Brahms p15 a beamed group (2.407 r6's control): one beam", 1),
    ("keep_foot_lit_2_0_8_13_9", "litolff", 2, "glyph/2/0/8/13/9", "bottom",
     "Litolff p2 beamed eighths, stems UP; the note's beam count is read at its HEAD (the bottom end): the heads' ink there must not be ruled 'no beam' "
     "(it would write a quarter): stays 'cannot tell'", None),
    ("keep_foot_11_1_10_4_18", "brahms", 11, "glyph/11/1/10/4/18", "bottom",
     "Brahms p11 a slashed dotted quarter, stem UP, its count read at the head end: stays as it was", None),
    ("keep_short_lit_2_1_4_14_6", "litolff", 2, "glyph/2/1/4/14/6", "bottom",
     "Litolff p2 half-note chord: the note's 'stem' is the hollow head's own rim (1.5 sp), its end inside the other head: stays as it was", None),
    ("keep_natural_lit_2_1_9_4_8", "litolff", 2, "glyph/2/1/9/4/8", "bottom",
     "Litolff p2: a boxed natural no claim holds, its bars stacked under the real beam (open 3-4): another cause, not this rule's; stays", None),
]


def unpack(z, k):
    h, w = z["shape"]
    return np.unpackbits(z[k], axis=1)[:, :w].astype(bool)


def main():
    d = pathlib.Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    arrays, doc = {}, {"what": __doc__.splitlines()[0], "pages": {}, "cases": []}
    loaded = {}
    for name, plate, page, note, end, who, truth in CASES:
        key = (plate, page)
        if key not in loaded:
            z = np.load(d / ("page_%s_%d.npz" % key))
            meta = json.loads((d / ("page_%s_%d.json" % key)).read_text())
            rec = json.loads((d / ("rec_%s_%d.json" % key)).read_text())
            rec = rec.get("record", rec)
            heads = [o["detail"]["bbox_page_px"] for o in rec["observations"] if o["quantity"] == "glyph_box"
                     and (o["detail"] or {}).get("category") == "notehead" and (o["detail"] or {}).get("bbox_page_px")]
            cen = json.loads((d / ("census_all_%s_%d.json" % key)).read_text())
            loaded[key] = ({k: unpack(z, k) for k in ("ink", "raw", "claimed", "letters", "slashes")}, meta, heads, cen)
            doc["pages"]["%s_%d" % key] = dict(sp=meta["sp"], t=meta["t"], p=meta["p"], t0=meta["t0"])
        arrs, meta, heads, cen = loaded[key]
        sp = meta["sp"]
        o = [o for o in cen if o["note"] == note and o["end"] == end][0]
        x0, x1, yt, yb = o["stem"]
        end_y = yt if end == "top" else yb
        cx0, cx1 = int(max(0, x0 - 12 * sp)), int(x1 + 12 * sp)
        cy0, cy1 = int(max(0, yt - 6 * sp)), int(yb + 6 * sp)
        sl = (slice(cy0, cy1), slice(cx0, cx1))
        for k, a in arrs.items():
            arrays[name + "_" + k] = np.packbits(a[sl], axis=1)
        hb = [[b[0] - cx0, b[1] - cy0, b[2] - cx0, b[3] - cy0] for b in heads if b[2] > cx0 and b[0] < cx1 and b[3] > cy0 and b[1] < cy1]
        pr = o["page"]
        doc["cases"].append(dict(
            name=name, plate=plate, page_index=page, note=note, end=end, who=who, truth=truth, origin=[cx0, cy0], shape=[cy1 - cy0, cx1 - cx0],
            stem_x=[x0 - cx0, x1 - cx0], end_y=end_y - cy0, length_px=yb - yt, head_boxes=hb,
            page_reading={k: pr.get(k) for k in ("state", "certain", "possible", "why")} | {"tip_y": (pr.get("tip_y") or 0) - cy0}))
        print(name, "crop", cx0, cy0, cx1 - cx0, cy1 - cy0, "page", pr.get("state"), pr.get("certain"), pr.get("possible"), pr.get("why"), "heads", len(hb))
    np.savez_compressed(OUT / "crops.npz", **arrays)
    (OUT / "controls.json").write_text(json.dumps(doc, indent=1))


if __name__ == "__main__":
    main()
