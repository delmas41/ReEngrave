"""Which bars' written notes differ between two traced exports: per (page, system, staff, cell) the sorted (pitch, type, voice, tie, rest) tuples."""
import sys, re, json, collections
import xml.etree.ElementTree as ET
def bars(path):
    out = collections.defaultdict(list)
    for part in ET.parse(path).getroot().iter("part"):
        for m in part.iter("measure"):
            for n in m.iter("note"):
                rg = n.get("rg")
                if not rg: continue
                p = rg.split("/"); key = "staff/%s/%s/%s|%s" % (p[1], p[2], p[3], p[4])
                pit = n.find("pitch")
                pt = "r" if n.find("rest") is not None else (pit.findtext("step") + pit.findtext("octave") + (pit.findtext("alter") or "") if pit is not None else "?")
                out[key].append((pt, n.findtext("type"), n.findtext("voice"), n.findtext("duration"), "".join(sorted(t.get("type") for t in n.findall("tie")))))
    return {k: sorted(v, key=lambda t: tuple(str(x) for x in t)) for k, v in out.items()}
if __name__ == "__main__":
    a, b = bars(sys.argv[1]), bars(sys.argv[2])
    ch = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
    print(len(ch), "bars changed:", ch)
