"""2.595 r5 item 1: each slur of his that count.py files "not written (his tie stacked on it)" (or any listed class), traced into the record.

    python3 r5_nested.py PLATE PAGES FILE.musicxml PROBE.json ITEMS.json CLASS_SUBSTRING OUT.json

For each item: his slur's start and stop notes (the file's written notes at his bar and beat), and every page-ink run of that staff whose
extended ink (the observation's `ends`, the tracer's ink end through the head; NOT the binder's trimmed core end, the probe call's `ends`)
starts within 2 spaces of his start note's head. Per run: status / kind, each end's binding (box key -> bar/beat of the written note), the
far (right) end's extended ink x vs core x, the written notes standing in the column of the extended end (head box x-span +- 0.5 space),
and his stop note's head x. Values: note place by box (box identifies), ends by ink."""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
PL, PAGES_S, XML, PROBE, ITEMS, CLS, OUT_JSON = sys.argv[1:8]
sys.argv = [sys.argv[0], PL, PAGES_S, XML, PROBE, "1.0"]
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stems.py")).read()
exec(_src.split("# stems per staff")[0])
I = [i for i in json.load(open(ITEMS)) if CLS in (i.get("cls") or "")]
xy = {}
for s in P["stems"]:
    for h in s["heads"]:
        xy[h["key"]] = (h["cx"], h["cy"], h["w"], h["h"])
for c in P["calls"]:
    for h in c["heads"]:
        if not h["tip"]:
            xy.setdefault(h["key"], (h["cx"], h["cy"], h["w"], h["h"]))
calls = {}
for c in P["calls"]:
    calls[(c["xr"] and tuple(c["xr"]) or None, c["ord"])] = c
by_ord = {}
for c in P["calls"]:
    by_ord.setdefault(c["ord"], []).append(c)
at = collections.defaultdict(list)          # (page, system, staff, cell, t) -> written note keys
for k, (c, t, p) in note_of.items():
    at[c + (t,)].append(k)
runs_by_staff = collections.defaultdict(list)
for r in P["runs"]:
    if r.get("home"):
        runs_by_staff[tuple(int(v) for v in r["home"].split("/")[1:4])].append(r)

def where(k):
    n = note_of.get(k)
    return None if n is None else "%s/%s@%s %s" % (n[0][1], n[0][3], n[1], n[2])

def parse_truth(s):
    # 'slur bar 11 beat 0.5 -> bar 11 beat 2'
    w = s.split()
    return (w[2], float(w[4])), (w[7], float(w[9]))
out = []
seen = set()
for it in I:
    key = (it["page"], it["system"], it["staff"], it["cell"], it["truth"])
    if key in seen:
        continue
    seen.add(key)
    (b0, t0), (b1, t1) = parse_truth(it["truth"])
    st = (it["page"], it["system"], it["staff"])
    c0 = it["cell"]
    c1 = c0 + (int(b1) - int(b0))
    starts = at.get(st + (c0, round(t0, 3)), [])
    stops = at.get(st + (c1, round(t1, 3)), [])
    sx = [xy[k][0] for k in starts if k in xy]
    zx = [xy[k][0] for k in stops if k in xy]
    rec = dict(where=it["where"], truth=it["truth"], count=sum(1 for j in I if (j["page"], j["system"], j["staff"], j["cell"], j["truth"]) == key),
               start_notes=[where(k) for k in starts], stop_notes=[where(k) for k in stops], start_x=sx, stop_x=zx, runs=[])
    for r in runs_by_staff.get(st, []):
        rw = P["rows"].get(r["row"]) or {}
        e = rw.get("ends") or []
        if len(e) < 2 or not sx:
            continue
        sp = float(rw.get("sp") or 15)
        lx, rx = float(e[0][0]), float(e[1][0])
        if min(abs(lx - x) for x in sx) > 2.5 * sp:
            continue
        cs = by_ord.get(r["ordinal"], [])
        core = cs[-1]["ends"] if cs else None
        col = [where(k) for k, (hx, hy, hw, hh) in xy.items() if k.split("/")[1:4] == [str(v) for v in st] and abs(hx - rx) <= hw / 2 + 0.5 * sp]
        rec["runs"].append(dict(row=r["row"], status=r["status"], kind=r.get("kind"), why=r.get("why"), kind_unread=r.get("kind_unread"),
                                left=(r.get("left") or {}).get("head") and where(r["left"]["head"]) or (r.get("left") or {}).get("unbound"),
                                right=(r.get("right") or {}).get("head") and where(r["right"]["head"]) or (r.get("right") or {}).get("unbound"),
                                right_how={k: v for k, v in (r.get("right") or {}).items() if k in ("by_height", "by_rule", "via_stem_tip", "distance_spaces", "second", "by_ink", "candidates", "margin_spaces")},
                                ext_right_x=rx, core_right_x=core and core["right"][0], stop_x=zx, past_core_sp=core and round((rx - core["right"][0]) / sp, 2),
                                to_stop_sp=zx and round((min(zx) - rx) / sp, 2), column_at_ext_end=col, width_sp=round((rx - lx) / sp, 2)))
    out.append(rec)
json.dump(out, open(OUT_JSON, "w"), indent=1, default=str)
for r in out:
    print("%s x%d | his %s | start %s stop %s" % (r["where"], r["count"], r["truth"], r["start_notes"], r["stop_notes"]))
    for u in r["runs"]:
        print("    ", u["row"], u["status"], u["kind"], u["why"], "| L", u["left"], "| R", u["right"], u["right_how"], "| ext-core", u["past_core_sp"], "ext->stop", u["to_stop_sp"], "w", u["width_sp"], "| column", u["column_at_ext_end"])
