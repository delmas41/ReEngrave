"""2.477: write what flag-ON `gather_meter` would file for the header template rows of the named pages into a COPY of a
record (replayed reader on the same raster; the OFF replay matched the record row for row). usage: patch_record.py PDF REC OUT PAGES"""
import sys, json, dataclasses, os
sys.path.insert(0, ".")
from tools.omr.measure_extractor import detect_barlines
from tools.omr.preprocessing import render_page
from tools.omr.staff_detector import detect_staves
from tools.omr.staff_header import header_cells_for_page, header_windows_for_page
from tools.omr import time_signature_locator as T
from tools.omr.key_signature_template import claimed_header_edge
from tools.omr.staged.record_io import load_record
pdf, rec_path, out, pages = sys.argv[1], sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(",")]
D = load_record(rec_path); R = D["record"]
cfg = dataclasses.replace(T.DEFAULT_LOCATOR_CONFIG, meters=T.LINE_START_METERS)
idx_obs = {(o["subject"], o["quantity"]): i for i, o in enumerate(R["observations"]) if o["quantity"] == "meter_template"}
idx_abs = {(o["subject"], o["quantity"]): i for i, o in enumerate(R["abstentions"]) if o["quantity"] == "meter_template"}
changes = []
for pi in pages:
    pws = detect_barlines(detect_staves(render_page(pdf, pi, dpi=600)))
    cells = header_cells_for_page(pws, windows=header_windows_for_page(pws))
    local = {}
    for st in sorted(pws.staves, key=lambda s: s.staff_index):
        local.setdefault(st.system_index, []).append(st.staff_index)
    for sy, sis in local.items():
        for li, si in enumerate(sis):
            c = cells.get(si)
            if c is None: continue
            sub = f"staff/{pi}/{sy}/{li}"
            xm0 = claimed_header_edge(c); xm1 = claimed_header_edge(c, clef_within_spaces=T.LINE_START_CLEF_WITHIN_SPACES)
            a = T.locate_time_signature(c, x_min_canonical=xm0)
            b = T.locate_time_signature(c, x_min_canonical=xm1, config=cfg)
            ra = None if a is None else a.raw; rb = None if b is None else b.raw
            key = (sub, "meter_template")
            have = R["observations"][idx_obs[key]]["detail"]["raw"] if key in idx_obs else None
            if have != ra: print("WARN replay differs from record", sub, have, ra)
            if ra == rb: continue
            changes.append((sub, ra, rb))
            if b is None:
                o = R["observations"].pop(idx_obs[key]); idx_obs.clear()
                R["abstentions"].append({"id": o["id"], "subject": sub, "quantity": "meter_template", "reader": o["reader"], "frame": o["frame"], "reason": "below_threshold", "detail": {}})
                continue
            row = {"subject": sub, "quantity": "meter_template", "value": [b.numerator, b.denominator], "reader": "template",
                   "frame": "header_window", "score": float(b.score), "basis": [],
                   "detail": {"raw": b.raw, "runner_up": b.runner_up_raw, "runner_up_score": b.runner_up_score, "score_margin": b.score_margin}}
            if key in idx_obs:
                R["observations"][idx_obs[key]].update(row)
            else:
                ab = R["abstentions"][idx_abs[key]]
                row["id"] = ab["id"]; row["reader"] = ab.get("reader", "template")
                R["observations"].append(row)
                R["abstentions"][idx_abs[key]] = None
    R["abstentions"] = [a for a in R["abstentions"] if a is not None]
    idx_abs = {(o["subject"], o["quantity"]): i for i, o in enumerate(R["abstentions"]) if o["quantity"] == "meter_template"}
    idx_obs = {(o["subject"], o["quantity"]): i for i, o in enumerate(R["observations"]) if o["quantity"] == "meter_template"}
R["verdicts"] = []
json.dump({"record": R}, open(out, "w"), default=str)
print("changed header reads:", len(changes)); [print("  ", c) for c in changes]
