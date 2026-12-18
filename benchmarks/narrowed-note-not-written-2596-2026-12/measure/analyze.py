"""2.596 r1 population A (a measure; nothing under tools/ changes): every head on his three bar-truth pages that EXPORT did not write
because its length was left open (fate duration_narrowed / duration_abstained / chord_value_undecided), one line each, matched to the
note his truth names at the same pitch in the same bar (by place: page, system, staff, cell; nearest onset by the head's x in the cell).

    python3 analyze.py WORK OUT.json > OUT.txt      (WORK holds <plate>.fates.json / .fates.extract.json / score_<plate>_<page>.json)

Per head: the record's pitch; the ADJUDICATE narrowing (reason, candidates in the reader's own order with support, margin) and the
standing verdict; the 11-09 ruling's pick as 2.279 r3 built it (`pick_by_shape`: CLAUDE s4's no-eighth-without-evidence filter, the
reader's support order, a tie takes the longer) and its nevers (pitch decided, chord mates that disagree get none, the bar's veto);
the two bar exceptions of CLAUDE s4 as written (a: one event fills; b: all others decided, this one narrowed to exactly two -> the
longer when it fills) and the 2026-12-09 widening (c: either of two that fills, everything else decided); what the file does today.
Every value is the record's (box or ink as the reader filed it); nothing here reads the page."""
import json, pathlib, sys
from fractions import Fraction
from types import SimpleNamespace as NS

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import bar_truth as B
from tools.omr.staged.consequences import _shortens_without_evidence, _eighth_evidence

W = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
PAGES = {"litolff": (2, 3), "brahms": (1,)}
VALUE_FATES = {"duration_narrowed", "duration_abstained", "chord_value_undecided"}


def frac(x):
    return Fraction(x).limit_denominator(64)


def vns(v):
    return NS(detail=v.get("detail") or {}, reason=v.get("reason"),
              candidates=[NS(value=c.get("value"), support=c.get("support") or 0.0) for c in (v.get("candidates") or [])])


def pick_by_shape(v):
    """2.279 r3's `pick_by_shape` (origin/lane-2.279-r3 inferences.py), copied on a namespace."""
    cands = [c for c in v.candidates if isinstance(c.value, dict) and c.value.get("beats") and not c.value.get("is_rest")]
    if not cands:
        return None
    avail = [c for c in cands if not _shortens_without_evidence(v, c.value)] or cands
    if len(avail) == 1:
        return {"cand": avail[0], "clause": "only_candidate" if len(cands) == 1 else "no_eighth_evidence_unbeamed"}
    ranked = sorted(avail, key=lambda c: (-float(c.support), -float(c.value.get("beats") or 0.0)))
    gap = float(ranked[0].support) - float(ranked[1].support)
    return {"cand": ranked[0], "clause": "reader_support" if gap > 0 else "tie_takes_the_longer", "margin": gap}


def cname(val):
    if not isinstance(val, dict):
        return str(val)
    return "%g%s" % (val.get("beats") or 0, "." * int(val.get("dots") or 0) if False else "") + ("(d)" if val.get("dots") else "")


def main():
    rows = []
    for plate, pages in PAGES.items():
        J = json.loads((W / ("%s.fates.json" % plate)).read_text())
        X = json.loads((W / ("%s.fates.extract.json" % plate)).read_text())
        fates, rep = J["fates"], J["report"]
        superseded = {v["supersedes"] for v in X["verdicts"] if v.get("supersedes")}
        hist, stand = {}, {}
        for v in X["verdicts"]:
            k = (v["quantity"], v["subject"])
            hist.setdefault(k, []).append(v)
            if v["id"] not in superseded:
                stand[k] = v
        for k, vs in hist.items():
            stand.setdefault(k, vs[-1])
        boxes = {o["subject"]: o for o in X["glyph_boxes"]}
        truth = B.load_truth(plate)
        kinds = {}
        for kind in ("unread", "red", "partial"):
            for b in rep["red_bar_reasons"][kind]["list"]:
                kinds[(b["page"], b["system"], b["staff"], b["cell"])] = (kind, b["reason"])
        for page in pages:
            score = json.loads((W / ("score_%s_%d.json" % (plate, page))).read_text())["items"]
            tbars = {(page, b["place"]["system"], b["place"]["staff"], b["place"]["cell"]): b for b in truth[(plate, page)]}
            for sub, fate in sorted(fates.items()):
                p = sub.split("/")
                if int(p[1]) != page or fate not in VALUE_FATES:
                    continue
                key = (page, int(p[2]), int(p[3]), int(p[4]))
                g = int(p[5])
                tb = tbars.get(key)
                dur_h = hist.get(("duration", sub), [])
                adj = next((v for v in dur_h if v.get("outcome") in ("narrowed", "abstained")), dur_h[0] if dur_h else None)
                st = stand.get(("duration", sub))
                pv = stand.get(("pitch", sub))
                bo = boxes.get(sub, {})
                box = (bo.get("detail") or {}).get("bbox_page_px")      # the detector BOX on the page (box, not ink)
                cls = (bo.get("value") or [None])[0]
                row = dict(plate=plate, page=page, system=key[1], staff=key[2], cell=key[3], glyph=sub, fate=fate,
                           pitch_record=(pv or {}).get("value"), pitch_outcome=(pv or {}).get("outcome"),
                           reader=(adj or {}).get("decider"), reason=(adj or {}).get("reason"), margin=(adj or {}).get("margin"),
                           standing=(st or {}).get("outcome"), standing_decider=(st or {}).get("decider"),
                           candidates=[(c["value"].get("beats"), c["value"].get("written"), c["value"].get("dots"),
                                        c["value"].get("beam_levels"), c.get("support")) for c in ((adj or {}).get("candidates") or [])
                                       if isinstance(c.get("value"), dict)],
                           eighth_evidence=list(_eighth_evidence(vns(adj))) if adj else [],
                           box=box, box_class=cls, bar_kind=kinds.get(key))
                # the event (chord) the head belongs to, and its neighbours
                ev = stand.get(("event", "cell/%d/%d/%d/%d" % key))
                events = ((ev or {}).get("value") or {}).get("events") or []
                mine = next((i for i, e in enumerate(events) if g in e.get("glyphs", ())), None)
                row["event_index"], row["n_events"] = mine, len(events)
                row["chord_mates"] = [x for x in (events[mine]["glyphs"] if mine is not None else []) if x != g]
                # r3 pick
                pick = pick_by_shape(vns(adj)) if adj and adj.get("candidates") else None
                row["r3_pick"] = pick["cand"].value.get("beats") if pick else None
                row["r3_clause"] = pick["clause"] if pick else "no_candidate"
                # neighbours' standing values (for the bar exceptions and the veto)
                meter = stand.get(("meter", "system/%d/%d" % (page, key[1])))
                mv = (meter or {}).get("value") or {}
                segs = [s for s in mv.get("segments") or [] if s.get("from_cell", 0) <= key[3]]
                seg = segs[-1] if segs else mv
                want = frac(4 * seg["numerator"] / seg["denominator"]) if seg.get("numerator") else None
                row["meter"] = seg.get("raw")
                others, open_others = Fraction(0), 0
                ev_vals = []
                for i, e in enumerate(events):
                    if i == mine:
                        continue
                    # only glyphs EXPORT keeps as marks (written, or held back for value): a refused duplicate box adds no time
                    gs = ["glyph/%d/%d/%d/%d/%d" % (key + (x,)) for x in e.get("glyphs", ())]
                    gs = [x for x in gs if fates.get(x) in ("written", "written_relocated") or fates.get(x) in VALUE_FATES]
                    ms = [stand.get(("duration", x)) for x in gs]
                    ms = [m for m in ms if m is not None]
                    dec = [m for m in ms if m.get("outcome") == "decided" and isinstance(m.get("value"), dict)]
                    if not ms:
                        continue
                    if dec and len(dec) == len(ms):
                        b_ = max(frac(m["value"].get("beats") or 0) for m in dec)
                        others += b_
                        ev_vals.append(float(b_))
                    else:
                        open_others += 1
                        ev_vals.append(None)
                row["other_events"] = ev_vals
                row["want"] = float(want) if want is not None else None
                row["others_sum"] = float(others)
                cand_beats = sorted({frac(c[0]) for c in row["candidates"] if c[0]})
                fills = [float(b_) for b_ in cand_beats if want is not None and open_others == 0 and others + b_ == want]
                row["fills"] = fills
                row["exc_a_one_event"] = (float(want) if (len(events) == 1 and want is not None) else None)
                two = len(cand_beats) == 2
                row["exc_b_longer"] = (float(cand_beats[-1]) if (two and open_others == 0 and want is not None
                                                                  and others + cand_beats[-1] == want) else None)
                row["exc_c_either"] = (fills[0] if (two and len(fills) == 1) else None)
                row["veto_overfull"] = (want is not None and open_others == 0 and row["r3_pick"] is not None
                                        and others <= want and others + frac(row["r3_pick"]) > want)
                # his truth
                row["truth_bar"] = tb["events"] if tb else None
                row["truth_where"] = ("%s bar %s" % (tb["place"].get("staff_name"), tb["place"].get("bar"))) if tb else None
                tmatch = []
                if tb:
                    tn, _tr = B._items_of(B.parse_bar(tb["events"]))
                    blen = sum(e["dur_q"] or 0 for e in B.parse_bar(tb["events"])[0])
                    cb = tb["place"].get("cell_box_page_px")
                    xf = ((box[0] + box[2]) / 2 - cb[0]) / (cb[2] - cb[0]) if (box and cb) else None
                    for (t, nm, q, *_r) in tn:
                        if pv and nm[0] == str(pv.get("value") or "")[:1] and nm[-1] == str(pv.get("value") or "")[-1]:
                            # a truth note the file already has right at its place is not this head's: prefer the ones not right
                            st_ = [it["verdict"] for it in score if (it["page"], it["system"], it["staff"], it["cell"]) == key
                                   and it["kind"] == "pitch" and it["sub"] == "beat %g %s" % (t, nm)]
                            tmatch.append(((st_ == ["right"]), abs((t / blen if blen else 0) - (xf or 0)), t, nm, q))
                    row["x_frac"] = xf
                tmatch.sort()
                row["truth_candidates"] = [(t, nm, q, "right" if r_ else "not right") for r_, _d, t, nm, q in tmatch]
                if tmatch:
                    _r, _d, t, nm, q = tmatch[0]
                    row["truth_note_already_right"] = bool(_r)
                    row["truth_note"] = dict(onset=t, pitch=nm, q=q)
                    its = [it for it in score if (it["page"], it["system"], it["staff"], it["cell"]) == key
                           and it["sub"] == "beat %g %s" % (t, nm)]
                    row["score_now"] = {it["kind"]: (it["verdict"], it.get("flag"), it.get("got"), it.get("seen"), it.get("loss")) for it in its}
                    row["his_value_among"] = any(abs(c[0] - q) < 1e-6 for c in row["candidates"])
                    row["his_value_first"] = bool(row["candidates"]) and abs(row["candidates"][0][0] - q) < 1e-6
                    row["r3_right"] = (row["r3_pick"] is not None and abs(row["r3_pick"] - q) < 1e-6)
                    for k in ("exc_a_one_event", "exc_b_longer", "exc_c_either"):
                        row[k + "_right"] = None if row[k] is None else abs(row[k] - q) < 1e-6
                    # does every other note of the bar stand right by his truth (the bar sum inherits every error)
                    bar_items = [it for it in score if (it["page"], it["system"], it["staff"], it["cell"]) == key
                                 and it["kind"] in ("pitch", "value", "rest", "extra") and it["sub"] != "beat %g %s" % (t, nm)]
                    row["bar_others_all_right"] = all(it["verdict"] == "right" for it in bar_items)
                    row["bar_others_wrong"] = ["%s %s %s->%s" % (it["kind"], it["sub"], it["truth"], it["got"]) for it in bar_items
                                               if it["verdict"] != "right"]
                rows.append(row)
    OUT.write_text(json.dumps(rows, indent=1, default=str))
    for r in rows:
        tnote = r.get("truth_note") or {}
        print("%s p%d %s | %s | rec %s %s | %s %s/%s margin=%s cands(beats,written,dots,levels,support)=%s ev=%s | "
              "his %s %s | among=%s first=%s | r3 pick %s (%s) right=%s veto=%s | a=%s b=%s c=%s | others right=%s %s | bar %s | now %s"
              % (r["plate"], r["page"], r["glyph"], r.get("truth_where"), r["pitch_record"], r["pitch_outcome"], r["fate"],
                 r["reader"], r["reason"], r["margin"], r["candidates"], r["eighth_evidence"], tnote.get("pitch"), tnote.get("q"),
                 r.get("his_value_among"), r.get("his_value_first"), r["r3_pick"], r["r3_clause"], r.get("r3_right"),
                 r["veto_overfull"], r["exc_a_one_event"], r["exc_b_longer"], r["exc_c_either"], r.get("bar_others_all_right"),
                 r.get("bar_others_wrong"), r["bar_kind"], r.get("score_now")))
        print("      truth bar: %s | events (others' beats) %s want %s meter %s mates %s | truth candidates %s"
              % (r.get("truth_bar"), r["other_events"], r["want"], r["meter"], r["chord_mates"], r.get("truth_candidates")))


main()
