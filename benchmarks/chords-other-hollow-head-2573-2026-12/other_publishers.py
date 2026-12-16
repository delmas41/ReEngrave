"""ROADMAP 2.573 -- what the rule does on other publishers (Mozart 40/i Barenreiter, Tchaikovsky 4/i Jurgenson): one plain-JSON streaming
pass over each saved whole-movement record (read only, ijson), keeping the hollow-head candidates the chord rescue refused on the pages
named, with the boxes, staff lines and cell boxes of those pages; then the reader on each candidate, with the page binary the pipeline
reads (render_page at 600 dpi). No truth exists there: every proposal is cropped for our look (labelled ours).

    python3 other_publishers.py mozart 18,20 ; python3 other_publishers.py tchaikovsky 141,143
"""
import ast
import collections
import json
import pathlib
import sys

import ijson
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
from tools.omr.staged import dyad_head_rescue as DHR  # noqa: E402
from tools.omr.staged import stem_end_heads as SEH  # noqa: E402

LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library")
REC = {"mozart": LIB / "_shared-records/mozart40-barenreiter-mvt1-whole-20261214-third.record.json",
       "tchaikovsky": LIB / "_shared-records/tchaikovsky4-jurgenson-mvt1-whole-20261215-fourth.record.json"}
PDF = {"mozart": LIB / "editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf",
       "tchaikovsky": LIB / "editions/tchaikovsky/symphony-4-op36/tchaikovsky--symphony-4-op36--jurgenson--imslp377460.pdf"}
OUT = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/l2573")


def parse(d):
    if isinstance(d, dict):
        return d
    try:
        return ast.literal_eval(d) if d else {}
    except Exception:  # noqa: BLE001
        return {}


def page_of(subj):
    parts = str(subj).split("/")
    try:
        return int(parts[1])
    except (IndexError, ValueError):
        return None


def extract(name, pages):
    obs = collections.defaultdict(list)
    cands = []
    with open(REC[name], "rb") as f:
        for o in ijson.items(f, "record.observations.item"):
            q = o.get("quantity")
            if q not in ("glyph_box", "staff_lines", "staff_spacing", "cell_box"):
                continue
            if page_of(o.get("subject")) not in pages:
                continue
            obs[q].append(dict(subject=o["subject"], value=o.get("value"), reader=o.get("reader"), score=o.get("score"),
                               detail=parse(o.get("detail"))))
    with open(REC[name], "rb") as f:
        for a in ijson.items(f, "record.abstentions.item"):
            if (a.get("reader") or a.get("decider")) != "yolo_rescue_stem_head" or page_of(a.get("subject")) not in pages:
                continue
            d = parse(a.get("detail"))
            if str(d.get("why") or "").startswith("dyad") and str(d.get("candidate_class") or "").startswith("noteheadHalf") \
                    and d.get("box_canonical"):
                cands.append(dict(cell=a["subject"], box=[int(v) for v in d["box_canonical"]], why=d.get("why"),
                                  score=float(d.get("score") or 0)))
    return obs, cands


def main():
    name, pages = sys.argv[1], [int(v) for v in sys.argv[2].split(",")]
    obs, cands = extract(name, set(pages))
    lines = {o["subject"]: [float(v) for v in o["value"]] for o in obs["staff_lines"]}
    spc = {o["subject"]: float(o["value"]) for o in obs["staff_spacing"]}
    cellbox = {o["subject"]: [float(v) for v in o["value"]] for o in obs["cell_box"]}
    boxes = [dict(subj=o["subject"], cls=o["value"][0], conf=float(o["score"] or 0), box=[float(v) for v in o["detail"]["bbox_page_px"]])
             for o in obs["glyph_box"] if (o["detail"] or {}).get("bbox_page_px")]
    from tools.omr.preprocessing import render_page
    uniq = {}
    for c in cands:
        uniq.setdefault((c["cell"], tuple(c["box"])), c)
    res = collections.Counter()
    props = []
    for pg in pages:
        b = render_page(str(PDF[name]), pg, dpi=600).binary
        for (ck, bc), c in uniq.items():
            if page_of(ck) != pg:
                continue
            p, s, st, cell = (int(v) for v in ck.split("/")[1:])
            L = lines["staff/%d/%d/%d" % (p, s, st)]
            x0, y0, x1, y1 = cellbox[ck]
            span = int(round(L[-1] - L[0]))
            sc = 400.0 / span
            if int((int(round(x1)) - int(round(x0))) * sc) > 2048:
                sc = 2048.0 / (int(round(x1)) - int(round(x0)))
            X, Y = int(round(x0)), int(round(y0))
            cand = [X + bc[0] / sc, Y + bc[1] / sc, X + (bc[0] + bc[2]) / sc, Y + (bc[1] + bc[3]) / sc]
            pre = "glyph/%d/%d/%d/%d/" % (p, s, st, cell)
            heads = [q["box"] for q in boxes if q["subj"].startswith(pre) and SEH.is_head(q["cls"])]
            seen = [q["box"] for q in boxes if page_of(q["subj"]) == pg and SEH.is_head(q["cls"])]
            foreign = [q["box"] for q in boxes if q["subj"].startswith(pre) and str(q["cls"]).startswith(SEH._OTHER_FAMILY_PREFIXES)
                       and not str(q["cls"]).startswith(SEH.BLOCK_RESTS) and q["conf"] >= SEH.CLAIM_FLOOR]
            sp = spc.get("staff/%d/%d/%d" % (p, s, st)) or (L[-1] - L[0]) / 4.0
            reads, refused = DHR.other_hollow_heads(b, cand, heads, seen, foreign, sp, L, bar_span=(x0, x1))
            res["candidates"] += 1
            res["proposed"] += len(reads)
            for r in refused:
                res["why:" + r["why"]] += 1
            for r in reads:
                props.append(dict(cell=ck, box=r["box"], step=r["step"], how=r["how"], dy_sp=r["dy_sp"], sp=sp, page=pg))
        np.save(OUT / ("bin_%s_%d.npy" % (name, pg)), b)
    json.dump(dict(result=res, props=props), open(OUT / ("other_%s.json" % name), "w"), indent=0, default=str)
    print(name, pages, dict(res))
    for pr in props:
        print("  PROP", pr)


if __name__ == "__main__":
    main()
