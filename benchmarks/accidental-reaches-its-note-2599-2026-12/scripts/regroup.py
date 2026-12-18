"""2.599 round 3, item 2: the unread signs as one population -- group C (no finder reads the sign's ink) and group D's 'own sign unread' (the sign a
reader bound stands a space or more from this note's height and went elsewhere, so this note's own sign was never read) -- traced the way C was
(classify.py's first stage with no sign, with every box or by-ink claim at ANOTHER height set aside), then described by what the INK shows, on the
same features for the kept signs:
  held          sign ink an earlier page-wide claim holds (and whose)
  under_head    sign ink a confident head box holds, or the head-shaped blob block
  split         two or more upright pieces of a sign's length in the zone that the stroke map never joined (a sharp's or natural's two uprights)
  seed_word     the seed reader's refusal word on the zone's uprights
  size          the zone ink's height against the page's kept signs of that kind (small < 0.75x, tall > 1.3x)
A sign's own detector box also holds its ink on the replay, so 'held' counts only EARLIER page-wide claims: a barline or word rectangle (round 2's
wide-claims list, the piece's centre inside it as `held_strokes` holds) or a claim naming page strokes (an arc, a hairpin).
usage: regroup.py TRACE RP_TPL COUNT D_OWNER WIDE OUT"""
import json, sys, collections, statistics
T = json.load(open(sys.argv[1]))
rp_tpl, COUNT, DOWN, WIDE, OUT = sys.argv[2:7]
WIDE_OF = collections.defaultdict(set)
for w in json.load(open(WIDE)):
    # held as the reader holds it: the piece's CENTRE inside the rectangle (`page_accidental_ink.held_strokes`), never a mere overlap
    cx, cy = (w["piece_box"][0] + w["piece_box"][2]) / 2.0, (w["piece_box"][1] + w["piece_box"][3]) / 2.0
    if not (w["rect"][0] <= cx <= w["rect"][2] and w["rect"][1] <= cy <= w["rect"][3]):
        continue
    WIDE_OF[(w["page"], w["where"], w["his"], w["side"])].add(w["owner"])
count = json.load(open(COUNT))["rows"]
down = json.load(open(DOWN))
RP = {}


def rp(p):
    if p not in RP:
        d = json.load(open(rp_tpl % p))
        d["group_of"] = {m: g for g in d["groups"] for m in g["mem"]}
        d["held"], d["blocked"] = set(d["held"]), set(d["blocked"])
        RP[p] = d
    return RP[p]


def box4(s):
    x, y, w, h = s["box"]
    return [x, y, x + w, y + h]


def share_in(b, h):
    ix = min(b[2], h[2]) - max(b[0], h[0]); iy = min(b[3], h[3]) - max(b[1], h[1])
    return 0.0 if ix <= 0 or iy <= 0 else ix * iy / max(1.0, (b[2] - b[0]) * (b[3] - b[1]))


def features(r, own_height_only, wide_owners):
    sp, hb = r["sp"], r["head_box"]
    hcy = (hb[1] + hb[3]) / 2.0
    d = rp(r["page"])
    hx = hb[0]
    zone = (hx - 1.8 * sp, hcy - 2.2 * sp, hx + 0.15 * sp, hcy + 2.2 * sp)
    mem = []
    for s in d["strokes"]:
        b = box4(s)
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if zone[0] <= cx <= zone[2] and zone[1] <= cy <= zone[3] and not (s["kind"] == "horizontal" and s["len"] > 1.6) \
                and not (s["kind"] == "vertical" and s["len"] > 4.6):
            mem.append(s)
    f = {}
    if mem:
        f["h_sp"] = round((max(box4(s)[3] for s in mem) - min(box4(s)[1] for s in mem)) / sp, 2)
    else:
        f["h_sp"] = 0.0
    ups = [s for s in mem if s["kind"] == "vertical" and 1.0 <= s["len"] <= 4.6]
    ids = {s["i"] for s in ups}
    joined = lambda a, b: b["i"] in {j[0] if isinstance(j, list) else j for j in a.get("joined") or []} or \
        (a["i"] in d["group_of"] and b["i"] in d["group_of"][a["i"]]["mem"])
    f["uprights"] = len(ups)
    f["split"] = len(ups) >= 2 and not all(joined(a, b) or joined(b, a) for a in ups for b in ups if a["i"] < b["i"])
    f["held_by"] = sorted(set(wide_owners) | {d["owners"][str(s["i"])] for s in mem if d["owners"].get(str(s["i"]))})
    heads = [h[0] for h in d["heads"] if h[1] >= 0.5]
    f["under_head"] = any(s["i"] in d["blocked"] for s in mem) or any(share_in(box4(s), h) >= 0.5 for s in mem for h in heads if not (abs((h[1] + h[3]) / 2 - hcy) < 0.3 * sp and h[0] >= hx - 2))
    f["seed_word"] = sorted({w.split(":")[0] + ":" + w.split(":")[1] if ":" in w else w for s in ups for w in (d["trace"].get(str(s["i"])) or [])})
    # the first stage with no sign (classify.py), a box or by-ink claim at another height set aside
    accs = [a for a in r["det_accidentals"] if -0.5 <= a["dx_sp"] <= 3.6 and abs(a["dy_sp"]) <= (0.9 if own_height_only else 2.0) and not a["cls"].startswith("key")]
    own = [o for o in r["own_ink"] if not own_height_only or abs((o["area"][1] + o["area"][3]) / 2 - hcy) <= 0.9 * sp]
    if accs:
        a = min(accs, key=lambda a: a["dx_sp"])
        nota, ow = a.get("accidental_is_not_an_accidental"), a.get("accidental_owner")
        f["stage"] = ("boxed_refused:" + str(nota[2])) if nota and nota[1] is True else \
            ("boxed_bound_" + ("here" if ow[1] == r["rg"] else "elsewhere")) if ow and ow[0] == "decided" else "boxed_owner_abstained:" + str(ow and ow[2])
    elif own:
        o = own[0]
        f["stage"] = ("own_ink_bound_" + ("here" if o["owner"][1] == r["rg"] else "elsewhere")) if o["owner"] and o["owner"][0] == "decided" else "own_ink_owner_abstained:" + str(o["owner"] and o["owner"][2])
    elif f["h_sp"] < 1.8:
        f["stage"] = "no_sign_ink"
    else:
        sw = [w for s in ups for w in (d["trace"].get(str(s["i"])) or [])]
        grp = {tuple(d["group_of"][s["i"]]["mem"]): d["group_of"][s["i"]] for s in mem if s["i"] in d["group_of"]}
        gw = [w for g in grp.values() for w in g["why"]]
        f["stage"] = ("seed_refused:" + collections.Counter(sw).most_common(1)[0][0]) if sw else ("stack_refused:" + collections.Counter(gw).most_common(1)[0][0]) if gw \
            else "stack_taken" if grp and any(g["taken"] for g in grp.values()) else "stack_silent" if grp else ("unseen_held:" + ",".join(f["held_by"])) if f["held_by"] else "unseen_no_seed"
    return f


key = lambda o: (o["page"], o["where"], o["his"], o["side"])
F = {key(r) for r in down if r["side"] == "lost" and r.get("d_this") is not None and r["d_this"] >= 1.0 and r.get("value") != r.get("this_rg")}
rows = []
for o, r in zip(count, T):
    if not r.get("head_box"):
        continue
    pop = "C" if o["group"].startswith("C") else "D_own_unread" if key(o) in F else ("kept" if o["side"] == "kept" else None)
    if pop is None:
        continue
    f = features(r, own_height_only=(pop == "D_own_unread"), wide_owners=WIDE_OF.get(key(o), ()))
    rows.append(dict(pop=pop, page=o["page"], where=o["where"], his=o["his"], ours=o["ours"], kind=o["kind"], **f))
# page sizes from the kept signs of each kind (their zone height), and the size word
ref = collections.defaultdict(list)
for x in rows:
    if x["pop"] == "kept" and x["h_sp"] > 0:
        ref[(x["page"], x["kind"])].append(x["h_sp"])
for x in rows:
    rs = ref.get((x["page"], x["kind"])) or [v for (p, k), vs in ref.items() if k == x["kind"] for v in vs]
    m = statistics.median(rs) if rs else None
    x["ref_h"] = m
    x["size"] = None if not m or not x["h_sp"] else "small" if x["h_sp"] < 0.75 * m else "tall" if x["h_sp"] > 1.3 * m else "ok"


def label(x):
    """the one thing the ink shows first (in this order: a claim holds it, a head box holds it, its pieces were never joined, the seed refused it, its size)"""
    if x["held_by"]:
        return "held:" + "+".join(x["held_by"])
    if x["under_head"]:
        return "under_head"
    if x["split"]:
        return "split_uprights"
    if x["seed_word"]:
        return "seed:" + x["seed_word"][0]
    if x["size"] in ("small", "tall"):
        return "size:" + x["size"]
    return "other:" + x["stage"]


for x in rows:
    x["label"] = label(x)
json.dump(rows, open(OUT, "w"), indent=0)
lost = [x for x in rows if x["pop"] != "kept"]
kept = [x for x in rows if x["pop"] == "kept"]
print("population", collections.Counter(x["pop"] for x in rows))
print("first stage (D own-unread):", collections.Counter(x["stage"] for x in lost if x["pop"] == "D_own_unread").most_common())
print("\nby label (lost C / lost D / kept with the same first label):")
lab = collections.Counter(x["label"] for x in lost)
for l, n in lab.most_common():
    print("  %-40s %2d  (C %2d, D %2d)  kept %3d" % (l, n, sum(1 for x in lost if x["label"] == l and x["pop"] == "C"), sum(1 for x in lost if x["label"] == l and x["pop"] != "C"),
                                                    sum(1 for x in kept if x["label"] == l)))
print("\nfeature (not exclusive): lost / kept")
for name, fn in (("held", lambda x: bool(x["held_by"])), ("held by barline", lambda x: "barline" in x["held_by"]), ("held by word", lambda x: "word" in x["held_by"]),
                 ("under_head", lambda x: x["under_head"]), ("split", lambda x: x["split"]), ("seed refused", lambda x: bool(x["seed_word"])),
                 ("size small", lambda x: x["size"] == "small"), ("size tall", lambda x: x["size"] == "tall")):
    print("  %-18s %2d / %3d" % (name, sum(1 for x in lost if fn(x)), sum(1 for x in kept if fn(x))))
