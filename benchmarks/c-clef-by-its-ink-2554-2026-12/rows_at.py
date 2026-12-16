"""All claimed_area rows (any owner) and abstentions of owner clef / barline on given staves, from a saved record. TEST TOOLING.
   python3 rows_at.py RECORD staff/136/0/14 [staff/...]"""
import sys, json, ijson
rec, subs = sys.argv[1], set(sys.argv[2:])
with open(rec, "rb") as fh:
    for o in ijson.items(fh, "record.observations.item", use_float=True):
        if o["subject"] in subs and o["quantity"] in ("claimed_area", "barline_ink", "barline") :
            d = o.get("detail") or {}
            print(o["subject"], o["quantity"], o["value"], {k: d.get(k) for k in ("owner", "standing", "source", "unit", "kind", "pieces", "barline_ink_px", "x_page")})
with open(rec, "rb") as fh:
    for a in ijson.items(fh, "record.abstentions.item", use_float=True):
        if a["subject"] in subs and a["quantity"] == "claimed_area":
            d = a.get("detail") or {}
            print("ABS", a["subject"], a.get("reason"), {k: v for k, v in d.items() if k in ("owner","why","family","cls","barline_ink_px","x_page","uprights","candidates","detector_box")})
