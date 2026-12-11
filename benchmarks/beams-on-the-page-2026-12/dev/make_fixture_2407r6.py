"""Dev only (ROADMAP 2.407 r6): real-pixel controls for `tools/omr/tests/test_tremolo_slash_not_a_beam_2_407r6.py`.

Crops of the Brahms p15 band-ink inputs as the beam pass saw them (a one-page `--through gather` on the lane tree, `dump_gather.py` in the manager's r6
folder: the staff-erased canvas, the page render, every earlier claim's ink, the letters' ink and the tremolo claims' ink), round a stem's end, with the
page's beam measure, the stem's geometry (its `Q.STROKE` row brought to page px) and the 20261210-night record's reading at that end.

usage: python3 make_fixture_2407r6.py DUMP_DIR NIGHT_ROWS_JSONL   (rows of Brahms pp15-16 from the 20261210-night record)
"""
import json
import pathlib
import sys

import numpy as np

OUT = pathlib.Path("tools/omr/tests/fixtures/tremolo_slash_not_a_beam_2_407r6")
# (case, stem stroke subject, end, who says, truth beams at that end, or None: the reading must not move)
SLASHED = "a dotted quarter in the strings, two tremolo slashes across its stem and no beam (agent's look at the render, out/print/2407-tremolo/)"
CASES = [
    ("slash_15_1_9_4_8", "glyph/15/1/9/4/375014", "top",
     "P11 bar 297 glyph/15/1/9/4/8, lost on 20261210-night: " + SLASHED + "; render crop out/print/2407-tremolo/r6_render_15_1_9_4.png", 0),
    ("slash_15_1_9_5_1", "glyph/15/1/9/5/375007", "top", "glyph/15/1/9/5/1, lost on 20261210-night: " + SLASHED, 0),
    ("slash_15_1_10_3_1", "glyph/15/1/10/3/375053", "top", "glyph/15/1/10/3/1, lost on 20261210-night: " + SLASHED, 0),
    ("slash_15_1_10_9_down", "glyph/15/1/10/9/375010", "bottom", "a stem DOWN on staff 10: " + SLASHED, 0),
    ("keep_slash_half_unclaimed_15_1_10_11", "glyph/15/1/10/11/375005", "bottom",
     "a slashed stem whose upper slash the tremolo claim holds only in part (4 rows of the slash left as band ink): stays 'cannot tell' (rule 8; render crop "
     "out/print/2407-tremolo/r6_render_15_1_10_11.png)", None),
    ("keep_beam_15_0_6_0_a", "glyph/15/0/6/0/375027", "top", "a three-note beamed group, first stem: one beam (agent's look; no slash)", 1),
    ("keep_beam_15_0_6_0_b", "glyph/15/0/6/0/375030", "top", "the same group, middle stem: one beam", 1),
    ("keep_beam_15_0_6_0_c", "glyph/15/0/6/0/375032", "top", "the same group, last stem: one beam", 1),
    ("keep_two_beams_15_0_2_4", "glyph/15/0/2/4/375007", "bottom", "a stem down with two beams (agent's look; no slash)", 2),
    ("keep_other_claim_15_0_3_1", "glyph/15/0/3/1/375005", "top", "claimed ink of another kind at a tip (no slash): stays as it was", None),
]


def subj_key(s):
    """`Subject(kind=<Kind.GLYPH: 'glyph'>, page=15, system=1, staff=9, cell=4, glyph=375014)` -> glyph/15/1/9/4/375014."""
    import re
    if s.startswith("glyph/"):
        return s
    v = dict(re.findall(r"(page|system|staff|cell|glyph)=(\d+)", s))
    return "glyph/%s/%s/%s/%s/%s" % (v["page"], v["system"], v["staff"], v["cell"], v["glyph"])


def unpack(z, k):
    h, w = z["shape"]
    return np.unpackbits(z[k], axis=1)[:, :w].astype(bool)


def main():
    d = pathlib.Path(sys.argv[1])
    z = np.load(d / "page_brahms_15.npz")
    meta = json.loads((d / "page_brahms_15.json").read_text())
    arrs = {k: unpack(z, k) for k in ("ink", "raw", "claimed", "letters", "slashes")}
    ends = {subj_key(s): b for s, _rid, b in meta["ends"]}
    night = {}
    for line in open(sys.argv[2]):
        r = json.loads(line)
        if r.get("quantity") == "beam_ink_at_stem":
            night[r["subject"]] = r["value"]
    cases = list(CASES)
    OUT.mkdir(parents=True, exist_ok=True)
    sp = meta["sp"]
    arrays, doc = {}, {"what": __doc__.splitlines()[0], "page_measure": dict(t=meta["t"], p=meta["p"], t0=meta["t0"]), "sp": sp, "cases": []}
    for name, subj, end, who, truth in cases:
        x0, x1, yt, yb = ends[subj]
        end_y = yt if end == "top" else yb
        cx0, cx1 = int(x0 - 8 * sp), int(x1 + 8 * sp)
        cy0, cy1 = int(yt - 4 * sp), int(yb + 4 * sp)
        sl = (slice(cy0, cy1), slice(cx0, cx1))
        for k, a in arrs.items():
            arrays[name + "_" + k] = np.packbits(a[sl], axis=1)
        rec = (night.get(subj) or {}).get(end) or {}
        doc["cases"].append(dict(
            name=name, page=15, stem=subj, end=end, who=who, truth=truth, origin=[cx0, cy0], shape=[cy1 - cy0, cx1 - cx0],
            stem_x=[x0 - cx0, x1 - cx0], end_y=end_y - cy0, length_px=yb - yt,
            night_record={k: rec.get(k) for k in ("state", "certain", "possible", "why")} | {"tip_y": (rec.get("tip_y") or 0) - cy0}))
        print(name, "crop", cx0, cy0, cx1 - cx0, cy1 - cy0, "night", rec.get("state"), rec.get("certain"), rec.get("possible"), rec.get("why"))
    np.savez_compressed(OUT / "crops.npz", **arrays)
    (OUT / "controls.json").write_text(json.dumps(doc, indent=1))


if __name__ == "__main__":
    main()
