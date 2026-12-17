import json, os, collections
PAGES = [int(x) for x in os.environ["PAGES"].split(",")]
by_id = {o["id"]: o for o in rec.observations if o["quantity"] == "dynamic_letter"}
gs = {o["subject"]: o for o in rec.observations if o["quantity"] == "glyph_strokes"}
st = {}
for o in rec.observations:
    if o["quantity"] == "page_stroke":
        st[(int(o["subject"].split("/")[1]), (o.get("detail") or {}).get("ordinal"))] = o.get("detail") or {}
WANT = json.loads(os.environ["WANT"])
for v in rec.verdicts:
    if v["quantity"] != "dynamic" or rec.verdict("dynamic", v["subject"]) is not v: continue
    p = v["subject"].split("/")
    if int(p[1]) not in PAGES or "/".join(p[1:5]) not in WANT: continue
    for w in (v.get("detail") or {}).get("words") or []:
        subs = sorted({by_id[l]["subject"] for l in w.get("letters") or [] if l in by_id})
        comps = collections.defaultdict(list)
        for s in subs:
            for e in ((gs.get(s) or {}).get("detail") or {}).get("page_ink") or []:
                if len(e) >= 7 and e[2] == 0:
                    d = st.get((int(p[1]), e[0])) or {}
                    comps[d.get("component")].append((e[0], e[1], d.get("value") if False else None, [round(x) for x in (d.get("bbox_page_px") or [])]))
        print(WANT["/".join(p[1:5])], "read", w.get("text"), "components", {k: sum(x[1] for x in vv) for k, vv in comps.items()})
