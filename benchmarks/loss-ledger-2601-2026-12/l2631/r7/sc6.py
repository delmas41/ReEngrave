"""L2631 r5 scorer: the gate on the right heads, his place taken under HIS page's clef (hisclef.py). usage: sc5.py fs|bra TAG [BASE]
BASE (default r4/run.PL.X.json = round 4 reproduced) is the run to say what moved against."""
import json, sys, os, re, collections
sys.argv_ = list(sys.argv)
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 else ""
BASE = sys.argv[3] if len(sys.argv) > 3 else f"{L}/r4/run.{PL}.X.json"
HIS = os.environ.get("HISCLEF", "1") == "1"
sys.argv = [sys.argv[0], PL]
sys.path.insert(0, f"{L}/r5")
import hisclef as HC
ST = "CDEFGAB"
# truth open (manager 12-23): full-size p5 Flute bars 168-169, the two hollow heads printed against three notes in his truth
OPEN = {(5, "Flute bar 168"), (5, "Flute bar 169")}


R_ = os.path.expanduser("~/Desktop/ReEngrave-measure-raw-1223/report")
EV = collections.defaultdict(set)
for p_ in HC.PAGES:
    for it in json.load(open(HC.SCORE(p_)))["items"]:
        m_ = re.fullmatch(r"([A-G])([#bnx]*)(-?\d)", it["truth"] or "") if it["kind"] == "pitch" else None
        if m_: EV[(p_, it["system"], it["staff"], it["cell"], it["t"])].add(int(m_.group(3)) * 7 + ST.index(m_.group(1)))
SECOND = os.environ.get("SECOND", "1") == "1"


def box_note(r):
    """his note whose head the box holds. At a SECOND (two of his notes a step apart at that beat) the lower head stands left of the
    stem and the upper right of it, whichever way the stem goes: the box's side of its stem (read from the ink) names his note.
    Our file can write one pitch on the wrong head of a second and still be paired to his note by pitch (Flute 250, 230)."""
    m = re.fullmatch(r"([A-G])([#bnx]*)(-?\d)", r["his"]); d0 = int(m.group(3)) * 7 + ST.index(m.group(1))
    if not SECOND: return d0
    s = EV.get((r["page"], r["sys"], r["staff"], r["cell"], r["t"]), set())
    side = r["f"].get("stem_side")
    if (d0 - 1 in s) and (d0 + 1 in s): return d0          # a cluster: left as it was
    if side == "right" and d0 - 1 in s: return d0 - 1      # the head stands left of its stem: the lower note of the second
    if side == "left" and d0 + 1 in s: return d0 + 1       # right of its stem: the upper note
    return d0


def qh(r):
    if not HIS: return r["q_his"]
    tp = HC.his_top(r["page"], r["sys"], r["staff"], r["cell"], r["t"])
    hd = box_note(r)
    hp = tp - hd
    return -hp if r["side"] == "above" else hp - 8


def v(f, r):
    if not f.get("ok"): return "cannot"
    return "agree" if f["q"] == qh(r) else "disagree"


def load(fn):
    rows = json.load(open(fn))
    return [r for r in rows if (r["page"], r["where"]) not in OPEN]


def why(f):
    w = f.get("why", "")
    if w.startswith("witnesses_disagree"): return "two readings disagree"
    return w


if __name__ == "__main__":
    fn = TAG if TAG.endswith(".json") else f"{L}/r6/run.{PL}.{TAG}.json"
    rows = load(fn); base = {(r["page"], r["where"], r["his"], str(r["box"])): r for r in load(BASE)}
    R = [r for r in rows if r["lab"] == "right"]
    n_open = len([r for r in json.load(open(fn)) if (r["page"], r["where"]) in OPEN and r["lab"] == "right"])
    print(PL, TAG, "right heads", len(R), "(truth open, left out: %d)" % n_open, dict(collections.Counter(v(r["f"], r) for r in R)))
    mv = []
    for r in R:
        b = base.get((r["page"], r["where"], r["his"], str(r["box"])))
        if b is None: continue
        vb = v(b["f"], dict(b, q_his=b["q_his"])) if not HIS else v(b["f"], b)
        va = v(r["f"], r)
        if va != vb: mv.append((vb, va, r))
    print(" moved vs base:", sorted(collections.Counter((a, b) for a, b, _ in mv).items()))
    if os.environ.get("MOVED"):
        for a, b, r in mv:
            if "disagree" in (a, b) or os.environ.get("MOVED") == "all":
                print("   %s -> %s  p%d %-20s %-6s his %s q_his %s  now %s" % (a, b, r["page"], r["where"], r["kind"], r["his"], qh(r), r["f"].get("q") if r["f"].get("ok") else r["f"].get("why")))
    print(" cannot why:", collections.Counter(why(r["f"]) for r in R if v(r["f"], r) == "cannot").most_common())
    print(" disagree:")
    for r in R:
        if v(r["f"], r) == "disagree":
            f = r["f"]; print("   p%d %-22s %-6s his %s q%s vs his q%s n=%s how=%s" % (r["page"], r["where"], r["kind"], r["his"], f["q"], qh(r), f.get("n_heads"), f.get("how")))
    for lab in ("one_off", "further"):
        S = [r for r in rows if r["lab"] == lab]
        if not S: continue
        hisq = sum(1 for r in S if r["f"].get("ok") and r["f"]["q"] == qh(r))
        ours = sum(1 for r in S if r["f"].get("ok") and r.get("q_ours") is not None and r["f"]["q"] == r["q_ours"])
        spk = sum(1 for r in S if r["f"].get("ok"))
        print(" LOST", lab, len(S), "speaks", spk, "at his", hisq, "at ours", ours, "elsewhere", spk - hisq - ours, "silent", len(S) - spk)
