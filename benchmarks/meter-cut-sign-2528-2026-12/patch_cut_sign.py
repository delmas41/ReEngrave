"""2.528: write what flag-ON `gather_meter` files as `Q.METER_CUT_SIGN` for the named pages into a COPY of a record (the real reader, run on the
same raster; its template rows are compared with the record's as the control). usage: patch_cut_sign.py PDF REC OUT PAGES"""
import sys, os, json
sys.path.insert(0, ".")
os.environ["OMR_METER_CUT_SIGN"] = "1"
from tools.omr.measure_extractor import detect_barlines
from tools.omr.preprocessing import render_page
from tools.omr.staff_detector import detect_staves
from tools.omr.staged import gather as G
from tools.omr.staged.record import Log, Q
from tools.omr.staged.record_io import load_record
pdf, rec_path, out, pages = sys.argv[1], sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(",") if x.strip()]
G._gather_meter_ocr_header = lambda *a, **k: None          # the OCR reader is not under test and is not read by the rule
D = load_record(rec_path); R = D["record"]
have = {(o["subject"]): (o["detail"].get("raw"), round(o["score"], 3)) for o in R["observations"] if o["quantity"] == "meter_template"}
next_id = 900000
new_obs, new_abs, mism, n_tmpl = [], [], 0, 0
for pi in pages:
    pws = detect_barlines(detect_staves(render_page(pdf, pi, dpi=600)))
    pws.staged_page_wide = True
    local = {}
    for st in sorted(pws.staves, key=lambda s: s.staff_index):
        local.setdefault(st.system_index, []).append(st.staff_index)
    loc = {si: (sy, li) for sy, sis in local.items() for li, si in enumerate(sis)}
    log = Log()
    G.gather_meter(log, pws, [], loc, {})
    j = log.to_json()
    for o in j["observations"]:
        if o["quantity"] == Q.METER_CUT_SIGN:
            next_id += 1; o["id"] = f"obs:{next_id}"; new_obs.append(o)
        elif o["quantity"] == Q.METER_TEMPLATE:
            n_tmpl += 1
            if have.get(o["subject"]) != (o["detail"].get("raw"), round(o["score"], 3)): mism += 1; print("WARN template row differs from the record", o["subject"], have.get(o["subject"]), o["detail"].get("raw"))
    for a in j["abstentions"]:
        if a["quantity"] == Q.METER_CUT_SIGN:
            next_id += 1; a["id"] = f"abs:{next_id}"; new_abs.append(a)
    print("page", pi, "done", flush=True)
R["observations"].extend(new_obs); R["abstentions"].extend(new_abs); R["verdicts"] = []
json.dump({"record": R}, open(out, "w"), default=str)
print("cut-sign rows filed:", len(new_obs), "refused:", len(new_abs), "| template rows replayed:", n_tmpl, "differing from the record:", mism)
