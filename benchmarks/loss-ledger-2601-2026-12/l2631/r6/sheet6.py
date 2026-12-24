"""L2631 r6 sheets: tiles cut from the GREY page image (the 600-dpi render the finder reads, r3/ras/*.npz 'gray'), the WHOLE staff
(all five lines) plus the head and every ledger line out to it, one thin red box sized to the head; label = page, instrument, bar,
his notes at that beat on that staff, and nothing else of ours. At most 12 tiles a sheet.
usage: sheet6.py fs|bra|nov RUN.json FILTER OUT.png [SCALE]   (FILTER: python expr on r, f)"""
import json, sys, os, re, collections
import numpy as np, cv2
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, FILE, FIL, OUT = sys.argv[1:5]
SC = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}, "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
R_ = os.path.expanduser("~/Desktop/ReEngrave-measure-raw-1223/report")
EVN = collections.defaultdict(list)
if PL != "nov":
    PAGES = (1, 2, 3, 5, 7, 8, 9) if PL == "fs" else (1, 4)
    SCORE = (lambda p: R_ + f"/truth/score.new.p{p}.json") if PL == "fs" else (lambda p: R_ + f"/brahms/truth/score.new.p{p}.json")
    for p_ in PAGES:
        for it in json.load(open(SCORE(p_)))["items"]:
            if it["kind"] == "pitch" and it.get("truth"):
                EVN[(p_, it["system"], it["staff"], it["cell"], it["t"])].append(it["truth"])
rows = json.load(open(FILE))
sel = [r for r in rows if eval(FIL, dict(np=np), dict(r=r, f=r.get("f") or {}))]
a, b = [int(t) for t in os.environ.get("SLICE", "0:12").split(":")]
sel = sel[a:b]
print(len(sel), "tiles", file=sys.stderr)
tiles = []; gcache = {}
for i, r in enumerate(sel):
    p = r["page"]
    if p not in gcache:
        gcache.clear(); gcache[p] = np.load(f"{L}/r3/ras/{PL}.p{p}.npz")["gray"]
    g = gcache[p]
    st = pf[PF[p]]["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]
    x0, y0, x1, y1 = [int(round(t)) for t in r["box"]]
    sp = (st[-1] - st[0]) / 4.0
    lo = min(st[0], y0); hi = max(st[-1], y1)
    ya = int(lo - 1.2 * sp); yb = int(hi + 1.2 * sp)
    xa = int(x0 - 5 * sp); xb = int(x1 + 5 * sp)
    ya, xa = max(0, ya), max(0, xa); yb, xb = min(g.shape[0], yb), min(g.shape[1], xb)
    c = cv2.cvtColor(g[ya:yb, xa:xb], cv2.COLOR_GRAY2BGR)
    c = cv2.resize(c, (int(c.shape[1] * SC), int(c.shape[0] * SC)), interpolation=cv2.INTER_AREA if SC < 1 else cv2.INTER_CUBIC)
    cv2.rectangle(c, (int((x0 - xa) * SC) - 2, int((y0 - ya) * SC) - 2), (int((x1 - xa) * SC) + 2, int((y1 - ya) * SC) + 2), (0, 0, 255), 1)
    lab = np.full((44, max(c.shape[1], 300), 3), 255, np.uint8)
    his = EVN.get((p, r["sys"], r["staff"], r["cell"], r.get("t")))
    txt1 = f"{a+i+1} p{p} {r['where']}"
    txt2 = "his: " + (" ".join(sorted(set(his))) if his else (r.get("his") or "(no truth)"))
    cv2.putText(lab, txt1, (2, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    cv2.putText(lab, txt2[:44], (2, 37), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    W = max(c.shape[1], lab.shape[1]); t = np.full((c.shape[0] + 44, W, 3), 255, np.uint8)
    t[:c.shape[0], :c.shape[1]] = c; t[c.shape[0]:, :lab.shape[1]] = lab
    tiles.append(t)
if not tiles: sys.exit()
per = int(os.environ.get("PER", "4")); out_rows = []
for k in range(0, len(tiles), per):
    rr = tiles[k:k + per]; W = sum(t.shape[1] for t in rr) + 10 * len(rr); H = max(t.shape[0] for t in rr)
    row = np.full((H + 10, W, 3), 255, np.uint8); x = 0
    for t in rr: row[:t.shape[0], x:x + t.shape[1]] = t; x += t.shape[1] + 10
    out_rows.append(row)
W = max(r.shape[1] for r in out_rows)
sheet = np.full((sum(r.shape[0] for r in out_rows), W, 3), 255, np.uint8); y = 0
for r in out_rows: sheet[y:y + r.shape[0], :r.shape[1]] = r; y += r.shape[0]
cv2.imwrite(OUT, sheet)
