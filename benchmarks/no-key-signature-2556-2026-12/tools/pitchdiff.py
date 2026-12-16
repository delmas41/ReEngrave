"""notes whose pitch changed OFF->ON, paired by glyph key (rg); how many sit on staves whose key verdict changed. python3 pitchdiff.py OFFDIR ONDIR"""
import json, sys, re, collections
a, b = sys.argv[1], sys.argv[2]
ha = {h["rg"]: h for h in json.load(open(a + "/hosts.json")) if h.get("rg")}
hb = {h["rg"]: h for h in json.load(open(b + "/hosts.json")) if h.get("rg")}
def idx(d): return {k.rsplit("|", 1)[0]: v for k, v in json.load(open(d + "/keys.json")).items()}
ka, kb = idx(a), idx(b)
chg = {k.split("|")[0] for k in ka if k.endswith("|key_signature") and ka[k][:3] != kb.get(k, [None] * 3)[:3]}
chg |= {k.split("|")[0] for k in kb if k.endswith("|key_signature") and k not in ka}
changed_sub = {s for s in chg}
n_pitch = n_on_changed = 0; lost = [x for x in ha if x not in hb]; gained = [x for x in hb if x not in ha]
per = collections.Counter(); other = []
for rg, h in ha.items():
    g = hb.get(rg)
    if g and h.get("pitch") != g.get("pitch"):
        n_pitch += 1
        m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/", rg); st = "staff/%s/%s/%s" % m.groups()
        if st in changed_sub: n_on_changed += 1; per[st] += 1
        else: other.append((rg, h.get("pitch"), g.get("pitch")))
print("notes OFF", len(ha), "ON", len(hb), "lost", len(lost), "gained", len(gained))
print("pitch changed", n_pitch, "on staves whose key changed", n_on_changed, "on other staves", len(other))
print("other staves:", collections.Counter(re.match(r"glyph/(\d+/\d+/\d+)", o[0]).group(1) for o in other).most_common(10))
