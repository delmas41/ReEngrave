"""ROADMAP 2.573 step 1 -- the real refused candidates. Read only.

Every hollow-head candidate the detector scored under the production line that the chord rescue (2.268 dyad / 2.461 at its step)
looked at and refused, on Litolff pp 2-3 (the 20261216-night record, 2.563's extract) and Brahms p1 (`read3/on`, 2.563's extract): one
row per candidate box (its last refusal), its page box (the cell's own scale, `rescue_trace.scale_of`), and what his bar truth says
stands there -- a LOST head (2.571's population, nothing written at its place), a head READ right, or NEITHER.
Plus the hollow chord heads the rescues WROTE right (the happier side: must stay as they are).

    python3 cand.py   -> SCR/l2573/cand.json
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import c2571 as C  # noqa: E402

OUT = C.SCR / "l2573"
POP = C.SCR / "2571" / "pop.json"


def scale_of(P, ck):
    x0, y0, x1, y1 = P.cellbox[ck]
    p = [int(v) for v in ck.split("/")[1:]]
    L = P.lines["staff/%d/%d/%d" % tuple(p[:3])]
    span = int(round(L[-1] - L[0]))
    s = 400.0 / span
    w = int(round(x1)) - int(round(x0))
    if int(w * s) > 2048:
        s = 2048.0 / w
    return s, int(round(x0)), int(round(y0))


def canon_to_page(P, ck, xywh):
    s, x0, y0 = scale_of(P, ck)
    x, y, w, h = xywh
    return [x0 + x / s, y0 + y / s, x0 + (x + w) / s, y0 + (y + h) / s]


def share_in(a, b):
    """share of box a's area inside box b"""
    w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    return w * h / max(1e-6, (a[2] - a[0]) * (a[3] - a[1]))


def main():
    pop = json.load(open(POP))
    rows = []
    for plate, pages in (("litolff", (2, 3)), ("brahms", (1,))):
        P = C.Plate(plate)
        marks = [r for r in pop if r["plate"] == plate and r["kind"] == "note"]
        seen = {}
        for a in P.abst:
            if a["decider"] != "yolo_rescue_stem_head":
                continue
            d = C.parse(a["detail"])
            why = str(d.get("why") or "")
            cls = str(d.get("candidate_class") or "")
            if not why.startswith("dyad") or not cls.startswith("noteheadHalf") or not d.get("box_canonical"):
                continue
            ck = a["subject"]
            p = int(ck.split("/")[1])
            if p not in pages:
                continue
            k = (ck, tuple(int(v) for v in d["box_canonical"]))
            seen.setdefault(k, dict(whys=[], score=float(d.get("score") or 0), cls=cls))
            seen[k]["whys"].append(why)
        for (ck, bc), v in sorted(seen.items()):
            pb = canon_to_page(P, ck, bc)
            p, s, st, cell = (int(x) for x in ck.split("/")[1:])
            here = [r for r in marks if (r["page"], r["system"], r["staff"]) == (p, s, st)]
            hit = [r for r in here if share_in(r["ink_box"], pb) >= 0.5]
            lost = [r for r in hit if r["group"] == "lost"]
            read = [r for r in hit if r["group"] == "read"]
            kind = "lost" if lost else ("read" if read else "neither")
            rows.append(dict(plate=plate, cell=ck, box_canonical=list(bc), box_page=[round(x, 1) for x in pb], score=round(v["score"], 3),
                             cls=v["cls"], whys=v["whys"], kind=kind, marks=[r["id"] for r in (lost or read)],
                             where=(lost or read or [{"where": ""}])[0].get("where", ""),
                             pitch=[r["pitch"] for r in (lost or read)]))
        # the hollow chord heads the rescues wrote right (read rows whose own box is a rescue's chord head)
    happy = []
    for r in pop:
        if r["group"] != "read" or r["kind"] != "note":
            continue
        for o in r.get("over") or []:
            if o.get("source") in ("dyad_head_rescue", "chord_head_ring") and str(o.get("cls", "")).startswith("noteheadHalf") \
                    and o.get("cover", 0) >= 0.5 and not o.get("refused"):
                happy.append(dict(plate=r["plate"], id=r["id"], where=r["where"], pitch=r["pitch"], source=o["source"],
                                  subj=o["subj"], box=o["box"], ink_box=r["ink_box"]))
                break
    OUT.mkdir(exist_ok=True)
    json.dump(dict(cands=rows, happy=happy), open(OUT / "cand.json", "w"), indent=0)
    import collections
    print(collections.Counter((r["plate"], r["kind"]) for r in rows))
    print("happy", collections.Counter((h["plate"], h["source"]) for h in happy))


if __name__ == "__main__":
    main()
