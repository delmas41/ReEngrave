"""2.402: OFF vs ON symbols.json -- hosts present in one arm only, by kind and page, matched by (kind, page, rounded centre); a few examples each."""
import json, sys, collections


def load(p):
    d = json.load(open(p))
    out = collections.Counter()
    ex = {}
    for h in d.get("hosts") or []:
        k = (h.get("kind"), h.get("page"), round(h.get("cx") or 0, -1), round(h.get("cy") or 0, -1), h.get("type"), h.get("text") if "text" in h else None)
        out[k] += 1
        ex[k] = h
    return out, ex


a, ea = load(sys.argv[1])
b, eb = load(sys.argv[2])
only_off = a - b
only_on = b - a
for name, d, e in (("OFF only", only_off, ea), ("ON only", only_on, eb)):
    c = collections.Counter((k[0], k[1]) for k in d.elements())
    print(name, dict(c))
    for k in list(d)[:int(sys.argv[3]) if len(sys.argv) > 3 else 6]:
        h = e[k]
        print("   ", k[0], h.get("rg"), h.get("page"), round(h.get("cx") or 0), round(h.get("cy") or 0), h.get("type"), str(h.get("text", ""))[:30])
