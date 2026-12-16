"""ROADMAP 2.560 -- the values nobody decided, on a finished record (STAGED, read-only, no pipeline code).

    python3 census.py EXTRACT.pkl OUT.json [--pages 1-16]

EXTRACT.pkl is what `extract.py` wrote (one streaming pass over the record). Works only on the extract.

WHAT IT COUNTS. Every bar (page, system, staff, cell) whose event grouping is decided, sorted into ONE state:
  value_undecided   a live note or rest (not refused as a head / rest, not owned by another staff) whose LAST duration
                    verdict is not DECIDED -- the bar is written with an unread gap (red);
  value_guessed     every value decided, but one of them by INFER (written blue);
  voices_abstain    every value decided, the voice count abstained (`no_voice_convention_fits`);
  sum_open          every value decided, voices decided, and a voice does not sum to the meter in force (red bar);
  no_meter          no decided meter for the bar;
  adds_up           none of the above.
Per undecided note or rest: the FIRST refusal, traced back (a value abstained because no stem was joined is a STEM case):
the stage, the reader, its reason word, its candidates and margin where recorded.

THE STAFF KIND comes from the staff's decided slot (`Q.SLOT_INDEX`) and the part names decided on that slot's staves
(woodwind / brass -> two players on one staff unless the name is a one-player wind; Timpani -> one player; strings).
Everything here is OURS (the record's own verdicts, read); it says where the reader refused, never what is printed.
"""
import collections
import json
import pickle
import sys
from decimal import Decimal

STRINGS = {"Violin", "Viola", "Cello", "Contrabass", "Violoncello", "Double Bass"}
ONE_PLAYER = {"Timpani", "Harp", "Piano"}
ONE_PLAYER_WIND = {"Piccolo", "Contrabassoon", "Tuba", "Bass Trombone", "English Horn", "Cor Anglais", "Bass Clarinet"}
EPS = 1e-6


def num(x):
    if x is None:
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def final(rows):
    """last verdict per subject, honouring `supersedes` (EVALUATE / INFER revisions)."""
    sup = {r.get("supersedes") for r in rows if r.get("supersedes")}
    out = {}
    for r in rows:
        if r["id"] in sup:
            continue
        out[r["subject"]] = r
    return out


def parse_pages(spec):
    if not spec:
        return None
    out = set()
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.update(range(int(a), int(b) + 1))
        else:
            out.add(int(part))
    return out


def group_of(b):
    """the census group of a bar that does not add up or holds an unread value (None for a bar that is read)."""
    st = b["state"]
    two = bool(b.get("voices") and str(b["voices"][1]).startswith("two_voices"))
    if st == "value_undecided":
        return "C value undecided"
    if st == "sum_open":
        if two:
            return "D two voices decided, a voice does not fill"
        return "A one line, short of the bar" if b.get("sum_side") == "short" else "B one line, over the bar"
    if st == "voices_abstain":
        return "E voices abstain and the one line does not fill"
    if st == "nothing_live":
        return "F every box in the bar refused, no whole rest found"
    if st == "chord_values_differ":
        return "G wind chord on one stem with two values"
    if st == "empty_nothing_found":
        return "H no box in the bar and no whole rest found"
    if st == "no_meter":
        return "I no meter"
    return None


def main(pkl, out_path, pages=None):
    D = pickle.load(open(pkl, "rb"))
    K = D["kept"]
    V = {q: final([r for r in K.get(q, []) if r["_k"] == "v"]) for q in (
        "duration", "event", "voices", "notehead_is_not_a_notehead", "rest_is_not_a_rest", "head_stem", "stem_direction",
        "stem_value", "meter", "slot_index", "part_name", "glyph_owner", "tuplet_ratio", "notehead_is_an_eighth_rest",
        "empty_bar_whole_rest")}
    first_dur = {}
    all_dur = collections.defaultdict(list)
    for r in K.get("duration", []):
        all_dur[r["subject"]].append(r)
        if r["decider"] == "adjudicate_duration":
            first_dur.setdefault(r["subject"], r)
    box = {r["subject"]: r for r in K.get("glyph_box", []) if r["_k"] == "o"}
    cellbox = {r["subject"]: [num(v) for v in r["value"]] for r in K.get("cell_box", [])}
    stems_in_cell = collections.Counter()
    for r in K.get("stem", []):
        if r["_k"] == "o":
            p = r["subject"].split("/")
            stems_in_cell["cell/" + "/".join(p[1:5])] += 1

    # ---- staff kind, by slot
    slot = {s: r["value"] for s, r in V["slot_index"].items() if r["outcome"] == "decided"}
    names_on_slot = collections.defaultdict(collections.Counter)
    for s, r in V["part_name"].items():
        if r["outcome"] == "decided" and s in slot:
            names_on_slot[slot[s]][r["value"]] += 1
    slot_name = {k: c.most_common(1)[0][0] for k, c in names_on_slot.items()}

    def staff_kind(staff):
        n = (V["part_name"].get(staff) or {}).get("value")
        if n is None and staff in slot:
            n = slot_name.get(slot[staff])
        if n is None:
            return "unknown", None
        if n in STRINGS:
            return "strings", n
        if n in ONE_PLAYER:
            return "timpani" if n == "Timpani" else "one_player", n
        if n in ONE_PLAYER_WIND:
            return "wind_one_player", n
        return "wind_two_players", n

    def meter_quarters(cell):
        p = cell.split("/")
        m = V["meter"].get("system/%s/%s" % (p[1], p[2]))
        if not m or m["outcome"] != "decided":
            return None
        val = m["value"]
        seg = val
        segs = val.get("segments") if isinstance(val, dict) else None
        if segs:
            c = int(p[4])
            seg = None
            for sg in segs:
                if int(sg.get("from_cell", 0) or 0) <= c:
                    seg = sg
            seg = seg or segs[0]
        try:
            return float(seg["numerator"]) * 4.0 / float(seg["denominator"])
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            return None

    def gsub(cell, g):
        return "glyph/" + "/".join(cell.split("/")[1:]) + "/%d" % g

    def refused(q, g):
        r = V[q].get(g)
        return r is not None and r["outcome"] == "decided" and r["value"] is True

    def live(g, kind):
        """is this glyph a note / rest the file writes in THIS bar? (refused boxes and boxes another staff owns are not)"""
        if kind == "rest":
            if refused("rest_is_not_a_rest", g):
                return False
        else:
            if refused("notehead_is_not_a_notehead", g) and V["notehead_is_an_eighth_rest"].get(g, {}).get("value") is not True:
                return False
        d = V["duration"].get(g)
        if d is not None and d["outcome"] != "decided" and d.get("reason") in ("owned_by_another_staff", "not_a_note_mark"):
            return False
        return True

    def beats(g):
        d = V["duration"].get(g)
        if d and d["outcome"] == "decided" and isinstance(d["value"], dict):
            return num(d["value"].get("beats"))
        return None

    def candidates(r):
        out = []
        for c in r.get("candidates") or []:
            v = c.get("value")
            out.append({"beats": num(v.get("beats")) if isinstance(v, dict) else v, "support": num(c.get("support"))})
        return out

    def first_cause(g, kind):
        """trace the FIRST refusal behind an undecided value (OURS: read off the record's verdicts, in stage order)."""
        last = V["duration"].get(g)
        f = first_dur.get(g) or last
        dt = (f or {}).get("detail") or {}
        hs = V["head_stem"].get(g)
        nn = V["notehead_is_not_a_notehead"].get(g)
        row = {"glyph": g, "kind": kind, "last_decider": last and last["decider"], "last_reason": last and last.get("reason"),
               "last_outcome": last and last["outcome"], "first_reason": f and f.get("reason"),
               "first_outcome": f and f["outcome"], "candidates": candidates(last or {}), "margin": (last or {}).get("margin"),
               "head_stem": hs and (hs["outcome"], hs.get("reason")),
               "cls": ((box.get(g) or {}).get("value") or [None])[0],
               "bbox": [num(v) for v in ((box.get(g) or {}).get("detail") or {}).get("bbox_page_px") or []]}
        if last is None:
            row.update(stage="ADJUDICATE", reader="adjudicate_duration", cause="no_duration_verdict", group="X no duration verdict at all")
            return row
        reason = f.get("reason")
        obc = dt.get("one_beam_count") or {}
        row["one_beam_count"] = {k: obc.get(k) for k in ("state", "certain", "possible", "why", "side")}
        row["stems_attached"] = dt.get("stems_attached")
        if kind == "rest":
            row.update(stage="ADJUDICATE", reader=f["decider"], cause=reason,
                       group={"rest_stands_where_no_rest_hangs": "R1 a rest box where no rest of its class hangs",
                              "rest_slot_contradicts_class": "R2 a rest whose height says another class",
                              "taller_than_one_rest": "R3 a rest box taller than one rest",
                              "unreadable_rest": "R4 a rest unreadable"}.get(reason, "R9 rest: " + str(reason)))
            row["rest_detail"] = {k: dt.get(k) for k in ("rest", "staff_step", "slot_says", "outside_its_own_staff")}
            return row
        # notes
        if last["decider"] == "reconcile_unjoined_dots":
            row.update(stage="EVALUATE", reader="reconcile_unjoined_dots", cause=last.get("reason"),
                       group="D1 a dot beside the note that no head took")
            return row
        if reason == "wide_box_unread":
            row.update(stage="ADJUDICATE", reader="adjudicate_notehead_is_not_a_notehead", cause=reason,
                       group="H1 a box wider than one head (two heads or a head and a mark)")
            return row
        no_stem_ink = obc.get("why") == "no_vertical_touches_the_head"
        hs_reason = hs and hs.get("reason")
        hs_out = hs and hs["outcome"]
        if reason == "beams_ambiguous":
            if hs_out == "abstained" or (hs_out == "narrowed"):
                row.update(stage="ADJUDICATE", reader="adjudicate_head_stem", cause="head_stem:" + str(hs_reason),
                           group="S1 no stem joined to the head (head_stem %s)" % ("abstains" if hs_out == "abstained" else "two stems"))
            elif no_stem_ink:
                row.update(stage="GATHER", reader="stroke map (beam_strokes.stems_by_ink)", cause="no_vertical_touches_the_head",
                           group="S2 a stem joined by box, but no stem stroke found in the ink")
            elif (dt.get("stems_attached") or 0) == 0:
                row.update(stage="ADJUDICATE", reader="adjudicate_duration", cause="no_cv_stem_attached:" + str(hs_reason),
                           group="S3 the stem joined by head ink only; the beam count cannot reach its tip")
            else:
                row.update(stage="ADJUDICATE", reader="adjudicate_duration (one beam count)", cause="beam_count_possible",
                           group="B1 a stroke at the stem tip that may or may not be a beam")
            return row
        if reason in ("flags_disagree", "flag_ink_unread", "open_head_flag_contradiction", "tip_readers_disagree"):
            row.update(stage="ADJUDICATE", reader="adjudicate_duration", cause=reason, group="F1 the flag readers disagree / flag ink unread")
            return row
        if reason in ("head_fill_from_ink", "whole_class_filled_or_stemmed", "whole_class_filled_on_a_stem", "head_reads_disagree"):
            row.update(stage="ADJUDICATE", reader="adjudicate_duration", cause=reason,
                       group="H2 black or open head not told (fill readers disagree / whole-note box on a stem)")
            return row
        if reason == "dot_ink_no_box":
            row.update(stage="ADJUDICATE", reader="adjudicate_duration", cause=reason, group="D1 a dot beside the note that no head took")
            return row
        row.update(stage="ADJUDICATE", reader=f["decider"], cause=reason, group="Z other: " + str(reason))
        return row

    # ---- incoming heads: a glyph another staff's crop boxed, decided to belong here, with no twin on this staff
    incoming = collections.Counter()
    staff_boxes = collections.defaultdict(list)
    for s, r in box.items():
        p = s.split("/")
        bb = (r.get("detail") or {}).get("bbox_page_px")
        if bb and p[0] == "glyph":
            staff_boxes["staff/%s/%s/%s" % (p[1], p[2], p[3])].append([num(v) for v in bb])
    for s, r in V["glyph_owner"].items():
        if r["outcome"] != "decided" or not isinstance(r["value"], str):
            continue
        p = s.split("/")
        own = "staff/%s/%s/%s" % (p[1], p[2], p[3])
        if r["value"] == own:
            continue
        bb = [num(v) for v in ((box.get(s) or {}).get("detail") or {}).get("bbox_page_px") or []]
        if not bb:
            continue
        twin = False
        for ob in staff_boxes.get(r["value"], []):
            ix = min(bb[2], ob[2]) - max(bb[0], ob[0])
            iy = min(bb[3], ob[3]) - max(bb[1], ob[1])
            if ix > 0 and iy > 0 and ix * iy > 0.4 * (bb[2] - bb[0]) * (bb[3] - bb[1]):
                twin = True
                break
        if twin:
            continue
        cx = (bb[0] + bb[2]) / 2
        q = r["value"].split("/")
        for c in range(0, 60):
            cb = cellbox.get("cell/%s/%s/%s/%d" % (q[1], q[2], q[3], c))
            if cb is None:
                break
            if cb[0] <= cx < cb[2]:
                incoming["cell/%s/%s/%s/%d" % (q[1], q[2], q[3], c)] += 1
                break

    # ---- rests EVALUATE adds from unboxed ink (subjects past the detector's boxes): written by EXPORT, not in Q.EVENT
    extra_rests = collections.defaultdict(list)
    unboxed_unsure = collections.Counter()
    for s, r in V["duration"].items():
        if r["decider"] in ("size_unboxed_rest", "size_head_ink_rest") and r["outcome"] == "decided":
            p = s.split("/")
            extra_rests["cell/" + "/".join(p[1:5])].append(num((r["value"] or {}).get("beats")))
    for r in K.get("unboxed_ink_is_a_rest", []):
        if r["_k"] == "v" and r["outcome"] == "abstained" and r.get("reason") == "shape_cannot_tell":
            p = r["subject"].split("/")
            unboxed_unsure["cell/" + "/".join(p[1:5])] += 1

    head_whole = {r["subject"] for r in K.get("notehead_is_a_whole_rest", [])
                  if r["_k"] == "v" and r["outcome"] == "decided" and r["value"] is True}

    def is_whole_rest(g):
        """a whole rest: boxed as one, or a head box ADJUDICATE decided is a whole rest's ink (EXPORT writes it as the rest)"""
        return ((box.get(g) or {}).get("value") or [None])[0] == "restWhole" or g in head_whole

    bars = []
    notes = []
    for cell, ev in sorted(V["event"].items(), key=lambda kv: [int(x) for x in kv[0].split("/")[1:]]):
        p = cell.split("/")
        if pages and int(p[1]) not in pages:
            continue
        if ev["outcome"] != "decided":
            continue
        staff = "staff/%s/%s/%s" % (p[1], p[2], p[3])
        kind, name = staff_kind(staff)
        events = (ev["value"] or {}).get("events") or []
        tgt = meter_quarters(cell)
        und, guessed, ev_beats, glyph_event = [], [], [], {}
        chord_disagree = False
        n_live = 0
        for i, e in enumerate(events):
            k = "rest" if e.get("kind") == "rest" else "note"
            lv = [gsub(cell, g) for g in e.get("glyphs") or [] if live(gsub(cell, g), k)]
            for g in e.get("glyphs") or []:
                glyph_event[g] = i
            if not lv:
                ev_beats.append(0.0)
                continue
            n_live += len(lv)
            bs = []
            for g in lv:
                d = V["duration"].get(g)
                if g in head_whole:
                    bs.append(4.0)
                    continue
                if d is None or d["outcome"] != "decided":
                    und.append(first_cause(g, k))
                else:
                    if str(d["decider"]).startswith("infer"):
                        guessed.append(g)
                    bs.append(beats(g))
            if kind.startswith("wind") and len(set(b for b in bs if b is not None)) > 1:
                chord_disagree = True
            ev_beats.append(max([b for b in bs if b is not None] or [None]) if bs and len(bs) == len(lv) else None)
        vv = V["voices"].get(cell)
        sums = None
        if not und and tgt is not None and vv and vv["outcome"] == "decided":
            val = vv["value"] or {}
            voices = val.get("voices") or []
            sums = []
            for vg in voices:
                idx = sorted({glyph_event[g] for g in vg if g in glyph_event})
                live_idx = [i for i in idx if ev_beats[i]]
                s_ = 0.0
                for i in idx:
                    s_ += ev_beats[i] or 0.0
                # a whole rest alone in its voice means the bar (page-facts; EXPORT `_lone_whole_rest_is_the_bar`,
                # `_size_rest_alone_in_its_voice`); one whole rest beside notes that fill the bar alone is the other
                # player's (EXPORT `_own_voice_from_written_events`)
                wr = [i for i in live_idx if all(is_whole_rest(gsub(cell, g)) for g in events[i].get("glyphs") or []
                                                 if live(gsub(cell, g), "rest" if events[i].get("kind") == "rest" else "note"))]
                if len(live_idx) == 1 and wr:
                    s_ = tgt
                elif len(voices) == 1 and len(wr) == 1 and abs(sum(ev_beats[i] or 0.0 for i in live_idx if i not in wr)
                                                               + sum(b for b in extra_rests.get(cell, []) if b) - tgt) < EPS:
                    s_ = tgt - sum(b for b in extra_rests.get(cell, []) if b)
                if len(voices) == 1:
                    s_ += sum(b for b in extra_rests.get(cell, []) if b)
                sums.append(round(s_, 4))
        found = (V["empty_bar_whole_rest"].get(cell) or {}).get("value") is True
        # the voices abstained: does the bar still fill as ONE stream (EXPORT writes a non-decided Q.VOICES as one line)?
        one_stream = None
        abstain_reads_foreign = False
        if vv is not None and vv["outcome"] != "decided" and not und and tgt is not None:
            live_idx = [i for i, b_ in enumerate(ev_beats) if b_]
            wr = [i for i in live_idx if all(is_whole_rest(gsub(cell, g)) for g in events[i].get("glyphs") or []
                                             if live(gsub(cell, g), "rest" if events[i].get("kind") == "rest" else "note"))]
            one_stream = sum(ev_beats[i] for i in live_idx if i not in wr) + sum(b for b in extra_rests.get(cell, []) if b)
            if len(live_idx) == len(wr) and wr:
                one_stream = tgt
            one_stream = round(one_stream, 4)
            for e in events:
                for g in e.get("glyphs") or []:
                    sg = gsub(cell, g)
                    k_ = "rest" if e.get("kind") == "rest" else "note"
                    f_ = first_dur.get(sg)
                    if not live(sg, k_) and f_ is not None and f_["outcome"] != "decided":
                        abstain_reads_foreign = True
        state = "adds_up"
        if und:
            state = "value_undecided"
        elif n_live == 0:
            state = "whole_rest_by_search" if found else "nothing_live"
        elif tgt is None:
            state = "no_meter"
        elif vv is None or vv["outcome"] != "decided":
            state = "voices_abstain_one_line_fills" if one_stream is not None and abs(one_stream - tgt) < EPS else "voices_abstain"
        elif chord_disagree:
            state = "chord_values_differ"
        elif sums is not None and any(abs(s_ - tgt) > EPS for s_ in sums):
            state = "sum_open"
        elif guessed:
            state = "value_guessed"
        row = {"cell": cell, "page": int(p[1]), "kind": kind, "name": name, "state": state, "target": tgt, "sums": sums,
               "voices": vv and (vv["outcome"], vv.get("reason")), "n_events": len(events), "n_live": n_live,
               "incoming_heads": incoming.get(cell, 0), "stems_in_cell": stems_in_cell.get(cell, 0),
               "cell_box": cellbox.get(cell), "n_undecided": len(und), "guessed": guessed,
               "extra_rests": extra_rests.get(cell, []), "unboxed_ink_unsure": unboxed_unsure.get(cell, 0),
               "one_stream": one_stream, "abstain_reads_a_box_not_this_bars": abstain_reads_foreign, "search_found_whole_rest": found,
               "voice_detail": {k: (vv.get("detail") or {}).get(k) for k in ("stream_quarters", "target_quarters", "merged_quarters")} if vv else None}
        if state == "sum_open":
            short = [s_ for s_ in sums if s_ < tgt - EPS]
            row["sum_side"] = "short" if short else "over"
        bars.append(row)
        for u in und:
            u["cell"] = cell
            u["staff_kind"] = kind
            u["name"] = name
            notes.append(u)
    # cells the grouping never saw (no box in them): the empty-bar whole-rest search found a rest there, or nothing
    seen = {b["cell"] for b in bars}
    for cell, cb in cellbox.items():
        p = cell.split("/")
        if cell in seen or (pages and int(p[1]) not in pages) or cell in V["event"]:
            continue
        kind, name = staff_kind("staff/%s/%s/%s" % (p[1], p[2], p[3]))
        found = (V["empty_bar_whole_rest"].get(cell) or {}).get("value") is True
        bars.append({"cell": cell, "page": int(p[1]), "kind": kind, "name": name,
                     "state": "empty_whole_rest_by_search" if found else "empty_nothing_found", "target": meter_quarters(cell),
                     "sums": None, "voices": None, "n_events": 0, "n_live": 0, "cell_box": cb, "n_undecided": 0,
                     "extra_rests": extra_rests.get(cell, []), "unboxed_ink_unsure": unboxed_unsure.get(cell, 0),
                     "search_found_whole_rest": found})
    # first cause of a value_undecided BAR: the group of its first undecided glyph (stage order: GATHER < ADJUDICATE < EVALUATE)
    stage_rank = {"GATHER": 0, "ADJUDICATE": 1, "EVALUATE": 2}
    by_cell = collections.defaultdict(list)
    for n in notes:
        by_cell[n["cell"]].append(n)
    for b in bars:
        if b["state"] == "value_undecided":
            ns = sorted(by_cell[b["cell"]], key=lambda n: (stage_rank.get(n["stage"], 9), n["group"]))
            b["first_group"] = ns[0]["group"]
            b["groups"] = sorted({n["group"] for n in ns})
    for b in bars:
        b["group"] = group_of(b)
    json.dump({"bars": bars, "notes": notes, "pages": sorted(pages) if pages else None, "src": D.get("src")},
              open(out_path, "w"), default=str)
    gc = collections.Counter(b["group"] for b in bars if b["group"])
    small = {"src": D.get("src"), "pages": sorted(pages) if pages else None, "bars_total": len(bars),
             "states": dict(collections.Counter(b["state"] for b in bars)),
             "groups": {g: {"bars": n, "by_staff_kind": dict(collections.Counter(b["kind"] for b in bars if b["group"] == g)),
                            "cells": [b["cell"] for b in bars if b["group"] == g]} for g, n in gc.most_common()},
             "undecided_notes_by_first_cause": {k: {"notes": n, "bars_first": sum(1 for b in bars if b.get("first_group") == k),
                                                    "by_staff_kind": dict(collections.Counter(x["staff_kind"] for x in notes if x["group"] == k)),
                                                    "stage_reader": sorted({(x["stage"], x["reader"]) for x in notes if x["group"] == k})}
                                                for k, n in collections.Counter(x["group"] for x in notes).most_common()}}
    json.dump(small, open(out_path.replace(".json", "") + ".groups.json", "w"), indent=1, default=str)
    print("groups (bars):", [(g, n) for g, n in gc.most_common()])
    # ---- summary
    st = collections.Counter((b["state"]) for b in bars)
    print("bars with a decided grouping: %d" % len(bars))
    for k, n in st.most_common():
        print("  %-20s %5d   by staff kind: %s" % (k, n, dict(collections.Counter(b["kind"] for b in bars if b["state"] == k))))
    print("undecided notes/rests: %d in %d bars" % (len(notes), st.get("value_undecided", 0)))
    g = collections.Counter(n["group"] for n in notes)
    gb = collections.Counter(b["first_group"] for b in bars if b["state"] == "value_undecided")
    for k, n in g.most_common():
        print("  %-75s notes %4d  bars(first) %4d  %s" % (k, n, gb.get(k, 0),
                                                           dict(collections.Counter(x["staff_kind"] for x in notes if x["group"] == k))))
    so = collections.Counter((b["kind"], b.get("sum_side"), b["voices"][1] if b["voices"] else None) for b in bars if b["state"] == "sum_open")
    print("sum_open by kind / side / voice rule:")
    for k, n in so.most_common():
        print("  %5d %s" % (n, k))
    va = collections.Counter((b["kind"], b["voices"][1] if b["voices"] else None, b.get("abstain_reads_a_box_not_this_bars"),
                              None if b.get("one_stream") is None else round(b["one_stream"] - b["target"], 3))
                             for b in bars if b["state"] == "voices_abstain")
    print("voices_abstain by kind / reason:", dict(va))


if __name__ == "__main__":
    args = sys.argv[1:]
    pg = None
    if "--pages" in args:
        i = args.index("--pages")
        pg = parse_pages(args[i + 1])
        del args[i:i + 2]
    main(args[0], args[1], pg)
