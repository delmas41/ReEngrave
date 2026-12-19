"""2.593 r15 step 1: the population of heads the ON file (6c45f4d95 replay) writes blue with two or more steps, by rule, and which candidate is his."""
import sys, re, json, collections, pickle
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9032957f80b2958c")
from tools.omr.staged import bar_truth as BT
R = "/private/tmp/claude-501/s/939606582134/scratchpad/r14/replay/"
ON = {"litolff": R + "litolff-ink2/litolff.on.musicxml", "brahms": R + "brahms-ink/brahms.on.musicxml"}
PAGES = {"litolff": [2, 4, 6, 8, 9, 10], "brahms": [4]}
def dia(p):
    m = re.match(r"([A-G])[#bx]*(-?\d+)", p or ""); return None if not m else "CDEFGAB".index(m.group(1)) + 7 * int(m.group(2))
def notes(xml):
    t = open(xml).read(); out = {}
    for m in re.finditer(r'<note rg="([^"]+)"([^>]*)>(.*?)</note>', t, re.S):
        b = m.group(3); p = re.search(r"<step>(\w)</step>\s*(?:<alter>(-?\d)</alter>)?\s*<octave>(\d)</octave>", b)
        if not p: continue
        g = None
        for gm in re.finditer(r"reengrave:guessed (\{.*?\})</other-notation>", b):
            try: j = json.loads(gm.group(1))
            except Exception: continue
            for e in [j] + list(j.get("also") or []):
                if e.get("quantity") == "pitch": g = e
        out[m.group(1)] = dict(got=p.group(1) + p.group(3), blue="1F6FEB" in m.group(2), g=g)
    return out
pop = []
for plate in ON:
    N = notes(ON[plate])
    res = BT.score_file(open(ON[plate]).read(), plate, PAGES[plate])
    his = {}
    for it in res["items"]:
        if it["kind"] != "pitch" or not it.get("got"): continue
        k = (it["page"], it["system"], it["staff"], it["cell"], dia(it["got"]))
        his.setdefault(k, set()).add(dia(it["got"]) if it["verdict"] == "right" else dia(it.get("truth")))
    for rg, n in N.items():
        if not rg.startswith("glyph/"): continue
        pg, sy, st, ce = (int(x) for x in rg.split("/")[1:5])
        if pg not in PAGES[plate]: continue
        g = n["g"]; cands = [c["value"] for c in (g or {}).get("candidates", [])]
        k = (pg, sy, st, ce, dia(n["got"]))
        h = his.get(k)
        hd = None if not h or len(h) != 1 or None in h else next(iter(h))
        pop.append(dict(plate=plate, rg=rg, got=n["got"], blue=n["blue"], rule=(g or {}).get("rule"), cands=cands,
                        cd=[dia(c) for c in cands], his=hd, answered=h is not None))
pickle.dump(pop, open("pop.pkl", "wb"))
C = collections.Counter()
for x in pop:
    if len(set(x["cd"])) < 2: continue
    who = ("unanswered" if not x["answered"] else "no his" if x["his"] is None else
           "written=his" if dia(x["got"]) == x["his"] else "other cand=his" if x["his"] in x["cd"] else "neither")
    C[(x["plate"], x["rule"], x["blue"], who)] += 1
for k, v in sorted(C.items(), key=str): print(v, k)
