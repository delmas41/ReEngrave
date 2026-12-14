"""ROADMAP 2.488 confirming read -- OFF vs ON: line-start clef / key / meter / instrument verdicts, notes written and pitch per page,
red bars, notes not written, blue marks. TEST TOOLING.  python3 compare_2488.py OFF.symbols.json ON.symbols.json"""
import json, sys
from collections import Counter
a, b = (json.load(open(p)) for p in sys.argv[1:3])
for q in ("clef", "key_signature", "meter", "instrument"):
    A, B = a["heads"].get(q, {}), b["heads"].get(q, {})
    print(f"== {q}: {len(A)} / {len(B)} verdicts")
    for k in sorted(set(A) | set(B), key=lambda s: [int(x) for x in s.split('/')[1:]]):
        va, vb = A.get(k), B.get(k)
        print(f"  {k}: {va[:2] if va else None} -> {vb[:2] if vb else None}{'' if va == vb else '   CHANGED'}" if q == "clef" or va != vb else "", end="\n" if (q == "clef" or va != vb) else "")
def per_page(s):
    c = Counter(); bl = Counter()
    for h in s["hosts"]:
        if h.get("kind") != "note": continue
        c[h.get("page")] += 1
        if h.get("blue"): bl[h.get("page")] += 1
    return c, bl
ca, ba = per_page(a); cb, bb = per_page(b)
print("notes written per page OFF->ON:", {p: (ca[p], cb[p]) for p in sorted(set(ca) | set(cb), key=str)}, " blue hosts:", {p: (ba[p], bb[p]) for p in sorted(set(ba) | set(bb), key=str)})
print("red bars", a["red_bars"], "->", b["red_bars"], "| notes not written", a["notes_not_written"], "->", b["notes_not_written"], "| blue marks", a["blue_marks"], "->", b["blue_marks"])
print("part names", a.get("part_names") == b.get("part_names"))
print("host keys", list(a["hosts"][0].keys()) if a["hosts"] else None)
