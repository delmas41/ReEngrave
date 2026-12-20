"""2.595 r3: each dashed unread-kind arc's first note, against his bar truth: a tie starts there, a slur starts there, both, or neither (stems.py's reading).
    python3 r3_drawn_truth.py PLATE PAGES FILE.musicxml"""
import sys, os, re, collections
sys.path.insert(0, os.getcwd())
PL, PG, XML = sys.argv[1:4]
sys.argv = [sys.argv[0], PL, PG, XML, "/dev/null", "1.0"]
import json
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stems.py")).read()
_src = _src.replace("P = json.load(open(PROBE))", "P = {}")
exec(_src.split("# stems per staff")[0])
ties, slurs = collections.defaultdict(set), collections.defaultdict(set)
x = open(XML).read()
c = collections.Counter()
for m in re.finditer(r'<note\b[^>]*rg="([^"]+)"[^>]*>.*?</note>', x, re.S):
    if 'type="start" line-type="dashed"' not in m.group(0):
        continue
    n = note_of.get(m.group(1))
    if n is None:
        c["note not placed"] += 1; continue
    cell, t, p = n
    if cell not in answered:
        c["bar not judged"] += 1; continue
    # his truth: a tie start or a slur start at this note (ends[] holds both; tie-ness from the events)
    c["his arc starts here" if "start" in ends.get(cell + (t,), ()) else "no arc of his starts here"] += 1
    print(m.group(1), cell, t, p, sorted(ends.get(cell + (t,), ())))
print(dict(c))
