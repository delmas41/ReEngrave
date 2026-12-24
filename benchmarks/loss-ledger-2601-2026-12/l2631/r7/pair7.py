"""L2631 r7 THE COMPARISON, re-paired (read-only; nothing of the pipeline). Two changes against round 6's rows:

1. PRINT ORDER, NOT A SHIFTED ONSET. His note events in a bar (his pitch items grouped by beat, in beat order) are paired with
   our written note events in that bar (our heads grouped by onset, in the order their boxes stand left to right -- the print
   order). Where the two counts agree the k-th pairs with the k-th; where they differ (a head or a whole event lost or added) the
   two sequences are aligned with gaps, and a pairing is used only if EVERY best alignment gives it (else "cannot pair").
   Before (the scorer's pairing): his note at beat t was paired with our note at onset t, so a bar that lost an eighth rest
   paired each printed head with his previous note.
2. ORDER ON THE STEM, NOT THE BOX. Inside a paired event our heads and his notes are each ordered from the staff outward and
   paired by that order where the counts agree; otherwise by nearest pitch (labelled "nearest").

OVERRIDES (Sean 2026-12-23, his words on the print-against-truth sheet; the truth files are NOT edited -- another session
regenerates them): "Oboes bar 32 F bassoon bar 89 C oboe 249 G flute 168 is a box around 2 notes A Nat and Eb."
and, 23:10, "Clarinets 18 box is around an E" (no change of his file needed: the pairing).
"""
import json, re, collections, itertools, os, sys
from fractions import Fraction
R = os.path.expanduser("~/Desktop/ReEngrave-measure-raw-1223/report")
ST = "CDEFGAB"
CFG = {"fs": (R + "/truth/new/fs.whole.off.symbols.json", lambda p: R + f"/truth/score.new.p{p}.json"),
       "bra": (R + "/brahms/truth/new/whole.symbols.json", lambda p: R + f"/brahms/truth/score.new.p{p}.json")}
# (page, where, his truth) -> new truth, or None = no such note printed. QUOTE beside each.
OVERRIDE = {
    (1, "Oboes bar 32", "G5"): ("F5", "Oboes bar 32 F"),
    (3, "Bassoon bar 89", "D4"): ("C4", "bassoon bar 89 C"),
    (8, "Oboe bar 249", "Ab5"): ("G5", "oboe 249 G"),
    (5, "Flute bar 168", "C6"): (None, "flute 168 is a box around 2 notes A Nat and Eb"),
    (5, "Flute bar 169", "C6"): (None, "flute 168 is a box around 2 notes A Nat and Eb"),
    (1, "Clarinets bar 18", "A3", 1.0): ("E4", "Clarinets 18 box is around an E"),
}
USE_OVERRIDE = os.environ.get("OVR", "1") == "1"
PRINT_ORDER = os.environ.get("PORDER", "1") == "1"
EXACT_OFF = os.environ.get("EXACT_OFF", "0") == "1"
STACK_ORDER = os.environ.get("SORDER", "1") == "1"


def dia(s):
    m = re.fullmatch(r"([A-G])([#bnx]*)(-?\d)", s or "")
    return int(m.group(3)) * 7 + ST.index(m.group(1)) if m else None


def dia_host(s):
    m = re.fullmatch(r"([A-G])(-?[12])?(\d)", s or "")
    return int(m.group(3)) * 7 + ST.index(m.group(1)) if m else None


def items(PL, p):
    out = []
    for it in json.load(open(CFG[PL][1](p)))["items"]:
        if it["kind"] != "pitch": continue
        it = dict(it)
        k = (p, it["where"], it["truth"]); kt = k + (float(it["t"]),)
        if USE_OVERRIDE and (k in OVERRIDE or kt in OVERRIDE):
            new, q = OVERRIDE.get(kt) or OVERRIDE[k]
            if new is None: continue
            it["truth"] = new; it["override"] = q
        out.append(it)
    return out


def build(PL, pages):
    hosts = [h for h in json.load(open(CFG[PL][0]))["hosts"] if h["kind"] == "note" and h.get("rg")]
    ours = collections.defaultdict(list)
    for h in hosts:
        k = h["rg"].split("/"); ours[(int(k[1]), int(k[2]), int(k[3]), int(k[4]))].append(h)
    his = collections.defaultdict(list)
    for p in pages:
        for it in items(PL, p):
            his[(p, it["system"], it["staff"], it["cell"])].append(it)
    return ours, his


def events_ours(hs):
    g = collections.defaultdict(list)
    for h in hs: g[Fraction(h["onset"])].append(h)
    ev = sorted(g.values(), key=lambda e: min(h["box"][0] for h in e))
    return ev


def events_his(its):
    g = collections.defaultdict(list)
    for it in its: g[float(it["t"])].append(it)
    return [g[t] for t in sorted(g)]


def cost(eo, eh):
    do = [dia_host(h["pitch"]) for h in eo]; dh = [dia(i["truth"]) for i in eh]
    do = [d for d in do if d is not None]; dh = [d for d in dh if d is not None]
    if not do or not dh: return 2.0
    return sum(min(2, min(abs(a - b) for b in dh)) for a in do) / len(do)


def align(EO, EH, gap=1.5):
    """all best alignments; -> dict our_index -> his_index or None (cannot pair)"""
    n, m = len(EO), len(EH)
    if n == m and PRINT_ORDER: return {i: i for i in range(n)}
    C = [[cost(a, b) for b in EH] for a in EO]
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): D[i][0] = i * gap
    for j in range(1, m + 1): D[0][j] = j * gap
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j - 1] + C[i - 1][j - 1], D[i - 1][j] + gap, D[i][j - 1] + gap)
    pairs = []

    def walk(i, j, acc):
        if len(pairs) > 50: return
        if i == 0 and j == 0: pairs.append(dict(acc)); return
        if i > 0 and j > 0 and abs(D[i][j] - (D[i - 1][j - 1] + C[i - 1][j - 1])) < 1e-9:
            acc[i - 1] = j - 1; walk(i - 1, j - 1, acc); del acc[i - 1]
        if i > 0 and abs(D[i][j] - (D[i - 1][j] + gap)) < 1e-9:
            acc[i - 1] = None; walk(i - 1, j, acc); del acc[i - 1]
        if j > 0 and abs(D[i][j] - (D[i][j - 1] + gap)) < 1e-9:
            walk(i, j - 1, acc)
    walk(n, m, {})
    res = {}
    for i in range(n):
        vals = {a.get(i) for a in pairs}
        if len(vals) == 1: res[i] = vals.pop(); continue
        # several best alignments: the one that keeps the onset our file gave it, if that is among them
        on = Fraction(EO[i][0]["onset"])
        same = [j for j in vals if j is not None and abs(float(EH[j][0]["t"]) - float(on)) < 1e-9]
        res[i] = same[0] if same else "cannot"
    return res


def repair(PL, rows, his_top):
    """rows: round-6 row dicts (with rg). Returns new rows with t / his / lab / q-related fields renewed and 'pair' = how."""
    pages = sorted(set(r["page"] for r in rows))
    ours, his = build(PL, pages)
    cache = {}
    out = []
    for r in rows:
        r = dict(r); r["his0"] = r["his"]; r["t0"] = r["t"]; r["lab0"] = r["lab"]
        if not r.get("rg"): out.append(r); continue
        key = (r["page"], r["sys"], r["staff"], r["cell"])
        if key not in cache:
            EO = events_ours(ours.get(key, [])); EH = events_his(his.get(key, []))
            cache[key] = (EO, EH, align(EO, EH) if PRINT_ORDER else None)
        EO, EH, A = cache[key]
        host = next((h for h in ours.get(key, []) if h["rg"] == r["rg"]), None)
        if host is None: r["pair"] = "no_host"; out.append(r); continue
        if PRINT_ORDER and not EXACT_OFF:
            # never undo an exact match: his note at the onset our file gave, with our pitch, stays paired (only a mismatch is re-paired)
            same_t = [i for i in his.get(key, []) if abs(float(i["t"]) - float(Fraction(host["onset"]))) < 1e-9 and dia(i["truth"]) == dia_host(host["pitch"])]
            if same_t and r["lab0"] == "right": r["pair"] = "onset_exact"; out.append(r); continue
        if PRINT_ORDER:
            k = next(i for i, e in enumerate(EO) if host in e)
            j = A.get(k)
            if j == "cannot": r["pair"] = "cannot_pair"; r["lab"] = "cannot_pair"; out.append(r); continue
            if j is None: r["pair"] = "ours_extra"; r["lab"] = "ours_extra"; out.append(r); continue
            eh = EH[j]; eo = EO[k]
        else:
            eh = [i for i in his.get(key, []) if abs(float(i["t"]) - float(r["t"])) < 1e-9]; eo = [h for h in ours.get(key, []) if Fraction(h["onset"]) == Fraction(host["onset"])]
        # order on the stem / at the beat, from the staff outward
        sgn = 1 if r["side"] == "above" else -1
        os_ = sorted(eo, key=lambda h: sgn * (dia_host(h["pitch"]) or 0))
        hs_ = sorted(eh, key=lambda i: sgn * (dia(i["truth"]) or 0))
        dh = dia_host(host["pitch"])
        if STACK_ORDER and len(os_) == len(hs_):
            pick = hs_[os_.index(host)]; how = "order"
        else:
            pick = min(hs_, key=lambda i: abs((dia(i["truth"]) or 0) - dh)); how = "nearest"
        r["his"] = pick["truth"]; r["t"] = float(pick["t"]); r["pair"] = how
        if pick.get("override"): r["override"] = pick["override"]
        hd = dia(pick["truth"])
        if (pick["truth"], float(pick["t"])) == (r["his0"], float(r["t0"])) and not pick.get("override"): out.append(r); continue
        tp = his_top(r["page"], r["sys"], r["staff"], r["cell"], r["t"])
        hp = tp - hd
        changed = (r["his"], r["t"]) != (r["his0"], float(r["t0"]))
        if -1 < hp < 9 and changed: r["lab"] = "his_in_staff"
        else:
            r["lab"] = "right" if hd == dh else ("one_off" if abs(hd - dh) == 1 else "further")
        out.append(r)
    return out
