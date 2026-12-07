"""ROADMAP 2.378 stage 6k: on a SAVED page, which hairpin rows carry a crossing (a stroke the arm meets that holds another mark's ink), and do the crossing
stroke and the arm strokes link to the SAME page stroke (then naming the page stroke would take the crossing's ink)?
    python3 benchmarks/claim-order-2026-12/stage6k_crossings.py <dir holding observations.jsonl>"""
import json
import pathlib
import sys

D = pathlib.Path(sys.argv[1])
BASE = 375000
rows = [json.loads(line) for line in open(D / "observations.jsonl")]
st = {r["subject"]: r for r in rows if r["quantity"] == "stroke"}
hp = [r for r in rows if (r.get("detail") or {}).get("owner") == "hairpin" and r["quantity"] == "claimed_area"]
n_cross_rows = 0
for r in hp:
    cr = r["detail"].get("crossings") or []
    if not cr:
        continue
    n_cross_rows += 1
    _, p, s, t = r["subject"].split("/")

    def link(cell, o):
        sr = st.get("glyph/%s/%s/%s/%s/%d" % (p, s, t, cell, BASE + o))
        return None if sr is None else (sr["detail"].get("page_stroke") or [None])[0]

    arm = {(c, o): link(c, o) for c, o in r["value"]}
    cro = {(c[0], c[1]): link(c[0], c[1]) for c in cr}
    shared = sorted({v for v in cro.values() if v is not None} & {v for v in arm.values() if v is not None})
    print(r["id"], r["subject"], "arms", arm, "crossings", cro, "SAME PAGE STROKE" if shared else "distinct", shared)
print("rows with a crossing:", n_cross_rows, "of", len(hp))
