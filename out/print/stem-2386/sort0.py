"""2.386 step 0: sort the no-stem kept heads of the probe pages (probe386.py output) by what the CELL and the PAGE stroke maps hold.
    python3 out/print/stem-2386/sort0.py STEP0_DIR OUT.json
Prints, for Sean's judged heads and for every head, the cell's reason, the page's reason, and the class pairs."""
import collections
import json
import pathlib
import random
import sys

JUDGED = {  # Sean's judged real notes written or lost for want of a stem (2.384 tiles 2026-12-02; 2.381 chord sheets)
    ("brahms", "glyph/3/1/13/5/2"): "dotted quarter (2384 t4)", ("litolff", "glyph/15/1/8/8/1"): "quarter (2384 t7)",
    ("brahms", "glyph/16/0/4/10/0"): "dotted quarter (2384 t8)", ("brahms", "glyph/4/1/12/8/13"): "quarter (2384 t9)",
    ("brahms", "glyph/4/1/12/8/8"): "eighth (2384 t12)", ("litolff", "glyph/12/0/2/11/2"): "quarter (2384 t15)",
    ("brahms", "glyph/4/0/0/6/9"): "dotted quarter (2384 t16)", ("litolff", "glyph/15/1/8/8/2"): "quarter (2384 t17)",
    ("brahms", "glyph/23/1/11/3/9"): "eighth (2384 t18)", ("litolff", "glyph/12/0/0/5/0"): "quarter (2384 t20)",
    ("litolff", "glyph/15/1/2/1/5"): "quarter (2384 t21)", ("litolff", "glyph/3/1/1/5/0"): "quarter (2384 t24)",
    ("brahms", "glyph/3/0/1/3/6"): "dotted quarter (2381 t24)", ("litolff", "glyph/3/0/2/4/4"): "half (2381 t1)",
}


def cause(x):
    """The class of WHY no stem was found, from the page strokes that touch the head's ink (ours, from the stroke rows; the look confirms)."""
    p = x["page"] or {}
    if p.get("why") == "":
        return "A_page_finds_stem(cell:%s)" % x["cell"]["cls"]
    ink = p.get("ink") or []
    longi = [e for e in ink if e["len"] >= 2.0 and max(e["up_past"], e["down_past"]) >= 1.0]
    if longi:
        fams = sorted({("owned:" + (e["fam"] or "?")) if e["kind"] in ("owned", "contested") else e["k"] + ":" + e["kind"] for e in longi})
        if any(f.startswith("owned:accidental") for f in fams):
            return "B_stem_held_by_an_accidental"
        if any(f.startswith("owned:") for f in fams):
            return "C_stem_held_by:" + ",".join(f for f in fams if f.startswith("owned:"))
        return "D_free_upright_refused:" + ",".join(fams)
    if ink:
        return "E_short_upright_only"
    return "F_no_upright_touches_the_head"


def main(src, outp):
    rows = []
    for f in sorted(pathlib.Path(src).glob("*-p*.json")):
        plate = f.name.split("-")[0]
        if f.name.endswith(".all.json"):
            continue
        for x in json.loads(f.read_text()):
            x["plate"] = plate
            rows.append(x)
    def key(x):
        return cause(x)
    cnt = collections.Counter(key(x) for x in rows)
    print("all no-stem kept heads:", len(rows))
    for k, n in cnt.most_common():
        print("  %4d %s" % (n, k))
    print("judged:")
    seen = set()
    for x in rows:
        j = JUDGED.get((x["plate"], x["glyph"])) or next((JUDGED.get((x["plate"], g)) for g in x.get("others") or () if (x["plate"], g) in JUDGED), None)
        if j:
            seen.add((x["plate"], x["glyph"]))
            p = x["page"] or {}
            print("  %s %s %s | fate %s written %s | %s | page %s %s %s" % (x["plate"], x["glyph"], j, x["fate"], x["written"], key(x), p.get("why"),
                                                                       p.get("stems"), (p.get("count") or {})))
    for k, v in JUDGED.items():
        if k not in seen and not any((x["plate"], g) == k for x in rows for g in x.get("others") or ()):
            print("  NOT IN THE NO-STEM SET:", k, v)
    random.seed(2386)
    pool = [x for x in rows if (x["plate"], x["glyph"]) not in JUDGED]
    sample = random.sample(pool, min(40, len(pool)))
    pathlib.Path(outp).write_text(json.dumps(dict(sample=sample, judged=[x for x in rows if (x["plate"], x["glyph"]) in JUDGED]), indent=0, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
