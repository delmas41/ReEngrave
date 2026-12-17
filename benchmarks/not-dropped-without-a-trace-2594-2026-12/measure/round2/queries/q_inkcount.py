import json, os, statistics, collections
PAGES = [int(x) for x in os.environ["PAGES"].split(",")]
by_id = {o["id"]: o for o in rec.observations if o["quantity"] == "dynamic_letter"}
gs = {o["subject"]: o for o in rec.observations if o["quantity"] == "glyph_strokes"}
def ink(sub):
    g = gs.get(sub)
    if not g: return []
    return [e for e in ((g.get("detail") or {}).get("page_ink") or []) if len(e) >= 7 and e[2] == 0]
rows = []
for v in rec.verdicts:
    if v["quantity"] != "dynamic" or rec.verdict("dynamic", v["subject"]) is not v: continue
    p = v["subject"].split("/")
    if int(p[1]) not in PAGES: continue
    for w in (v.get("detail") or {}).get("words") or []:
        subs = sorted({by_id[l]["subject"] for l in w.get("letters") or [] if l in by_id})
        strokes = {}
        for s in subs:
            for e in ink(s): strokes[e[0]] = e
        if not strokes: continue
        x0 = min(e[3] for e in strokes.values()); x1 = max(e[5] for e in strokes.values())
        y0 = min(e[4] for e in strokes.values()); y1 = max(e[6] for e in strokes.values())
        rows.append(dict(cell=v["subject"], text=w.get("text"), spelled=w.get("spelled"), n_letters=w.get("n_letters"), x=w.get("x_page"), ink_w=x1 - x0, ink_h=y1 - y0, nboxes=len(subs)))
# the page's own single-letter ink width: words read as one letter
for pg in PAGES:
    one = [r["ink_w"] for r in rows if r["cell"].split("/")[1] == str(pg) and r["spelled"] and r["n_letters"] == 1 and r["nboxes"] == 1]
    unit = statistics.median(one) if one else None
    for r in rows:
        if r["cell"].split("/")[1] == str(pg): r["unit"] = unit; r["ink_letters"] = round(r["ink_w"] / unit, 2) if unit else None
    print("page", pg, "single-letter ink widths n=%d median=%s" % (len(one), unit), sorted(one)[:5], sorted(one)[-5:])
json.dump(rows, open(os.environ["OUTJ"], "w"), default=str)
