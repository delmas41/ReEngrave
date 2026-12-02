import json
import sys

r = json.load(open(sys.argv[1]))
staff = sys.argv[2]
for k in ("observations", "abstentions"):
    for x in r[k]:
        if x["subject"] == staff and x["quantity"].startswith("keysig_marker"):
            d = x.get("detail") or {}
            print(k, x["quantity"], str(x["value"])[:60], {a: b for a, b in d.items() if a in ("x_page", "bbox_page_px", "cls", "glyph", "marker", "x")}, x.get("reason"))
for x in r["verdicts"]:
    if x["quantity"] in ("key_signature", "system_key") and (x["subject"] == staff or x["subject"].startswith("system/")):
        print(x["subject"], x["value"], x["outcome"], x.get("reason"))
