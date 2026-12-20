"""2.599 count, part A: group every lost and every kept sign by what the INK shows and where it is lost.

Reads trace.json (trace.py) and the six page replays (replay.py: the page map's strokes, the seed trace, the fused-stack groups,
what the reader found). For each note, in the head's own rows, on the page map's strokes (staff lines erased):
  SIGN ZONE: from 1.8 spaces left of the head's ink to the head's ink, 2.2 spaces up and down. The strokes there that are not the
  note's own (not inside the head's columns) are the candidate sign's ink; its height and how the stroke map cut it are recorded.
  TIED IN: an arc claim ending within 2 spaces left of the head at its height (a tie carries its accidental across the barline).
First stage with no sign:
  boxed_*        a detector accidental box beside the head (bound here / bound elsewhere / abstained / refused)
  own_ink_*      a by-ink claim beside the head (bound here / elsewhere / abstained)
  no_sign_ink    nothing of a sign's height in the zone (not a sign before this note)
  seed_*         sign ink there and the by-ink reader looked at it: the seed's refusal word
  stack_*        sign ink there, cut into a fused group the stack finder looked at: its refusal word
  unseen_*       sign ink there and neither finder looked at it: why (no stroke of a stem's length; held; ...)
usage: classify.py TRACE RP_TPL OUT"""
import json, sys, collections

T = json.load(open(sys.argv[1]))
rp_tpl, OUT = sys.argv[2], sys.argv[3]
RP = {}


def rp(p):
    if p not in RP:
        d = json.load(open(rp_tpl % p))
        d["by_i"] = {s["i"]: s for s in d["strokes"]}
        d["group_of"] = {}
        for g in d["groups"]:
            for m in g["mem"]:
                d["group_of"][m] = g
        d["found_of"] = {}
        for f in d["found"]:
            for m in f["members"]:
                d["found_of"][m] = f
        d["held"] = set(d["held"])
        d["blocked"] = set(d["blocked"])
        RP[p] = d
    return RP[p]


def box4(s):
    x, y, w, h = s["box"]
    return [x, y, x + w, y + h]


def classify(r):
    if not r.get("head_box"):
        return dict(stage="no_host")
    sp, hb = r["sp"], r["head_box"]
    hcy = (hb[1] + hb[3]) / 2.0
    d = rp(r["page"])
    # 1. detector boxes / by-ink claims beside the head (the trace's)
    accs = [a for a in r["det_accidentals"] if -0.5 <= a["dx_sp"] <= 3.6 and abs(a["dy_sp"]) <= 2.0 and not a["cls"].startswith("key")]
    res = dict(sp=sp)
    # 2. the ink in the sign zone (page map strokes, staff lines erased)
    hx = hb[0]
    zone = (hx - 1.8 * sp, hcy - 2.2 * sp, hx + 0.15 * sp, hcy + 2.2 * sp)
    mem = []
    for s in d["strokes"]:
        b = box4(s)
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if not (zone[0] <= cx <= zone[2] and zone[1] <= cy <= zone[3]):
            continue
        if s["kind"] == "horizontal" and s["len"] > 1.6:
            continue
        if s["kind"] == "vertical" and s["len"] > 4.6:
            continue        # a stem (the note's own or a neighbour's), not a sign
        if s["kind"] in ("barline",):
            continue
        mem.append(s)
    if mem:
        y0, y1 = min(box4(s)[1] for s in mem), max(box4(s)[3] for s in mem)
        x0, x1 = min(box4(s)[0] for s in mem), max(box4(s)[2] for s in mem)
        res["zone_h_sp"], res["zone_w_sp"] = round((y1 - y0) / sp, 2), round((x1 - x0) / sp, 2)
    else:
        res["zone_h_sp"] = res["zone_w_sp"] = 0.0
    res["zone_kinds"] = sorted(collections.Counter(s["kind"] for s in mem).items())
    res["zone_ids"] = [s["i"] for s in mem]
    # tied in: an arc claim ends just left of the head at its height
    tie = False
    for st in r["strokes"]:
        pass
    res["tied_in"] = any(("arc" in (st["named"] or [])) for st in r["strokes"]
                         if hx - 2.0 * sp <= st["box"][2] <= hx + 0.3 * sp and abs((st["box"][1] + st["box"][3]) / 2 - hcy) <= 1.2 * sp)
    if accs:
        a = min(accs, key=lambda a: a["dx_sp"])
        nota, own = a.get("accidental_is_not_an_accidental"), a.get("accidental_owner")
        res["box"] = a
        if nota and nota[1] is True:
            res["stage"] = "boxed_refused:" + str(nota[2])
        elif own and own[0] == "decided":
            res["stage"] = "boxed_bound_here" if own[1] == r["rg"] else "boxed_bound_elsewhere"
        else:
            res["stage"] = "boxed_owner_abstained:" + str(own and own[2])
        return res
    if r["own_ink"]:
        o = r["own_ink"][0]
        res["own"] = o
        if o["owner"] and o["owner"][0] == "decided":
            res["stage"] = "own_ink_bound_here" if o["owner"][1] == r["rg"] else "own_ink_bound_elsewhere"
        else:
            res["stage"] = "own_ink_owner_abstained:" + str(o["owner"] and o["owner"][2])
        return res
    if res["zone_h_sp"] < 1.8:
        res["stage"] = "no_sign_ink" + ("+tied_in" if res["tied_in"] else "")
        return res
    # 3. what the by-ink finders said of that ink
    seeds = [(s["i"], d["trace"].get(str(s["i"]))) for s in mem if s["kind"] == "vertical"]
    held = [s["i"] for s in mem if s["i"] in d["held"]]
    owners = sorted({d["owners"].get(str(s["i"])) for s in mem if d["owners"].get(str(s["i"]))})
    groups = {tuple(d["group_of"][s["i"]]["mem"]): d["group_of"][s["i"]] for s in mem if s["i"] in d["group_of"]}
    res.update(seeds=seeds, held=held, owners=owners, groups=[dict(mem=g["mem"], why=g["why"], taken=g["taken"]) for g in groups.values()])
    res["n_vertical_seedlen"] = sum(1 for s in mem if s["kind"] == "vertical" and 1.9 <= s["len"] <= 4.6)
    sw = [w for _i, ws in seeds if ws for w in ws]
    gw = [w for g in groups.values() for w in g["why"]]
    if sw:
        res["stage"] = "seed_refused:" + collections.Counter(sw).most_common(1)[0][0]
    elif gw:
        res["stage"] = "stack_refused:" + collections.Counter(gw).most_common(1)[0][0]
    elif groups and any(g["taken"] for g in groups.values()):
        res["stage"] = "stack_taken"
    elif groups:
        res["stage"] = "stack_silent"
    elif held:
        res["stage"] = "unseen_held:" + ",".join(owners or ["box"])
    else:
        res["stage"] = "unseen_no_seed"
    return res


out = []
for r in T:
    c = classify(r)
    out.append(dict(side=r["side"], where=r["where"], page=r["page"], rg=r.get("rg"), his=r["his"], ours=r.get("ours"), seen=r.get("seen"),
                    beat=r["beat"], head_class=r.get("head_class"), host_sub=r.get("host_sub"), **c))
json.dump(out, open(OUT, "w"), indent=0)
for side in ("lost", "kept"):
    print(side, collections.Counter(o["stage"] for o in out if o["side"] == side).most_common())
