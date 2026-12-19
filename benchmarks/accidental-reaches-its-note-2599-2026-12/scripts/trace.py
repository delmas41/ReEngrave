"""2.599 count, part A: every lost note (and every kept note with a sign) traced through the saved record.

Inputs: the manager's data file (lost / read_right_with_a_sign), the baseline's symbols.json (hosts: the written head per note),
and a page slice of the 12-16 night record (`slice_pages.py`: the full GATHER/ADJUDICATE rows, which the baseline's mini-record
does not keep). For each note: the written head (baseline host), the same head in the night record (same glyph key, box checked),
its pitch / accidental verdicts there, and everything standing in the window LEFT of the head at its height:
  * detector accidental boxes (with their `accidental_is_not_an_accidental`, `accidental_owner`, staff-position rows),
  * own-ink accidental claims (`accidental_ink`),
  * the page strokes there (staff lines left out) and WHO holds each (a ledger claim naming it, a claim rectangle over its centre,
    a detector box covering it).
Writes one JSON row per note. usage: trace.py DATA SYMBOLS SLICE OUT"""
import json, sys, re, collections
from fractions import Fraction

DATA, SYM, SLICE, OUT = sys.argv[1:5]
data = json.load(open(DATA))
hosts = json.load(open(SYM))["hosts"]
rec = json.load(open(SLICE))["record"]

gbox, vby, oby = {}, collections.defaultdict(dict), collections.defaultdict(lambda: collections.defaultdict(list))
claims = collections.defaultdict(list)
pstrokes = collections.defaultdict(dict)
gstrokes = {}
cell_sp = {}
for o in rec["observations"]:
    q, s = o["quantity"], o["subject"]
    if q == "glyph_box":
        gbox[s] = o
    elif q == "claimed_area":
        claims[s.split("/")[1]].append(o)
    elif q == "page_stroke":
        pstrokes[s.split("/")[1]][o["detail"]["ordinal"]] = o
    elif q == "glyph_strokes":
        gstrokes[s] = o
    elif q == "cell_staff_space":
        cell_sp[s] = o["value"]
    oby[s][q].append(o)
for v in rec["verdicts"]:
    vby[v["subject"]][v["quantity"]] = v


def norm(p):
    """'Bb4' / 'B-14' / 'B4' -> (step, alter, octave)."""
    if p is None:
        return None
    m = re.match(r"^([A-G])(#{1,2}|b{1,2}|-?\d)?(-?\d)$", p)
    if not m:
        m2 = re.match(r"^([A-G])(-?\d)(-?\d)$", p)
        return None if not m2 else (m2.group(1), int(m2.group(2)), int(m2.group(3)))
    st, a, o = m.group(1), m.group(2), int(m.group(3))
    if a is None:
        alt = 0
    elif a.startswith("#"):
        alt = len(a)
    elif a.startswith("b"):
        alt = -len(a)
    else:
        alt = int(a)
    return (st, alt, o)


def host_pitch(h):
    p = h.get("pitch")
    if not p:
        return None
    m = re.match(r"^([A-G])(-?[12])?(-?\d)$", p)
    if m and m.group(2) is not None and len(p) >= 3:
        # 'B-14' : step B, alter -1, octave 4; 'B5': natural
        return (m.group(1), int(m.group(2)), int(m.group(3)))
    m = re.match(r"^([A-G])(\d)$", p)
    return (m.group(1), 0, int(m.group(2))) if m else None


hosts_by_cell = collections.defaultdict(list)
for h in hosts:
    if h["kind"] != "note" or not h.get("rg"):
        continue
    p = h["rg"].split("/")
    if p[0] != "glyph":
        continue
    hosts_by_cell[tuple(int(x) for x in p[1:5])].append(h)


def find_host(it, pitch):
    c = (it["page"], it["system"], it["staff"], it["cell"])
    cand = [h for h in hosts_by_cell.get(c, []) if float(Fraction(h["onset"])) == float(it["beat"])]
    exact = [h for h in cand if host_pitch(h) == pitch]
    if exact:
        return exact[0], "pitch+onset"
    same_line = [h for h in cand if host_pitch(h) and host_pitch(h)[0] == pitch[0] and host_pitch(h)[2] == pitch[2]]
    if same_line:
        return same_line[0], "step+onset"
    return None, "no_host"


def sp_of(page, sy, st, ce):
    v = cell_sp.get("cell/%d/%d/%d/%d" % (page, sy, st, ce))
    if isinstance(v, (int, float)) and 8 < v < 40:
        return float(v)
    return 15.75


def overlaps(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def trace(it, side):
    pitch_ours = norm(it.get("ours")) if side == "lost" else norm(it["his"])
    if side == "kept":
        rg = it["signs"][0][0]
        h = next((x for x in hosts if x.get("rg") == rg and x["kind"] == "note"), None)
        how = "signs[0]"
    else:
        h, how = find_host(it, pitch_ours)
    row = dict(side=side, where=it["where"], page=it["page"], system=it["system"], staff=it["staff"], cell=it["cell"], beat=it["beat"],
               his=it["his"], ours=it.get("ours"), seen=it.get("seen"), host_how=how)
    if h is None:
        return row
    page, sy, st, ce = it["page"], it["system"], it["staff"], it["cell"]
    sp = sp_of(page, sy, st, ce)
    hb = h["box"]
    row.update(rg=h["rg"], head_box=[round(v, 1) for v in hb], sp=sp, host_pitch=h.get("pitch"), host_blue=h.get("blue"), host_sub=h.get("sub"))
    g = gbox.get(h["rg"])
    if g:
        nb = g["detail"]["bbox_page_px"]
        row["night_box_same"] = max(abs(a - b) for a, b in zip(nb, hb)) < 2.0
        row["head_class"], row["head_conf"] = g["value"][0], round(g["score"] or 0, 2)
    for q in ("pitch", "accidental", "notehead_is_not_a_notehead"):
        v = vby.get(h["rg"], {}).get(q)
        if v:
            row["night_" + q] = [v["outcome"], v["value"], v["decider"], v["reason"]]
    hcy = (hb[1] + hb[3]) / 2.0
    W = (hb[0] - 3.2 * sp, hcy - 2.2 * sp, hb[0] + 0.3 * sp, hcy + 2.2 * sp)
    row["window"] = [round(v) for v in W]
    # detector accidental boxes (and any box) in the window
    accs, boxes = [], []
    pre = "glyph/%d/%d/%d/" % (page, sy, st)
    for s, o in gbox.items():
        if not s.startswith(pre):
            continue
        b = o["detail"]["bbox_page_px"]
        if not overlaps(b, W) or s == h["rg"]:
            continue
        cls = o["value"][0]
        ent = dict(g=s, cls=cls, conf=round(o["score"] or 0, 2), box=[round(v) for v in b], dx_sp=round((hb[0] - b[2]) / sp, 2),
                   dy_sp=round(((b[1] + b[3]) / 2 - hcy) / sp, 2))
        if o["detail"].get("category") == "accidental" or cls.lower().startswith("accidental"):
            for q in ("accidental_is_not_an_accidental", "accidental_owner"):
                v = vby.get(s, {}).get(q)
                if v:
                    ent[q] = [v["outcome"], v["value"], v["reason"], v.get("margin")]
            asp = oby[s].get("accidental_staff_position")
            if asp:
                d = asp[0]["detail"]
                ent["asp"] = dict(value=asp[0]["value"], alteration=d.get("alteration"), family=(d.get("family") or {}).get("type"),
                                  why=(d.get("family") or {}).get("why"), shape=(d.get("shape") or {}).get("shape"))
            accs.append(ent)
        else:
            nn = vby.get(s, {}).get("notehead_is_not_a_notehead")
            if nn:
                ent["nn"] = [nn["value"], nn["reason"]]
            boxes.append(ent)
    row["det_accidentals"], row["det_other_boxes"] = accs, boxes
    # own-ink claims in the window
    own = []
    for o in claims[str(page)]:
        d = o["detail"]
        if d.get("owner") != "accidental_ink":
            continue
        a = o["value"] if isinstance(o["value"], list) and len(o["value"]) == 4 else d.get("area")
        if isinstance(a, list) and len(a) == 4 and all(isinstance(x, (int, float)) for x in a) and overlaps(a, W):
            og = d.get("owner_glyph")
            v = vby.get(og, {}).get("accidental_owner") if og else None
            own.append(dict(kind=d.get("kind"), area=[round(x) for x in a], fused=d.get("fused"), owner_glyph=og,
                            owner=v and [v["outcome"], v["value"], v["reason"]]))
    row["own_ink"] = own
    # page strokes in the window and their holders
    named = collections.defaultdict(list)
    rects = []
    for o in claims[str(page)]:
        d = o["detail"]
        for k in (d.get("page_strokes") or []):
            if isinstance(k, int):
                named[k].append(d.get("owner"))
        if d.get("unit") == "area" and isinstance(o["value"], list) and len(o["value"]) == 4:
            rects.append((d.get("owner"), o["value"], (d.get("own_ink") or {}).get("page_strokes")))
    covered = collections.defaultdict(list)
    for s, o in gstrokes.items():
        if not s.startswith("glyph/%d/" % page):
            continue
        for e in o["detail"].get("page_ink") or []:
            if isinstance(e, list) and len(e) >= 3 and e[0] >= 0 and e[2] == 0:
                covered[e[0]].append(gbox[s]["value"][0] if s in gbox else s)
    strokes = []
    for k, o in pstrokes[str(page)].items():
        b = o["detail"]["bbox_page_px"]
        if not overlaps(b, W):
            continue
        L = o["detail"].get("length_spaces") or 0.0
        if o["value"] == "horizontal" and L > 2.2:
            continue
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if cx > hb[0] + 0.2 * sp:
            continue
        rh = [r[0] for r in rects if r[1][0] <= cx <= r[1][2] and r[1][1] <= cy <= r[1][3]]
        strokes.append(dict(i=k, kind=o["value"], box=[round(v) for v in b], len=L, named=named.get(k, []), rect=rh,
                            det=covered.get(k, []), staff=o["detail"].get("staff")))
    row["strokes"] = sorted(strokes, key=lambda s: s["box"][0])
    return row


out = [trace(it, "lost") for it in data["lost"]] + [trace(it, "kept") for it in data["read_right_with_a_sign"]]
json.dump(out, open(OUT, "w"), indent=0)
print(collections.Counter((r["side"], r["host_how"]) for r in out))
print(collections.Counter((r["side"], r.get("night_box_same")) for r in out))
