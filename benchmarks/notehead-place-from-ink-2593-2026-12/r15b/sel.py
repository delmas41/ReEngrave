"""r15b step 1: choose 40 two-step heads to look at; key kept apart from the sheets."""
import pickle, random, json
random.seed(1519)
E = pickle.load(open("../r15/ev.pkl", "rb"))
WRONG18 = """glyph/2/0/4/6/6 glyph/2/1/9/14/8 glyph/4/0/4/11/7 glyph/4/1/8/8/10 glyph/6/0/2/12/2 glyph/6/0/3/3/6 glyph/6/0/3/8/22
glyph/6/0/3/12/4 glyph/6/1/8/11/11 glyph/8/0/2/2/3 glyph/8/0/2/17/3 glyph/8/1/3/14/5 glyph/8/1/3/17/10 glyph/10/1/8/1/1
glyph/2/1/1/14/3 glyph/8/1/7/2/0""".split()
sel = []; seen = set()
def add(pl, x, why):
    k = (pl, x["s"], x["kind"])
    if k in seen: return
    seen.add(k); sel.append(dict(plate=pl, s=x["s"], kind=x["kind"], w=x["w"], cands=x["cands"], his=x["his"], why=why))
L = E["litolff"]["pop"]
for x in L:
    if x["s"] in WRONG18 and x["his"] != x["w"]: add("litolff", x, "wrong now")
# Horn 94 written from the ink (A) -- find A rows where box step was his
for x in L:
    if x["kind"].startswith("A") and x["his"] != x["w"] and isinstance(x["his"], int): add("litolff", x, "A wrong")
# pair misses: W2 and W3 agree on the other candidate
for x in L:
    if x["W2"] is not None and x["W2"] == x["W3"] and isinstance(x["his"], int) and x["W2"] != x["his"]: add("litolff", x, "pair miss")
for kind, n in (("A", 6), ("B", 7), ("D", 2)):
    c = [x for x in L if x["kind"][0] == kind and x["his"] == x["w"]]; random.shuffle(c)
    for x in c[:n]: add("litolff", x, "right")
for x in E["brahms"]["pop"]: add("brahms", x, "brahms")
print(len(sel))
for i, x in enumerate(sel): print(i, x["plate"], x["s"], x["kind"][0], x["why"])
json.dump(sel, open("key.json", "w"), default=int)
