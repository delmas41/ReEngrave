"""Written slur ends with beat and pitch for given bars (page, sys, staff, cell) of the night export, beside the truth."""
import sys, json, re
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/sc")
import bt, xml.etree.ElementTree as ET
R = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261213-night/compare/rank/"
plate = sys.argv[1]
want = json.loads(sys.argv[2])  # list of [page,sys,staff,cell]
x = ET.parse(R + plate + ".tag-all.musicxml").getroot()
truth = bt.load_truth(plate)
tb = {}
for (pl, page), bars in truth.items():
    for b in bars:
        p = b["place"]; tb[(page, p["system"], p["staff"], p["cell"])] = b
want = [tuple(w) for w in want]
res = {w: [] for w in want}
for part in x.findall("part"):
    div = 1
    for m in part.findall("measure"):
        d_ = m.find("attributes/divisions")
        if d_ is not None: div = int(d_.text)
        t = 0; last = 0
        for el in m:
            if el.tag == "backup": t -= int(el.findtext("duration") or 0)
            elif el.tag == "forward": t += int(el.findtext("duration") or 0)
            elif el.tag == "note":
                on = last if el.find("chord") is not None else t
                c = bt.cell_of_rg(el.get("{http://reengrave}glyph") or "")
                rg = None
                for k, v in el.attrib.items():
                    if "glyph" in k or k.endswith("rg"): rg = v
                c = bt.cell_of_rg(rg)
                if c in res:
                    p = el.find("pitch")
                    pn = (p.findtext("step") + (p.findtext("alter") or "") + p.findtext("octave")) if p is not None else "r"
                    for sl in el.findall("notations/slur"):
                        res[c].append("%s%s@%g %s" % (sl.get("type"), sl.get("number") or "1", on / div, pn))
                    for tie in el.findall("notations/tied"):
                        res[c].append("tie-%s@%g %s" % (tie.get("type"), on / div, pn))
                if el.find("chord") is None:
                    last = t; t += int(el.findtext("duration") or 0)
for w in want:
    b = tb.get(w)
    print(w, b["place"]["staff_name"], b["place"]["bar"], "| T", b["events"], "|", b.get("marks"))
    print("    W", res[w])
