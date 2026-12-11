"""ROADMAP 2.426 (read-only): the bars written red 'does not add up' -- does the bar hold a refused head box that may be a note (not in export._NOT_A_GAP_REASONS)?
python3 red_bar_cause.py PLATE EXTRACT.json"""
import json, sys, collections
import xml.etree.ElementTree as ET
sys.path.insert(0, ".")
from tools.omr.staged.export import _NOT_A_GAP_REASONS
plate, ext = sys.argv[1:3]
B = "/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1210/night/compare/"
x = {"litolff": "beethoven5-litolff", "brahms": "brahms1-breitkopf"}[plate]
e = json.load(open(ext)); d = json.load(open(B + "rank/%s.tag-all.symbols.json" % plate))
bk = lambda k: tuple(k.split("/")[1:5])
gaps = collections.defaultdict(list)
for k, h in e["heads"].items():
    if h["fate"] != "written" and h["fate"] not in _NOT_A_GAP_REASONS: gaps[bk(k)].append(h["fate"])
pm2bar = collections.defaultdict(set)
for h in d["hosts"]: pm2bar[(h["part"], h["measure"])].add(bk(h["rg"]))
root = ET.parse(B + x + ".musicxml").getroot(); red = []
for part in root.iter("part"):
    for m in part.iter("measure"):
        for w in m.iter("words"):
            if w.get("color") == "#D00000" and (w.text or "").startswith("does not add up"): red.append((part.get("id"), m.get("number"))); break
c = collections.Counter(); nb = collections.Counter(); nohost = 0
for pm in red:
    bars = pm2bar.get(pm)
    if not bars: nohost += 1; continue
    g = [f for b in bars for f in gaps.get(b, [])]
    if g:
        c["bar holds a refused head box that may be a note"] += 1
        for f in set(g): nb[f] += 1
    else: c["no such refused head in the bar"] += 1
print(plate, "red 'does not add up' bars", len(red), "(no host row: %d)" % nohost, dict(c)); print("   fates in those bars:", nb.most_common(8))
