"""2.384 step 0: the written-on-no-stem population of 2.381 (kept heads, written with a value, no stem by ink), one row per head, and a seeded random 40.
    python3 out/print/not-notes-2384/population.py   -> population.json, sample40.json  (reads out/print/note-length-2381/{silent2,main})"""
import collections
import json
import pathlib
import random

H = pathlib.Path(__file__).resolve().parents[1] / "note-length-2381"
O = pathlib.Path(__file__).parent
pop = []
for f in sorted((H / "silent2").glob("*.json")):
    plate, pg = f.stem.split("-p")
    m = json.loads((H / "main" / f.name).read_text())
    ph = m.get("page_heads") or {}
    seen = set()
    for c in json.loads(f.read_text()):
        for g in c["glyphs"]:
            if g in seen or g not in ph:
                continue
            seen.add(g)
            h = ph[g]
            if not (h.get("nn") and h["nn"][2] is False):
                continue
            if h["fate"] not in ("written", "written_relocated"):
                continue
            pop.append(dict(plate=plate, page=int(pg), glyph=g, box=h["box"], cls=h.get("cls"), cut=c["cls"], dur=h.get("dur"), nn=h.get("nn")))
(O / "population.json").write_text(json.dumps(pop, indent=0))
random.seed(2384)
s = sorted(random.sample(pop, 40), key=lambda r: (r["plate"], r["page"], r["glyph"]))
(O / "sample40.json").write_text(json.dumps(s, indent=0))
print(len(pop), collections.Counter(r["plate"] for r in pop))
