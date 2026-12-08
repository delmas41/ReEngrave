"""ROADMAP 2.378 stage 6k: on a SAVED page, find hairpins an unnamed cell stroke crosses: a stroke of the hairpin's own staff cells, not named by the hairpin, whose page box meets the
hairpin's page box and stands upright (a stem or barline piece) -- with the page stroke it lies on, to see whether it is one of the arm's page strokes.
    python3 benchmarks/claim-order-2026-12/stage6k_find_crossing.py <dir holding observations.jsonl>"""
import json
import pathlib
import sys

D = pathlib.Path(sys.argv[1])
BASE = 375000
rows = [json.loads(line) for line in open(D / "observations.jsonl")]
strokes = [r for r in rows if r["quantity"] == "stroke"]
hp = [r for r in rows if (r.get("detail") or {}).get("owner") == "hairpin" and r["quantity"] == "claimed_area"]
named = set()
for r in hp:
    _, p, s, t = r["subject"].split("/")
    for cell, o in r["value"]:
        named.add("glyph/%s/%s/%s/%s/%d" % (p, s, t, cell, BASE + o))
shown = 0
for r in hp:
    _, p, s, t = r["subject"].split("/")
    bb = r["detail"]["bbox_page_px"]
    mine = {}
    for cell, o in r["value"]:
        g = "glyph/%s/%s/%s/%s/%d" % (p, s, t, cell, BASE + o)
        sr = next(x for x in strokes if x["subject"] == g)
        mine[g] = (sr["detail"].get("page_stroke") or [None])[0]
    for x in strokes:
        if x["subject"] in named or not x["subject"].startswith("glyph/%s/%s/%s/" % (p, s, t)):
            continue
        b = x["detail"].get("bbox_page_px")
        if not b or b[2] < bb[0] or b[0] > bb[2] or b[3] < bb[1] or b[1] > bb[3]:
            continue
        ang = x["detail"].get("angle_deg")
        if x["value"] == "vertical" or (ang is not None and abs(abs(ang) - 90) < 15):
            shown += 1
            print(r["id"], r["subject"], "hairpin box", bb, "arms->page", sorted(set(v for v in mine.values() if v is not None)), "| unnamed upright", x["subject"], x["value"], "angle", ang,
                  "box", b, "page stroke", x["detail"].get("page_stroke"))
print("hairpin rows with an unnamed upright stroke meeting their box:", shown)
