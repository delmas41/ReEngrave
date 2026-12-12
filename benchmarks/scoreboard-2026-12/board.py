"""ROADMAP 2.435 -- THE SCOREBOARD: what the WRITTEN file gets wrong, counted by what the file does, with the first reader or rule
where each item goes wrong, grouped into general mechanisms.  STAGED path only.  READ-ONLY: no reader, adjudicator or exporter changes.

    python3 benchmarks/scoreboard-2026-12/board.py --plate litolff [--night 20261210-night] [--out DIR]
    python3 benchmarks/scoreboard-2026-12/board.py --plate brahms  --report R.json --symbols S.json --extract E.json --record REC.json \
            --musicxml X.musicxml [--judged J.json] [--checks CHECKS.json] --out DIR

Inputs (all produced by the overnight; nothing is re-gathered or re-adjudicated):
  --report    the exporter's own report        (compare/rank/<plate>.tag-all.report.json)
  --symbols   the exported file's hosts        (compare/rank/<plate>.tag-all.symbols.json; one row per written note/rest, with its glyph)
  --musicxml  the exported file                (compare/<work>.musicxml; read for blue marks by their written rule)
  --extract   every detector head box and its exporter fate (`python3 -m tools.omr.staged.lost_notes_rank extract REC OUT`; built here if absent)
  --record    the saved record, STREAMED (verdicts/abstentions of the glyphs in the bars counted here; cell boxes)
  --judged    `python3 -m tools.omr.staged.judged score REC --doc PLATE --json J` (Sean's answers vs the record)
  --checks    print checks (out/print/2435/<plate>/checks.json): the lane's look at seeded random samples; agreement per label

Outputs: DIR/<plate>.board.json (every item, its file-level bucket, its first-wrong cause and its mechanism) and DIR/<plate>.board.txt.

Counting rule (2.427): a loss is counted by what the FILE does (a red bar, an unread bar, a printed note absent, a blue mark); its cause is the
FIRST reader or rule where it goes wrong, followed upstream (a value narrowed because no stem/beam was joined is a stem/beam cause, not a
duration cause).  A cause the record cannot name is `unseen` and stays apart; a share is only ranked once a print sample agrees with it.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import pathlib
import re
import sys
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

MAIN = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave")
REC_DIR = MAIN / "library" / "_shared-records"
WORK = {"litolff": "beethoven5-litolff", "brahms": "brahms1-breitkopf"}
BLUE = "#1F6FEB"

# ───────────────────────────── general mechanisms (named once; every cause maps to one) ─────────────────────────────
#: plain-words name of each mechanism.  A cause label (below) maps to exactly one mechanism; `unseen` is never ranked.
MECHANISMS = {
    "M1_two_voices_one_stream": "two parts or voices printed on one staff are written as ONE stream (their notes and rests follow each other "
                                "instead of standing together), so the bar overfills",
    "M2_value_not_joined": "a note's length mark (flag, augmentation dot, beam) is printed on it but not joined to it by ink (or a "
                           "foreign mark -- staccato, speck, slur end -- is joined instead), so the value is wrong or stays open",
    "M3_box_is_not_the_mark": "the detector's box is taken as the mark: one head shattered into pieces (or two boxes on one head) is refused "
                              "or counted twice by box geometry, not by its ink",
    "M4_owner_staff": "a mark is given to the wrong staff (or refused as belonging to a nearer one), so it is missing here",
    "M5_header_unread": "a printed key or clef header is not read, so the notes after it are filled from elsewhere (blue)",
    "M6_reader_bar_not_set": "a mark is read but its reader has no READ bar yet (policy), so it is written blue",
    "M7_one_gap_blues_the_bar": "one unwritten mark in a bar turns its read neighbours blue (onset from a partial bar)",
    "M8_no_box_drawn": "a printed (filled) head is never read: no box, or its box went to another mark, so the note is absent",
    "M9_rest_unread": "a printed rest is refused or never read, so the bar comes up short",
    "M10_value_misread": "a note is written with the wrong length for another reason (beam count, slur taken for a flag)",
    "M11_meter_or_bar_lines": "the bar is cut wrongly: a cell that is not a printed bar (a repeat barline, a key-change slot) or a box "
                              "that covers part of a bar",
    "M12_hollow_head": "a hollow (half-note) head is not taken as a head, or is read filled (a quarter) or as a rest",
    "M13_other_ink_read_as_note": "ink of another kind (flag, stem, clef, accidental, key flat, dynamic letter, tie) is read as a note or "
                                  "a rest, because nothing claimed it first",
    "M14_tremolo_slash": "tremolo slashes on a stem are read as beams or as noteheads",
    "M15_clef_misread": "the printed clef (tenor/alto vs bass) is read wrongly, so every pitch after it is wrong",
    "M16_pitch_misread": "a single pitch is misread (head position or a printed accidental not applied)",
    "not_a_loss": "the print sample says the item is not an error of the file (the refused box was not a note; the gap hides nothing)",
    "unseen": "the record does not name a cause; only the print can",
}

# ───────────────────────────── helpers ─────────────────────────────


def bar_of(key: str) -> Tuple[int, int, int, int]:
    p = key.split("/")
    return int(p[1]), int(p[2]), int(p[3]), int(p[4])


def frac(x: Any) -> float:
    s = str(x)
    if "/" in s:
        a, b = s.split("/")
        return float(a) / float(b)
    return float(s)


def default_paths(plate: str, night: str) -> Dict[str, str]:
    comp = REC_DIR / ("overnight-%s" % night) / "compare"
    return {"report": str(comp / "rank" / ("%s.tag-all.report.json" % plate)),
            "symbols": str(comp / "rank" / ("%s.tag-all.symbols.json" % plate)),
            "musicxml": str(comp / ("%s.musicxml" % WORK[plate])),
            "record": str(REC_DIR / ("%s-mvt1-whole-%s.record.json" % (WORK[plate], night))),
            "extract": "", "judged": "", "checks": str(ROOT / "out" / "print" / "2435" / plate / "checks.json")}


# ───────────────────────────── 0. load ─────────────────────────────

Q_KEEP = {"duration", "notehead_is_not_a_notehead", "head_stem", "stem_value", "stem_direction", "rest_is_not_a_rest",
          "unboxed_ink_is_a_rest", "notehead_is_an_eighth_rest", "voices", "unison_voices"}


def stream_record(record: str, want_bars: set, want_glyphs: set) -> Dict[str, Any]:
    """One pass over the saved record: cell boxes and staff spacing for every bar, and the verdicts/abstentions of the glyphs that
    stand in a counted bar or are a candidate lost note.  Only `Q_KEEP` quantities are kept."""
    from tools.omr.staged.judged import iter_array
    cells: Dict[Tuple[int, int, int, int], List[float]] = {}
    space: Dict[Tuple[int, int, int], float] = {}
    staff_geo: Dict[str, Dict[str, Any]] = {}
    for o in iter_array(pathlib.Path(record), "observations"):
        s = o.get("subject") or ""
        q = o.get("quantity")
        if q == "cell_box" and s.startswith("cell/"):
            p = s.split("/")
            cells[(int(p[1]), int(p[2]), int(p[3]), int(p[4]))] = o["value"]
        elif q == "staff_spacing" and s.startswith("staff/"):
            p = s.split("/")
            space[(int(p[1]), int(p[2]), int(p[3]))] = float(o["value"])
        elif q in ("staff_extent", "staff_lines") and s.startswith("staff/"):
            p = s.split("/")
            staff_geo.setdefault("%s/%s/%s" % (p[1], p[2], p[3]), {})[q] = o["value"]
    ver: Dict[str, Dict[str, Dict[str, Any]]] = collections.defaultdict(dict)
    for arr in ("verdicts", "abstentions"):
        for v in iter_array(pathlib.Path(record), arr):
            s = v.get("subject") or ""
            q = v.get("quantity")
            if q not in Q_KEEP or not s.startswith("glyph/"):
                continue
            if s in want_glyphs or (s.count("/") == 5 and bar_of(s) in want_bars):
                slim = {k: v.get(k) for k in ("outcome", "value", "reason", "decider")}
                c = v.get("candidates") or []
                slim["candidates"] = sorted({json.dumps(x.get("value"), sort_keys=True) if isinstance(x, dict) else json.dumps(x)
                                             for x in c})[:6]
                # a later verdict on the same quantity supersedes (share_stem_value after adjudicate_duration)
                ver[s][q] = slim
    return {"cells": cells, "space": space, "verdicts": ver, "staff_geo": staff_geo}


def load_extract(path: str, record: str) -> Dict[str, Any]:
    if path and os.path.exists(path):
        return json.load(open(path))
    from tools.omr.staged import lost_notes_rank
    out = path or str(pathlib.Path(record).with_suffix(".lost_extract.json"))
    lost_notes_rank.extract(record, out)
    return json.load(open(out))


def blue_census(musicxml: str) -> Dict[str, Any]:
    """Every blue (GUESSED) note/rest of the file, by the FIRST rule written on it (`reengrave:guessed` JSON), as 2.426 census_blue."""
    root = ET.parse(musicxml).getroot()
    out = collections.Counter()
    kinds = collections.Counter()
    parts = 0
    for part in root.iter("part"):
        parts += 1
        for m in part.iter("measure"):
            for ch in m:
                if ch.tag != "note":
                    continue
                g = []
                for o in ch.iter("other-notation"):
                    t = o.text or ""
                    if t.startswith("reengrave:guessed"):
                        try:
                            g.append(json.loads(t[len("reengrave:guessed"):].strip()))
                        except ValueError:
                            g.append({"rule": "?"})
                blue = ch.get("color") == BLUE
                if not (blue or g):
                    continue
                kind = "rest" if ch.find("rest") is not None else "note"
                kinds[kind] += 1
                out[(kind, g[0].get("rule", "?") if g else "NO_GUESS_JSON")] += 1
    return {"by_rule": out, "kinds": kinds, "parts": parts}


# ───────────────────────────── 1. buckets + 2. first cause ─────────────────────────────

def duration_cause(v: Dict[str, Dict[str, Any]]) -> str:
    """The first reader where a head's VALUE goes wrong, from its own verdicts (followed upstream: stem -> beam -> duration)."""
    d = v.get("duration") or {}
    hs = v.get("head_stem") or {}
    r = d.get("reason") or "none"
    if hs and hs.get("outcome") != "decided":
        return "no_stem_joined:%s" % (hs.get("reason") or "?")
    return "duration:%s:%s" % (d.get("outcome") or "none", r)


#: unwritten-head fate -> (cause label, mechanism).  duration_narrowed is refined by the head's own verdicts (duration_cause).
FATE_MECH = [
    ("duration_narrowed", "M2_value_not_joined"),
    ("chord_value_undecided", "M2_value_not_joined"),
    ("duration_abstained", "M2_value_not_joined"),
    ("not_a_notehead:clipped_fragment", "M3_box_is_not_the_mark"),
    ("not_a_notehead:too_narrow", "M3_box_is_not_the_mark"),
    ("not_a_notehead:head_cut_piece", "M3_box_is_not_the_mark"),
    ("not_a_notehead:notehead_is_a_duplicate_box", "M3_box_is_not_the_mark"),
    ("not_a_notehead:stacked_head_duplicate", "M3_box_is_not_the_mark"),
    ("not_a_notehead:wider_than_a_head", "M3_box_is_not_the_mark"),
    ("not_a_notehead:taller_than_a_head", "M3_box_is_not_the_mark"),
    ("not_a_notehead:taller_than_a_filled_head", "M3_box_is_not_the_mark"),
    ("unread:wide_box_unread", "M3_box_is_not_the_mark"),
    ("owned_by_another_staff", "M4_owner_staff"),
    ("not_a_notehead:belongs_to_a_nearer_staff", "M4_owner_staff"),
    ("relocation", "M4_owner_staff"),
    ("not_a_notehead:stem_end_ink", "M2_value_not_joined"),
    ("not_a_rest:", "M9_rest_unread"),
]


def fate_mechanism(fate: str) -> str:
    for pre, m in FATE_MECH:
        if fate.startswith(pre):
            return m
    return "unseen"


def same_place_pairs(hosts: List[Dict[str, Any]], tol: float) -> Tuple[int, int]:
    """Events of ONE voice that stand at the same place (|dx| < tol) and are NOT one chord: (pairs, pairs with a rest)."""
    by_v = collections.defaultdict(list)
    for h in hosts:
        by_v[h.get("voice")].append(h)
    n = nr = 0
    for v, hs in by_v.items():
        ev = collections.OrderedDict()
        for h in sorted(hs, key=lambda h: (frac(h.get("onset") or 0), h["cx"])):
            ev.setdefault(h.get("onset"), []).append(h)
        evs = list(ev.values())
        for a, b in zip(evs, evs[1:]):
            if any(abs(x["cx"] - y["cx"]) < tol for x in a for y in b):
                n += 1
                if any(x["kind"] == "rest" for x in a + b):
                    nr += 1
    return n, nr


def red_bars(rep, hosts_by_pm, gaps, ver, cells, space, partial_why):
    """Every bar the file marks 'does not add up' (the red-bar count), with WHY by what the file and the record show."""
    out = []
    reds = rep["bars_written_red"]["bars_list"]
    by_measure = collections.defaultdict(list)
    for b in reds:
        by_measure[(b["page"], b["system"], b["cell"])].append(b)
    staves_in_system = collections.Counter()
    for (p, s, st, c) in cells:
        if c == 0:
            staves_in_system[(p, s)] += 1
    for b in reds:
        key = (b["page"], b["system"], b["staff"], b["cell"])
        w = b["want_quarters"]
        cs = b["counted_quarters"]
        dirn = "short" if all(x < w for x in cs) else "long" if all(x > w for x in cs) else "mixed"
        hs = hosts_by_pm.get((b["part"], str(b["measure"])), [])
        hs = [h for h in hs if bar_of(h["rg"]) == key] or hs
        sp = space.get(key[:3], 15.0)
        pairs, rest_pairs = same_place_pairs(hs, 0.8 * sp)
        whole_rest_with_notes = any(h["kind"] == "rest" and h.get("type") == "whole" for h in hs) and any(h["kind"] == "note" for h in hs)
        g = gaps.get(key, [])
        same_meas = by_measure[(b["page"], b["system"], b["cell"])]
        n_st = staves_in_system.get((b["page"], b["system"]), 1)
        system_wide = len(same_meas) >= max(3, 0.5 * n_st)
        # value trace of the written rows: any row whose own duration verdict is not decided, or a stem not joined
        undecided = []
        for r in b.get("rows", []):
            vv = ver.get(r.get("glyph") or "", {})
            d = vv.get("duration") or {}
            if r.get("kind") == "note" and d and d.get("outcome") != "decided":
                undecided.append(duration_cause(vv))
        if system_wide:
            label = "whole_system_disagrees"
        elif dirn in ("short", "mixed") and g:
            label = "short_a_head_refused"
        elif dirn in ("long", "mixed") and (pairs or whole_rest_with_notes):
            label = "long_same_place_events_in_sequence"
        elif dirn == "long":
            label = "long_nothing_at_one_place"
        elif dirn == "short":
            label = "short_nothing_refused"
        else:
            label = "mixed_nothing_refused"
        out.append({"bar": "%d/%d/%d/%d" % key, "part": b["part"], "measure": b["measure"], "words": b["words"], "dir": dirn,
                    "want": w, "counted": cs, "two_voice": b["two_voice"], "doubled": b["doubled_staff_copy"],
                    "same_place_pairs": pairs, "same_place_rest_pairs": rest_pairs, "whole_rest_with_notes": whole_rest_with_notes,
                    "refused_heads": g, "system_wide": system_wide, "guessed_rows": b.get("guessed", 0), "undecided_rows": undecided,
                    "exporter_why": partial_why.get((b["bar_key"], b["part"])), "label": label,
                    "cell_box": cells.get(key), "rows": b.get("rows", [])})
    return out


#: the auto label's mechanism (only the print sample says whether it holds; see `checks`)
RED_LABEL_MECH = {"whole_system_disagrees": "M11_meter_or_bar_lines", "short_a_head_refused": None,
                  "long_same_place_events_in_sequence": "M1_two_voices_one_stream",
                  "long_nothing_at_one_place": "unseen", "short_nothing_refused": "unseen", "mixed_nothing_refused": "unseen"}


def unread_bars(rep, heads_by_bar, cells, ver):
    out = []
    for b in rep["unread_empty_bars"]["list"]:
        key = (b["page"], b["system"], b["staff"], b["cell"])
        hs = heads_by_bar.get(key, [])
        fates = collections.Counter(h["fate"] for h in hs)
        if not hs:
            label = "no_head_box_in_bar"
        elif any(f == "written" for f in fates):
            label = "head_written_elsewhere"
        else:
            label = "heads_boxed_all_refused:" + fates.most_common(1)[0][0]
        out.append({"bar": "%d/%d/%d/%d" % key, "part": b["part"], "measure": b["measure"], "head_fates": dict(fates), "label": label,
                    "cell_box": cells.get(key), "doubled": b.get("doubled_staff_copy")})
    return out


def partial_bars(rep, ver, heads_by_bar):
    out = []
    for b in rep["partial_bars"]["bars"]:
        if b["status"] != "partial":
            continue
        key = (b["page"], b["system"], b["staff"], b["cell"])
        fs = b.get("unread_glyphs") or []
        first = fs[0] if fs else "?"
        cause = first
        if first in ("duration_narrowed", "chord_value_undecided"):
            causes = [duration_cause(ver.get(h["key"], {})) for h in heads_by_bar.get(key, []) if h["fate"] == first]
            if causes:
                cause = first + "|" + collections.Counter(causes).most_common(1)[0][0]
        out.append({"bar": "%d/%d/%d/%d" % key, "part": b["part"], "measure": b["measure"], "unread_glyphs": fs, "cause": cause,
                    "mechanism": fate_mechanism(first), "gap_quarters": b.get("gap_quarters")})
    return out


def unwritten_notes(ext, ver):
    """Candidate lost notes (clusters of head boxes with no written twin; `counted_marks.note_census`), each with the first cause on the record."""
    out = []
    for cause, clusters in ext["lost"].items():
        for members in clusters:
            h0 = ext["heads"][members[0]]
            fate = h0["fate"] or "none"
            first = fate
            if fate in ("duration_narrowed", "chord_value_undecided", "duration_abstained"):
                first = fate + "|" + duration_cause(ver.get(members[0], {}))
            out.append({"key": members[0], "members": members, "page": h0["page"], "box": h0["box"], "census_cause": cause, "fate": fate,
                        "first_cause": first, "mechanism": fate_mechanism(fate)})
    return out


def judged_wrong(judged, ext, hosts):
    """Sean's judged marks the record has wrong, and whether the FILE has a note at that place (a judged verdict on one box is not the file)."""
    if not judged:
        return []
    by_page = collections.defaultdict(list)
    for h in hosts:
        by_page[h["page"]].append(h)
    out = []
    for t in judged["tiles"]:
        if t.get("status") != "wrong":
            continue
        s = t.get("subject")
        hb = (ext["heads"].get(s) or {})
        box = hb.get("box")
        here = []
        if box:
            for h in by_page.get(hb.get("page"), []):
                b = h["box"]
                if b[0] < box[2] and box[0] < b[2] and b[1] < box[3] and box[1] < b[3]:
                    here.append({"kind": h["kind"], "type": h.get("type"), "pitch": h.get("pitch")})
        out.append({"item": t["item"], "tile": t["tile"], "subject": s, "sean": t.get("answer"), "ours": t.get("note"),
                    "file_at_place": here, "fate": hb.get("fate")})
    return out


# ───────────────────────────── checks (print samples) ─────────────────────────────

# ───────────────────────────── print answers -> mechanism (the TRUTH side of a share) ─────────────────────────────
import re as _re


def _has(t, *pats):
    return any(_re.search(p, t) for p in pats)


VOICE_PATS = (r"phantom voice", r"voice [12] lacks", r"one voice split", r"serves both parts", r"shared head", r"shared by",
              r"duplicates voice", r"one voice only", r"begins both parts", r"ends both parts", r"as two voices", r"copied into",
              r"other part", r"second part", r"lower part", r"upper part", r"both players", r"stems up and down", r"down-stem note",
              r"second voice", r"voice-2", r"voice 2 row")


def answer_mechanism(bucket: str, label: str, a: Dict[str, Any]) -> str:
    t = " ".join(str(a.get(k) or "") for k in ("detail", "printed", "missing", "written_wrong")).lower()
    f = a.get("fault") or ""
    if bucket == "red_bars":
        if f == "two_voices_one_stream" or _has(t, *VOICE_PATS):
            return "M1_two_voices_one_stream"
        if f in ("print_unclear",):
            return "unseen"
        if _has(t, r"hollow"):
            return "M12_hollow_head"
        if f == "wrong_value" or f == "wrong_rest_value":
            if _has(t, r"tremolo"):
                return "M14_tremolo_slash"
            if _has(t, r"dot", r"flag", r"beam", r"speck", r"staccato"):
                return "M2_value_not_joined"
            return "M10_value_misread"
        if f in ("extra_rest", "extra_note"):
            if _has(t, r"duplicate", r"twice", r"read again", r"two duplicates"):
                return "M3_box_is_not_the_mark"
            if _has(t, r"is the (flag|stem|.*clef|.*accidental|sharp|natural|flat|key|f of|pp|tie|quarter rest|eighth rest|.*stem)",
                    r"is a key-signature", r"tie arc", r"no head", r"is an accidental", r"is the \w+ (sign|clef)", r"not printed"):
                return "M13_other_ink_read_as_note"
            return "unseen"
        if f == "missing_rest":
            return "M9_rest_unread"
        if f == "missing_note":
            return "M8_no_box_drawn"
        if f == "tuplet":
            return "M10_value_misread"
        if f == "meter_or_barline":
            return "M11_meter_or_bar_lines"
        return "unseen"
    if bucket == "unread_bars":
        pr = a.get("printed") or ""
        if pr in ("rest_bar", "multibar_rest", "rests"):
            return "M9_rest_unread"
        if pr in ("other", "empty"):
            return "M11_meter_or_bar_lines" if _has(t, r"repeat", r"barline", r"key", r"double") else "not_a_loss"
        if _has(t, r"hollow", r"half"):
            return "M12_hollow_head"
        if _has(t, r"tremolo", r"slash"):
            return "M14_tremolo_slash"
        if label.endswith("owned_by_another_staff"):
            return "M4_owner_staff"
        return "M8_no_box_drawn"
    if bucket == "partial_bars":
        g = a.get("gap_is") or ""
        if g == "unclear":
            return "unseen"
        if g == "nothing_missing":
            if _has(t, r"dot"):
                return "M2_value_not_joined"
            if _has(t, *VOICE_PATS) or _has(t, r"voice"):
                return "M1_two_voices_one_stream"
            return "not_a_loss"
        if g == "real_rest":
            return "M9_rest_unread"
        if _has(t, *VOICE_PATS) or _has(t, r"voice"):
            return "M1_two_voices_one_stream"
        if _has(t, r"hollow", r"half note"):
            return "M12_hollow_head"
        if _has(t, r"tremolo"):
            return "M14_tremolo_slash"
        if _has(t, r"box (misses|ends|too narrow|shifted)", r"outside the box"):
            return "M11_meter_or_bar_lines"
        return "M2_value_not_joined" if label.startswith("duration_narrowed") or label.startswith("chord_value") else \
            ("M9_rest_unread" if label.startswith("not_a_rest") else "M3_box_is_not_the_mark")
    if bucket == "unwritten_notes":
        b = a.get("box_is") or ""
        if b not in ("notehead", "part_of_a_head", "two_heads"):
            return "not_a_loss"
        v = str(a.get("value") or "").lower()
        if "half" in v and "dotted half" not in v:
            return "M12_hollow_head"
        if _has(t, r"tremolo"):
            return "M14_tremolo_slash"
        if label.startswith("owned_by_another_staff") or "nearer_staff" in label or label.startswith("relocation"):
            return "M4_owner_staff"
        if label.startswith("duration_narrowed") or label.startswith("chord_value"):
            return "M2_value_not_joined"
        return "M3_box_is_not_the_mark"
    if bucket == "written_notes":
        if a.get("pitch_ok") == "no":
            return "M15_clef_misread" if _has(t, r"clef") else "M16_pitch_misread"
        if a.get("value_ok") == "no":
            return "M2_value_not_joined" if _has(t, r"dot", r"flag", r"beam") else "M10_value_misread"
        return "not_a_loss" if a.get("pitch_ok") == "yes" and a.get("value_ok") == "yes" else "unseen"
    return "unseen"


#: per bucket, the field of a board item that names its share, and whether a "not_a_loss" answer shrinks the bucket
SHARE_FIELD = {"red_bars": "label", "unread_bars": "label", "partial_bars": "cause", "unwritten_notes": "first_cause"}


def estimate(board: Dict[str, Any], checks: Dict[str, Any]) -> Dict[str, Any]:
    """For each bucket: each share's size, its sampled items' mechanisms (truth from the print), the share's agreement with the
    auto mechanism, and the bucket's estimated size per mechanism = share size x sample fraction (unsampled shares stay `unranked`)."""
    ans = (checks or {}).get("answers", {})
    plate = board["plate"]
    out = {}
    for bucket, field in SHARE_FIELD.items():
        items = board[bucket]
        sizes = collections.Counter(x[field] for x in items)
        est = collections.Counter()
        shares = []
        for lab, n in sizes.most_common():
            pre = "%s|%s|%s|" % (plate, bucket, lab)
            samp = {i: a for i, a in ans.items() if i.startswith(pre)}
            if not samp:
                est["unranked (not sampled)"] += n
                continue
            mc = collections.Counter(answer_mechanism(bucket, lab, a) for a in samp.values())
            auto = collections.Counter(x.get("mechanism") for x in items if x[field] == lab).most_common(1)[0][0]
            agree = mc.get(auto, 0) if auto not in (None, "unseen") else None
            for m, k in mc.items():
                est[m] += n * k / len(samp)
            shares.append({"share": lab, "size": n, "sampled": len(samp), "truth": dict(mc.most_common()), "auto": auto,
                           "agree": agree})
        out[bucket] = {"shares": shares, "estimate": {k: round(v, 1) for k, v in est.most_common()}}
    w = {i: a for i, a in ans.items() if i.startswith(plate + "|written_notes|")}
    if w:
        mc = collections.Counter(answer_mechanism("written_notes", "random", a) for a in w.values())
        n = board["headline"]["written"] or 0
        out["written_notes"] = {"sampled": len(w), "truth": dict(mc), "pitch_wrong": sum(1 for a in w.values() if a.get("pitch_ok") == "no"),
                                "value_wrong": sum(1 for a in w.values() if a.get("value_ok") == "no"),
                                "estimate": {k: round(n * v / len(w), 1) for k, v in mc.items() if k != "not_a_loss"}}
    return out


#: blue notes/rests: the rule written on the mark -> mechanism (2.426's traced causes; the label is the file's own word, so
#: it cannot disagree with the file -- what is NOT print-checked here is the upstream cause for the rules marked '(2.426)')
BLUE_RULE_MECH = {"accidental_family": "M6_reader_bar_not_set", "fill_part_key": "M5_header_unread",
                  "carry_clef_past_unread_mark": "M5_header_unread", "onset_from_partial_bar_prefix": "M7_one_gap_blues_the_bar",
                  "onset_from_partial_bar_suffix": "M7_one_gap_blues_the_bar", "bar_sum_wrong_after_claimed_gap": "M7_one_gap_blues_the_bar",
                  "stem_end_ink_only": "M2_value_not_joined", "length_of_a_black_head_with_no_stem_found": "M2_value_not_joined",
                  "length_read_without_a_stem": "M2_value_not_joined", "head_ink_hollow_over_black": "M12_hollow_head",
                  "voice_guessed": "M1_two_voices_one_stream", "far_head_ledger_unread": "M6_reader_bar_not_set",
                  "quarter_rest_boxed_as_other": "M6_reader_bar_not_set"}
#: what one item costs the reader of the file (red/unread/partial bar and a lost note weigh most; blue least)
WEIGHT = {"red_bars": 1.0, "unread_bars": 1.0, "partial_bars": 1.0, "unwritten_notes": 1.0, "blue": 0.25}


def rank(board: Dict[str, Any]) -> List[Dict[str, Any]]:
    E = board.get("estimate") or {}
    tot = collections.defaultdict(lambda: collections.Counter())
    for bucket in ("red_bars", "unread_bars", "partial_bars", "unwritten_notes"):
        for m, v in (E.get(bucket) or {}).get("estimate", {}).items():
            tot[m][bucket] += v
    for kind, rule, n in board["blue_by_rule"]:
        tot[BLUE_RULE_MECH.get(rule, "blue_other_rules")]["blue"] += n
    rows = []
    for m, c in tot.items():
        cost = 0.0 if m in ("not_a_loss", "unranked (not sampled)", "unseen") else sum(WEIGHT[b] * v for b, v in c.items())
        rows.append({"mechanism": m, "cost": round(cost, 1), "ranked": cost > 0,
                     "by_bucket": {b: round(v, 1) for b, v in c.items()}})
    return sorted(rows, key=lambda r: -r["cost"])


def load_checks(path: str) -> Dict[str, Any]:
    if path and os.path.exists(path):
        return json.load(open(path))
    return {}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", required=True, choices=sorted(WORK))
    ap.add_argument("--night", default="20261210-night")
    for k in ("report", "symbols", "musicxml", "record", "extract", "judged", "checks"):
        ap.add_argument("--" + k, default=None)
    ap.add_argument("--out", default=str(ROOT / "benchmarks" / "scoreboard-2026-12"))
    a = ap.parse_args(argv)
    P = default_paths(a.plate, a.night)
    for k in P:
        if getattr(a, k):
            P[k] = getattr(a, k)
    rep = json.load(open(P["report"]))
    sym = json.load(open(P["symbols"]))
    ext = load_extract(P["extract"], P["record"])
    judged = json.load(open(P["judged"])) if P["judged"] and os.path.exists(P["judged"]) else None
    from tools.omr.staged.export import _NOT_A_GAP_REASONS

    hosts = sym["hosts"]
    hosts_by_pm = collections.defaultdict(list)
    for h in hosts:
        hosts_by_pm[(h["part"], h["measure"])].append(h)
    heads_by_bar = collections.defaultdict(list)
    gaps = collections.defaultdict(list)
    for k, h in ext["heads"].items():
        b = bar_of(k)
        heads_by_bar[b].append(dict(h, key=k))
        if h["fate"] != "written" and h["fate"] not in _NOT_A_GAP_REASONS:
            gaps[b].append(h["fate"])
    want_bars = set()
    for b in rep["bars_written_red"]["bars_list"] + rep["unread_empty_bars"]["list"] + rep["partial_bars"]["bars"]:
        want_bars.add((b["page"], b["system"], b["staff"], b["cell"]))
    want_glyphs = {m for cl in ext["lost"].values() for ms in cl for m in ms}
    R = stream_record(P["record"], want_bars, want_glyphs)
    partial_why = {(b["bar_key"], b["part"]): b["why"] for b in rep["partial_bars"]["bars"]}

    red = red_bars(rep, hosts_by_pm, gaps, R["verdicts"], R["cells"], R["space"], partial_why)
    for r in red:
        if r["label"] == "short_a_head_refused":
            r["mechanism"] = fate_mechanism(r["refused_heads"][0])
        else:
            r["mechanism"] = RED_LABEL_MECH[r["label"]]
    unread = unread_bars(rep, heads_by_bar, R["cells"], R["verdicts"])
    for u in unread:
        f = u["label"].split(":", 1)[-1]
        u["mechanism"] = fate_mechanism(f) if u["label"].startswith("heads_boxed") else "unseen"
    part = partial_bars(rep, R["verdicts"], heads_by_bar)
    lost = unwritten_notes(ext, R["verdicts"])
    blue = blue_census(P["musicxml"])
    jw = judged_wrong(judged, ext, hosts)
    checks = load_checks(P["checks"])

    board = {"plate": a.plate, "inputs": P, "headline": {
        "red_bars": len(red), "unread_bars": len(unread), "partial_bars": len(part),
        "printed_notes": ext["census"].get("printed"), "written": ext["census"].get("written"), "candidate_lost": len(lost),
        "blue_notes": blue["kinds"].get("note", 0), "blue_rests": blue["kinds"].get("rest", 0), "parts": blue["parts"],
        "judged": judged["totals"] if judged else None},
        "red_bars": red, "unread_bars": unread, "partial_bars": part, "unwritten_notes": lost,
        "blue_by_rule": [[k[0], k[1], n] for k, n in blue["by_rule"].most_common()], "judged_wrong": jw, "checks": checks,
        "mechanisms": MECHANISMS, "staff_geo": R["staff_geo"],
        "loose": [x for x in sym.get("loose", []) if x.get("kind") in ("clef", "key", "time")]}
    board["estimate"] = estimate(board, checks)
    board["checks"] = {"n": len((checks or {}).get("answers", {}))}
    board["ranking"] = rank(board)
    os.makedirs(a.out, exist_ok=True)
    jp = os.path.join(a.out, "%s.board.json" % a.plate)
    json.dump(board, open(jp, "w"), indent=0, default=str)
    txt = render(board)
    open(os.path.join(a.out, "%s.board.txt" % a.plate), "w").write(txt)
    print(txt)
    return 0


def _tab(title, c: collections.Counter, total=None, n=12):
    tot = total if total is not None else sum(c.values())
    lines = ["  %s (%d)" % (title, tot)]
    for k, v in c.most_common(n):
        lines.append("    %5d  %4.0f%%  %s" % (v, 100.0 * v / max(1, tot), k))
    rest = sum(c.values()) - sum(v for _, v in c.most_common(n))
    if rest:
        lines.append("    %5d        (%d more labels)" % (rest, len(c) - n))
    return lines


def render(B) -> str:
    L = ["SCOREBOARD 2.435 -- %s -- what the written file gets wrong, by what the file does (STAGED)" % B["plate"], ""]
    h = B["headline"]
    L.append("headline: red bars (does not add up) %d | unread empty bars %d | partial bars %d | printed notes written %s of %s "
             "(candidate lost clusters %d) | blue notes %d, blue rests %d | parts %d" % (
                 h["red_bars"], h["unread_bars"], h["partial_bars"], h["written"], h["printed_notes"], h["candidate_lost"],
                 h["blue_notes"], h["blue_rests"], h["parts"]))
    if h.get("judged"):
        j = h["judged"]
        L.append("judged (Sean's answers vs the record): right %s wrong %s narrowed %s" % (j.get("right"), j.get("wrong"), j.get("narrowed")))
    L.append("")
    L.append("1. RED BARS -- why each bar does not add up (auto label from the file + record; the print sample is in checks)")
    L += _tab("by label", collections.Counter(r["label"] for r in B["red_bars"]))
    L += _tab("by direction", collections.Counter(r["dir"] for r in B["red_bars"]))
    L += _tab("refused head fates in short bars", collections.Counter(r["refused_heads"][0] for r in B["red_bars"]
                                                                       if r["label"] == "short_a_head_refused"))
    L += _tab("by mechanism (auto)", collections.Counter(r["mechanism"] for r in B["red_bars"]))
    L.append("")
    L.append("2. UNREAD EMPTY BARS")
    L += _tab("by label", collections.Counter(r["label"] for r in B["unread_bars"]))
    L.append("")
    L.append("3. PARTIAL BARS (a red gap inside a written bar)")
    L += _tab("by first unread fate | first cause", collections.Counter(r["cause"] for r in B["partial_bars"]))
    L.append("")
    L.append("4. PRINTED NOTES NOT WRITTEN (candidate lost clusters)")
    L += _tab("by census cause", collections.Counter(r["census_cause"] for r in B["unwritten_notes"]))
    L += _tab("by first cause on the record", collections.Counter(r["first_cause"] for r in B["unwritten_notes"]))
    L += _tab("by mechanism (auto)", collections.Counter(r["mechanism"] for r in B["unwritten_notes"]))
    L.append("")
    L.append("5. BLUE (GUESSED) marks by the first rule written on them")
    c = collections.Counter()
    for kind, rule, n in B["blue_by_rule"]:
        c["%s %s" % (kind, rule)] += n
    L += _tab("blue", c, n=14)
    L.append("")
    L.append("6. WRONG: Sean's judged marks the record has wrong (hand-picked tiles, not a rate)")
    jw = B["judged_wrong"]
    L += _tab("by our verdict", collections.Counter(re.sub(r"\d+(\.\d+)? beats", "N beats", str(x["ours"]))[:70] for x in jw))
    L.append("    of these, the FILE has a note at the place: %d; nothing written there: %d" % (
        sum(1 for x in jw if x["file_at_place"]), sum(1 for x in jw if not x["file_at_place"])))
    E = B.get("estimate") or {}
    if E:
        L.append("")
        L.append("7. PRINT SAMPLES (seeded random, >= 20 per top-5 share or all; read blind by model readers, NOT Sean)")
        for bucket in ("red_bars", "unread_bars", "partial_bars", "unwritten_notes"):
            e = E.get(bucket)
            if not e:
                continue
            L.append("  %s" % bucket)
            for sh in e["shares"]:
                ag = "" if sh["agree"] is None else "  auto %s agrees %d/%d" % (sh["auto"], sh["agree"], sh["sampled"])
                L.append("    %-58s n=%4d sampled %2d -> %s%s" % (sh["share"][:58], sh["size"], sh["sampled"],
                                                                 ", ".join("%s %d" % (k, v) for k, v in sh["truth"].items()), ag))
            L.append("    ESTIMATE by mechanism: " + ", ".join("%s %.0f" % (k, v) for k, v in e["estimate"].items()))
        w = E.get("written_notes")
        if w:
            L.append("  written notes: sampled %d, pitch wrong %d, value wrong %d -> estimate %s" % (
                w["sampled"], w["pitch_wrong"], w["value_wrong"], w["estimate"]))
    if B.get("ranking"):
        L.append("")
        L.append("8. RANKING of mechanisms by cost (weights %s; sample-weighted estimates, NOT counts)" % json.dumps(WEIGHT))
        for r in B["ranking"]:
            L.append("  %7.1f  %-30s %s" % (r["cost"], r["mechanism"], ", ".join("%s %.0f" % kv for kv in r["by_bucket"].items())))
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    sys.exit(main())
