"""ROADMAP 2.421 (read-only): the page boxes (`glyph_box`) of named glyph keys, streamed from a night record.
usage: extract_boxes.py RECORD.json KEYS.json OUT.json   (KEYS.json: list of glyph keys)"""
import ijson, json, sys

rec, keys_f, out = sys.argv[1:4]
keys = set(json.load(open(keys_f)))
got = {}
with open(rec, "rb") as f:
    for o in ijson.items(f, "record.observations.item", use_float=True):
        if o.get("quantity") == "glyph_box" and o.get("subject") in keys:
            dt = o.get("detail") or {}
            got[o["subject"]] = dt.get("bbox_page_px") or dt.get("bbox") or dt
json.dump(got, open(out, "w"))
print(len(keys), len(got))
