"""ROADMAP 2.470 -- Brahms p0: Sean's page-pass arc labels the 2.311 judge scores UNREAD or WRONG, as census items for trace.py.

    python3 benchmarks/arcs-from-truth-2026-12/p0items.py JUDGE.json FACTS.json PAGEPASS.json OUT.json

The judge (`benchmarks/note-loss-funnel-2026-11/judge.py --json`) names each unread arc by its label id and each wrong one by its
two written notes. An unread label's end notes are the WRITTEN notes nearest its rect's two ends (the judge's own place rule:
centre within 2 sp of the end in x, within the rect's height +-3 sp in y); a label end with no written note there has none.
"""
import json
import sys


def main():
    jd, facts, pp, out = (json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), json.load(open(sys.argv[3])), sys.argv[4])
    L = {x["id"]: x for x in pp["labels"]}
    w = [n for n in facts["written"] if n.get("kind") == "note" and n.get("page") == 0]
    hs = sorted(n["box"][3] - n["box"][1] for n in w)
    u = hs[len(hs) // 2]
    tol = 2.0 * u

    def near(x, y0, y1):
        c = [n for n in w if abs(n["cx"] - x) <= tol and y0 - 3 * u <= n["cy"] <= y1 + 3 * u]
        c.sort(key=lambda n: abs(n["cx"] - x) + 0.25 * min(abs(n["cy"] - y0), abs(n["cy"] - y1)))
        return c

    def chord(n):
        return [m["rg"] for m in w if m["part"] == n["part"] and m["measure"] == n["measure"] and m["onset"] == n["onset"]]
    items = {"tie_missing": [], "slur_missing": [], "slur_extra": []}
    tied = {n["rg"] for n in w if "start" in ((n.get("sub") or {}).get("tie") or [])}
    for kind in ("tie", "slur"):
        for key, ids in jd[kind]["ex"].items():
            st = key.split("|")[0]
            if st == "unread":
                for i in ids:
                    r = L[i]["shape"]["rect"]
                    a, b = near(r[0], r[1], r[3]), near(r[2], r[1], r[3])
                    it = dict(label=i, staff="p0 label %s" % i, rect=[round(v) for v in r])
                    if kind == "tie":
                        it.update(rg=a[0]["rg"] if a else None, rg_stop=b[0]["rg"] if b else None,
                                  chord_start=chord(a[0]) if a else [], chord_stop=chord(b[0]) if b else [],
                                  mate_tied=[m for m in (chord(a[0]) if a else []) if m != a[0]["rg"] and m in tied])
                    else:
                        it.update(truth_rg_start=[a[0]["rg"]] if a else [], truth_rg_stop=[b[0]["rg"]] if b else [],
                                  truth_rg_start_chord=chord(a[0]) if a else [], truth_rg_stop_chord=chord(b[0]) if b else [])
                    items["%s_missing" % kind].append(it)
            elif st == "wrong":
                for i in ids:
                    a, b = i.split("->")
                    items["%s_extra" % kind].append(dict(staff="p0 written %s" % i, rg_start=a, rg_stop=b, rg=a))
    json.dump(dict(items=items, written=sorted(n["rg"] for n in w)), open(out, "w"), indent=1)
    print({k: len(v) for k, v in items.items()})


if __name__ == "__main__":
    main()
