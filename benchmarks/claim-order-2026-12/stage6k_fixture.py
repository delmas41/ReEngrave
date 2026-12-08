"""ROADMAP 2.378 stage 6k: cut the control fixture from the SAVED Brahms p8 page: one real hairpin (the claim row `obs:136972`, system 1 staff 2, bars 10-11) that a barline
crosses, with every row of it and of the strokes it meets, reduced to what the control reads.
    python3 benchmarks/claim-order-2026-12/stage6k_fixture.py <dir holding observations.jsonl> tools/omr/tests/fixtures/hairpin_page_ink_brahms_p8.json"""
import json
import pathlib
import sys

D = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
BASE = 375000
ROW = "obs:136972"
rows = [json.loads(line) for line in open(D / "observations.jsonl")]
claim = next(r for r in rows if r["id"] == ROW)
hair = claim["detail"]["owner_row"]
siblings = [r for r in rows if (r.get("detail") or {}).get("owner") == "hairpin" and r["quantity"] == "claimed_area" and r["detail"]["owner_row"] == hair]
bb = claim["detail"]["bbox_page_px"]
named = set()
for r in siblings:
    _, p, s, t = r["subject"].split("/")
    for cell, o in r["value"]:
        named.add("glyph/%s/%s/%s/%s/%d" % (p, s, t, cell, BASE + o))
keep = []
for r in rows:
    if r["quantity"] != "stroke":
        continue
    b = r["detail"].get("bbox_page_px")
    meets = bool(b) and not (b[2] < bb[0] or b[0] > bb[2] or b[3] < bb[1] or b[1] > bb[3])
    same_staff = any(r["subject"].startswith("glyph/%s/%s/%s/" % tuple(x["subject"].split("/")[1:4])) for x in siblings)
    if r["subject"] in named or (meets and same_staff):
        d = r["detail"]
        keep.append({"subject": r["subject"], "value": r["value"], "angle_deg": d.get("angle_deg"), "bbox_page_px": b, "page_stroke": d.get("page_stroke"),
                     "named_by_hairpin": r["subject"] in named})
out = {"source": "library/_shared-records/lane-2.378-slices-20261203/brahms/p8 (saved 2026-12-03, commit 9aa15d8d1)", "hairpin_bbox_page_px": bb,
       "claim_rows": [{"id": r["id"], "subject": r["subject"], "value": r["value"], "owner_row": r["detail"]["owner_row"]} for r in siblings],
       "strokes": keep}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, indent=1))
print("claim rows", len(siblings), "| stroke rows kept", len(keep), "| named", sum(k["named_by_hairpin"] for k in keep))
