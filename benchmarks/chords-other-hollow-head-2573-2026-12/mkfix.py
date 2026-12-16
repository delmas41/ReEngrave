"""ROADMAP 2.573 -- cut the test fixture from REAL pixels (rule 7): the page binary GATHER reads, cropped round each case, with the
record's own boxes and staff lines moved into crop px. Read only; writes `tools/omr/tests/fixtures/chord_other_hollow_head_2573.npz`.

Cases (his bar truth names every mark; `micro.py` sorts them):
* `found_*`: the hollow chord heads the rescues wrote RIGHT that this reader finds when the box over the head is taken away (2.573's
  knock-out: Litolff p2 Clarinets bars 44 and 45, A4 a third under C5, the two rings joined);
* `held_*`: the same two with every box kept -- a head already read is never copied;
* `cand_*`: every refused hollow candidate of Litolff pp 2-3 and Brahms p1 (`cand.py`: on a lost head, a read head, or no note), with
  the boxes as GATHER had them -- this reader proposes none of them (micro test).

    python3 mkfix.py
"""
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
import c2571 as C  # noqa: E402
import cand as CA  # noqa: E402
import micro as M  # noqa: E402

OUT = HERE.parents[1] / "tools/omr/tests/fixtures/chord_other_hollow_head_2573.npz"
FOUND = ("R-lit-p2-1-2-10-0-A4", "R-lit-p2-1-2-11-0-A4")


def cut(plate, ck, cand, drop=None):
    P = PL[plate]
    pg = int(ck.split("/")[1])
    b = M.binary(plate, pg)
    heads, seen, foreign, lines, span, sp = M.inputs(P, ck)
    if drop is not None:
        heads = [q for q in heads if not drop(q)]
        seen = [q for q in seen if not drop(q)]
    pad = 4.0 * sp
    x0, y0 = int(max(0, cand[0] - pad)), int(max(0, min(lines) - pad, cand[1] - pad))
    x1, y1 = int(min(b.shape[1], cand[2] + pad)), int(min(b.shape[0], max(max(lines) + pad, cand[3] + pad)))
    sh = lambda q: [float(q[0]) - x0, float(q[1]) - y0, float(q[2]) - x0, float(q[3]) - y0]  # noqa: E731
    near = lambda q: q[2] > x0 and q[0] < x1 and q[3] > y0 and q[1] < y1  # noqa: E731
    meta = dict(cand=sh(cand), heads=[sh(q) for q in heads if near(q)], seen=[sh(q) for q in seen if near(q)],
                foreign=[sh(q) for q in foreign if near(q)], line_ys=[float(v) - y0 for v in lines], space=float(sp),
                span=[float(span[0]) - x0, float(span[1]) - x0])
    return b[y0:y1, x0:x1].copy(), meta


def main():
    global PL
    PL = {n: C.Plate(n) for n in ("litolff", "brahms")}
    D = json.load(open(C.SCR / "l2573" / "cand.json"))
    pop = {r["id"]: r for r in json.load(open(C.SCR / "2571" / "pop.json"))}
    arrays, metas = {}, []
    for h in D["happy"]:
        if h["id"] not in FOUND:
            continue
        P = PL[h["plate"]]
        ck = "cell/" + "/".join(h["subj"].split("/")[1:5])
        cand = CA.canon_to_page(P, ck, P.by_subj[h["subj"]]["detail"]["detector_box_canonical"])
        ib = pop[h["id"]]["ink_box"]
        mx, my = (ib[0] + ib[2]) / 2.0, (ib[1] + ib[3]) / 2.0
        for kind, drop in (("found", lambda q: q[0] <= mx <= q[2] and q[1] <= my <= q[3]), ("held", None)):
            a, m = cut(h["plate"], ck, cand, drop)
            ox, oy = cand[0] - m["cand"][0], cand[1] - m["cand"][1]
            name = "%s_%s" % (kind, h["id"].replace("-", "_"))
            m.update(name=name, kind=kind, mark=h["id"], where=h["where"], pitch=h["pitch"], target=[mx - ox, my - oy])
            arrays[name] = a
            metas.append(m)
    for i, c in enumerate(D["cands"]):
        a, m = cut(c["plate"], c["cell"], c["box_page"])
        name = "cand_%03d" % i
        m.update(name=name, kind="cand", on=c["kind"], plate=c["plate"], cell=c["cell"], where=c["where"], pitch=c["pitch"])
        arrays[name] = a
        metas.append(m)
    np.savez_compressed(OUT, meta=json.dumps(metas), **arrays)
    print(OUT, len(metas), OUT.stat().st_size)


if __name__ == "__main__":
    main()
