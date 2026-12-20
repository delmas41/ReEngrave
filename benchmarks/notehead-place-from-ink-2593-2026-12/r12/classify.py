"""classify.py: every scored pitch row whose OFF and ON differ -> the head in its cell that moved, and how its ink place was read."""
import sys, json, re, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
W = S + "r11/wide-litolff/work/"
def rec(p):
    r = load_record(p); return r.get("record", r)
off, on = rec(W + "litolff.off.gathered.record.json"), rec(W + "litolff.on.gathered.record.json")
def idx(r):
    d = collections.defaultdict(dict)
    for k in ("observations", "abstentions", "verdicts"):
        for x in r.get(k, ()):
            d[x.get("subject")].setdefault(x.get("quantity"), x)
    return d
I0, I1 = idx(off), idx(on)
nat = lambda p: re.sub(r"[#b]+(?=-?\d)", "", p or "") if p else p
def how(s):
    ip = I1[s].get("notehead_staff_position_ink"); bp = I1[s].get("notehead_staff_position")
    if ip is None: return "none", None, None
    d = ip.get("detail") or {}
    if ip.get("value") is None: return "refused:" + str(ip.get("reason")), bp and bp.get("value"), None
    if d.get("head_place_bound"): k = "bound"
    elif "head_place_from_ink" in d: k = "reading"
    elif "stacked_upper_refused" in d: k = "stacked_upper"
    else: k = "box_fallback(" + str(d.get("ink_centre_why") or "centre") + ")"
    return k, bp and bp.get("value"), ip.get("value")
out = collections.Counter(); lines = []
for p in (2, 4, 6, 8, 9, 10):
    d = json.load(open(S + "r11cmp/p%d.json" % p))
    for r in d["rows"]:
        if r["kind"] != "pitch" or r["off"] == r["on"] or r["move"] in ("right->gone", "unwritten->right"): continue
        pre = "glyph/%d/%d/%d/%d/" % (p, r["system"], r["staff"], r["cell"])
        hits = [s for s in I1 if s and s.startswith(pre) and "pitch" in I1[s]
                and nat(I1[s]["pitch"].get("value")) == nat(r["on"]) and nat((I0.get(s, {}).get("pitch") or {}).get("value")) == nat(r["off"])]
        if not hits:
            k = "unmatched(accidental only?)" if nat(r["off"]) == nat(r["on"]) else "unmatched"
            out[(r["move"], k)] += 1; lines.append((r["move"], k, p, r["where"], r["sub"], r["truth"], r["off"], r["on"], "", "", "")); continue
        s = hits[0]; k, b, i = how(s)
        out[(r["move"], k)] += 1
        lines.append((r["move"], k, p, r["where"], r["sub"], r["truth"], r["off"], r["on"], s, b, i))
for k, v in sorted(out.items()): print(v, k)
print()
for l in sorted(lines, key=str): print(*l)
