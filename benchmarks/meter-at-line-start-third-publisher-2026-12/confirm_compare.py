"""2.477 confirming gather: compare the OFF and ON gathered arms of one plate.
(1) system meter verdicts per line start; (2) the ON arm's header meter_template rows against the patched replay record;
(3) the exported files OFF -> ON by kind, per page (lane_report.parse_symbols / diff_arms), and red bars from the run report.
usage: confirm_compare.py DIR TAG PATCHED_REC"""
import sys, json, pathlib, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged import lane_report as LR

d, tag, patched = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
recs = {a: load_record(str(d / f"{tag}.{a}.record.json"))["record"] for a in ("off", "on")}
pages = sorted({int(o["subject"].split("/")[1]) for o in recs["on"]["observations"] if o["subject"].startswith("staff/")})

print(f"== {tag} pages {pages}")
print("(1) system meters  OFF -> ON")
def sysm(R):
    out = {}
    for v in R["verdicts"]:
        if v["quantity"] == "meter" and v["subject"].startswith("system/"):
            val = v.get("value"); raw = val.get("raw") if isinstance(val, dict) else val
            seg = [(s.get("from_cell"), s.get("raw")) for s in (val.get("segments") or [])] if isinstance(val, dict) else []
            out[v["subject"]] = (v["outcome"], v["reason"], raw, seg, (v.get("detail") or {}).get("carried_from"))
    return out
mo, mn = sysm(recs["off"]), sysm(recs["on"])
for k in sorted(set(mo) | set(mn), key=lambda s: [int(x) for x in s.split("/")[1:]]):
    print("  ", k, mo.get(k), "->", mn.get(k))
for v in recs["on"]["verdicts"]:
    if v["quantity"] == "movement_spans":
        print("   movement ON", v["outcome"], v["reason"], str(v.get("value"))[:100])

print("(2) ON header meter_template rows vs patched replay")
P = load_record(patched)["record"]
def tmpl(R):
    t = {o["subject"]: o["detail"].get("raw") for o in R["observations"] if o["quantity"] == "meter_template"}
    for o in R["abstentions"]:
        if o["quantity"] == "meter_template": t.setdefault(o["subject"], None)
    return {k: v for k, v in t.items() if int(k.split("/")[1]) in pages}
g, r, off = tmpl(recs["on"]), tmpl(P), tmpl(recs["off"])
diff = [(k, g.get(k), r.get(k)) for k in sorted(set(g) | set(r)) if g.get(k) != r.get(k)]
print(f"   rows ON {len(g)} replay {len(r)} differ {len(diff)}; OFF->ON changed {sum(1 for k in set(g)|set(off) if g.get(k)!=off.get(k))}")
for x in diff[:20]: print("   DIFF", x)
print("   ON reads:", dict(collections.Counter(v for v in g.values())))

print("(3) exported file OFF -> ON by kind, per page")
sym = {}
for a in ("off", "on"):
    boxes = LR.glyph_boxes(recs[a]["observations"])
    sym[a] = LR.parse_symbols((d / f"{tag}.{a}.musicxml").read_text(), boxes)
for p in pages + [None]:
    s = {a: dict(hosts=[h for h in sym[a]["hosts"] if h["page"] == p], loose=[x for x in sym[a]["loose"] if x.get("page") == p]) for a in sym}
    rep = LR.diff_arms(s["off"], s["on"], 0.5)
    print(f"   p{p}: hosts {rep['hosts']}  {LR.format_counts(rep['counts'])}")
json.dump({"meters": {k: [mo.get(k), mn.get(k)] for k in set(mo) | set(mn)}, "template_diff": diff}, open(d / f"{tag}.compare.json", "w"), default=str)
