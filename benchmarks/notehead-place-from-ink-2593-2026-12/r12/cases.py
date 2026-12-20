"""cases.py: for each scored right->wrong cell, every head in it: OFF/ON pitch, box place, ink place (or refusal), ink detail."""
import sys, json
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
W = "/private/tmp/claude-501/s/939606582134/scratchpad/r11/wide-litolff/work/"
def rec(p):
    r = load_record(p); return r.get("record", r)
off, on = rec(W + "litolff.off.gathered.record.json"), rec(W + "litolff.on.gathered.record.json")
def idx(r):
    d = {}
    for k in ("observations", "abstentions", "verdicts"):
        for x in r.get(k, ()):
            d.setdefault(x.get("subject"), []).append((k, x))
    return d
I0, I1 = idx(off), idx(on)
cells = [l.split() for l in open(sys.argv[1]) if l.strip()]
for c in cells:
    pre = "glyph/%s/%s/%s/%s/" % tuple(c[:4]); print("==", " ".join(c))
    for s in sorted(k for k in I1 if k and k.startswith(pre)):
        rows = I1[s]
        gb = [x for k, x in rows if x.get("quantity") == "glyph_box"]
        if not gb or "notehead" not in gb[0]["value"][0]: continue
        def get(I, q):
            for k, x in I.get(s, []):
                if x.get("quantity") == q: return (x.get("value"), x.get("reason"), x.get("detail"))
            return None
        p0, p1 = get(I0, "pitch"), get(I1, "pitch")
        bp, ip = get(I1, "notehead_staff_position"), get(I1, "notehead_staff_position_ink")
        b = gb[0]["detail"]["bbox_page_px"]
        print(" ", s.split("/")[-1], gb[0]["value"][0], [round(v) for v in b], "OFF", p0 and p0[0], "ON", p1 and (p1[0], p1[1]), "box", bp and bp[0], "ink", ip and (ip[0], ip[1]), json.dumps(ip and ip[2])[:200])
