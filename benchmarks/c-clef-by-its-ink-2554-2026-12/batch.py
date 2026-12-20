"""ROADMAP 2.554 step 0 / controls: `clef_pagewide.read_header_ink` on the header crop of every clef in the set, flag OFF and ON, on the page
binaries (render_page, 600 dpi), the record's staff lines and sibling header reads. READER LEVEL, no gather. TEST TOOLING.
   python3 batch.py OUT.json           (set: the 22 wrong clefs, every header-by-ink read, every C clef read, on the four saved scores)"""
import json, os, sys, collections
import numpy as np
sys.path.insert(0, "."); sys.path.insert(0, "benchmarks/c-clef-by-its-ink-2554-2026-12")
import probe as P
from tools.omr.staged import clef_pagewide as CP

SC = P.SC
CENSUS = json.load(open(SC + "/census.json"))
ALL = os.environ.get("BATCH_ALL") == "1"   # every header clef read of the four scores (F and G by box too)
WRONG = {  # the 22 (2548 key): score -> staves
 "moz": ["staff/0/1/7", "staff/4/1/7", "staff/16/1/7", "staff/20/0/7"],
 "tch": ["staff/136/0/9", "staff/136/0/14"] + [f"staff/{p}/{s}/2" for p, ss in ((137, (0, 1, 2)), (138, (0, 1, 2)), (139, (0, 1, 2)), (140, (0, 1))) for s in ss]
        + ["staff/145/0/9", "staff/145/0/14", "staff/140/2/4", "staff/142/0/0"],
 "brh": ["staff/22/1/9"],
}

def run_one(k, sub, b_cache):
    _, page, si, li = sub.split("/")
    page, si, li = int(page), int(si), int(li)
    h = P.header(k, page, si, li, b=b_cache)
    if h is None:
        return {"why": "no_sibling_reads"}
    ink, ll, sp, xa, xb = h["ink"], h["lines"], h["sp"], h["xa"], h["xb"]
    place = [xa, ll[0] - 2.5 * sp, xb, ll[4] + 2.5 * sp]
    out = {}
    for flag in ("0", "1"):
        os.environ[CP.ENV_C_BY_INK] = flag
        r = CP.read_header_ink(ink, place, ll, sp)
        out["on" if flag == "1" else "off"] = {kk: r.get(kk) for kk in ("passed", "plain", "family", "kind", "line", "residual", "why", "witness", "candidates")}
        if flag == "1":
            bl = CP.barline_left_of(ink, ll, sp, place[0] - 0.5 * sp, place[0] + 0.8 * sp)
            p2 = [float(bl + 1), place[1], place[2], place[3]] if bl is not None and bl + 1 < place[2] else place
            cs = CP.c_bars(ink, ll, sp, p2[0], p2[2], pinholed=True)
            out["pin"] = [{kk: c.get(kk) for kk in ("x0", "x1", "bar_width_spaces", "thin_beside_spaces", "bowl_fill_upper", "bowl_fill_lower",
                                                    "bowl_asymmetry", "g_shape", "outside_middle", "passed", "why")} for c in sorted(cs, key=lambda c: not c["passed"])[:3]]
            out["lines"] = [round(v, 1) for v in ll]
            out["sp"] = round(sp, 2)
    os.environ[CP.ENV_C_BY_INK] = "0"
    return out

def main(outp):
    items = []
    for k, rows in CENSUS.items():
        seen = set()
        for sub, kind, fam, wit in rows:
            ink_read = "clef_column" in wit
            if ALL or ink_read or fam == "C" or sub in WRONG.get(k, ()):
                if sub not in seen:
                    seen.add(sub); items.append((k, sub, {"record": f"{fam}/{kind}", "wit": "+".join(wit), "ink_read": ink_read}))
        for sub in WRONG.get(k, ()):
            if sub not in seen:
                seen.add(sub); items.append((k, sub, {"record": "wrong-list", "wit": "", "ink_read": False}))
    res = {}
    bycache = {}
    items.sort(key=lambda t: (t[0], int(t[1].split("/")[1])))
    for k, sub, meta in items:
        page = int(sub.split("/")[1])
        if (k, page) not in bycache:
            bycache.clear()
            from tools.omr.preprocessing import render_page  # noqa
            import replay_2488 as RP
            bycache[(k, page)] = RP.page_binary(P.pdf_of(k), page)
        try:
            r = run_one(k, sub, bycache[(k, page)])
        except Exception as e:  # keep going; the failure is a row
            r = {"why": f"error:{type(e).__name__}:{e}"}
        r["meta"] = meta
        res[f"{k}:{sub}"] = r
    json.dump(res, open(outp, "w"), indent=0)
    print(len(res), "staves")

if __name__ == "__main__":
    main(sys.argv[1])
