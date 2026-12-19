import pickle, collections
R = pickle.load(open("ev7.pkl", "rb"))
def ok(v): return v is not None and v not in ("neither", "x")
SRC = {"W0": "outline", "W2": "outline", "Wx": "outline", "W4": "outline", "W3": "page heads", "W1": "neighbour"}
for plate in R:
    pop, ctl = R[plate]["pop"], R[plate]["ctl"]
    for x in pop:
        if x["s"] in ("glyph/2/1/1/14/3", "glyph/10/1/8/1/1", "glyph/4/0/4/11/7", "glyph/4/1/8/8/10"):
            print(plate, x["s"], x["kind"], "w", x["w"], "c", x["cands"], "his", x["his"], {w: x.get(w) for w in ("W0", "W1", "W2", "W3", "W4", "Wx")})
    P = [x for x in pop if isinstance(x["his"], int) and x["his"] in x["cands"]]
    # plain: first look + W3 + W1 (three sources) all one step
    for name, ws in (("W0+W3+W1", ("W0", "W3", "W1")), ("(W0|W2|Wx)+W3+W1", None)):
        def f(x):
            if ws:
                vs = [x.get(w) for w in ws]
                return vs[0] if all(ok(v) for v in vs) and len(set(vs)) == 1 else None
            o = [x.get(w) for w in ("W0", "W2", "Wx") if ok(x.get(w))]
            if not o or len(set(o)) != 1: return None
            return o[0] if ok(x["W3"]) and ok(x["W1"]) and x["W3"] == x["W1"] == o[0] else None
        sp = [x for x in P if f(x) is not None]
        A = [x for x in P if x["kind"][0] == "A" and x["his"] == x["w"]]
        cb = [o for o in ctl if f(o) is not None and f(o) != o["step"]]
        print("%s %-20s speaks %d his %d | of the right-by-ink (A, written his) %d: qualify %d | control %d contradict %d" % (
            plate, name, len(sp), sum(f(x) == x["his"] for x in sp), len(A), sum(f(x) is not None and f(x) == x["his"] for x in A), len(ctl), len(cb)))
    Bp = [x for x in pop if x["kind"][0] == "B" and not x["blue"]]
    print(plate, "B written plain at the box step:", len(Bp), "answered", sum(isinstance(x["his"], int) for x in Bp), "his==written", sum(x["his"] == x["w"] for x in Bp),
          "wrong", [x["s"] for x in Bp if isinstance(x["his"], int) and x["his"] != x["w"]])
