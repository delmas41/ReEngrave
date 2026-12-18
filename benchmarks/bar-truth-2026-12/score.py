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
            if e["rest"] and e.get("hidden"):
                continue          # a spacer: no printed rest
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
                notes.append((t, F.pname(p["step"], p["octave"], p["alter"]), e["dur_q"], F.ptied(p, e), e.get("trem", False),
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


MARK_KINDS = ("dynamic", "word", "hairpin", "fermata", "slur", "staccato", "clef")


def canon(marks: List[str]) -> List[str]:
    """One spelling for every mark, the same for the truth, the program's file and my reading.
    slur2-x (both players on one stem, a slur each: Sean, Litolff p3 tiles 114-120) is two slurs; arc-to-next /
    arc-from-prev (p2's first sheets) are a slur leaving / entering the bar; hairpins and clef changes by kind;
    words lower case without a final stop (cresc. and dim. keep theirs)."""
    out = []
    for k in marks:
        k0 = (k or "").strip()
        if k0.startswith(F.BELOW):
            k0 = k0[len(F.BELOW):]        # where a word is printed, not what it is
        kl = k0.lower()
        if kl.startswith("key=") or kl == "slurs-below":
            continue          # the key a staff prints (a drawing fact for the tile), not a mark scored here
        if kl == "fermata2":
            out.append("fermata")     # the lower voice's fermata (Litolff p9 oboe 268): a fermata
            continue
        if kl.startswith("slur2-"):
            out += ["slur-" + kl[6:]] * 2
        elif kl == "arc-to-next":
            out.append("slur-start")
        elif kl == "arc-from-prev":
            out.append("slur-stop")
        elif kl in ("slur?", "dyn?"):
            out.append(kl)
        elif kl.startswith("slur") or kl.startswith("stacc") or kl == "fermata" or k0 in F.DYNAMICS:
            out.append("staccato" if kl.startswith("stacc") else k0 if k0 in F.DYNAMICS else kl)
        elif kl == "hairpin-stop" or kl.endswith("-cont"):
            continue          # a hairpin's end, or one running on from the bar before: its start is scored there
        elif kl.startswith("rehearsal-"):
            out.append("rehearsal-" + k0[len("rehearsal-"):])
        elif "hairpin" in kl or kl in ("wedge-crescendo", "wedge-diminuendo"):
            out.append("hairpin-dim" if ("dim" in kl or "decresc" in kl) else "hairpin-cresc")
        elif F.clef_of(kl):
            sign, line = F.clef_of(kl)
            out.append("clef-" + {("C", 4): "tenor", ("C", 3): "alto", ("F", 4): "bass", ("G", 2): "treble"}.get((sign, line), kl))
        else:
            out.append(F.norm_mark(kl) or kl.rstrip("."))
    return out


def mark_kind(k: str) -> str:
    if k == "dyn?":
        return "dynamic"
    if k == "slur?":
        return "slur"
    if k in F.DYNAMICS:
        return "dynamic"
    if k == "fermata":
        return "fermata"
    if k.startswith("slur"):
        return "slur"
    if k.startswith("stacc"):
        return "staccato"
    if k.startswith("hairpin"):
        return "hairpin"
    if k.startswith("clef-"):
        return "clef"
    if k == F.FREE_TIME:
        return "meter"
    if k.startswith("grace-"):
        return "grace"
    if k == "tr" or k.startswith("trill-line"):
        return "trill"
    return "word"


CLEF_NAME = {("C", "4"): "tenor", ("C", "3"): "alto", ("F", "4"): "bass", ("G", "2"): "treble"}


def program_part_marks(root: ET.Element, part: Optional[str]) -> Dict[str, List[str]]:
    """Every mark the program wrote, per bar of one part, read off its file the way the truth names them:
    dynamics, words, fermatas (fill.program_marks), and here: every <slur> start/stop (one per slur number and
    onset, not one per chord note), a slur still open over a whole bar = slur-through, one staccato per event, each
    wedge's start (crescendo / diminuendo), and a clef change (a clef other than the one in force)."""
    p = [x for x in root.findall("part") if x.get("id") == part] if part else []
    if not p:
        return {}
    out: Dict[str, List[str]] = {}
    open_: set = set()
    clef_now = None
    div = 1
    for m in p[0].findall("measure"):
        d_ = m.find("attributes/divisions")
        if d_ is not None:
            div = int(d_.text)
        ks = [k for k, _ in F.program_marks(m, div)]
        slurs, stacc, t, last = set(), set(), 0, 0
        started_or_stopped = set()
        for el in m:
            if el.tag == "backup":
                t -= int(el.findtext("duration") or 0)
            elif el.tag == "forward":
                t += int(el.findtext("duration") or 0)
            elif el.tag == "attributes":
                for c in el.findall("clef"):
                    nm = CLEF_NAME.get((c.findtext("sign"), c.findtext("line")), "%s%s" % (c.findtext("sign"), c.findtext("line")))
                    if clef_now is not None and nm != clef_now:
                        ks.append("clef-" + nm)
                    clef_now = nm
            elif el.tag == "direction":
                for w in el.findall("direction-type/words"):
                    txt = (w.text or "").strip()
                    col = (w.get("color") or "").upper()
                    if col == "#D00000":
                        # the program's own UNREAD note, not a printed word: an arc it saw and could not bind is a
                        # slur it did not read; the rest (notes, ties, meter) are scored with the events
                        if txt.startswith("arc") or txt.startswith("slur"):
                            ks.append("slur?")
                        continue
                    if col == "#1F6FEB" and txt.lower().startswith("dyn"):
                        ks.append("dyn?")      # a dynamic seen and not named
                        continue
                    if txt and not F.norm_mark(txt):
                        ks.append(txt)
                for rh in el.findall("direction-type/rehearsal"):
                    ks.append("rehearsal-" + (rh.text or "").strip())
                for wd in el.findall("direction-type/wedge"):
                    if wd.get("type") in ("crescendo", "diminuendo"):
                        ks.append("hairpin-" + ("cresc" if wd.get("type") == "crescendo" else "dim"))
            elif el.tag == "note":
                on = last if el.find("chord") is not None else t
                for sl in el.findall("notations/slur"):
                    key = (sl.get("type"), sl.get("number") or "1", on)
                    if key not in slurs:
                        slurs.add(key)
                        started_or_stopped.add(key[1])
                        if sl.get("type") == "start":
                            ks.append("slur-start")
                            open_.add(key[1])
                        elif sl.get("type") == "stop":
                            ks.append("slur-stop")
                            open_.discard(key[1])
                if el.find("notations/articulations/staccato") is not None and on not in stacc:
                    stacc.add(on)
                    ks.append("staccato")
                if el.find("chord") is None:
                    last = t
                    t += int(el.findtext("duration") or 0)
        ks += ["slur-through"] * len([n for n in open_ if n not in started_or_stopped])
        out[m.get("number")] = canon(ks)
    return out


def score_marks(truth: List[str], got: List[str], place: str, out: Dict[str, Counter], wrong: list,
                kinds: Tuple[str, ...] = MARK_KINDS) -> None:
    """Marks in a bar, matched by what they are (not where): same mark = right; a different mark of the same kind
    (fff for ff, f for sf) = wrong; a mark the truth has and the reading lacks = unread; one the truth lacks = wrong."""
    for kind in kinds:
        tc = Counter(k for k in truth if mark_kind(k) == kind)
        gc = Counter(k for k in got if mark_kind(k) == kind)
        same = tc & gc
        out["mark:" + kind]["right"] += sum(same.values())
        tl, gl = list((tc - same).elements()), list((gc - same).elements())
        # a mark the reading saw and could not name ("dyn?", "slur?") stands against a truth mark as UNREAD, never
        # wrong; a leftover unnamed arc may be a tie (scored with the events) and counts nowhere
        unk = [g_ for g_ in gl if g_.endswith("?")]
        gl = [g_ for g_ in gl if not g_.endswith("?")]
        while unk and tl:
            unk.pop(0)
            out["mark:" + kind]["unread"] += 1
            tl.pop(0)
        for g_ in unk:
            if g_ == "dyn?":
                out["mark:" + kind]["wrong"] += 1
                wrong.append((place, kind, "an unnamed dynamic written, truth has none"))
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
    part_marks: Dict[str, Dict[str, List[str]]] = {}
    # clef changes are scored only on a page whose truth records them as marks (p2's answers predate clef marks:
    # its tenor clefs live in the notes of tiles 144 and 323)
    clef_judged = any(mark_kind(k) == "clef" for b_ in truth for k in canon([x for x, _ in F.parse_marks(b_.get("marks") or "")]))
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
            tmarks = canon([k for k, _ in F.parse_marks(b.get("marks") or "")])
            marks_judged = "marks" in (b.get("kinds_complete") or [])

            if name == "program":
                score_bar(tv, prog, place, out, wrong, string_staff=is_string_staff(t["staff_name"]))
                if t["part"] not in part_marks:
                    part_marks[t["part"]] = program_part_marks(root, t["part"])
                if marks_judged:
                    score_marks(tmarks, part_marks[t["part"]].get(str(xb), []), place, out, wrong,
                                MARK_KINDS if clef_judged else tuple(k for k in MARK_KINDS if k != "clef"))
                continue
            if marks_judged:
                score_marks(tmarks, canon([k for k, _ in F.parse_marks(filled[(pl["staff"], int(t["bar"]))].get("marks") or "")]),
                            place, out, wrong, MARK_KINDS if clef_judged else tuple(k for k in MARK_KINDS if k != "clef"))
            mine = F.parse_bar(filled[(pl["staff"], int(t["bar"]))]["events"])
            ev_right: dict = {}
            score_bar(tv, mine, place, out, wrong, ev_right, string_staff=is_string_staff(t["staff_name"]))
            # my additions: an event I added or changed is right when every one of its notes (or its rest) is right
            prov = F.provenance(mine, prog)
            tn, tr = items(tv)
            for v, pv in zip(mine, prov):
                for tt, e, src in zip(F.onsets(v), v, pv):
                    if src != "mine" or e.get("hidden"):    # a hidden spacer is not a mark on the page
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
