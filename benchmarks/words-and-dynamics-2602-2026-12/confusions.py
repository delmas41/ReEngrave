"""2.602 r2 A1: the reader's letter confusions, MEASURED on the sample pages that are NOT Sean's truth pages (Litolff 11, 16; Brahms 0, 5,
8, 12, 14, 19, 25), from the text reader's own strings (run_nt.pkl: a GATHER-only rerun of the pipeline's reader on d1f8983df's boxes).
A refused string is paired with a READ string of the same system whose folded letters are within 2 plain edits of one of its words
(the same printed word read on one staff and refused on another); the letter substitutions of the best alignment are counted per plate.
argv[1] = run_nt.pkl"""
import sys, pickle, collections, re, unicodedata
def fold(s):
    s = unicodedata.normalize("NFD", s or ""); s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9(]", "", s.lower())
def align(a, b):
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + (a[i-1] != b[j-1]))
    subs, i, j = [], n, m
    while i and j:
        if D[i][j] == D[i-1][j-1] + (a[i-1] != b[j-1]):
            if a[i-1] != b[j-1]: subs.append((b[j-1], a[i-1]))   # (printed, read)
            i, j = i - 1, j - 1
        elif D[i][j] == D[i-1][j] + 1: i -= 1
        else: j -= 1
    return D[n][m], subs
R = pickle.load(open(sys.argv[1], "rb"))
from tools.omr import direction_lexicon as DL, musical_terms as MT
WORDS = {fold(t) for t in DL.TERMS} | {MT.fold(t.term) for t in MT.terms()}   # a refused token that is itself a word is no confusion
C = collections.defaultdict(collections.Counter); pairs = collections.defaultdict(list)
for (plate, page), r in R.items():
    loc = {int(k): tuple(v) for k, v in r["local"].items()}
    by_sys = collections.defaultdict(lambda: ([], []))
    for c in r["rows"]:
        ss = loc.get(c["staff"])
        if ss is None: continue
        if c["accepted"]: by_sys[ss[0]][0].append(c)
        else: by_sys[ss[0]][1].append(c)
    for s, (acc, ref) in by_sys.items():
        words = {fold(w) for a in acc for w in a["accepted"].split() if len(fold(w)) >= 4}
        for c in ref:
            best = None
            for st in c["seen"] or []:
                for tok in st.split():
                    f = fold(tok)
                    if len(f) < 4 or f in WORDS: continue
                    for w in words:
                        d, subs = align(f, w)
                        if 1 <= d <= 2 and (best is None or d < best[0]): best = (d, subs, tok, w)
            if best:
                for p_, r_ in best[1]: C[plate][(p_, r_)] += 1
                pairs[plate].append((page, s, best[2], best[3]))
for plate in C:
    print(plate, "pairs", len(pairs[plate]))
    for p in pairs[plate]: print("   ", p)
    print("  subs (printed->read):", C[plate].most_common())
