"""2.602 r2 A1 dry run, outside the pipeline: the built rule's 'close' (`word_near_miss.catalog_near_miss`, measured classes) over every
refused candidate on Sean's nine truth pages (Probe W's rerun; rows and truth state from catalog_probe.json) -- held out, the classes
came from the other pages. Short words (<5) are counted apart (they need a sibling READ word, not modelled here). argv[1] = catalog_probe.json"""
import sys, json, collections
from tools.omr.staged import word_near_miss as WN
cat = WN.catalog(["German", "Italian", "Latin"])
R = json.load(open(sys.argv[1]))
T = collections.Counter()
def same(a, b):
    a, b = WN.fold(a), WN.fold(b)
    return bool(a) and bool(b) and (a.startswith(b[:4]) or b.startswith(a[:4]))
for x in R:
    if x["accepted"]:
        continue
    ws = WN.catalog_near_miss(x["seen"], cat)
    if not ws:
        continue
    long_ = [w for w in ws if len(w) >= WN.CATALOG_MIN_LETTERS]
    kind = "long" if long_ else "short-only"
    if x["state"] == "word":
        v = "RIGHT" if any(same(w, t) for w in ws for t in x["truth_words"]) else "WRONG-WORD"
    elif x["state"] == "no word":
        v = "near-bar word" if any(same(w, t) for w in ws for tw in x["nb_words"] for t in tw) else "INVENT"
    else:
        v = x["state"]
    T[(x["plate"], kind, v, "two+" if len(ws) > 1 else "one")] += 1
    print(x["plate"], x["page"], x["sys"], x["staff"], x["cell"], kind, v, ws, x["truth_words"], x["seen"][:2])
for k, n in sorted(T.items()):
    print(k, n)
