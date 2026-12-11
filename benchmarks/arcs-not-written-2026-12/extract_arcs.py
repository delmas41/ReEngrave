"""ROADMAP 2.421 (read-only): stream a night record and keep, for the counted sample pages, the arc verdicts and the page_arc / arc_box observations.
usage: extract_arcs.py RECORD.json OUT.json PAGE,PAGE,..   (reads, never writes the record)"""
import ijson, json, sys

QS = {"page_arc_binding", "tie_pair", "arc_kind", "arc_owner", "arc_is_not_an_arc"}
OBS = {"page_arc", "arc_box", "arc_ink_shape"}


def page_of(s):
    p = (s or "").split("/")
    if len(p) >= 2 and p[0] in ("glyph", "cell", "staff", "system", "mark", "page", "mg", "measure") and p[1].lstrip("-").isdigit():
        return int(p[1])
    return None


rec, out, pages = sys.argv[1], sys.argv[2], {int(x) for x in sys.argv[3].split(",")}
verd, obs = [], []
n = m = 0
with open(rec, "rb") as f:
    for o in ijson.items(f, "record.observations.item", use_float=True):
        m += 1
        if o.get("quantity") in OBS and page_of(o.get("subject")) in pages:
            obs.append(o)
with open(rec, "rb") as f:
    for v in ijson.items(f, "record.verdicts.item", use_float=True):
        n += 1
        if v.get("quantity") in QS and page_of(v.get("subject")) in pages:
            verd.append(v)
json.dump({"n_verdicts": n, "n_obs": m, "verdicts": verd, "obs": obs}, open(out, "w"))
print(n, len(verd), m, len(obs))
