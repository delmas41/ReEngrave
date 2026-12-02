"""2.381: summarize the probe JSONs of one TAG folder: each judged target (fate, written value vs Sean's), and the page's value_undecided lost notes by reason.
    python3 out/print/note-length-2381/summarize.py TAG"""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
TYPE = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25, "32nd": 0.125}


def beats(w):
    b = TYPE.get(w.get("type"))
    return None if b is None else b * (2 - 0.5 ** w.get("dots", 0))


def main(tag, verbose=True):
    targets = json.loads((HERE / "targets.json").read_text())
    res = collections.Counter()
    lines = []
    vu = collections.Counter()
    vu_pages = collections.Counter()
    for f in sorted((HERE / tag).glob("*.json")):
        d = json.loads(f.read_text())
        for c in d["value_undecided"]:
            durs = [x for x in c["dur"]]
            last = durs[-1] if durs else (None, None, None, None)
            stem = c["stem"][-1] if c["stem"] else (None, None)
            key = "%s:%s | stem %s:%s | %s" % (last[0], last[1], stem[0], stem[1], "+".join(sorted(set(str(x) for x in c["fates"]))))
            vu[key] += 1
            vu_pages[(d["plate"], d["page"])] += 1
        for t in d["targets"]:
            meta = [x for x in targets if x["glyph"] == t["glyph"] and x["plate"] == d["plate"]][0]
            w = [x for x in (t["written"] or []) if not x["rest"]]
            got = beats(w[0]) if w else None
            if got is None:
                state = "unwritten"
            elif abs(got - meta["want"]) < 1e-6:
                state = "his value" + (" (blue)" if w[0]["blue"] else "")
            else:
                state = "OTHER value %s" % got
            res[state.split(" (")[0]] += 1
            dur = [r for r in t["rows"] if r["q"] == "duration"]
            hs = [r for r in t["rows"] if r["q"] == "head_stem"]
            lines.append("%-7s %-8s %-18s want %.2f -> %-16s fate %-22s dur %s:%s  stem %s:%s" % (
                d["plate"], meta["tile"], t["glyph"], meta["want"], state, t["fate"],
                dur[-1]["out"] if dur else None, dur[-1]["why"] if dur else None, hs[-1]["out"] if hs else None, hs[-1]["why"] if hs else None))
    print("\n".join(lines))
    print("JUDGED:", dict(res))
    print("VALUE_UNDECIDED lost on these pages: %d" % sum(vu.values()), dict(vu_pages))
    for k, n in vu.most_common():
        print("  %3d  %s" % (n, k))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
