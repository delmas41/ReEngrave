"""2.599 round 2, group D: every sign we read beside a lost note (and the same for the kept side) through `adjudicate_accidental_owner` as the night
record filed it: reason, value, margin, detail; the sign's filed staff position and kind; this note's staff position and the bound note's.
usage: d_owner.py CLASSES[,CLASSES2] SLICE OUT"""
import json, sys, collections
CL = [r for p in sys.argv[1].split(",") for r in json.load(open(p))]
rec = json.load(open(sys.argv[2]))["record"]
OUT = sys.argv[3]
want = set()
for r in CL:
    g = (r.get("box") or {}).get("g") or (r.get("own") or {}).get("owner_glyph")
    if g:
        want.add(g)
own_v, nn_v = {}, {}
for v in rec["verdicts"]:
    if v["quantity"] == "accidental_owner" and v["subject"] in want:
        own_v[v["subject"]] = v
    elif v["quantity"] == "accidental_is_not_an_accidental" and v["subject"] in want:
        nn_v[v["subject"]] = v
apos, hpos, gbox = {}, {}, {}
for o in rec["observations"]:
    q = o["quantity"]
    if q == "accidental_staff_position" and o["subject"] in want:
        apos[o["subject"]] = dict(value=o["value"], **{k: (o.get("detail") or {}).get(k) for k in ("alteration", "x0", "x1", "y0", "y1", "family", "detector_class", "fused")})
    elif q == "notehead_staff_position":
        hpos[o["subject"]] = o["value"]
    elif q == "glyph_box":
        gbox[o["subject"]] = o["value"]
out = []
for r in CL:
    g = (r.get("box") or {}).get("g") or (r.get("own") or {}).get("owner_glyph")
    if not g:
        continue
    v = own_v.get(g, {})
    d = v.get("detail") or {}
    a = apos.get(g, {})
    his_kind = "sharp" if "#" in r["his"] else "flat" if (len(r["his"]) > 2 and r["his"][1] == "b") else "natural"
    alt = {"#": "sharp", "b": "flat", "natural": "natural"}.get(str(a.get("alteration") or d.get("alteration")), str(a.get("alteration")))
    row = dict(side=r["side"], where=r["where"], page=r["page"], his=r["his"], ours=r.get("ours"), stage=r["stage"], sign=g,
               reader="own_ink" if r.get("own") else "box", sign_kind=alt, his_kind=his_kind, kind_right=alt == his_kind,
               reason=v.get("reason"), outcome=v.get("outcome"), value=v.get("value"), margin=v.get("margin"),
               apos=a.get("value"), family=(a.get("family") or {}).get("type") if isinstance(a.get("family"), dict) else a.get("family"),
               this_pos=hpos.get(r.get("rg")), bound_pos=hpos.get(v.get("value")) if isinstance(v.get("value"), str) else None,
               dx=d.get("dx_spaces"), dy=d.get("dy_positions"), cands=d.get("candidates"), offs=d.get("offsets_positions"),
               column=d.get("sign_column"), heads_in_cell=d.get("heads_in_cell"), excluded=d.get("heads_excluded"),
               sign_box=gbox.get(g), bound_box=gbox.get(v.get("value")) if isinstance(v.get("value"), str) else None,
               this_rg=r.get("rg"))
    if isinstance(row["apos"], (int, float)) and isinstance(row["this_pos"], (int, float)):
        row["d_this"] = round(abs(row["apos"] - row["this_pos"]), 2)
    if isinstance(row["apos"], (int, float)) and isinstance(row["bound_pos"], (int, float)):
        row["d_bound"] = round(abs(row["apos"] - row["bound_pos"]), 2)
    out.append(row)
json.dump(out, open(OUT, "w"), indent=0, default=str)
print(collections.Counter((r["side"], r["reason"]) for r in out))
