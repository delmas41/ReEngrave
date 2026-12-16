"""ROADMAP 2.567 -- the real rows the tests replay, and the both-sides table. Cut from the page extracts of the saved records (made by lane 2.563's
`extract.py` + `gs_extract.py`: page strokes with contacts, glyph boxes, each box's own strokes, the notehead verdicts) and Sean's bar truth through the
written files (`bars.py`, lane 2.566). Read-only; changes no pipeline file.

    python3 cut_real_rows.py OUT_DIR     (run from the repo root; the scratchpad extracts are named below)

real_rows.json   role flag_written / flag_other / real_rest / real_rest_touching / flag_box_cannot_tell: per box its own strokes, the page strokes near it,
                 the ink of the decided noteheads of its cell (all in page px), and what says it is what it is.
both_sides.json  every rest box written on Litolff p2, p3 and Brahms p1 and the 21 flag boxes, with `rest_flag.measure`'s state."""
import collections, json, math, pickle, sys
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/2567")
from tools.omr.staged import rest_flag as RF
from explore import Pg, load, ov
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/2567/"
RR = json.load(open(SC + "realrests.json"))             # written rests, split by whether his bar truth has a rest at that onset
WRITTEN = {(r["plate"], r["rg"]): r for r in RR["real"] + RR["wrong"]}
REAL = {(r["plate"], r["rg"]): r for r in RR["real"]}


def strokes_of(P):
    return {o: dict(kind=d["kind"], box=list(d["bbox_page_px"]), ends=list(d.get("ends") or ()), length_sp=d.get("length_spaces") or 0.0,
                    space_px=d.get("staff_space_local_px") or 0.0, touches=[[j, c] for j, c in (d.get("touches") or [])]) for o, d in P.S.items()}


def heads_of(P):
    h = set()
    for k, g in P.G.items():
        if g["cls"].startswith("notehead"):
            vs = [v for v in P.V.get(k, []) if v["quantity"] == "notehead_is_not_a_notehead"]
            if vs and vs[-1]["value"] == "False":
                h.update(P.own.get(k, []))
    return h


def near(P, ST, own, pad_sp=5.0):
    b = [min(ST[o]["box"][0] for o in own), min(ST[o]["box"][1] for o in own), max(ST[o]["box"][2] for o in own), max(ST[o]["box"][3] for o in own)]
    sp = max(ST[o]["space_px"] for o in own) or 27.0
    b = [b[0] - pad_sp * sp, b[1] - pad_sp * sp, b[2] + pad_sp * sp, b[3] + pad_sp * sp]
    keep = {o for o, s in ST.items() if ov(s["box"], b) > 0}
    for o in list(keep):
        keep |= {int(j) for j, _c in ST[o]["touches"]}
    return {str(o): ST[o] for o in sorted(keep) if o in ST}


def main(out):
    rows, both = [], []
    tip = {}
    for name, plate, pages in (("bra", "brahms", [1]), ("lit", "litolff", [2, 3])):
        X, GS = load(name)
        for pg in pages:
            P = Pg(X, GS, pg)
            ST, H = strokes_of(P), heads_of(P)
            STEMS = {j: RF.stem_ends(ST, H, j) for j in ST if ST[j]["kind"] == "vertical"}
            STEMS = {j: v for j, v in STEMS.items() if v}
            flags = [g for g in P.G.values() if g["cls"].startswith("flag")]
            for g in P.G.values():
                if not g["cls"].startswith("rest"):
                    continue
                a = (g["box"][2] - g["box"][0]) * (g["box"][3] - g["box"][1])
                onflag = any(ov(g["box"], f["box"]) > 0.5 * a for f in flags if f["key"] == g["key"])
                own = P.own.get(g["subj"], [])
                m = RF.measure(own, ST, H)
                wr = (plate, g["subj"]) in WRITTEN
                ref = [v for v in P.V.get(g["subj"], []) if v["quantity"] == "rest_is_not_a_rest"]
                prior = ("refused:" + ref[-1]["reason"]) if ref and ref[-1]["value"] == "True" else "kept"
                if onflag or wr:
                    both.append(dict(plate=plate, page=pg, subject=g["subj"], cls=g["cls"], flag_box=onflag, written=wr,
                                     bar_truth_has_a_rest_there=((plate, g["subj"]) in REAL) and not onflag, prior_verdict=prior, state=m["state"],
                                     why=m.get("why"), tip_gap_sp=m.get("tip_gap_sp"), closest=m.get("closest")))
                # the real rows
                role = None
                if onflag and m["state"] == "flag":
                    role = "flag_written" if wr else "flag_other"
                elif onflag and m["state"] == "cannot_tell":
                    role = "flag_box_cannot_tell"
                elif not onflag and m["state"] == "flag":
                    role = "flag_other"
                elif (plate, g["subj"]) in REAL and not onflag and own:
                    # how near a blob / curve of its own ink comes to the free end of a stem that carries a head (touching or not)
                    best = 99.0
                    for s in own:
                        if ST[s]["kind"] not in RF.FLAG_KINDS or not ST[s]["ends"]:
                            continue
                        for j, se in STEMS.items():
                            sx = (ST[j]["box"][0] + ST[j]["box"][2]) / 2
                            if abs(sx - (ST[s]["box"][0] + ST[s]["box"][2]) / 2) > 6 * se["space_px"]:
                                continue
                            e = ST[s]["ends"]
                            best = min(best, min(math.hypot(e[i] - se["free_end"][0], e[i + 1] - se["free_end"][1]) for i in (0, 2)) / se["space_px"])
                    tip[g["subj"]] = best
                    if m["state"] == "cannot_tell":
                        role = "real_rest_touching"
                    elif best < 99.0:
                        role = "real_rest_candidate"
                if role:
                    nb = near(P, ST, own) if own else {}
                    rows.append(dict(role=role, plate=plate, page=pg, subject=g["subj"], cls=g["cls"], prior_verdict=prior, written=wr,
                                     truth=REAL.get((plate, g["subj"])), own=own, heads=sorted(h for h in H if str(h) in nb or h in own),
                                     strokes=nb, nearest_tip_gap_sp=tip.get(g["subj"]), measure_at_cut=m))
    real = sorted([r for r in rows if r["role"] == "real_rest_candidate"], key=lambda r: r["nearest_tip_gap_sp"])[:10]
    rest = [r for r in rows if r["role"] != "real_rest_candidate"]
    json.dump(rest + [dict(r, role="real_rest") for r in real], open(out + "/real_rows.json", "w"))
    json.dump(both, open(out + "/both_sides.json", "w"), indent=0, default=str)
    c = collections.Counter((b["flag_box"], b["bar_truth_has_a_rest_there"], b["state"]) for b in both)
    for k in sorted(c, key=str):
        print(k, c[k])


if __name__ == "__main__":
    main(sys.argv[1])
