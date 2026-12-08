import re
import xml.etree.ElementTree as ET
W = "out/lane-report/2383-r5b/read/work/litolff."
def red(arm):
    t = ET.parse(W + arm + ".musicxml").getroot()
    out = {}
    for p in t.iter("part"):
        for m in p.iter("measure"):
            s = ET.tostring(m, encoding="unicode")
            n = s.count('D00000')
            out[(p.get("id"), m.get("number"))] = (n, s.count("<note"))
    return out
a, b = red("off"), red("on")
for k in sorted(set(a) | set(b)):
    ra, rb = (a.get(k, (0, 0))[0] > 0), (b.get(k, (0, 0))[0] > 0)
    if ra != rb:
        print(k, "off", a.get(k), "on", b.get(k))
