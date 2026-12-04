"""ROADMAP 2.378 stage 6c: Sean's Brahms too-narrow tile 12 (`glyph/22/1/3/0/18`, "part of a staff bracket") on the saved page: what the saved record says about the box (verdicts, claims that name it),
and which page strokes lie under it. usage: tile12.py [SLICE_DIR]"""
import json
import pathlib
import sys

GLYPH = "glyph/22/1/3/0/18"
d = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices/brahms/p22")
for kind in ("observations", "abstentions", "verdicts"):
    for line in open(d / ("%s.jsonl" % kind)):
        if GLYPH in line and '"subject": "%s"' % GLYPH in line:
            r = json.loads(line)
            det = r.get("detail") or {}
            print(kind[:3], r.get("id"), r.get("quantity"), str(r.get("value"))[:80], "| reason", r.get("reason"), "|", {k: (str(v)[:70]) for k, v in det.items() if k in ("reason", "claims", "used", "category", "owner", "by", "state")})
n = 0
for line in open(d / "observations.jsonl"):
    if '"claimed_area"' not in line:
        continue
    r = json.loads(line)
    det = r.get("detail") or {}
    bi = det.get("boxes_inside") or {}
    if GLYPH in bi:
        n += 1
        print("claim row", r["id"], "owner", det.get("owner"), "source", det.get("source"), "standing", det.get("standing"), "unit", det.get("unit"), "box", {k: bi[GLYPH][k] for k in bi[GLYPH] if k in ("ink_share_inside", "named", "through")})
print("claims that name the glyph in boxes_inside:", n)
