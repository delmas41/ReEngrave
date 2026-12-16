"""Pair Sean's far notes with the written heads (hosts of the written file's traced symbols.json) by place, pitch and column."""
from common import *

def hosts_of(plate):
    s = json.load(open(ARM / ("%s.on.symbols.json" % plate)))
    out = collections.defaultdict(list)
    for h in s["hosts"]:
        if h["kind"] != "note":
            continue
        p = h["rg"].split("/")
        key = (int(p[1]), int(p[2]), int(p[3]), int(p[4]))
        h = dict(h); h["glyph"] = int(p[5]); h["key"] = key
        out[key].append(h)
    return out

def pitch_norm(p):
    """truth spelling 'Cb6' and the symbols file's host spelling (step + signed alter digit + octave: 'A-15' is Ab5, 'C14' is C#4) -> 'Cb6'.
    A printed natural 'n' is dropped."""
    if not p:
        return p
    m = re.fullmatch(r"([A-G])(bb|b|#|x|n)?(-?\d+)", p)
    if m and (m.group(2) is not None or len(m.group(3)) == 1 and int(m.group(3)) >= 0):
        # truth style (or a plain step+octave)
        if not (m.group(2) is None and False):
            if m.group(2) is not None or len(m.group(3)) == 1:
                return "%s%s%s" % (m.group(1), {"n": "", "x": "x"}.get(m.group(2) or "", m.group(2) or ""), m.group(3))
    m = re.fullmatch(r"([A-G])(-?\d)(\d)", p)           # host style with an alter digit
    if m:
        a = {-2: "bb", -1: "b", 0: "", 1: "#", 2: "x"}[int(m.group(2))]
        return "%s%s%s" % (m.group(1), a, m.group(3))
    return p


def pair_cell(truth, hosts):
    """truth: notes of one cell (dicts with pitch,t); hosts: written notes of that cell. -> list of (truth_note, host|None, how)"""
    res = {}
    left_h = list(hosts)
    # pass 1: same pitch, k-th occurrence in time order <-> k-th in x order
    by_p = collections.defaultdict(list)
    for i, n in enumerate(truth):
        by_p[pitch_norm(n["pitch"])].append(i)
    hp = collections.defaultdict(list)
    for h in hosts:
        hp[pitch_norm(h["pitch"])].append(h)
    for p, idxs in by_p.items():
        idxs = sorted(idxs, key=lambda i: truth[i]["t"])
        hs = sorted(hp.get(p, []), key=lambda h: h["cx"])
        if not hs:
            continue
        # if counts equal pair in order; else pair the first min(n) in order (extras/lost resolved by pass 2)
        if len(hs) == len(idxs):
            for i, h in zip(idxs, hs):
                res[i] = (h, "pitch")
                left_h.remove(h)
        else:
            # more truth than hosts or the reverse: pair greedily by relative order position
            m = min(len(hs), len(idxs))
            # choose hosts evenly across x order matching truth order from the left
            for i, h in zip(idxs[:m], hs[:m]):
                res[i] = (h, "pitch_order")
                left_h.remove(h)
    # x of each onset from the matched
    xs = collections.defaultdict(list)
    for i, (h, _) in res.items():
        xs[round(truth[i]["t"], 3)].append(h["cx"])
    for i, n in enumerate(truth):
        if i in res:
            continue
        t = round(n["t"], 3)
        if t in xs:
            x = sum(xs[t]) / len(xs[t])
            cand = [h for h in left_h if abs(h["cx"] - x) < 18]
            if cand:
                n_d = diat(pitch_norm(n["pitch"]))
                h = min(cand, key=lambda h: abs(diat(pitch_norm(h["pitch"])) - n_d))
                res[i] = (h, "column")
                left_h.remove(h)
    return [(truth[i], res[i][0] if i in res else None, res[i][1] if i in res else None) for i in range(len(truth))], left_h
