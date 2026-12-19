"""2.602 r1 study, way (a): ONE CATALOG + a 'close' that knows this reader's confusions. Read-only, outside the pipeline.
Inputs: Probe W's GATHER-only rerun of the pipeline's text reader (run1.pkl: every candidate on the nine truth pages, its accepted text or its
refused strings) and Sean's bar truth. For every REFUSED candidate: the catalog entries within reach of any of its strings, and what his
truth has in that cell (a word / no word in a bar he answered / not answered).
The confusion table is OURS, read off Litolff p2's refused strings only (the TRAIN page); every other page is held out.
argv[1] = out dir."""
import sys, json, pickle, re, unicodedata, collections
from tools.omr import direction_lexicon as DL, musical_terms as MT
from tools.omr.staged import bar_truth as BT

OUT = sys.argv[1]
W = pickle.load(open("/private/tmp/claude-501/s/939606582134/scratchpad/probe-W/run1.pkl", "rb"))

# ---- the catalog: every single-word form a score may print (TERMS, connectives, library terms/abbreviations/variants printed in scores)
def fold(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", s.lower())
CAT = {}   # folded token -> (source, entry)
for t, cat in DL.TERMS.items():
    CAT.setdefault(fold(t), ("TERMS:" + cat, t))
for t in MT.terms():
    if not t.printed_in_scores:
        continue
    for form in (t.term,) + t.abbreviations + t.variants:
        for tok in form.split():
            f = fold(tok)
            # the work's scope (Italian, Latin, German for both truth works), never the library's connective 'general' words
            if len(f) >= 4 and t.language in ("Italian", "German", "Latin") and t.category != "general":
                CAT.setdefault(f, ("library:%s/%s" % (t.language, t.category), t.term))
GLUE = {fold(c) for c in DL.CONNECTIVE} | {"a"}
DYN = set(DL._DYNAMIC_LETTERS)

# ---- 'close': a weighted edit distance; a substitution inside one confusion class costs CONF, any other 1; case folded before
CLASSES = ["rt7pf", "ce(", "itnl1", "unr", "s58", "ao", "mn"]   # OURS, from Litolff p2 refused strings (CTESC/c7esc/crese/Crest)
import os as _os
if _os.environ.get("CLASSES"): CLASSES = _os.environ["CLASSES"].split(",")   # r2: the measured classes (confusions.py)
CONF = 0.34
def sub_cost(a, b):
    if a == b:
        return 0.0
    return CONF if any(a in k and b in k for k in CLASSES) else 1.0
def dist(a, b):
    prev = [j * 1.0 for j in range(len(b) + 1)]
    for i, ca in enumerate(a, 1):
        cur = [i * 1.0]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + sub_cost(ca, cb)))
        prev = cur
    return prev[-1]
REACH = 0.25          # cost per letter of the entry
import os
STRICT = os.environ.get("STRICT") == "1"   # variant B: an edit outside the confusion classes only on an entry of 6+ letters
def near(tok):
    """catalog entries within reach of one read token (>= 4 letters only); exact first"""
    f = fold(tok.lower())
    if len(f) < 4:
        return []
    if f in CAT:
        return [(0.0, f)]
    hits = []
    for e in CAT:
        if abs(len(e) - len(f)) > 2:
            continue
        d = dist(f, e)
        if STRICT and len(e) < 6 and (d - round(d / CONF) * CONF) ** 2 > 1e-6 and d >= 1:
            continue
        if d <= REACH * len(e):
            hits.append((round(d, 2), e))
    hits.sort()
    return hits
def unglue(tok):
    f = fold(tok)
    for k in (2, 1):
        if len(f) > k + 3 and f[-k:] in DYN:
            return [tok[:-k], tok[-k:]]
    return [tok]
def read_phrase(s):
    """-> set of catalog phrases this string is within reach of, or None. Junk tokens (no letters) are dropped; a 1-3 letter token must be
    a connective or dynamic exactly; at least one token must reach a catalog word of 4+ letters."""
    toks = []
    for w in s.replace("\n", " ").split():
        toks += unglue(w)
    opts, real = [], False
    for w in toks:
        f = fold(w)
        if not f:
            continue
        if len(f) <= 3:
            if f in GLUE or f in DYN:
                opts.append([f]); continue
            return None
        h = near(w)
        if not h:
            return None
        best = h[0][0]
        opts.append(sorted({e for d, e in h if d <= best + CONF}))
        real = True
    if not real:
        return None
    out = {""}
    for o in opts:
        out = {(x + " " + y).strip() for x in out for y in o}
    return out

# ---- truth per cell
truth = BT.load_truth()
NOTWORD = ("accent", "ten", "trill", "fermata", "free-time")
cells = {}
for (plate, page), bars in truth.items():
    for b in bars:
        pl = b["place"]
        words = [k for k in BT.canon([x for x, _ in BT.parse_marks(b.get("marks") or "")]) if BT.mark_kind(k) == "word"
                 and not any(k.startswith(n) for n in NOTWORD)]
        done = "marks" in (b.get("kinds_complete") or [])
        cells[(plate, page, pl["system"], pl["staff"], pl["cell"])] = (done, words)

def same(entry_phrase, word):
    a, b = fold(entry_phrase), fold(word)
    return bool(a) and bool(b) and (a.startswith(b[:4]) or b.startswith(a[:4]))

rows = []
for (plate, page), r in W.items():
    psf = {int(k): tuple(v) for k, v in r["local"].items()}
    for c in r["rows"]:
        ss = psf.get(c["staff"])
        if ss is None:
            continue
        key = (plate, page, ss[0], ss[1], c["meas"])
        done, words = cells.get(key, (None, []))
        nb = [cells.get((plate, page, ss[0], ss[1], c["meas"] + d), (None, []))[1] for d in (-1, 1)]
        state = "not answered" if done is None else ("word" if words else ("no word" if done else "marks not judged"))
        rec = dict(plate=plate, page=page, sys=ss[0], staff=ss[1], cell=c["meas"], placement=c["placement"], sibling=c["sibling"],
                   accepted=c["accepted"], seen=c["seen"] or [], truth_words=words, nb_words=nb, state=state, train=(plate, page) == ("litolff", 2))
        if not c["accepted"]:
            hits = set()
            for s in rec["seen"]:
                ph = read_phrase(s)
                if ph:
                    hits |= ph
            rec["near"] = sorted(hits)
            rec["near_right"] = any(same(h, w) for h in hits for w in words)
            rec["near_nb"] = any(same(h, w) for h in hits for ws in nb for w in ws)
        rows.append(rec)
json.dump(rows, open(OUT + "/catalog_probe.json", "w"), indent=0)

# ---- tallies (held-out pages only, and train page apart)
T = collections.Counter()
for x in rows:
    if x["accepted"]:
        T[(x["plate"], "train" if x["train"] else "test", "accepted", x["state"])] += 1
        continue
    n = len(x["near"])
    reach = "none" if n == 0 else ("one" if n == 1 else "two+")
    if x["state"] == "word":
        what = "his word here: " + ("RIGHT" if x["near_right"] else ("wrong word" if n else "none"))
    elif x["state"] == "no word":
        what = "no word here: " + ("nb word" if x["near_nb"] else ("INVENT" if n else "none"))
    else:
        what = x["state"] + (": reached" if n else ": none")
    T[(x["plate"], "train" if x["train"] else "test", "refused", reach, what)] += 1
for k, v in sorted(T.items()):
    print(k, v)
print("catalog single-word forms:", len(CAT))
