"""2.468: Brahms p0 (Sean's fully-judged cells): per guess label, right/wrong of every BLUE written head, using the 2.311 judge's own matching.
  PYTHONPATH=.:benchmarks/note-loss-funnel-2026-11 python3 p0_labels.py out/tb/brahms.facts.json
Captures the written head `h` inside judge.judge() at each Count.add (frame inspection, no change to the judge), joins its rg key to the guess
labels on the facts file's own XML (traced export)."""
import collections, json, sys, io
import xml.etree.ElementTree as ET
sys.path.insert(0, "benchmarks/note-loss-funnel-2026-11")
import judge as J

facts = json.load(open(sys.argv[1]))
cap = collections.defaultdict(dict)       # rg -> kind -> outcome


def add(self, what, why, item=None):
    self.n[what] += 1
    self.ex[(what, why)].append(item)
    f = sys._getframe(1).f_locals
    h = f.get("h")
    if isinstance(h, dict) and h.get("rg"):
        kind = [k for k, v in f["C"].items() if v is self]
        if kind:
            cap[h["rg"]].setdefault(kind[0], []).append((what, why))


J.Count.add = add
J.judge(facts)
root = ET.fromstring(facts["xml"])
info = {}
for el in root.iter("note"):
    rg = el.get("rg")
    if not rg:
        continue
    g = [json.loads(o.text[len("reengrave:guessed"):]) for o in el.iter("other-notation") if (o.text or "").startswith("reengrave:guessed")]
    info[rg] = dict(blue=el.get("color") == "#1F6FEB" or bool(g), rule=g[0]["rule"] if g else None, also=[x["rule"] for x in g[1:]],
                    chosen=(g[0].get("chosen") or {}).get("value") if g else None, margin=g[0].get("margin") if g else None,
                    rest=el.find("rest") is not None)
lab = collections.defaultdict(collections.Counter)
acc = collections.defaultdict(collections.Counter)
tot = collections.Counter()
for rg, ks in cap.items():
    i = info.get(rg)
    if not i or not i["blue"] or i["rest"]:
        tot["plain_judged"] += 1
        continue
    r = i["rule"] or "NO_GUESS_JSON"
    n = ks.get("note", [("?", "")])[0][0]
    v = ks.get("note value", [("?", "")])[0][0]
    a = [w for w, _ in ks.get("accidental", [])]
    ok = n == "right" and v == "right" and all(x != "wrong" for x in a)
    bad = n == "wrong" or v == "wrong" or any(x == "wrong" for x in a)
    lab[r]["wrong" if bad else "right" if ok else "unread"] += 1
    lab[r]["note_" + n] += 1
    lab[r]["value_" + v] += 1
    for x in a:
        lab[r]["acc_" + x] += 1
    if r == "accidental_family":
        # by printed type and margin (accidental outcome is the judged quantity)
        m = i["margin"]
        b = "None" if m is None else ("<0.25" if m < 0.25 else "<0.5" if m < 0.5 else "<1.0" if m < 1.0 else ">=1.0")
        acc[(i["chosen"], b)][("wrong" if "wrong" in a else "right" if "right" in a else "unread")] += 1
print("Brahms p0 blue written heads in his fully-judged cells, by first guess label (right = note, value, accidental all right)")
for r, c in sorted(lab.items(), key=lambda x: -sum(x[1][k] for k in ("right", "wrong", "unread"))):
    print("  %-40s right %3d wrong %3d unread %3d | note r/w %d/%d value r/w %d/%d accidental r/w %d/%d" % (
        r, c["right"], c["wrong"], c["unread"], c["note_right"], c["note_wrong"], c["value_right"], c["value_wrong"], c["acc_right"], c["acc_wrong"]))
print("plain (not blue) judged heads:", tot["plain_judged"])
print("accidental_family on p0 by (printed type, margin bucket):")
for k, c in sorted(acc.items(), key=str):
    print("  ", k, dict(c))
