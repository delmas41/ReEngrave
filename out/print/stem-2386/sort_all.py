"""2.386 step 0: the cause count over every probed page, NOTE-LIKE heads only (written as a note, or lost with a value-type fate), and
Sean's judged heads. python3 out/print/stem-2386/sort_all.py STEP0_DIR"""
import collections
import glob
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import sort0  # noqa: E402

LOST = ("duration_narrowed", "chord_value_undecided", "duration_abstained", "owned_by_another_staff")


def note_like(x):
    w = x.get("written") or []
    if w:
        return not w[0].get("rest")
    return x["fate"] in LOST


def main(src):
    rows = []
    for f in sorted(glob.glob(src + "/*-p*.json")):
        if f.endswith(".all.json"):
            continue
        pl = pathlib.Path(f).name.split("-")[0]
        for x in json.load(open(f)):
            x["plate"] = pl
            rows.append(x)
    short = lambda k: k.split("(")[0].split(":")[0]
    c, cp = collections.Counter(), collections.Counter()
    sub = collections.Counter()
    for x in rows:
        if note_like(x):
            k = sort0.cause(x)
            c[short(k)] += 1
            cp[(x["plate"], short(k))] += 1
            if short(k) == "A_page_finds_stem":
                sub[(k, (x["page"] or {}).get("count", {}).get("state"), (x["page"] or {}).get("count", {}).get("certain"))] += 1
            if short(k) == "B_stem_held_by_an_accidental":
                fams = sorted({e["fam"] for e in (x["page"] or {}).get("ink") or () if e["kind"] in ("owned", "contested")})
                sub[("B", tuple(fams))] += 1
    print("no-stem kept heads", len(rows), "note-like", sum(c.values()))
    for k, v in c.most_common():
        print("  %3d %s" % (v, k))
    print("by plate:", dict(sorted(cp.items())))
    print("sub:", dict(sub))
    print("JUDGED")
    found = set()
    for x in rows:
        j = sort0.JUDGED.get((x["plate"], x["glyph"]))
        if j:
            found.add((x["plate"], x["glyph"]))
            print(" ", x["plate"], x["glyph"], j, x["fate"], x["written"], sort0.cause(x), (x["page"] or {}).get("count"))
    print("judged not in the no-stem set:", [k for k in sort0.JUDGED if k not in found])


if __name__ == "__main__":
    main(sys.argv[1])
