"""2.608 r3 STEP 1 -- where the tip stands along the way, on every answered slur/tie end of the nine truth pages, with the PIPELINE's own ink:
the tip = the run's `tip_ends` (GATHER `arc_open_end.tip_of`), note ink = `arc_open_end.notes_of_page` over the record's page stroke map and head claims
(the construction of `ownership._open_end_notes`), the witness = `arc_open_end.witness_of_run` (the pipeline's). No head-finder of ours.
usage: meas.py plate:page ... -> writes ends.json (one row per matched end) and prints the match counts."""
import json, sys, pickle, os
from fractions import Fraction
from collections import defaultdict, Counter
sys.path.insert(0, os.getcwd())
from tools.omr.staged import arc_open_end as AOE
from tools.omr.staged import bar_truth as BT

R2 = "/private/tmp/claude-501/s/939606582134/scratchpad/l2608r2/out"
OUT = "/private/tmp/claude-501/s/939606582134/scratchpad/l2608r3"


def notes_from_record(rec, page):
    obs = rec["observations"]
    heads, strokes, gbox = [], {}, {}
    for o in obs:
        q, dd = o["quantity"], o.get("detail") or {}
        if q == "claimed_area" and o["subject"] == "page/%d" % page:
            if dd.get("standing", "READ") == "READ" and dd.get("owner") == "head" and dd.get("page_strokes") and dd.get("members"):
                heads.append({"strokes": [int(x) for x in dd["page_strokes"]], "members": [str(k) for k in dd["members"]], "rep": dd.get("rep"), "box": dd.get("oval")})
        elif q == "page_stroke" and o["subject"] == "page/%d" % page:
            if dd.get("ordinal") is None or not dd.get("bbox_page_px"):
                continue
            strokes[int(dd["ordinal"])] = {"kind": o["value"], "box": [float(v) for v in dd["bbox_page_px"]], "touches": dd.get("touches") or (),
                                           "thickness": float(dd.get("thickness_spaces") or 0.0), "component": dd.get("component")}
        elif q == "glyph_box" and o["subject"].startswith("glyph/%d/" % page):
            bb = dd.get("bbox_page_px")
            if dd.get("category") == "notehead" and bb and len(bb) == 4:
                gbox[o["subject"]] = [float(v) for v in bb]
    claimed = {k for h in heads for k in h["members"]}
    for h in heads:
        bs = [bb for bb in [h.get("box")] + [gbox.get(k) for k in h["members"]] if bb]
        h["box"] = [min(x[0] for x in bs), min(x[1] for x in bs), max(x[2] for x in bs), max(x[3] for x in bs)] if bs else None
    heads = [h for h in heads if h["box"]]
    for k, bb in sorted(gbox.items()):
        if k not in claimed:
            heads.append({"strokes": [], "members": [k], "rep": k, "box": bb})
    return AOE.notes_of_page(strokes, heads), gbox


def head_ink_box(notes, i):
    bs = [notes["strokes"][o]["box"] for o, who in notes["owner"].items() if i in who and len(who) == 1 and o in notes["strokes"]]
    if not bs:
        return None
    return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]


def frac(s):
    try:
        return float(Fraction(str(s)))
    except Exception:
        return None


def runs_of(res_path):
    r = json.load(open(res_path))["record"]
    v = [v for v in r["verdicts"] if v["quantity"] == "page_arc_binding"]
    return r, ({e["ordinal"]: e for e in v[0]["detail"]["runs"]} if v else {})


def main(pps):
    rows, counts = [], Counter()
    for pp in pps:
        P, PG = pp.split(":")
        PG = int(PG)
        st = "%s/%s.p%d" % (R2, P, PG)
        rec_on, on_runs = runs_of(st + ".on.result.json")
        _r, off_runs = runs_of(st + ".off.result.json")
        notes, gbox = notes_from_record(rec_on, PG)
        key2head = {}
        for i, h in enumerate(notes["heads"]):
            for k in h.get("members") or ():
                key2head.setdefault(str(k), i)
        hosts = [h for h in json.load(open(st + ".on.symbols.json"))["hosts"] if h.get("page") == PG and h["kind"] == "note" and h.get("rg")]
        arts = {h["rg"]: bool((h.get("sub") or {}).get("articulation")) for h in hosts}
        # events: (sys, staff) -> list of {cell, onset, keys, box(ink), cx}
        ev = defaultdict(lambda: defaultdict(list))
        for h in hosts:
            k = h["rg"].split("/")
            sy, sf, ce = int(k[2]), int(k[3]), int(k[4])
            ev[(sy, sf)][(ce, frac(h["onset"]), h.get("voice"))].append(h)
        events = {}
        for ss, d in ev.items():
            lst = []
            for (ce, on, vo), hs in d.items():
                ink = []
                for h in hs:
                    i = key2head.get(h["rg"])
                    b = head_ink_box(notes, i) if i is not None else None
                    # a head's own ink is never wider than about two heads: wider is ink it shares with its neighbour (Litolff merges)
                    hb = h["box"]
                    if b and (b[2] - b[0]) > 1.6 * (hb[2] - hb[0]):
                        b = None
                    ink.append(b)
                inks = [b for b in ink if b]
                box = [min(b[0] for b in inks), min(b[1] for b in inks), max(b[2] for b in inks), max(b[3] for b in inks)] if inks else None
                bx = [min(h["box"][0] for h in hs), min(h["box"][1] for h in hs), max(h["box"][2] for h in hs), max(h["box"][3] for h in hs)]
                lst.append({"cell": ce, "onset": on, "voice": vo, "keys": [h["rg"] for h in hs], "ink": box, "box": bx,
                            "cx": (box[0] + box[2]) / 2 if box else (bx[0] + bx[2]) / 2, "art": any(arts.get(h["rg"]) for h in hs),
                            "pitch": [h.get("pitch") for h in hs]})
            lst.sort(key=lambda e: e["cx"])
            events[ss] = lst
        # the page's arcs
        arcs = {}
        for o in rec_on["observations"]:
            if o["quantity"] != "page_arc":
                continue
            d = o["detail"]
            if not d.get("tip_ends"):
                continue
            arcs[int(d["ordinal"])] = d
        # truth
        truth = BT.load_truth(P)
        tb = truth.get((P, PG)) or []
        chains = defaultdict(list)
        for b in tb:
            chains[(b["place"]["system"], b["place"]["staff"])].append(dict(b, page=PG))
        tends = []   # (kind, sys, staff, (cell,t) start, (cell,t) stop, staff_name, bar)
        for (sy, sf), ch in chains.items():
            ch.sort(key=lambda b: b["place"]["cell"])
            sl, _un = BT._truth_slurs(ch)
            for s in sl:
                a, z = ch[s["start"][0]], ch[s["stop"][0]]
                tends.append(("slur", sy, sf, (a["place"]["cell"], s["start"][1]), (z["place"]["cell"], s["stop"][1]), a["place"].get("staff_name"),
                              a["place"]["bar"], z["place"]["bar"], s.get("ambiguous")))
            # ties: an event tied on -> the next event of its voice (this bar, else the next answered adjacent bar's same voice)
            for n, b in enumerate(ch):
                if "ties" not in (b.get("kinds_complete") or []):
                    continue
                vs = BT.parse_bar(b["events"])
                for vi, v in enumerate(vs):
                    ons = BT.onsets(v)
                    for j, e in enumerate(v):
                        if e["rest"] or not e["tie"]:
                            continue
                        if j + 1 < len(v):
                            tends.append(("tie", sy, sf, (b["place"]["cell"], ons[j]), (b["place"]["cell"], ons[j + 1]), b["place"].get("staff_name"),
                                          b["place"]["bar"], b["place"]["bar"], False))
                        elif n + 1 < len(ch) and ch[n + 1]["place"]["cell"] == b["place"]["cell"] + 1:
                            tends.append(("tie", sy, sf, (b["place"]["cell"], ons[j]), (ch[n + 1]["place"]["cell"], 0.0), b["place"].get("staff_name"),
                                          b["place"]["bar"], ch[n + 1]["place"]["bar"], False))
                        else:
                            counts["tie into the next system/page or an unanswered bar (not measured)"] += 1
        counts["truth slurs"] += sum(1 for t in tends if t[0] == "slur")
        counts["truth ties"] += sum(1 for t in tends if t[0] == "tie")

        tons = {}
        for (sy, sf), ch in chains.items():
            for b in ch:
                try:
                    vs = BT.parse_bar(b["events"])
                except Exception:
                    continue
                ons = sorted({round(o, 6) for v in vs for o, e in zip(BT.onsets(v), v) if not e["rest"]})
                tons[(sy, sf, b["place"]["cell"])] = ons

        def find_ev(sy, sf, cell, t):
            """his note at (cell, beat) -> our note(s): BY ORDER in the bar where our bar has as many note columns as his has note beats (our
            written onsets can be wrong where his notes are right: Litolff p4 Violin 106 read F5 and Eb5 both at beat 0); else by beat"""
            lst = [e for e in (events.get((sy, sf)) or []) if e["cell"] == cell]
            ons = tons.get((sy, sf, cell)) or []
            cols = []
            for e in sorted(lst, key=lambda e: e["cx"]):
                sp_ = 16.0
                if cols and e["cx"] - cols[-1][-1]["cx"] < 0.5 * sp_:
                    cols[-1].append(e)
                else:
                    cols.append([e])
            if ons and len(cols) == len(ons):
                k = [i for i, o in enumerate(ons) if abs(o - t) < 1e-6]
                if k:
                    counts["note found by order"] += 1
                    return cols[k[0]]
            hit = [e for e in lst if e["onset"] is not None and abs(e["onset"] - t) < 1e-6]
            if hit:
                counts["note found by beat (counts differ)"] += 1
            return hit
        used = set()
        for (kind, sy, sf, a, z, nm, bar0, bar1, amb) in tends:
            Es, Ee = find_ev(sy, sf, *a), find_ev(sy, sf, *z)
            if not Es or not Ee:
                counts["%s: a truth note has no written note at his beat" % kind] += 1
                continue
            ks, ke = {k for e in Es for k in e["keys"]}, {k for e in Ee for k in e["keys"]}
            xs, xe = min(e["cx"] for e in Es), max(e["cx"] for e in Ee)
            best = None
            for orl, d in arcs.items():
                if orl in used:
                    continue
                stf = d.get("staff")
                if not stf or (int(stf[0]), int(stf[1])) != (sy, sf):
                    # the binder's home may differ from the reader's staff; accept the home of the OFF run
                    home = (off_runs.get(orl) or {}).get("home") or ""
                    hk = home.split("/")
                    if not (len(hk) == 4 and (int(hk[2]), int(hk[3])) == (sy, sf)):
                        continue
                tl, tr = d["tip_ends"]
                for arm, runs in (("off", off_runs), ("on", on_runs)):
                    e = runs.get(orl) or {}
                    lh, rh = (e.get("left") or {}).get("head"), (e.get("right") or {}).get("head")
                    sc = None
                    if lh in ks and rh in ke:
                        sc = (0, abs(tr[0] - xe) + abs(tl[0] - xs), "both bound")
                    elif lh in ks and tr[0] > xs:
                        sc = (1, abs(tr[0] - xe), "left bound, measure right")
                    elif rh in ke and tl[0] < xe:
                        sc = (1, abs(tl[0] - xs), "right bound, measure left")
                    if sc and (best is None or sc[:2] < best[0][:2]):
                        best = (sc, orl, arm)
                    if sc:
                        break
            if best is None:
                # both ends open: the run whose two tips are nearest his two notes, each within the spacing either side
                for orl, d in arcs.items():
                    if orl in used:
                        continue
                    stf = d.get("staff")
                    if not stf or (int(stf[0]), int(stf[1])) != (sy, sf):
                        continue
                    tl, tr = d["tip_ends"]
                    sp = float(d["space_page_px"])
                    if abs(tl[0] - xs) < 3 * sp and abs(tr[0] - xe) < 3 * sp:
                        sc = (2, abs(tl[0] - xs) + abs(tr[0] - xe), "by its two tips")
                        if best is None or sc[:2] < best[0][:2]:
                            best = (sc, orl, "geom")
            if best is None:
                counts["%s: no arc of ours matched" % kind] += 1
                continue
            sc, orl, arm = best
            used.add(orl)
            counts["%s matched: %s" % (kind, sc[2])] += 1
            d = arcs[orl]
            sp = float(d["space_page_px"])
            lst = events[(sy, sf)]
            wit = AOE.witness_of_run({"left": d["tip_ink"].get("left"), "right": d["tip_ink"].get("right"), "own": d["tip_ink"].get("own") or []},
                                     notes, {"left": d["tip_ends"][0], "right": d["tip_ends"][1]}, sp)
            sides = []
            if sc[2] in ("both bound", "by its two tips"):
                sides = [("left", Es), ("right", Ee)]
            elif sc[2].startswith("left bound"):
                sides = [("right", Ee)]
            else:
                sides = [("left", Es)]
            for side, EN in sides:
                rows.append(dict(plate=P, page=PG, kind=kind, staff=nm, sys=sy, staff_i=sf, bars="%s-%s" % (bar0, bar1), t_start=a[1], t_stop=z[1],
                                 side=side, ordinal=orl, match=sc[2], match_arm=arm, sp=sp, tip=d["tip_ends"][0 if side == "left" else 1],
                                 tip_why=(d.get("tip_why") or [None, None])[0 if side == "left" else 1],
                                 truth_keys=[k for e in EN for k in e["keys"]],
                                 off=(off_runs.get(orl) or {}).get(side), on=(on_runs.get(orl) or {}).get(side),
                                 off_status=(off_runs.get(orl) or {}).get("status"), on_status=(on_runs.get(orl) or {}).get("status"),
                                 wit=wit.get(side), wit_keys=wit.get("keys"),
                                 staff_events=[{k: e[k] for k in ("cell", "onset", "keys", "ink", "box", "cx", "art", "pitch")} for e in lst],
                                 ambiguous=amb))
        # note -> keys of each witness note id
        pickle.dump({"note_of_head": notes["note_of_head"], "keys": notes["keys"], "stem_heads": notes["stem_heads"],
                     "stems": {sid: notes["strokes"][sid]["box"] for sid in notes["stem_heads"] if sid in notes["strokes"]}},
                    open("%s/%s.p%d.notes.pkl" % (OUT, P, PG), "wb"))
    json.dump(rows, open(OUT + "/ends.%s.json" % "_".join(p.replace(":", "") for p in pps), "w"), default=str)
    for k, v in sorted(counts.items()):
        print("%-70s %d" % (k, v))
    print("ends measured", len(rows))


if __name__ == "__main__":
    main(sys.argv[1:])
