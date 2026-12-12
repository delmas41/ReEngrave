"""ROADMAP 2.448 -- score a reading against Sean's bar-content truth, by place. WRONG first.

    PYTHONPATH=. python3 benchmarks/bar-truth-2026-12/score.py --sheet-dir out/print/2448-bar-truth/litolff-p2 \
        --read DIR                 # the program's export (read_page.py output) -- the product's score
        [--filled FILE]            # also score my filled reading, and how often MY ADDITIONS were right

A bar is scored only where Sean answered it (data/hand-truth/bars/<edition>/<page>.json); every other bar is
unjudged and counts nowhere. Events are matched by place: staff, written bar, onset in the bar, pitch -- never by
box. Per kind:
    pitch / value   a truth note: right (same pitch, same written value at that onset), wrong (another pitch or
                    value there), unread (nothing written there)
    rest            a truth rest (or whole-bar rest): right / wrong (a note, or another value) / unread
    extra           a note or rest written where the truth has none at that onset: always wrong
    tie             a truth tie, or a written tie the truth does not have
    slash           a half note with a slash on the stem (repeated eighths)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
_spec = importlib.util.spec_from_file_location("bt_fill", str(HERE / "fill.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def items(voices: List[List[dict]]) -> Tuple[list, list]:
    """(notes, rests) of a bar: notes (onset, pitch, value_q, tie, slash); rests (onset, value_q or 'bar').
    Two voices on ONE head (a2: the same pitch, onset and value) are one note on the page, and two voices' identical
    rests one rest (Sean 2026-12-12 judged such tiles "correct", sheet 1 tiles 3 and 5)."""
    notes, rests = [], []
    seen_n, seen_r = set(), set()
    for v in voices:
        for t, e in zip(F.onsets(v), v):
            t = round(t, 4)
            if e["rest"]:
                r = (t, "bar" if e["whole"] else e["dur_q"])
                if r not in seen_r:
                    seen_r.add(r)
                    rests.append(r)
                continue
            for p in e["pitches"]:
                k = (t, F.pname(p["step"], p["octave"], p["alter"]), e["dur_q"])
                if k in seen_n:
                    continue
                seen_n.add(k)
                notes.append((t, F.pname(p["step"], p["octave"], p["alter"]), e["dur_q"], e["tie"], e.get("trem", False),
                              e.get("blue", False)))
    return notes, rests


def is_string_staff(name: str) -> bool:
    import re as _re
    return bool(_re.match(r"(violin|viola|cello|contrabass(?!oon)|kontrabass(?!fagott)|basso\b)", (name or "").strip(), _re.I))


def score_bar(truth: List[List[dict]], got: List[List[dict]], place: str, out: Dict[str, Counter], wrong: list,
              ev_right: Optional[dict] = None, string_staff: bool = False):
    tn, tr = items(truth)
    # Sean 2026-12-12 (DECISIONS, page-facts): a string chord with mixed printed lengths is written as ONE chord of
    # its longest printed note; a shorter note written at that length is right
    longest = {}
    for (t, p, q, *_r) in tn:
        longest[t] = max(longest.get(t, 0), q)
    gn, gr = items(got)
    gn_left = list(gn)
    gr_left = list(gr)
    # notes
    for (t, p, q, tie, sl, _) in tn:
        same = [g for g in gn_left if g[0] == t and g[1] == p]
        if same:
            g = same[0]
            gn_left.remove(g)
            chord_ok = string_staff and q < g[2] == longest.get(t)
            if g[2] == q or chord_ok:
                out["pitch"]["right"] += 1
                out["value"]["right"] += 1
            else:
                out["pitch"]["right"] += 1
                out["value"]["wrong"] += 1
                wrong.append((place, "value", "%s at beat %g: truth %g quarters, written %g" % (p, t, q, g[2])))
            if tie or g[3]:
                ok = tie == g[3]
                out["tie"]["right" if ok else "wrong"] += 1
                if not ok:
                    wrong.append((place, "tie", "%s at beat %g: truth %s, written %s" % (p, t, "tied" if tie else "not tied",
                                                                                         "tied" if g[3] else "not tied")))
            if sl:
                out["slash"]["right" if g[4] else "unread"] += 1
            if ev_right is not None:
                ev_right[(t, p)] = (g[2] == q or chord_ok) and tie == g[3] and sl == g[4]
            continue
        other = [g for g in gn_left if g[0] == t]
        if other:
            g = other[0]
            gn_left.remove(g)
            out["pitch"]["wrong"] += 1
            out["value"]["right" if g[2] == q else "wrong"] += 1
            wrong.append((place, "pitch", "beat %g: truth %s, written %s" % (t, p, g[1])))
        else:
            rest_there = [r for r in gr_left if r[0] == t]
            if rest_there:
                gr_left.remove(rest_there[0])
                out["pitch"]["wrong"] += 1
                wrong.append((place, "pitch", "beat %g: truth %s, written a rest" % (t, p)))
            else:
                out["pitch"]["unread"] += 1
                out["value"]["unread"] += 1
        if tie:
            out["tie"]["unread"] += 1
        if sl:
            out["slash"]["unread"] += 1
    # rests
    for (t, q) in tr:
        same = [r for r in gr_left if r[0] == t]
        if same:
            r = same[0]
            gr_left.remove(r)
            ok = r[1] == q
            out["rest"]["right" if ok else "wrong"] += 1
            if not ok:
                wrong.append((place, "rest", "beat %g: truth rest %s, written rest %s" % (t, q, r[1])))
            continue
        note_there = [g for g in gn_left if g[0] == t]
        if note_there:
            for g in note_there:
                gn_left.remove(g)
            out["rest"]["wrong"] += 1
            wrong.append((place, "rest", "beat %g: truth a rest, written %s" % (t, "+".join(g[1] for g in note_there))))
        else:
            out["rest"]["unread"] += 1
    for g in gn_left:
        out["extra"]["wrong"] += 1
        wrong.append((place, "extra", "beat %g: %s written, truth has no such note" % (g[0], g[1])))
    for r in gr_left:
        out["extra"]["wrong"] += 1
        wrong.append((place, "extra", "beat %g: rest written, truth has none there" % r[0]))


def program_measure(root: ET.Element, part: Optional[str], bar: str) -> Optional[ET.Element]:
    p = [x for x in root.findall("part") if x.get("id") == part] if part else []
    m = [x for x in p[0].findall("measure") if x.get("number") == bar] if p else []
    return m[0] if m else None


def program_bar(root: ET.Element, part: Optional[str], bar: str) -> List[List[dict]]:
    if not part:
        return []
    p = [x for x in root.findall("part") if x.get("id") == part]
    if not p:
        return []
    m = [x for x in p[0].findall("measure") if x.get("number") == bar]
    if not m:
        return []
    return F.program_events(m[0])


MARK_KINDS = ("dynamic", "word", "fermata", "slur", "staccato")


def mark_kind(k: str) -> str:
    if k in F.DYNAMICS:
        return "dynamic"
    if k == "fermata":
        return "fermata"
    if k.startswith("slur"):
        return "slur"
    if k.startswith("stacc"):
        return "staccato"
    return "word"


def score_marks(truth: List[str], got: List[str], place: str, out: Dict[str, Counter], wrong: list) -> None:
    """Marks in a bar, matched by what they are (not where): same mark = right; a different mark of the same kind
    (fff for ff, f for sf) = wrong; a mark the truth has and the reading lacks = unread; one the truth lacks = wrong."""
    for kind in MARK_KINDS:
        tc = Counter(k for k in truth if mark_kind(k) == kind)
        gc = Counter(k for k in got if mark_kind(k) == kind)
        same = tc & gc
        out["mark:" + kind]["right"] += sum(same.values())
        tl, gl = list((tc - same).elements()), list((gc - same).elements())
        while tl and gl:
            t_, g_ = tl.pop(0), gl.pop(0)
            out["mark:" + kind]["wrong"] += 1
            wrong.append((place, kind, "truth %s, written %s" % (t_, g_)))
        out["mark:" + kind]["unread"] += len(tl)
        for g_ in gl:
            out["mark:" + kind]["wrong"] += 1
            wrong.append((place, kind, "%s written, truth has none" % g_))


def report(name: str, out: Dict[str, Counter], wrong: list, n_bars: int, n_all: int) -> str:
    lines = ["%s -- %d bars judged by Sean (of %d on the page)" % (name, n_bars, n_all)]
    lines.append("WRONG first:")
    for k in ("pitch", "value", "rest", "extra", "tie", "slash") + tuple("mark:" + x for x in MARK_KINDS):
        c = out[k]
        lines.append("  %-14s wrong %4d   unread %4d   right %4d" % (k, c["wrong"], c["unread"], c["right"]))
    if wrong:
        lines.append("wrong, by place:")
        for place, kind, what in sorted(wrong):
            lines.append("  %s  [%s] %s" % (place, kind, what))
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet-dir", required=True)
    ap.add_argument("--read", required=True)
    ap.add_argument("--filled")
    ap.add_argument("--truth", help="default: data/hand-truth/bars/<edition>/<page>.json")
    ap.add_argument("--json", help="write the counts here")
    a = ap.parse_args()
    key = json.loads((pathlib.Path(a.sheet_dir) / "key.json").read_text())
    tiles = key["tiles"]
    ed = tiles[0]["edition"]
    tf = pathlib.Path(a.truth) if a.truth else REPO / "data" / "hand-truth" / "bars" / ed / ("%d.json" % key["page"])
    truth = json.loads(tf.read_text())["bars"] if tf.exists() else []
    by_place = {(t["system"], t["staff"], t["cell"]): t for t in tiles}
    root = ET.parse(pathlib.Path(a.read) / ("%s-p%d.musicxml" % (key["plate"], key["page"]))).getroot()
    filled = F.parse_file(a.filled) if a.filled else None
    res = {}
    texts = []
    for name in (["program", "mine"] if filled else ["program"]):
        out: Dict[str, Counter] = defaultdict(Counter)
        wrong: list = []
        add = Counter()
        for b in truth:
            pl = b["place"]
            t = by_place[(pl["system"], pl["staff"], pl["cell"])]
            tv = F.parse_bar(b["events"])
            xb = t.get("export_bar") or t["bar"]
            prog = program_bar(root, t["part"], xb)
            place = "%s bar %s" % (t["staff_name"], t["bar"])
            tmarks = [k for k, _ in F.parse_marks(b.get("marks") or "")]
            marks_judged = "marks" in (b.get("kinds_complete") or [])
            if name == "program":
                score_bar(tv, prog, place, out, wrong, string_staff=is_string_staff(t["staff_name"]))
                pm = program_measure(root, t["part"], xb)
                if marks_judged:
                    score_marks(tmarks, [k for k, _ in F.program_marks(pm, 1)] if pm is not None else [], place, out, wrong)
                continue
            if marks_judged:
                score_marks(tmarks, [k for k, _ in F.parse_marks(filled[(pl["staff"], int(t["bar"]))].get("marks") or "")],
                            place, out, wrong)
            mine = F.parse_bar(filled[(pl["staff"], int(t["bar"]))]["events"])
            ev_right: dict = {}
            score_bar(tv, mine, place, out, wrong, ev_right, string_staff=is_string_staff(t["staff_name"]))
            # my additions: an event I added or changed is right when every one of its notes (or its rest) is right
            prov = F.provenance(mine, prog)
            tn, tr = items(tv)
            for v, pv in zip(mine, prov):
                for tt, e, src in zip(F.onsets(v), v, pv):
                    if src != "mine":
                        continue
                    tt = round(tt, 4)
                    if e["rest"]:
                        ok = (tt, "bar" if e["whole"] else e["dur_q"]) in tr
                    else:
                        ok = all(ev_right.get((tt, F.pname(p["step"], p["octave"], p["alter"]))) for p in e["pitches"])
                    add["right" if ok else "wrong"] += 1
        texts.append(report("the program's export" if name == "program" else "my filled reading", out, wrong,
                            len(truth), len(tiles)))
        if name == "mine":
            texts.append("my additions: %d right, %d wrong" % (add["right"], add["wrong"]))
        res[name] = {k: dict(v) for k, v in out.items()}
        if name == "mine":
            res["my_additions"] = dict(add)
    print("\n\n".join(texts))
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
