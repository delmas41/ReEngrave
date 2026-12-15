"""Lane 2.551 Step 0 + arm export. STAGED EXPORT only, on a saved record; no gather.

usage: python3 step0.py RECORD OUTDIR ARM [--ly]
Writes OUTDIR/<ARM>[-mvtN].musicxml(+.coverage.json), .ly, and OUTDIR/<ARM>.step0.json (the census).
The census asks, per movement: every staff of the record, the part it reached (or held out, why), every system's bar count
from its own staves, and per part per system what the FILE holds: its own staff / unread (held out) / tacet whole rests /
nothing (tacet without a meter) / nothing (system not on the number line).
"""
import collections, json, os, re, sys, time
from pathlib import Path

sys.path.insert(0, os.getcwd())
from tools.omr.staged import export as SX
from tools.omr.staged import movements as MV
from tools.omr.staged.record_io import load_record
from tools.omr.staged.record import Q

rec_path, outdir, arm = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
do_ly = "--ly" in sys.argv
outdir.mkdir(parents=True, exist_ok=True)
t0 = time.time()
result = load_record(rec_path)
print("loaded %.0fs" % (time.time() - t0), flush=True)

captured = {}
_orig_build = SX.build


def _build(rec):
    out = _orig_build(rec)
    captured["rec"] = rec
    captured["parts"] = out[0]
    captured["prov"] = out[1]
    return out


SX.build = _build


def census(rec, parts, prov, report, xml):
    runs = {}
    for v in rec.verdicts_of(Q.MEASURE_PARTITION):
        s = SX._parse_subject(v["subject"])
        runs[v["subject"]] = dict(page=s["page"] or 0, system=s["system"] or 0, staff=s["staff"] or 0,
                                  n=int(v["value"]) if v["outcome"] == "decided" else None)
    in_part = {}
    for pi, part in enumerate(parts):
        for r in part:
            in_part[r.key] = pi
    held = [k for k in runs if k not in in_part]
    # why each held staff is held: its slot verdict
    why = collections.Counter()
    held_rows = []
    for k in held:
        sv = rec.verdict(Q.SLOT_INDEX, k)
        reason = ("no_slot_verdict" if sv is None else "%s:%s" % (sv["outcome"], sv.get("reason")))
        why[reason] += 1
        held_rows.append({"staff": k, "why": reason})
    # system bar count from its own staves (decided ones; agreeing)
    sysvotes = collections.defaultdict(collections.Counter)
    sysstaves = collections.defaultdict(list)
    for k, r in runs.items():
        key = (r["page"], r["system"])
        sysstaves[key].append(k)
        if r["n"] is not None:
            sysvotes[key][r["n"]] += 1
    sysbars = {k: (next(iter(c)) if len(c) == 1 else None) for k, c in sysvotes.items()}
    for k in sysstaves:
        sysbars.setdefault(k, None)
    numbering = report.get("measure_numbering") or {}
    on_line = {(r["page"], r["system_index"]) for r in numbering.get("systems", ()) if r.get("bars") is not None}
    held_by_sys = collections.defaultdict(list)
    for k in held:
        r = runs[k]
        held_by_sys[(r["page"], r["system"])].append(k)
    held_places = {int(i): {tuple(int(x) for x in s.split("/")) for s in v}
                   for i, v in ((prov.get("first_lineup") or {}).get("held_places") or {}).items()}
    held_places.update({int(i): {tuple(int(x) for x in s.split("/")) for s in v}
                        for i, v in ((prov.get("held_out_marked") or {}).get("held_places") or {}).items()})
    unnamed = set(prov.get("unidentified_parts") or ())
    systems = sorted(sysstaves)
    movement_bars = sum(b for b in sysbars.values() if b) if all(sysbars.values()) else None
    # what the file holds per held-out system
    sys_rows = []
    tot = collections.Counter()
    for key in systems:
        hs = held_by_sys.get(key)
        if not hs:
            continue
        bars = sysbars[key]
        allheld = len(hs) == len(sysstaves[key])
        fills = collections.Counter()
        for pi, part in enumerate(parts):
            here = {(r.page, r.system) for r in part}
            if key in here:
                fills["own_staff"] += 1
            elif pi in unnamed:
                fills["nothing_unidentified_part_not_padded"] += 1
            elif key not in on_line:
                fills["nothing_system_not_on_number_line"] += 1
            elif key in held_places.get(pi, ()):
                fills["unread_red"] += 1
            else:
                meter_known = any(SX._meter_dict(SX.meter_at(r.meter, 0)) is not None
                                  for p in parts for r in p if (r.page, r.system) == key)
                fills["whole_rests_tacet" if meter_known else "nothing_tacet_without_meter"] += 1
        row = {"system": "%d/%d" % key, "staves": len(sysstaves[key]), "held": len(hs), "every_staff_held": allheld,
               "bars": bars, "parts_fill": dict(fills)}
        sys_rows.append(row)
        tot["systems"] += 1
        tot["systems_every_staff_held"] += allheld
        tot["staff_systems_held"] += len(hs)
        tot["staff_bars_held"] += len(hs) * (bars or 0)
        for f, n in fills.items():
            tot["part_bars_" + f] += n * (bars or 0)
    # bars per part in the XML
    per_part = []
    for m in re.finditer(r'<part id="(P\d+)">(.*?)</part>', xml, re.S):
        per_part.append((m.group(1), len(re.findall(r"<measure number=", m.group(2)))))
    counts = collections.Counter(n for _p, n in per_part)
    notes_written = len(re.findall(r"<note[ >]", xml))
    rests_written = len(re.findall(r"<rest", xml))
    return {
        "join_decided": prov.get("join_decided"), "join_used": prov.get("join_used"),
        "parts": len(parts), "unidentified_parts": len(unnamed),
        "staves_total": len(runs), "staves_held": len(held), "held_why": dict(why),
        "systems_total": len(systems), "systems_with_bar_count": sum(1 for b in sysbars.values() if b is not None),
        "movement_bars_from_barlines": movement_bars,
        "numbering_scheme": numbering.get("scheme"), "numbering_refused": numbering.get("refused"),
        "document_bars_on_number_line": numbering.get("document_bars"),
        "systems_not_on_number_line": ["%d/%d" % k for k in systems if k not in on_line],
        "held_out_totals": dict(tot),
        "held_out_systems": sys_rows,
        "bars_per_part": dict(sorted(counts.items())),
        "bars_per_part_list": per_part,
        "xml_note_elements": notes_written, "xml_rest_elements": rests_written,
        "notes_not_written": report.get("notes_not_written"),
        "unread_bar_marks": report.get("unread_bar_marks"),
        "bars_written_red": {k: v for k, v in (report.get("bars_written_red") or {}).items() if k != "bars_list"},
        "tacet_padding": {k: v for k, v in (report.get("tacet_padding") or {}).items() if k != "spans"},
        "held_rows": held_rows,
    }


spans = MV.spans_from_result(result)
subs = MV.split_result(result, spans) if spans else [(0, result)]
summary = {}
for number, sub in subs:
    tag = arm if not spans else "%s-mvt%d" % (arm, number)
    t1 = time.time()
    xml, report = SX.to_musicxml(sub)
    (outdir / (tag + ".musicxml")).write_text(xml)
    (outdir / (tag + ".musicxml.coverage.json")).write_text(json.dumps(report, indent=1, default=str))
    c = census(captured["rec"], captured["parts"], captured["prov"], report, xml)
    if do_ly:
        from tools.omr.staged import lilypond as LY
        ly, lrep = LY.to_lilypond(sub)
        (outdir / (tag + ".ly")).write_text(ly)
        (outdir / (tag + ".ly.coverage.json")).write_text(json.dumps(lrep, indent=1, default=str))
        c["ly_unread_bar_marks"] = lrep.get("unread_bar_marks")
    summary[tag] = c
    print("%s exported %.0fs" % (tag, time.time() - t1), flush=True)
(outdir / (arm + ".step0.json")).write_text(json.dumps(summary, indent=1, default=str))
print("done %.0fs" % (time.time() - t0), flush=True)
