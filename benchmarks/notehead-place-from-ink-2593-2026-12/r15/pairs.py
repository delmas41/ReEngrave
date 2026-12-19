import pickle, collections, itertools
R = pickle.load(open("ev.pkl", "rb")); WS = ("W0", "W1", "W2", "W3", "W4")
for plate in R:
    P = [x for x in R[plate]["pop"] if isinstance(x["his"], int) and x["his"] in x["cands"]]; C = R[plate]["ctl"]
    print("==", plate, "pop", len(P), "ctl", len(C))
    for a, b in itertools.combinations(WS, 2):
        ag = [x for x in P if x[a] is not None and x[a] == x[b] and x[a] != "neither"]
        r = sum(1 for x in ag if x[a] == x["his"]); dis = sum(1 for x in P if x[a] is not None and x[b] is not None and x[a] != x[b])
        cbad = sum(1 for o in C if o[a] is not None and o[a] == o[b] and o[a] != o["step"])
        print("  %s+%s agree %3d (his %3d, other %2d) disagree %3d | control both say another step %d" % (a, b, len(ag), r, len(ag) - r, dis, cbad))
    # with the first look (the written step w for A/B/D) as one witness
    for b in WS[1:]:
        ag = [x for x in P if x[b] is not None and x[b] == x["w"]]; r = sum(1 for x in ag if x["w"] == x["his"])
        ag2 = [x for x in P if x[b] is not None and x[b] != x["w"] and x[b] in x["cands"]]; r2 = sum(1 for x in ag2 if x[b] == x["his"])
        print("  first look+%s: agree with written %d (his %d) | %s picks the other candidate %d (his %d)" % (b, len(ag), r, b, len(ag2), r2))
print("\n-- a second pass that moves a two-step head to the step two witnesses agree on (only where it differs from what is written)")
for plate in R:
    P = [x for x in R[plate]["pop"] if isinstance(x["his"], int) and x["his"] in x["cands"]]
    wrong = [x for x in P if x["w"] != x["his"]]
    print("==", plate, "written wrong now:", len(wrong), collections.Counter(x["kind"] for x in wrong))
    for a, b in itertools.combinations(WS, 2):
        mv = [x for x in P if x[a] is not None and x[a] == x[b] and x[a] in x["cands"] and x[a] != x["w"]]
        fix = [x for x in mv if x[a] == x["his"]]; brk = [x for x in mv if x["w"] == x["his"]]
        if mv: print("  %s+%s moves %d: wrong->right %d, right->wrong %d  %s" % (a, b, len(mv), len(fix), len(brk), [(x["s"], x["kind"][0]) for x in brk][:4]))
    for x in wrong: print("   wrong now:", x["kind"], x["s"], "w", x["w"], "his", x["his"], {k: x[k] for k in WS})
