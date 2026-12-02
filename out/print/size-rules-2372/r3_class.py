"""2.372 r3: our own look at every mark the size rules removed or (r2) removed and r3 keeps -> r3_class.json {glyph: class}.
'held'   = correctly held (a stem, a piece of a flag, a sharp/flat, part of a letter, or a real note whose head another box writes) -- the 16 r3
           still removes, all of them Sean's judged holds (tiles 1-3, 5-17; tile 4 is kept).
'cannot' = NOT removed by r3 and our look says a real quarter rest, but the rule keeps it only through the pieces of its own ink (its straight
           stroke inside the box stands 3.04-3.17 spaces, where Sean's judged stems start at 3.07): the 14 longest of the 35 such rests.
'lost'   = a real mark r3 still loses: none.
Run from the repo root."""
import json

removed = json.load(open("out/print/size-rules-2372/r3_removed.json"))
cls = {r["glyph"]: "held" for r in removed}
for g in ("glyph/6/0/11/1/10", "glyph/6/0/3/3/7", "glyph/6/0/2/3/7", "glyph/3/0/3/8/4", "glyph/7/0/7/5/10", "glyph/8/1/5/0/17",
          "glyph/8/1/9/8/10", "glyph/14/0/3/2/2", "glyph/6/1/1/4/4", "glyph/6/1/3/2/36", "glyph/12/1/1/0/12", "glyph/6/1/3/4/11",
          "glyph/6/1/7/8/1", "glyph/5/1/5/8/9"):
    cls[g] = "cannot"
json.dump(cls, open("out/print/size-rules-2372/r3_class.json", "w"), indent=1)
print({k: sum(1 for v in cls.values() if v == k) for k in ("held", "cannot", "lost")})
