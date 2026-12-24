"""L2631 step 0 helper (read-only): from ONE saved gathered record, keep only what the finder needs per page -- the PDF, dpi,
each staff's five lines and extent as the staff finder filed them, and the page's own sizes (Q.PAGE_SIZE). usage:
extract.py RECORD OUT.json"""
import json, sys, gc
src, out = sys.argv[1], sys.argv[2]
r = json.load(open(src))
prov = r.get("provenance") or {}
args = (prov.get("settings") or {}).get("args") or {}
obs = r["record"]["observations"]
del r; gc.collect()
pages = {}
def pg(n):
    return pages.setdefault(str(n), {"staves": {}, "sizes": {}, "clefs": []})
for o in obs:
    q = o.get("quantity"); s = o.get("subject") or ""
    if q in ("staff_lines", "staff_extent", "staff_spacing", "staff_skew") and s.startswith("staff/"):
        p = s.split("/")[1]
        st = pg(p)["staves"].setdefault(s, {})
        st[q] = o["value"]
        if q == "staff_skew": st["thickness_px"] = (o.get("detail") or {}).get("thickness_px")
    elif q == "page_size" and s.startswith("page/"):
        pg(s.split("/")[1])["sizes"][o["value"]] = o["detail"]
    elif q == "page_size" and s == "document":
        pages.setdefault("document", {})[o["value"]] = o["detail"]
    elif q == "glyph_box" and isinstance(o.get("value"), list) and str(o["value"][0]).startswith("clef"):
        d = o.get("detail") or {}
        p = s.split("/")[1]
        pg(p)["clefs"].append(dict(g=s, cls=o["value"][0], box=d.get("bbox_page_px")))
for k, v in pages.items():
    if k == "document": continue
    for kind, d in v["sizes"].items():
        d.pop("values", None)
json.dump(dict(pdf=args.get("pdf"), dpi=args.get("dpi"), pages_arg=args.get("pages"), pages=pages), open(out, "w"))
print(out, {k: len(v.get("staves", {})) for k, v in pages.items()})
