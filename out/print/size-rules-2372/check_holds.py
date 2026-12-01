"""2.372 r2: for each of Sean's 17 judged holds, is the box WRITTEN in the exported page file with the rules ON?
python3 check_holds.py DIR   (DIR holds pPAGE.on.musicxml from readj_page.py). 15 right holds must be NOT WRITTEN; tile 4 rest and tile 9's
head (by its sibling box) must be written."""
import json
import pathlib
import sys
import xml.etree.ElementTree as ET

d = pathlib.Path(sys.argv[1])
here = pathlib.Path(__file__).parent
K = json.load(open(here / "key.json"))
A = json.load(open(here / "answers_holds_17.json"))["answers"]
cache = {}
for t in K:
    p = t["page"]
    f = d / ("p%d.on.musicxml" % p)
    if not f.exists():
        print("tile %2d p%-2d (page not run)" % (t["tile"], p))
        continue
    if p not in cache:
        cache[p] = {n.get("rg"): n for n in ET.fromstring(f.read_text()).iter("note")}
    n = cache[p].get(t["glyph"])
    w = "NOT WRITTEN" if n is None else "WRITTEN %s%s %s" % (n.findtext("pitch/step") or "rest", n.findtext("pitch/octave") or "", n.findtext("type"))
    print("tile %2d p%-2d %-5s %-44s %s" % (t["tile"], p, t["kind"], A[str(t["tile"])][:44], w))
