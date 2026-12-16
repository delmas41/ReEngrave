"""ROADMAP 2.573 step 2 -- the micro test, reader level, no pipeline. Read only.

Runs `dyad_head_rescue.other_hollow_heads` on every refused candidate of `cand.py` (Litolff pp 2-3, Brahms p1) with the page binary the
pipeline read (`cells.page`, render_page at 600 dpi), the record's own boxes (every head box of the cell = the read heads; every head box
of the page = seen; other marks' confident boxes = foreign) and the record's staff lines; then sorts what it proposes against his bar
truth (2.571's population): a LOST head found, a head already READ copied (must be 0), or NEITHER (looked at by eye at 600 dpi). Also runs
it at the hollow chord heads the rescues wrote right (nothing may change there: their white is held).

    python3 micro.py [--all-classes]   -> SCR/l2573/micro.json
"""
import collections
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
import c2571 as C  # noqa: E402
from tools.omr.staged import dyad_head_rescue as DHR  # noqa: E402
from tools.omr.staged import stem_end_heads as SEH  # noqa: E402

S = C.SCR / "l2573"
_BIN = {}


def binary(plate, pg):
    k = (plate, pg)
    if k not in _BIN:
        f = S / ("bin_%s_%d.npy" % k)
        if not f.exists():
            import cells as K
            np.save(f, K.page(plate, pg)[1])
        _BIN[k] = np.load(f)
    return _BIN[k]


def inputs(P, ck):
    p, s, st, cell = (int(v) for v in ck.split("/")[1:])
    pre = "glyph/%d/%d/%d/%d/" % (p, s, st, cell)
    page_pre = "glyph/%d/" % p
    heads = [b["box"] for b in P.boxes if b["subj"].startswith(pre) and SEH.is_head(b["cls"])]
    seen = [b["box"] for b in P.boxes if b["subj"].startswith(page_pre) and SEH.is_head(b["cls"])]
    foreign = [b["box"] for b in P.boxes if b["subj"].startswith(pre) and str(b["cls"]).startswith(SEH._OTHER_FAMILY_PREFIXES)
               and not str(b["cls"]).startswith(SEH.BLOCK_RESTS) and b["conf"] >= SEH.CLAIM_FLOOR]
    lines = P.lines["staff/%d/%d/%d" % (p, s, st)]
    cb = P.cellbox[ck]
    sp = P.sp.get("staff/%d/%d/%d" % (p, s, st)) or (lines[-1] - lines[0]) / 4.0
    return heads, seen, foreign, lines, (cb[0], cb[2]), sp


def classify(pop, plate, ck, box, sp):
    p, s, st, _cell = (int(v) for v in ck.split("/")[1:])
    cx, cy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
    pad = 0.2 * sp
    hit = [r for r in pop if r["plate"] == plate and (r["page"], r["system"], r["staff"]) == (p, s, st) and r["kind"] == "note"
           and r["ink_box"][0] - pad <= cx <= r["ink_box"][2] + pad and r["ink_box"][1] - pad <= cy <= r["ink_box"][3] + pad]
    lost = [r for r in hit if r["group"] == "lost"]
    read = [r for r in hit if r["group"] == "read"]
    return ("lost", lost) if lost else (("read", read) if read else ("neither", []))


def main():
    D = json.load(open(S / "cand.json"))
    pop = json.load(open(C.SCR / "2571" / "pop.json"))
    plates = {n: C.Plate(n) for n in ("litolff", "brahms")}
    out = []
    for c in D["cands"]:
        P = plates[c["plate"]]
        pg = int(c["cell"].split("/")[1])
        heads, seen, foreign, lines, span, sp = inputs(P, c["cell"])
        reads, refused = DHR.other_hollow_heads(binary(c["plate"], pg), c["box_page"], heads, seen, foreign, sp, lines, bar_span=span)
        props = []
        for rd in reads:
            kind, rows = classify(pop, c["plate"], c["cell"], rd["box"], sp)
            props.append(dict(kind=kind, marks=[r["id"] for r in rows], where=(rows[0]["where"] if rows else ""), step=rd["step"],
                              box=[round(v, 1) for v in rd["box"]], how=rd["how"], dy_sp=rd["dy_sp"], dx_sp=rd["dx_sp"],
                              off=rd["off_centre_sp"]))
        out.append(dict(c, props=props, refused=[{k: v for k, v in r.items()} for r in refused]))
    # the hollow chord heads the rescues wrote right: run the reader with their own box as the candidate; nothing may be proposed
    happy = []
    for h in D["happy"]:
        P = plates[h["plate"]]
        subj = h["subj"]
        ck = "cell/" + "/".join(subj.split("/")[1:5])
        pg = int(subj.split("/")[1])
        heads, seen, foreign, lines, span, sp = inputs(P, ck)
        reads, refused = DHR.other_hollow_heads(binary(h["plate"], pg), h["box"], heads, seen, foreign, sp, lines, bar_span=span)
        happy.append(dict(id=h["id"], where=h["where"], props=len(reads), refused=[r["why"] for r in refused]))
    json.dump(dict(cands=out, happy=happy), open(S / "micro.json", "w"), indent=0, default=str)
    tally = collections.Counter()
    for c in out:
        for p in c["props"]:
            tally[(c["plate"], "cand:" + c["kind"], "prop:" + p["kind"])] += 1
    for k, v in sorted(tally.items()):
        print(k, v)
    found = {m for c in out for p in c["props"] if p["kind"] == "lost" for m in p["marks"]}
    print("lost marks found:", sorted(found))
    print("happy proposing:", [h for h in happy if h["props"]])
    print("candidate refusal reasons:", collections.Counter(r["why"] for c in out for r in c["refused"]).most_common())


if __name__ == "__main__":
    main()
