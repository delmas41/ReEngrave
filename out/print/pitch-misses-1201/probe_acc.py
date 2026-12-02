import json
import sys

r = json.load(open(sys.argv[1]))
pre = sys.argv[2]   # e.g. glyph/10/1/3/
boxes = {}
for x in r["observations"]:
    if x["subject"].startswith(pre) and x["quantity"] == "glyph_box":
        b = (x.get("detail") or {}).get("bbox_page_px")
        boxes[x["subject"]] = (x["value"][0] if isinstance(x["value"], list) else x["value"], b)
own = {}
dec = {}
for v in r["verdicts"]:
    if v["subject"].startswith(pre):
        if v["quantity"] == "accidental_owner":
            own[v["subject"]] = (v["value"], v.get("outcome"), (v.get("detail") or {}).get("alteration"), v.get("reason"))
        if v["quantity"] == "accidental_is_not_an_accidental":
            dec[v["subject"]] = (v["value"], v.get("reason"))
rows = []
for k, (cls, b) in boxes.items():
    if cls and ("accidental" in str(cls) or "key" in str(cls)):
        rows.append((b[0] if b else 0, k, cls, own.get(k), dec.get(k)))
for x, k, cls, o, d in sorted(rows):
    print("x=%7.1f %-20s %-18s owner=%s notacc=%s" % (x, k, cls, o, d))
