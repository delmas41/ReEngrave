"""what the pass changed: notes whose pitch, colour or guessed rule differ between the control and ON files, by plate"""
import re, sys, collections
R = "/private/tmp/claude-501/s/939606582134/scratchpad/r15b/replay/"
def notes(f):
    t = open(f).read(); out = {}
    for m in re.finditer(r'<note rg="([^"]+)"([^>]*)>(.*?)</note>', t, re.S):
        b = m.group(3); p = re.search(r"<step>(\w)</step>\s*(?:<alter>(-?\d)</alter>)?\s*<octave>(\d)</octave>", b)
        rules = tuple(sorted(set(re.findall(r'"rule":"([^"]+)"', b.replace('": "', '":"')))))
        out.setdefault(m.group(1), []).append(((p.group(1) + (p.group(2) or "") + p.group(3)) if p else None, "1F6FEB" in m.group(2), "FF" in m.group(2) and "1F6FEB" not in m.group(2), rules))
    return out
for plate in ("litolff", "brahms"):
    a, b = notes(R + "%s-ctl/%s.on.musicxml" % (plate, plate)), notes(R + "%s-on/%s.on.musicxml" % (plate, plate))
    c = collections.Counter(); pm = []
    for k in set(a) | set(b):
        x, y = a.get(k), b.get(k)
        if x == y: continue
        if not x or not y: c["note appears/disappears"] += 1; continue
        if [n[0] for n in x] != [n[0] for n in y]: pm.append((k, [n[0] for n in x], [n[0] for n in y])); c["pitch moved"] += 1
        elif [n[1] for n in x] != [n[1] for n in y]: c["colour only: plain->blue" if not x[0][1] else "colour only: blue->plain"] += 1
        else: c["rule only"] += 1
    print(plate, dict(c)); [print("  ", *z) for z in sorted(pm)]
