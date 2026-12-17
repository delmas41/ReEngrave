import os
import json, re, xml.etree.ElementTree as ET
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594"
PL = os.environ["PL"]; PAGES = {"litolff": ("page/2", "page/3"), "brahms": ("page/1",)}[PL]
off = json.load(open("%s/r2/%s.off.readj.record.json" % (S, PL))); off = off.get("record", off)
def bind(R):
    out = {}
    for v in R["verdicts"]:
        if v["quantity"] == "page_arc_binding" and v["subject"] in PAGES:
            for r in v["detail"]["runs"]:
                out[(v["subject"], r.get("row"))] = r
    return out
A = bind(off); B = bind(res["record"])
root = ET.fromstring(xml)
arcs = {}
for n in root.iter("note"):
    rg = n.get("rg")
    if rg:
        arcs.setdefault(rg, []).extend([(x.tag, x.get("type")) for x in n.iter() if x.tag in ("slur", "tied")])
for k, b in sorted(B.items()):
    a = A.get(k, {})
    if b.get("status") == "written" and a.get("status") != "written":
        s, e = b.get("start"), b.get("stop")
        print(k[1], b.get("kind"), s, "->", e, "| at start:", arcs.get(s), "| at stop:", arcs.get(e), "| plan:", {kk: b.get(kk) for kk in ("why", "drop", "written_as") if b.get(kk)})
w = report.get("written") or {}
print({k: v for k, v in w.items() if any(t in k for t in ("arc", "slur", "tie")) and v})
