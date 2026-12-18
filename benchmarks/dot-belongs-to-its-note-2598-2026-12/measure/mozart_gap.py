"""2.598 B (third publisher): NO judged dots exist for Mozart / Baerenreiter (imslp273434), so this shows only where the dots our reader ATTACHED stand there (a DECIDED `dot_role` augmentation naming a head,
the saved 2026-12-14 whole-movement record, READ ONLY), measured from the ink as on the judged plates. It is a distribution of what we call a dot, not a verdict.
    python3 mozart_gap.py EXTRACT.json PAGES(9,19,8,5) OUT.json"""
import json, sys, pathlib, statistics
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import numpy as np
import inkgeom, geom_run as G
from tools.omr.preprocessing import render_page
LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library")
PDF = LIB / "editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf"
d, boxes, byid, strokes, hink = G.load(sys.argv[1]); pages = [int(x) for x in sys.argv[2].split(",")]
res = []
for pgn in pages:
    g = (np.asarray(render_page(str(PDF), pgn, dpi=600).rgb))
    g = g.mean(axis=2).astype(np.uint8) if g.ndim == 3 else g
    for v in d["verdicts"]:
        if v["quantity"] != "dot_role" or v["outcome"] != "decided" or v["value"] != "augmentation" or int(v["subject"].split("/")[1]) != pgn: continue
        head = (v.get("detail") or {}).get("head"); db = boxes.get(v["subject"]); hb = boxes.get(head)
        if not (head and db and hb) or boxes[v["subject"]]["value"][0] != "augmentationDot": continue
        hbox = hb["detail"]["bbox_page_px"]
        sp = G.sp_near(strokes, pgn, (hbox[0] + hbox[2]) / 2, (hbox[1] + hbox[3]) / 2, 0)
        if not sp: continue
        m = inkgeom.measure(g, hbox, db["detail"]["bbox_page_px"], sp, hink.get(head))
        if "gap_sp" in m: res.append(dict(dot=v["subject"], head=head, page=pgn, sp=sp, ink=m, head_by=m.get("head_by")))
pathlib.Path(sys.argv[3]).write_text(json.dumps(res))
xs = sorted(r["ink"]["gap_sp"] for r in res); hw = sorted(r["ink"]["gap_hw"] for r in res)
q = lambda a, p: a[int(p * (len(a) - 1))]
print(len(res), "dots; gap_sp min %.2f p5 %.2f p50 %.2f p95 %.2f p99 %.2f max %.2f" % (xs[0], q(xs, .05), q(xs, .5), q(xs, .95), q(xs, .99), xs[-1]))
print("gap_hw min %.2f p50 %.2f p95 %.2f max %.2f" % (hw[0], q(hw, .5), q(hw, .95), hw[-1]))
