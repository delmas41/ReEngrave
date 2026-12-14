"""ROADMAP 2.478 step 0 (READ ONLY): per staff, where the line-start clef is first lost, FROM THE RECORD.
    python3 trace_record.py RECORD.json [OUT.json]
Per staff: the ADJUDICATE clef verdict; the GATHER page-wide pass's clef rows (claims and abstentions, which cell, change or header);
the detector's clef boxes in the first cells; cell 0's box against the staff's extent. STAGED GATHER / ADJUDICATE rows only."""
import json, sys, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record

R = load_record(sys.argv[1])["record"]
def key3(s):
    p = s.split("/"); return (int(p[1]), int(p[2]), int(p[3]))
st = collections.defaultdict(dict)
cells = collections.defaultdict(dict)
gboxes = collections.defaultdict(list)
for o in R["observations"]:
    q = o["quantity"]
    if q in ("staff_lines", "staff_extent", "staff_spacing"):
        st[key3(o["subject"])][q] = o["value"]
    elif q == "cell_box":
        p = o["subject"].split("/"); cells[(int(p[1]), int(p[2]), int(p[3]))][int(p[4])] = o["value"]
    elif q == "glyph_box" and str(o["value"][0]).startswith("clef"):
        p = o["subject"].split("/")
        gboxes[(int(p[1]), int(p[2]), int(p[3]))].append((int(p[4]), str(o["value"][0]), o["detail"]["bbox_page_px"], o["subject"]))
claims = collections.defaultdict(list)
for o in R["observations"]:
    d = o.get("detail") or {}
    if o["quantity"] == "claimed_area" and d.get("owner") == "clef" and o["subject"].startswith("staff/"):
        claims[key3(o["subject"])].append(("claim", d.get("cell"), d.get("change"), d.get("kind"), d.get("source"), d.get("standing"),
                                            o["value"], d.get("witnesses")))
for a in R["abstentions"]:
    d = a.get("detail") or {}
    if a["quantity"] == "claimed_area" and d.get("owner") == "clef" and a["subject"].startswith("staff/"):
        claims[key3(a["subject"])].append(("abstain", a.get("frame"), d.get("header"), d.get("why"), d.get("family"), d.get("x_page"),
                                           d.get("detector_box")))
verd = collections.defaultdict(list)
for v in R["verdicts"]:
    if v["quantity"] == "clef" and v["subject"].startswith("staff/"):
        verd[key3(v["subject"])].append((v["outcome"], v["decider"], v["value"], v["reason"]))

def final(vs):
    for v in vs:
        if v[0] == "decided" and not str(v[1]).startswith("infer"): return ("read", v[2])
    for v in vs:
        if v[0] == "decided": return ("guessed", v[2])
    for v in vs:
        if v[0] == "narrowed": return ("narrowed", v[3])
    return ("abstained", vs[0][3] if vs else None)

out = {}
for k in sorted(st):
    s = st[k]; sp = float(s.get("staff_spacing") or 0)
    ext = s.get("staff_extent"); c = cells.get(k, {})
    c0 = c.get(0); c1 = c.get(1)
    fin = final(verd.get(k, []))
    hdr = [x for x in claims[k] if x[0] == "claim" and x[1] == 0 and not x[2] and x[3]]
    first_claim = sorted([x for x in claims[k] if x[0] == "claim" and isinstance(x[6], list) and len(x[6]) == 4], key=lambda x: x[6][0])[:1]
    gb = sorted([g for g in gboxes.get(k, []) if g[0] <= 1], key=lambda g: g[2][0])
    ab = [x for x in claims[k] if x[0] == "abstain" and (x[2] or str(x[1]) in ("cell:0",))]
    out["%d/%d/%d" % k] = {"final": fin, "sp": sp, "extent": ext, "cell0": c0, "cell1": c1,
                           "cell0_width_sp": round((c0[2] - c0[0]) / sp, 2) if c0 and sp else None,
                           "header_claims": [list(map(str, x)) for x in hdr], "first_claim": [list(map(str, x)) for x in first_claim],
                           "clef_boxes_cells01": [[g[0], g[1], [round(v) for v in g[2]], g[3]] for g in gb],
                           "header_abstains": [list(map(str, x)) for x in ab],
                           "lines": s.get("staff_lines")}
cnt = collections.Counter(v["final"][0] for v in out.values())
print(dict(cnt))
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], "w"), indent=1)
