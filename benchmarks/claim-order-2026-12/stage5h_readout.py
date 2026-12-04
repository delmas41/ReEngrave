"""Stage 5h readout (run by hand): every dynamic claim ON against OFF on the five pages, from the two gathered records of one plate.

    python3 benchmarks/claim-order-2026-12/stage5h_readout.py litolff|brahms [out_dir]

Prints, per page: dynamic claim rows ON / OFF; rows that file a smaller area; rows that keep the rectangle (by reason); pieces taken back by the join by ink;
named letters; refusals that still hold at least half of a stroke's ink inside the rectangle (letter pieces possibly given away); and what the strokes the rectangle held and
the letters did not became (cell strokes linked to them: owner OFF -> owner ON). Writes `<out_dir>/<plate>.dyn.json` (rows) for the crops.
"""
import collections
import json
import pathlib
import sys

plate = sys.argv[1]
out_dir = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "out/lane-report/2.378-s5h")
base = out_dir / plate / "work" / (plate + ".")
R = {arm: json.load(open(str(base) + arm + ".gathered.record.json"))["record"] for arm in ("on", "off")}


def dyn_rows(rec):
    return [o for o in rec["observations"] if o["quantity"] == "claimed_area" and (o.get("detail") or {}).get("source") == "dynamic_letters"]


def page_of(o):
    return int(o["subject"].split("/")[1])


on_rows, off_rows = dyn_rows(R["on"]), dyn_rows(R["off"])
pages = sorted({page_of(o) for o in on_rows} | {page_of(o) for o in off_rows})
pst = {}
for o in R["on"]["observations"]:
    if o["quantity"] == "page_stroke":
        pst[(o["subject"], o["detail"]["ordinal"])] = o["detail"]["bbox_page_px"]
off_by = collections.defaultdict(list)
for o in off_rows:
    off_by[(o["subject"], tuple(round(v, 1) for v in o["value"]))].append(o)

summary = {}
rows_out = []
for pg in pages:
    ro = [o for o in on_rows if page_of(o) == pg]
    rf = [o for o in off_rows if page_of(o) == pg]
    c = collections.Counter()
    c["on_rows"], c["off_rows"] = len(ro), len(rf)
    why = collections.Counter()
    still = collections.Counter()
    for o in ro:
        oi = (o.get("detail") or {}).get("own_ink") or {}
        ocr = oi.get("ocr_rect") or o["value"]
        match = off_by.get((o["subject"], tuple(round(v, 1) for v in ocr)))
        if oi.get("how") == "rectangle_kept":
            c["kept_rectangle"] += 1
            why[oi.get("kept_why")] += 1
        elif oi.get("how") == "letters_by_ink":
            a, b = o["value"], ocr
            if [round(v, 1) for v in a] != [round(v, 1) for v in b]:
                c["area_changed"] += 1
                ar_new, ar_old = (a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])
                c["area_smaller_by_5pct_or_more"] += int(ar_new <= 0.95 * ar_old)
                c["area_larger_or_within_5pct"] += int(ar_new > 0.95 * ar_old)
            if oi.get("taken_back"):
                c["rows_with_join_by_ink"] += 1
                c["pieces_joined_by_ink"] += len(oi["taken_back"])
            c["letters_named"] += len(oi.get("page_strokes") or [])
            for e in oi.get("near") or []:
                if e[2] >= 0.5:
                    still[e[1]] += 1
        else:
            c["no_own_ink"] += 1
        rows_out.append(dict(page=pg, subject=o["subject"], value=o["value"], ocr_rect=ocr, how=oi.get("how"), kept_why=oi.get("kept_why"), taken_back=oi.get("taken_back"),
                             text=(o.get("detail") or {}).get("text") or (o.get("detail") or {}).get("detector_letter"), named=oi.get("page_strokes"), matched_off=bool(match)))
    summary[pg] = dict(counts=dict(c), kept_why=dict(why), refused_half_ink_still=dict(still))
    print("page", pg, json.dumps(summary[pg]))

# what the freed ink became: strokes wholly inside the old rectangle (+1 px) that the letters did not name -> their cell strokes' owner OFF vs ON
verd = {arm: {v["subject"]: v for v in R[arm]["verdicts"] if v["quantity"] == "stroke_owner"} for arm in ("on", "off")}
cl = collections.defaultdict(list)
for o in R["on"]["observations"]:
    if o["quantity"] == "stroke" and (o.get("detail") or {}).get("page_stroke"):
        ps = o["detail"]["page_stroke"]
        if float(ps[1]) >= 0.8:
            parts = o["subject"].split("/")
            cl[(parts[1], int(ps[0]))].append(("cell/" + "/".join(parts[1:5]), int(parts[5]) - 375000))
freed = collections.Counter()
for r in rows_out:
    if r["how"] != "letters_by_ink":
        continue
    pg = str(r["page"])
    x0, y0, x1, y1 = r["ocr_rect"]
    named = set(r["named"] or [])
    for (p_, ordn), bb in [(k, v) for k, v in pst.items() if k[0] == "page/" + pg]:
        if x0 - 1 <= bb[0] and bb[2] <= x1 + 1 and y0 - 1 <= bb[1] and bb[3] <= y1 + 1 and ordn not in named:
            freed["page_strokes_freed"] += 1
            for subj, o_ in cl.get((pg, ordn), []):
                a, b = verd["on"].get(subj), verd["off"].get(subj)
                on_o = bool(a) and o_ in a["value"]["owned"]
                off_o = bool(b) and o_ in b["value"]["owned"]
                freed["cell:" + ("owned" if off_o else "unowned") + "_OFF->" + ("owned" if on_o else "unowned") + "_ON"] += 1
print("freed ink (strokes wholly in the old rectangle the letters did not name):", dict(freed))
json.dump(dict(rows=rows_out, summary=summary, freed=dict(freed)), open(out_dir / (plate + ".dyn.json"), "w"), default=str)
