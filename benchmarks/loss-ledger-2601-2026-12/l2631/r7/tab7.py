import json, sys, collections, statistics as S
for PL in ("fs", "bra"):
    O = [o for o in json.load(open(f"own.{PL}.json")) if o["lab"] in ("right", "one_off", "further")]
    def grp(o):
        if o["lab"] == "right": return "right-agree" if o["ok"] else "right-silent"
        return "lost-silent" if not o["ok"] else "lost-speaks"
    G = collections.defaultdict(list)
    for o in O: G[grp(o)].append(o)
    print(PL)
    for g in ("right-agree", "right-silent", "lost-speaks", "lost-silent"):
        X = G[g]
        if not X: continue
        c = collections.Counter(o["cls"] for o in X)
        wi = [o for o in X if "nb_ink" in o]
        ink = sum(1 for o in wi if o["nb_ink"] > 0)
        bm = sum(1 for o in wi if o["beyond_mid"])
        gap = S.median([o["gap_sp"] for o in wi]) if wi else None
        h2n = sum(1 for o in wi if o["head_to_nb_sp"] < 2.5)
        i2 = sum(1 for o in wi if o.get("nb_ink2", 0) > 0); rc = sum(1 for o in wi if o.get("win_reaches_nb"))
        print("     window: reaches the neighbour staff %d (%.0f%%); neighbour-half ink in the window %d (%.0f%%)" % (rc, 100.0*rc/max(1,len(wi)), i2, 100.0*i2/max(1,len(wi))))
        print("  %-13s n=%4d ladder %s | nb-ink in column %d (%.0f%%) | head past the middle %d | head within 2.5 sp of neighbour %d | median gap %s" % (g, len(X), dict(c), ink, 100.0 * ink / max(1, len(wi)), bm, h2n, gap))
