"""2.599 round 2: the KEPT side for sharps and flats (the manager's kept list holds only naturals): every written note on the six Litolff pages whose
written sharp or flat Sean's bar truth confirms (same step, octave and alteration at that onset), in the manager's item format, for trace.py.
usage: kept_sf.py SYMBOLS TRUTH_DIR OUT"""
import json, sys, re, pathlib
from fractions import Fraction
from tools.omr.staged import bar_truth as BT

SYM, TRUTH, OUT = sys.argv[1:4]
hosts = [h for h in json.load(open(SYM))["hosts"] if h["kind"] == "note" and h.get("rg")]
PAGES = (2, 4, 6, 8, 9, 10)
truth = {}
for p in PAGES:
    for b in json.load(open(pathlib.Path(TRUTH) / ("%d.json" % p)))["bars"]:
        pl = b["place"]
        try:
            truth[(p, pl["system"], pl["staff"], pl["cell"])] = (pl.get("staff_name"), pl.get("bar"), BT.parse_bar(b["events"]) if b.get("events") else [])
        except Exception:
            pass
out = []
for h in hosts:
    acc = (h.get("sub") or {}).get("accidental") or []
    if h["page"] not in PAGES or not acc or acc[0] not in ("sharp", "flat"):
        continue
    m = re.match(r"^([A-G])(-?[12])?(\d)$", h.get("pitch") or "")
    if not m:
        continue
    step, alt, octv = m.group(1), int(m.group(2) or 0), int(m.group(3))
    pg, sy, st, ce = (int(x) for x in h["rg"].split("/")[1:5])
    if (pg, sy, st, ce) not in truth:
        continue
    name, bar, voices = truth[(pg, sy, st, ce)]
    on = float(Fraction(h["onset"]))
    ok = any(abs(o - on) < 1e-6 and any(p["step"] == step and p["octave"] == octv and p["alter"] == alt for p in e["pitches"])
             for v in voices for o, e in zip(BT.onsets(v), v))
    if ok:
        his = "%s%s%d" % (step, {1: "#", -1: "b"}[alt], octv)
        out.append(dict(page=pg, system=sy, staff=st, cell=ce, where="%s bar %s" % (name, bar), beat=on, his=his,
                        signs=[[h["rg"], h["pitch"], acc, h["box"]]]))
json.dump(dict(lost=[], read_right_with_a_sign=out), open(OUT, "w"), indent=0)
print(len(out), "kept sharps/flats;", sum(1 for o in out if "#" in o["his"]), "sharps")
