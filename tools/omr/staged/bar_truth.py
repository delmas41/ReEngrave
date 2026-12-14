"""ROADMAP 2.475 -- SEAN'S BAR TRUTH AS A STANDING CHECK, PITCH INCLUDED.

WHY (the cause). The replay of Sean's answers (`judged`, `judged_claims`, `judged_compare`) compares lengths, rests, "is it a note" and
arcs -- never pitch. So 2.453's landing put 24 Brahms p22 cello notes at the wrong pitch while every gate read "right->wrong 0" (2.467),
and the 12 naturals he confirmed on 2026-12-13 had no comparator. Sean answered whole BARS (pitches, lengths, rests, ties, slurs) on
Litolff p2, p3 and Brahms p1; that truth lived only on the 2.448 session's branch and its scorer matched a bar by NUMBER, which drifts
on the whole-movement file. This module scores an exported file against his bars BY PLACE and says what went right->wrong between two arms.

WHAT IT IS. The 2.448 scorer's logic (`benchmarks/bar-truth-2026-12/score.py`, `fill.py` on `origin/claude/bar-truth-2448-e2cf67`, Opus
session; the note grammar `parse_bar`, the bar scoring, `canon` / mark scoring are theirs, copied and credited, not edited there) with
three changes:
  * PLACE, not number. A written note carries `rg="glyph/<page>/<system>/<staff>/<cell>/<n>"` (the traced export, `lane_report.traced_export`;
    the night's `*-all.musicxml` and every lane arm's `.musicxml` keep it). A written bar is the part's measure whose notes carry one
    cell; it is Sean's bar when (page, system, staff, cell) agree. Nothing is matched by measure number. A measure none of whose notes
    has a glyph (padding, unread-bar gaps) has no place and is scored as unwritten there.
  * every outcome is an ITEM with a stable id (kind, place, key), the verdict (right / wrong / unread) and how the written mark was
    drawn (plain / blue / red), so two arms compare item by item: right->wrong, wrong->right, unwritten->wrong, right->gone.
  * a chord's tie is read note by note on the written side (the scorer read it per chord); `legacy_chord_tie=True` is the old reading.

KINDS. pitch, value, rest, extra (a note or rest written where Sean's bar has none), tie, slash (tremolo), and the marks the scorer scores
(slur, staccato, dynamic, word, hairpin, fermata, clef). Single-note answers (`benchmarks/brahms-pitch-moved-2026-12/answers.json`, the 12
naturals) are scored as kind `natural`: the note at that place sounds natural, matched by place and overlapping page box, never by the glyph
id alone (twins).

WHAT IT CANNOT SEE is printed with every report (`covered_lines`): the pages of Sean's truth that the file holds, the pages it does not,
the kinds a bar's answer does not sweep, and everything on every page he has not answered.

    python3 -m tools.omr.staged.bar_truth score FILE.musicxml --plate litolff [--page 2]
    python3 -m tools.omr.staged.bar_truth compare OFF.musicxml ON.musicxml --plate litolff [--json OUT]
    python3 -m tools.omr.staged.bar_truth naturals SYMBOLS.json            # the 12 naturals against an arm's written notes
    python3 -m tools.omr.staged.bar_truth refresh                          # re-copy the answered bars from the 2.448 session's branch
"""
from __future__ import annotations

import argparse
import collections
import copy
import json
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[3]
TRUTH_DIR = ROOT / "data" / "hand-truth" / "bars"
NATURALS_PATH = ROOT / "benchmarks" / "brahms-pitch-moved-2026-12" / "answers.json"
SESSION_BRANCH = "origin/claude/bar-truth-2448-e2cf67"
BLUE = "#1F6FEB"
RED = "#D00000"
EDITION_OF = {"litolff": "imslp984073", "brahms": "imslp317803"}
PLATE_OF_EDITION = {v: k for k, v in EDITION_OF.items()}

#: the kinds, in the order a report lists them
EVENT_KINDS = ("pitch", "value", "rest", "extra", "tie", "slash")
MARK_KINDS = ("dynamic", "word", "hairpin", "fermata", "slur", "staccato", "clef", "grace", "trill", "rehearsal")
ALL_KINDS = EVENT_KINDS + tuple("mark:" + k for k in MARK_KINDS) + ("natural",)

# ───────────────────────────── the note grammar (2.448 session's fill.py, copied) ─────────────────────────────

TYPES = {1: "whole", 2: "half", 4: "quarter", 8: "eighth", 16: "16th"}
STEP_ALT = {"": None, "#": 1, "b": -1, "n": 0, "x": 2, "bb": -2}
DYNAMICS = {"ppp", "pp", "p", "mp", "mf", "f", "ff", "fff", "sf", "sfz", "fz", "fp", "sfp", "rf", "rfz"}
CLEFS = {"tenor": ("C", 4), "alto": ("C", 3), "bass": ("F", 4), "treble": ("G", 2)}
CLEF_NAME = {("C", "4"): "tenor", ("C", "3"): "alto", ("F", "4"): "bass", ("G", "2"): "treble"}


def _pitch(tok: str) -> Tuple[str, int, int, bool]:
    m = re.fullmatch(r"([A-G])(bb|b|#|x|n)?(\d)", tok)
    if not m:
        raise ValueError("bad pitch %r" % tok)
    acc = m.group(2) or ""
    alt = STEP_ALT[acc]
    return m.group(1), int(m.group(3)), (alt if alt is not None else 0), acc == "n"


def pname(step: str, octave: int, alter: int) -> str:
    return "%s%s%d" % (step, {-2: "bb", -1: "b", 0: "", 1: "#", 2: "x"}[alter], octave)


def parse_bar(s: str) -> List[List[dict]]:
    """Sean's bar text -> voices of events. A pitch is spelled in full whatever the key (Eb5 is E-flat, E5 is E natural; 'n' is a natural
    the page prints); `R` a whole-bar rest; `r/8` a rest; `X/4~` tied on; `A4+C5~/4` only C5 tied; `/2*` a tremolo slash."""
    voices = []
    for vs in s.split("||"):
        evs = []
        for tok in vs.split():
            rep = 1
            m = re.fullmatch(r"(.+?)\*(\d+)", tok)
            if m:
                tok, rep = m.group(1), int(m.group(2))
            if tok == "R":
                evs.append(dict(rest=True, whole=True, pitches=[], dur_q=None, type="whole", dots=0, tie=False, trem=False))
                continue
            m = re.fullmatch(r"(.+)/(\d+)(\.*)(~?)(\**)", tok)
            if not m:
                raise ValueError("bad event %r in %r" % (tok, s))
            body, d, dots, tie, trem = m.group(1), int(m.group(2)), len(m.group(3)), bool(m.group(4)), len(m.group(5))
            q = 4.0 / d * (1.5 if dots == 1 else 1.75 if dots == 2 else 1.0)
            if body in ("r", "s"):     # s: a spacer -- the voice holds the time and nothing is printed
                ev = dict(rest=True, whole=False, pitches=[], dur_q=q, type=TYPES[d], dots=dots, tie=False, trem=False,
                          hidden=body == "s")
            else:
                ps = []
                for p in body.split("+"):
                    ptie = p.endswith("~")
                    step, octv, alt, nat = _pitch(p.rstrip("~"))
                    ps.append(dict(step=step, octave=octv, alter=alt, natural=nat, tie=tie or ptie))
                ev = dict(rest=False, whole=False, pitches=ps, dur_q=q, type=TYPES[d], dots=dots,
                          tie=any(p["tie"] for p in ps), trem=trem)
            for _ in range(rep):
                evs.append(copy.deepcopy(ev))
        voices.append(evs)
    return voices


def onsets(v: List[dict]) -> List[float]:
    t, out = 0.0, []
    for e in v:
        out.append(t)
        t += e["dur_q"] or 0.0
    return out


def ptied(p: dict, e: dict) -> bool:
    """Is this note of the event tied on? A chord tied whole ('A4+C5/4~') ties every note; 'A4+C5~/4' only C5."""
    return bool(p.get("tie", e["tie"]))


def parse_marks(s: str) -> List[Tuple[str, Optional[float]]]:
    """'p@0.5 cresc.@0.5 fermata@1' -> [(mark, onset)]; a mark with no @ has no onset."""
    out = []
    for tok in (s or "").split():
        if "@" in tok:
            k, t = tok.rsplit("@", 1)
            out.append((k, float(t)))
        else:
            out.append((tok, None))
    return out


def norm_mark(w: str) -> Optional[str]:
    w = (w or "").strip().lower().replace("é", "e")
    if w in DYNAMICS:
        return w
    if w.startswith("cresc"):
        return "cresc."
    if w.startswith("dim"):
        return "dim."
    return None


def clef_of(k: str):
    k = (k or "").lower()
    if "clef" not in k:
        return None
    for nm, v in CLEFS.items():
        if nm in k:
            return v
    return None


def _type_q(t: str, dots: int) -> float:
    base = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25, "32nd": 0.125}.get(t, 0.0)
    return base * (1.5 if dots == 1 else 1.75 if dots == 2 else 1.0)


# ───────────────────────────── reading a written file by place ─────────────────────────────

def flag_of(el: ET.Element) -> str:
    """How the written mark is drawn: `blue` (GUESSED: the blue colour or a guess label), `red` (UNREAD), else `plain`."""
    col = (el.get("color") or "").upper()
    if col == BLUE.upper() or any((o.text or "").startswith("reengrave:guessed") for o in el.iter("other-notation")):
        return "blue"
    if col == RED.upper():
        return "red"
    return "plain"


def _strokes(el: ET.Element) -> int:
    """ROADMAP 2.485 round 2 (SLASH): the strokes of a single-note tremolo the file wrote (`<tremolo type="single">3</tremolo>`; 2.458), 0 if
    none. The count is the mark: a truth of one stroke against two written is WRONG, not right. (A two-note tremolo, `start`/`stop`, is not
    a slash on one stem and is not read here.)"""
    for t in el.findall("notations/ornaments/tremolo"):
        if (t.get("type") or "single") == "single":
            try:
                return max(1, int((t.text or "1").strip()))
            except ValueError:
                return 1
    return 0


def _hidden_event(q: Optional[float]) -> dict:
    """A voice's time that nothing is printed over: an invisible note (`print-object="no"`) or a `<forward>`. It keeps its time and is never
    scored (a rest that holds the time and prints nothing: `_items_of` skips it, as it skips Sean's spacer `s`)."""
    return dict(rest=True, whole=False, hidden=True, pitches=[], flag="plain", dur_q=q, type=None, dots=0, tie=False, trem=False)


def _divisions_of(m: ET.Element, divisions: Optional[int]) -> Optional[float]:
    """The bar's divisions per quarter: the part's running `<divisions>`, else read off the first typed note of the bar."""
    d_ = m.find("attributes/divisions")
    if d_ is not None:
        return float(d_.text)
    if divisions:
        return float(divisions)
    for el in m:
        if el.tag == "note" and el.findtext("duration") and el.findtext("type") and el.find("chord") is None:
            q = _type_q(el.findtext("type"), len(el.findall("dot")))
            if q:
                return float(el.findtext("duration")) / q
    return None


def written_events(m: ET.Element, legacy_chord_tie: bool = False, divisions: Optional[int] = None) -> List[List[dict]]:
    """The written bar as events per voice (written value from `<type>`, as Sean reads the page); each pitch carries its own tie
    (`<tie type="start"/>` on its note) and its draw flag. ROADMAP 2.485 (TIME): an invisible note (`print-object="no"`) and a `<forward>`
    keep their time in their voice and are never scored as written notes, so what follows them in the voice keeps its own onset. Before,
    they were skipped and the rest of that voice slid by their length (scored as an extra note and an unread one)."""
    voices: Dict[str, List[dict]] = {}
    div = _divisions_of(m, divisions)
    cur = "1"
    for el in m:
        if el.tag == "forward":
            v = el.findtext("voice") or cur
            dur = el.findtext("duration")
            if div and dur:
                voices.setdefault(v, []).append(_hidden_event(float(dur) / div))
            continue
        if el.tag != "note":
            continue
        v = el.findtext("voice") or "1"
        cur = v
        if el.get("print-object") == "no":
            if el.find("chord") is not None:
                continue            # another head of an invisible chord: its time was kept with the first
            if el.find("rest") is not None and el.find("rest").get("measure") == "yes":
                q = float(el.findtext("duration")) / div if div and el.findtext("duration") else None
            else:
                q = _type_q(el.findtext("type") or "", len(el.findall("dot"))) or (
                    float(el.findtext("duration")) / div if div and el.findtext("duration") else 0.0)
            voices.setdefault(v, []).append(_hidden_event(q))
            continue
        fl = flag_of(el)
        trem = _strokes(el)
        r = el.find("rest")
        if r is not None:
            whole = r.get("measure") == "yes"
            voices.setdefault(v, []).append(dict(rest=True, whole=whole, pitches=[], flag=fl,
                                                 dur_q=None if whole else _type_q(el.findtext("type") or "", len(el.findall("dot"))),
                                                 type=el.findtext("type"), dots=len(el.findall("dot")), tie=False, trem=False))
            continue
        p = el.find("pitch")
        if p is None:
            continue
        tie = any(t.get("type") == "start" for t in el.findall("tie"))
        pit = dict(step=p.findtext("step"), octave=int(p.findtext("octave")), alter=int(float(p.findtext("alter") or 0)),
                   natural=False, flag=fl)
        if not legacy_chord_tie:
            pit["tie"] = tie
        last = voices.get(v) and voices[v][-1]
        if el.find("chord") is not None and last:
            if last.get("hidden"):      # a visible head on an invisible one's time: it takes that time
                last.update(rest=False, hidden=False, pitches=[pit], flag=fl, type=el.findtext("type"), dots=len(el.findall("dot")), tie=tie)
                last["dur_q"] = _type_q(el.findtext("type") or "", len(el.findall("dot"))) or last["dur_q"]
                continue
            last["pitches"].append(pit)
            last["tie"] = last["tie"] or tie
            last["trem"] = max(last.get("trem") or 0, trem)
            continue
        voices.setdefault(v, []).append(dict(rest=False, whole=False, pitches=[pit], flag=fl,
                                             dur_q=_type_q(el.findtext("type") or "", len(el.findall("dot"))),
                                             type=el.findtext("type"), dots=len(el.findall("dot")), tie=tie, trem=trem))
    return [voices[k] for k in sorted(voices)]


#: ROADMAP 2.485 (SEEN). Every way the exporter marks a bar red -- `export.UNREAD_BAR_MARK_COLOR` on a `<words>` direction (a bar that
#: "does not add up", `unread`, `unread note`, `clef?`, `key?`, `meter?`, an arc or slur it could not place, `unread text`) or on a
#: `<bracket>` (an unread arc's span). The mark is read from THIS part's own measure only (never another staff's bar, never a
#: neighbouring bar). A note's own red is the case's `red`; a bar mark is what makes a plain note's error "in a marked bar".
def red_marks_of(m: ET.Element) -> List[str]:
    out = []
    for el in m.iter():
        if el.tag in ("words", "bracket") and (el.get("color") or "").upper() == RED.upper():
            out.append(((el.text or "").strip() if el.tag == "words" else "bracket") or "?")
    return out


def _items_of(voices: List[List[dict]]) -> Tuple[list, list]:
    """(notes, rests) of a bar. notes: (onset, pitch, value_q, tied, slash, flag); rests: (onset, value_q or 'bar', flag). Two voices on
    ONE head (a2: same pitch, onset, value) are one note on the page, and two voices' identical rests one rest."""
    notes, rests = [], []
    seen_n, seen_r = set(), set()
    for v in voices:
        for t, e in zip(onsets(v), v):
            t = round(t, 4)
            if e["rest"] and e.get("hidden"):
                continue
            if e["rest"]:
                r = (t, "bar" if e["whole"] else e["dur_q"])
                if r not in seen_r:
                    seen_r.add(r)
                    rests.append(r + (e.get("flag", "plain"),))
                continue
            for p in e["pitches"]:
                nm = pname(p["step"], p["octave"], p["alter"])
                k = (t, nm, e["dur_q"])
                if k in seen_n:
                    continue
                seen_n.add(k)
                notes.append((t, nm, e["dur_q"], ptied(p, e), e.get("trem", False), p.get("flag", e.get("flag", "plain"))))
    return notes, rests


def _program_marks(m: ET.Element, divisions: int) -> List[Tuple[str, float]]:
    """Dynamics, cresc./dim. words and fermatas the file wrote in a bar, at their onsets (quarters)."""
    out = []
    t = 0
    last_onset = 0
    for el in m:
        if el.tag == "backup":
            t -= int(el.findtext("duration") or 0)
        elif el.tag == "forward":
            t += int(el.findtext("duration") or 0)
        elif el.tag == "direction":
            for d in el.findall("direction-type/dynamics/*"):
                k = norm_mark(d.tag)
                if k:
                    out.append((k, round(t / divisions, 4)))
            k = norm_mark(el.findtext("direction-type/words") or "")
            if k:
                out.append((k, round(t / divisions, 4)))
        elif el.tag == "note":
            onset = last_onset if el.find("chord") is not None else t
            if el.find("notations/fermata") is not None and el.find("chord") is None:
                out.append(("fermata", round(onset / divisions, 4)))
            if el.find("chord") is None:
                last_onset = t
                t += int(el.findtext("duration") or 0)
    return sorted(set(out), key=lambda x: (x[1], x[0]))


def canon(marks: List[str]) -> List[str]:
    """One spelling for every mark, the same for the truth and the written file (2.448's `canon`): slur2-x is two slurs; arc-to-next /
    arc-from-prev are a slur leaving / entering; hairpins and clef changes by kind; words lower case without a final stop."""
    out = []
    for k in marks:
        k0 = (k or "").strip()
        kl = k0.lower()
        if kl.startswith("key="):
            continue
        if kl.startswith("slur2-"):
            out += ["slur-" + kl[6:]] * 2
        elif kl == "arc-to-next":
            out.append("slur-start")
        elif kl == "arc-from-prev":
            out.append("slur-stop")
        elif kl in ("slur?", "dyn?"):
            out.append(kl)
        elif kl.startswith("slur") or kl.startswith("stacc") or kl == "fermata" or k0 in DYNAMICS:
            out.append("staccato" if kl.startswith("stacc") else k0 if k0 in DYNAMICS else kl)
        elif kl == "hairpin-stop" or kl.endswith("-cont"):
            continue
        elif kl.startswith("rehearsal-"):
            out.append("rehearsal-" + k0[len("rehearsal-"):])
        elif "hairpin" in kl or kl in ("wedge-crescendo", "wedge-diminuendo"):
            out.append("hairpin-dim" if ("dim" in kl or "decresc" in kl) else "hairpin-cresc")
        elif clef_of(kl):
            out.append("clef-" + {("C", 4): "tenor", ("C", 3): "alto", ("F", 4): "bass", ("G", 2): "treble"}.get(clef_of(kl), kl))
        else:
            out.append(norm_mark(kl) or kl.rstrip("."))
    return out


def mark_kind(k: str) -> str:
    if k == "dyn?":
        return "dynamic"
    if k == "slur?":
        return "slur"
    if k in DYNAMICS:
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
    # ROADMAP 2.485 round 2 (KIND): the truth session's own spellings -- `grace-<pitch>` (a grace note), `tr` (a trill), `rehearsal-<letter>`.
    # The program has no reader for the first two: they are counted as what they are, so "words unread" counts words. The solo `1.` stays a
    # word: the truth session lists it with the printed words above the staff (`fill.py` WORDS_ABOVE).
    if k.startswith("grace-"):
        return "grace"
    if k == "tr":
        return "trill"
    if k.startswith("rehearsal-"):
        return "rehearsal"
    return "word"


def part_marks(part: ET.Element) -> List[List[str]]:
    """Every mark the file wrote, per bar of one part IN ORDER (a list aligned with the part's measures), spelled as the truth names
    them: dynamics, words, fermatas, each `<slur>` start/stop (one per slur number and onset), a slur still open over a whole bar =
    slur-through, one staccato per event, each wedge's start, a clef change. (2.448 `program_part_marks`, keyed by position, not number.)"""
    out: List[List[str]] = []
    open_: set = set()
    clef_now = None
    div = 1
    for m in part.findall("measure"):
        d_ = m.find("attributes/divisions")
        if d_ is not None:
            div = int(d_.text)
        ks = [k for k, _ in _program_marks(m, div)]
        slurs, stacc, t, last = set(), set(), 0, 0
        touched = set()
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
                    if col == RED.upper():
                        if txt.startswith("arc") or txt.startswith("slur"):
                            ks.append("slur?")
                        continue
                    if col == BLUE.upper() and txt.lower().startswith("dyn"):
                        ks.append("dyn?")
                        continue
                    if txt and not norm_mark(txt):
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
                        touched.add(key[1])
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
        ks += ["slur-through"] * len([n for n in open_ if n not in touched])
        out.append(canon(ks))
    return out


def part_mark_flags(part: ET.Element) -> List[Dict[str, str]]:
    """ROADMAP 2.485 round 2 (BLUE AS PLAIN): per bar of one part, the marks the file wrote BLUE (a GUESSED word: `<words color=blue>` with its
    `reengrave:guessed` label -- the only mark the exporter draws blue; slurs, ties, staccato and wedges carry no colour), spelled as
    `part_marks` spells them. `score_marks` read a mark as plain whatever its colour (a guessed `a pizz.` was counted hidden)."""
    out: List[Dict[str, str]] = []
    for m in part.findall("measure"):
        fl: Dict[str, str] = {}
        for d in m.findall("direction"):
            for w in d.findall("direction-type/words"):
                if (w.get("color") or "").upper() != BLUE.upper():
                    continue
                txt = (w.text or "").strip()
                if txt.lower().startswith("dyn"):
                    fl["dyn?"] = "blue"
                elif txt:
                    fl[canon([txt])[0]] = "blue"
        out.append(fl)
    return out


_RG = re.compile(r"glyph/(-?\d+)/(\d+)/(\d+)/(\d+)/")


def cell_of_rg(rg: Optional[str]) -> Optional[Tuple[int, int, int, int]]:
    """`glyph/<page>/<system>/<staff>/<cell>/<n>` -> (page, system, staff, cell): the written note's own place on the page."""
    m = _RG.match(rg or "")
    return tuple(int(x) for x in m.groups()) if m else None


class Written:
    """A written file read by place: `bars[(page, system, staff, cell)]` = {voices, marks, part, notes}; `pages` = every page any note of
    the file is stamped with (a truth page the file does not hold is NOT COVERED, never "unread"); `unplaced` = measures left with no
    place; `filled` = measures with no glyph of their own (padding, an unread bar) placed by their part's sequence between two glyph-placed
    neighbours that agree (see `_fill_gaps`)."""

    def __init__(self) -> None:
        self.bars: Dict[Tuple[int, int, int, int], dict] = {}
        self.pages: set = set()
        self.unplaced = 0
        self.filled = 0
        self.measures = 0
        self.multi_cell = 0


def _next_cell(c, ncells, nsys, pages):
    """The (page, system, cell) after `c` in reading order: the next bar of the system, else the next system's first bar, else the next
    page's; None where the file holds no such page."""
    p, s, k = c
    if k + 1 < ncells.get((p, s), 0):
        return (p, s, k + 1)
    if s + 1 < nsys.get(p, 0):
        return (p, s + 1, 0)
    if p + 1 in pages:
        return (p + 1, 0, 0)
    return None


def _prev_cell(c, ncells, nsys, pages):
    p, s, k = c
    if k > 0:
        return (p, s, k - 1)
    if s > 0:
        return (p, s - 1, ncells.get((p, s - 1), 0) - 1) if ncells.get((p, s - 1)) else None
    if p - 1 in pages and nsys.get(p - 1):
        return (p - 1, nsys[p - 1] - 1, ncells.get((p - 1, nsys[p - 1] - 1), 0) - 1)
    return None


def _fill_gaps(seq: List[Optional[Tuple[int, int, int, int]]], ncells, nsys, pages) -> List[Optional[Tuple[int, int, int, int]]]:
    """A part's measures in order, each with its glyph-placed cell (page, system, staff, cell) or None. A run of None between two placed
    neighbours is given the bars that run through the system from the first neighbour to the second (every staff of a system holds the
    same bars: `ncells`) -- ONLY when that walk arrives at the second neighbour with exactly the run's length; else the run stays
    unplaced. A run at the part's start or end is walked from its one neighbour and must stay inside the file's pages. A bar's staff index
    is its neighbour's in the same system (the later neighbour's after a system break)."""
    out = list(seq)
    n = len(seq)
    i = 0
    while i < n:
        if seq[i] is not None:
            i += 1
            continue
        j = i
        while j < n and seq[j] is None:
            j += 1
        prev = seq[i - 1] if i > 0 else None
        nxt = seq[j] if j < n else None
        run = j - i
        cells: List[Tuple[int, int, int]] = []
        if prev is not None:
            c = prev[:2] + prev[3:]
            for _ in range(run):
                c = _next_cell(c, ncells, nsys, pages)
                if c is None:
                    break
                cells.append(c)
            if len(cells) == run and nxt is not None and _next_cell(cells[-1] if cells else prev[:2] + prev[3:], ncells, nsys, pages) != nxt[:2] + nxt[3:]:
                cells = []
        elif nxt is not None:
            c = nxt[:2] + nxt[3:]
            for _ in range(run):
                c = _prev_cell(c, ncells, nsys, pages)
                if c is None:
                    break
                cells.insert(0, c)
        if len(cells) == run:
            for k, (pg, sy, ce) in enumerate(cells):
                if prev is not None and (pg, sy) == prev[:2]:
                    st = prev[2]
                elif nxt is not None:
                    st = nxt[2]
                else:
                    st = prev[2]
                out[i + k] = (pg, sy, st, ce)
        i = j
    return out


def read_written(xml: str, legacy_chord_tie: bool = False) -> Written:
    root = ET.fromstring(xml)
    w = Written()
    parts = []
    ncells: Dict[Tuple[int, int], int] = {}
    nsys: Dict[int, int] = {}
    for part in root.findall("part"):
        marks = part_marks(part)
        mflags = part_mark_flags(part)
        ms = part.findall("measure")
        seq: List[Optional[Tuple[int, int, int, int]]] = []
        for m in ms:
            w.measures += 1
            cells: Counter = Counter()
            for el in m.iter("note"):
                c = cell_of_rg(el.get("rg"))
                if c:
                    cells[c] += 1
                    w.pages.add(c[0])
            if len(cells) > 1:
                w.multi_cell += 1
            cell = cells.most_common(1)[0][0] if cells else None
            if cell:
                ncells[cell[:2]] = max(ncells.get(cell[:2], 0), cell[3] + 1)
                nsys[cell[0]] = max(nsys.get(cell[0], 0), cell[1] + 1)
            seq.append(cell)
        parts.append((part, ms, marks, seq, mflags))
    for part, ms, marks, seq, mflags in parts:
        full = _fill_gaps(seq, ncells, nsys, w.pages)
        div_now: Optional[int] = None
        for mi, m in enumerate(ms):
            d_ = m.find("attributes/divisions")
            if d_ is not None:
                div_now = int(d_.text)
            cell = full[mi]
            if cell is None:
                w.unplaced += 1
                continue
            if seq[mi] is None:
                w.filled += 1
            voices = written_events(m, legacy_chord_tie, div_now)
            # two parts' measures can carry one cell (a part the system does not hold is padded with a rest stamped from a neighbouring
            # staff): the bar is the one with the most stamped PITCHED notes of this cell, then the most stamped marks of it, then events
            stamped = [e for e in m.iter("note") if cell_of_rg(e.get("rg")) is not None and cell_of_rg(e.get("rg")) == cell]
            rank = (sum(1 for e in stamped if e.find("pitch") is not None), len(stamped), sum(len(v) for v in voices))
            keep = w.bars.get(cell)
            if keep is None or rank > keep["rank"]:
                w.bars[cell] = dict(voices=voices, marks=marks[mi], part=part.get("id"), rank=rank, number=m.get("number"), filled=seq[mi] is None,
                                    red_marks=red_marks_of(m), mark_flags=mflags[mi])
    return w


# ───────────────────────────── Sean's answered bars ─────────────────────────────

def is_string_staff(name: str) -> bool:
    return bool(re.match(r"(violin|viola|cello|contrabass(?!oon)|kontrabass(?!fagott)|basso\b)", (name or "").strip(), re.I))


def load_truth(plate: Optional[str] = None, truth_dir: Optional[pathlib.Path] = None) -> Dict[Tuple[str, int], List[dict]]:
    """{(plate, pdf page index): [answered bar]} from `data/hand-truth/bars/<edition>/<page>.json`. A bar: place (system, staff, cell, bar,
    staff_name, cell_box_page_px), events (his text), marks, kinds_complete."""
    out: Dict[Tuple[str, int], List[dict]] = {}
    d = truth_dir or TRUTH_DIR
    for f in sorted(d.glob("*/*.json")):
        j = json.loads(f.read_text())
        pl = j.get("plate") or PLATE_OF_EDITION.get(f.parent.name)
        if plate and pl != plate:
            continue
        out[(pl, int(j["pdf_page_index"]))] = j["bars"]
    return out


def _item(kind: str, page: int, pl: dict, sub: str, verdict: str, flag: Optional[str], truth: str, got: str, bar: str) -> dict:
    return dict(kind=kind, page=page, system=pl["system"], staff=pl["staff"], cell=pl["cell"], sub=sub, verdict=verdict, flag=flag,
                truth=truth, got=got, where="%s bar %s" % (pl.get("staff_name"), bar))


def score_bar(truth: List[List[dict]], got: List[List[dict]], page: int, pl: dict, string_staff: bool, out: List[dict]) -> None:
    """The 2.448 scorer's bar matching (notes by onset + pitch, then by onset alone; rests; what is left is extra), each outcome an item."""
    bar = pl.get("bar")
    tn, tr = _items_of(truth)
    longest: Dict[float, float] = {}
    for (t, p, q, *_r) in tn:
        longest[t] = max(longest.get(t, 0), q)
    gn, gr = _items_of(got)
    gn_left, gr_left = list(gn), list(gr)

    def add(kind, sub, verdict, flag, tru, gt):
        out.append(_item(kind, page, pl, sub, verdict, flag, tru, gt, bar))

    for (t, p, q, tie, sl, _) in tn:
        sub = "beat %g %s" % (t, p)
        same = [g for g in gn_left if g[0] == t and g[1] == p]
        if same:
            g = same[0]
            gn_left.remove(g)
            chord_ok = string_staff and q < g[2] == longest.get(t)
            add("pitch", sub, "right", g[5], p, g[1])
            if g[2] == q or chord_ok:
                add("value", sub, "right", g[5], "%g" % q, "%g" % g[2])
            else:
                add("value", sub, "wrong", g[5], "%g" % q, "%g" % g[2])
            if tie or g[3]:
                add("tie", sub, "right" if tie == g[3] else "wrong", g[5], "tied" if tie else "not tied", "tied" if g[3] else "not tied")
            if sl:
                ts, ws = int(sl), int(g[4] or 0)      # strokes: Sean's `*` count against the file's `<tremolo>`
                add("slash", sub, "right" if ws == ts else "wrong" if ws else "unread", g[5] if ws else None,
                    "%d stroke%s" % (ts, "" if ts == 1 else "s"), ("%d stroke%s" % (ws, "" if ws == 1 else "s")) if ws else "")
            continue
        other = [g for g in gn_left if g[0] == t]
        if other:
            g = other[0]
            gn_left.remove(g)
            add("pitch", sub, "wrong", g[5], p, g[1])
            add("value", sub, "right" if g[2] == q else "wrong", g[5], "%g" % q, "%g" % g[2])
        else:
            rest_there = [r for r in gr_left if r[0] == t]
            if rest_there:
                gr_left.remove(rest_there[0])
                add("pitch", sub, "wrong", rest_there[0][2], p, "a rest")
            else:
                add("pitch", sub, "unread", None, p, "")
                add("value", sub, "unread", None, "%g" % q, "")
        if tie:
            add("tie", sub, "unread", None, "tied", "")
        if sl:
            add("slash", sub, "unread", None, "slash", "")
    for (t, q) in [(x[0], x[1]) for x in tr]:
        sub = "beat %g rest" % t
        same = [r for r in gr_left if r[0] == t]
        if same:
            r = same[0]
            gr_left.remove(r)
            add("rest", sub, "right" if r[1] == q else "wrong", r[2], "%s" % q, "%s" % r[1])
            continue
        note_there = [g for g in gn_left if g[0] == t]
        if note_there:
            for g in note_there:
                gn_left.remove(g)
            add("rest", sub, "wrong", note_there[0][5], "a rest", "+".join(g[1] for g in note_there))
        else:
            add("rest", sub, "unread", None, "a rest", "")
    for g in gn_left:
        add("extra", "beat %g %s" % (g[0], g[1]), "wrong", g[5], "none", g[1])
    for r in gr_left:
        add("extra", "beat %g rest" % r[0], "wrong", r[2], "none", "rest")


def score_marks(truth: List[str], got: List[str], page: int, pl: dict, out: List[dict], kinds: Sequence[str],
                flags: Optional[Dict[str, str]] = None) -> None:
    """Marks in a bar, matched by what they are (2.448): same mark = right; another mark of the same kind (fff for ff) = wrong; a truth mark
    the file lacks = unread; one the truth lacks = wrong. A mark the file saw and could not name stands as unread, never wrong."""
    bar = pl.get("bar")
    flags = flags or {}
    for kind in kinds:
        tc = Counter(k for k in truth if mark_kind(k) == kind)
        gc = Counter(k for k in got if mark_kind(k) == kind)
        same = tc & gc
        for name, n in sorted(same.items()):
            for i in range(n):
                out.append(_item("mark:" + kind, page, pl, "%s #%d" % (name, i), "right", flags.get(name, "plain"), name, name, bar))
        tl, gl = sorted((tc - same).elements()), sorted((gc - same).elements())
        unk = [g_ for g_ in gl if g_.endswith("?")]
        gl = [g_ for g_ in gl if not g_.endswith("?")]
        seen: Counter = Counter()

        def sub_of(name, side):
            seen[(name, side)] += 1
            return "%s #%d" % (name, same.get(name, 0) + seen[(name, side)] - 1)

        while unk and tl:
            unk.pop(0)
            t_ = tl.pop(0)
            out.append(_item("mark:" + kind, page, pl, sub_of(t_, "t"), "unread", None, t_, "", bar))
        for g_ in unk:
            if g_ == "dyn?":
                out.append(_item("mark:" + kind, page, pl, "unnamed dynamic", "wrong", "blue", "none", "an unnamed dynamic", bar))
        while tl and gl:
            t_, g_ = tl.pop(0), gl.pop(0)
            out.append(_item("mark:" + kind, page, pl, sub_of(t_, "t"), "wrong", flags.get(g_, "plain"), t_, g_, bar))
        for t_ in tl:
            out.append(_item("mark:" + kind, page, pl, sub_of(t_, "t"), "unread", None, t_, "", bar))
        for g_ in gl:
            out.append(_item("mark:" + kind, page, pl, "extra " + sub_of(g_, "g"), "wrong", flags.get(g_, "plain"), "none", g_, bar))


SEEN = ("hidden", "marked", "blue", "red")      # what Sean can SEE of a wrong or unwritten case, hidden first


def seen_of(verdict: str, flag: Optional[str], bar_marks: Sequence[str]) -> Optional[str]:
    """ROADMAP 2.485. What Sean can see of a case that is not right: the NOTE's own colour first (red, blue), else whether this part's own
    bar carries a red mark (`marked`), else `hidden` (written plain in a bar with no red mark, or nothing written in one). A right case has
    no `seen`."""
    if verdict == "right":
        return None
    if flag == "red":
        return "red"
    if flag == "blue":
        return "blue"
    return "marked" if bar_marks else "hidden"


def _stamp(items: List[dict], n0: int, bar_marks: Sequence[str]) -> None:
    for it in items[n0:]:
        it["seen"] = seen_of(it["verdict"], it["flag"], bar_marks)
        it["bar_marked"] = bool(bar_marks)
        it["bar_marks"] = sorted(set(bar_marks))


def score_file(xml: str, plate: str, pages: Optional[Iterable[int]] = None, truth: Optional[Dict[Tuple[str, int], List[dict]]] = None,
               legacy_chord_tie: bool = False) -> Dict[str, Any]:
    """Score one written file against Sean's answered bars of `plate` (the pages he answered, or `pages`). Returns {items, covered,
    not_covered, bars, unplaced}: a truth page the file holds no note of is `not_covered` and gets no items."""
    truth = load_truth(plate) if truth is None else truth
    w = read_written(xml, legacy_chord_tie)
    items: List[dict] = []
    covered, not_covered, bars = [], [], {}
    for (pl_, page), tbars in sorted(truth.items()):
        if pl_ != plate or (pages is not None and page not in set(pages)):
            continue
        if page not in w.pages:
            not_covered.append(page)
            continue
        covered.append(page)
        clef_judged = any(mark_kind(k) == "clef" for b_ in tbars for k in canon([x for x, _ in parse_marks(b_.get("marks") or "")]))
        mk = MARK_KINDS if clef_judged else tuple(k for k in MARK_KINDS if k != "clef")
        n_found = 0
        for b in tbars:
            pl = b["place"]
            got = w.bars.get((page, pl["system"], pl["staff"], pl["cell"]))
            n_found += got is not None
            n0 = len(items)
            score_bar(parse_bar(b["events"]), got["voices"] if got else [], page, pl, is_string_staff(pl.get("staff_name")), items)
            if "marks" in (b.get("kinds_complete") or []):
                score_marks(canon([k for k, _ in parse_marks(b.get("marks") or "")]), got["marks"] if got else [], page, pl, items, mk,
                            got["mark_flags"] if got else None)
            _stamp(items, n0, got["red_marks"] if got else [])
        bars[page] = dict(answered=len(tbars), found=n_found)
    return dict(plate=plate, items=items, covered=covered, not_covered=not_covered, bars=bars, unplaced=w.unplaced, measures=w.measures,
                multi_cell=w.multi_cell)


# ───────────────────────────── the single-note answers (Sean's 12 naturals) ─────────────────────────────

def parse_host_pitch(p: Optional[str]) -> Optional[Tuple[str, int, int]]:
    """`lane_report.parse_symbols` spells a pitch step + alter + octave: `E5` (alter 0), `E-15` (E flat 5), `B14` (B sharp 4)."""
    if not p or not re.fullmatch(r"[A-G](-?\d+)?\d", p):
        return None
    rest = p[1:]
    return p[0], int(rest[-1]), int(rest[:-1] or 0)


def _iou(a: Sequence[float], b: Sequence[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def load_naturals(path: Optional[pathlib.Path] = None) -> List[dict]:
    j = json.loads((path or NATURALS_PATH).read_text())
    return [dict(t, said=j.get("answer_verbatim"), asked=j.get("asked"), date=j.get("date")) for t in j["tiles"]]


def score_naturals(hosts: Sequence[dict], plate: str, answers: Optional[Sequence[dict]] = None, pages: Optional[Iterable[int]] = None,
                   min_iou: float = 0.25) -> Dict[str, Any]:
    """Each answered tile: "the note at this place sounds natural". The note is found BY PLACE -- a written note whose own glyph cell is the
    answer's cell and whose page box overlaps the answer's box (or, failing a cell, any note whose box overlaps it) -- never by the glyph id
    alone (twins). right = the written note's alter is 0; wrong = it is sharp / flat (plain or blue); unread = nothing written there.
    `hosts`: `lane_report.parse_symbols` hosts (an arm's `symbols.json` hosts) with page, box, pitch, rg, blue."""
    answers = load_naturals() if answers is None else answers
    pset = None if pages is None else set(pages)
    held = {h["page"] for h in hosts if h.get("page") is not None}
    items, not_covered = [], []
    for a in answers:
        if a.get("plate") != plate:
            continue
        if pset is not None and a["page"] not in pset:
            continue
        if a["page"] not in held:
            not_covered.append(a["tile"])
            continue
        acell = cell_of_rg(a["rg"])
        cand = []
        for h in hosts:
            if h.get("kind") != "note" or h.get("page") != a["page"] or not h.get("box"):
                continue
            iou = _iou(h["box"], a["box"])
            if iou < min_iou:
                continue
            same_cell = cell_of_rg(h.get("rg")) == acell
            cand.append((same_cell, iou, h))
        cand.sort(key=lambda x: (x[0], x[1]), reverse=True)
        want = a.get("truth_accidental", "natural")
        pl = dict(system=acell[1], staff=acell[2], cell=acell[3], staff_name="staff %d" % acell[2], bar="tile %s" % a["tile"])
        if not cand:
            items.append(_item("natural", a["page"], pl, "tile %s" % a["tile"], "unread", None, want, "", "tile %s" % a["tile"]))
            continue
        h = cand[0][2]
        pp = parse_host_pitch(h.get("pitch"))
        sounds = None if pp is None else {0: "natural", 1: "sharp", -1: "flat", 2: "double sharp", -2: "double flat"}.get(pp[2], "alter %d" % pp[2])
        verdict = "right" if sounds == want else "wrong"
        items.append(_item("natural", a["page"], pl, "tile %s" % a["tile"], verdict, "blue" if h.get("blue") else "plain", want,
                           "%s (%s)" % (h.get("pitch"), sounds), "tile %s" % a["tile"]))
    return dict(plate=plate, items=items, not_covered=not_covered, said=(answers[0].get("said") if answers else None))


# ───────────────────────────── two arms ─────────────────────────────

def _key(it: dict) -> tuple:
    return (it["kind"], it["page"], it["system"], it["staff"], it["cell"], it["sub"])


def transition(a: Optional[str], b: Optional[str]) -> str:
    """a, b in {right, wrong, unread, None (an extra that is not there)}."""
    a = a or "right"
    b = b or "right"
    if a == b:
        return "wrong->wrong" if a == "wrong" else "same"
    return {("right", "wrong"): "right->wrong", ("wrong", "right"): "wrong->right", ("unread", "wrong"): "unwritten->wrong",
            ("right", "unread"): "right->gone", ("wrong", "unread"): "wrong->gone", ("unread", "right"): "unwritten->right"}[(a, b)]


MOVES = ("right->wrong", "wrong->right", "unwritten->wrong", "right->gone", "wrong->gone", "unwritten->right")


def _seen_label(it: Optional[dict]) -> str:
    """What Sean can see of this case (2.485); a case with no bar (the single-note answers, an absent extra) falls back to its note's colour."""
    if not it:
        return "hidden"
    return it.get("seen") or ("hidden" if (it.get("flag") or "plain") == "plain" else it["flag"])


def compare_items(a_items: Sequence[dict], b_items: Sequence[dict], pages: Optional[Iterable[Tuple[str, int]]] = None) -> Dict[str, Any]:
    """OFF -> ON, item by item (an item is a kind at a place, never a measure number). `pages`: restrict to (kind-agnostic) pages both arms
    cover. An extra written in one arm only is a right (absent) there. Returns counts per kind and per page, every move listed."""
    A = {_key(i): i for i in a_items}
    B = {_key(i): i for i in b_items}
    counts: Dict[str, Counter] = defaultdict(Counter)
    rows: List[dict] = []
    for k in sorted(set(A) | set(B), key=lambda k: tuple(str(x) for x in k)):
        a, b = A.get(k), B.get(k)
        tr = transition(a and a["verdict"], b and b["verdict"])
        kind = k[0]
        counts[kind][tr] += 1
        if tr in ("same",):
            continue
        ref = b or a
        side = b if tr in ("right->wrong", "unwritten->wrong", "wrong->wrong") else a
        flag = (side or {}).get("flag")
        seen = _seen_label(b if b and b["verdict"] != "right" else a)      # the case that is not right: ON's if ON is not right, else OFF's
        counts[kind]["%s:%s" % (tr, flag or "plain")] += 1          # the NOTE's own colour (as before 2.485)
        counts[kind]["%s@%s" % (tr, seen)] += 1                      # what Sean can see: hidden / marked / blue / red
        rows.append(dict(move=tr, kind=kind, page=k[1], system=k[2], staff=k[3], cell=k[4], where=ref["where"], sub=ref["sub"],
                         truth=ref["truth"], off=(a or {}).get("got", "") if a else "(absent)", on=(b or {}).get("got", "") if b else "(absent)",
                         off_flag=(a or {}).get("flag"), on_flag=(b or {}).get("flag"), flag=flag or "plain", seen=seen,
                         off_seen=(a or {}).get("seen"), on_seen=(b or {}).get("seen"),
                         bar_marks=sorted(set((side or {}).get("bar_marks") or []))))
    return dict(counts={k: dict(v) for k, v in counts.items()}, rows=rows)


def tally(items: Sequence[dict]) -> Dict[str, Dict[str, int]]:
    """One arm: per kind, wrong (plain / blue / red, the NOTE's own colour) and, ROADMAP 2.485, wrong_ and unread_ split by what Sean can see
    (hidden / marked = plain in a bar the file marks red / blue / red), unread, right."""
    out: Dict[str, Counter] = defaultdict(Counter)
    for i in items:
        c = out[i["kind"]]
        c[i["verdict"]] += 1
        if i["verdict"] == "wrong":
            c["wrong_" + (i["flag"] or "plain")] += 1
        if i["verdict"] != "right" and i.get("seen"):
            c["%s@%s" % ("wrong" if i["verdict"] == "wrong" else "unread", i["seen"])] += 1
    return {k: dict(v) for k, v in out.items()}


def compare_files(off_xml: str, on_xml: str, plate: str, pages: Optional[Iterable[int]] = None, truth=None,
                  legacy_chord_tie: bool = False) -> Dict[str, Any]:
    """Score both files, keep the pages BOTH hold, compare item by item."""
    truth = load_truth(plate) if truth is None else truth
    a = score_file(off_xml, plate, pages, truth, legacy_chord_tie)
    b = score_file(on_xml, plate, pages, truth, legacy_chord_tie)
    both = sorted(set(a["covered"]) & set(b["covered"]))
    ai = [i for i in a["items"] if i["page"] in both]
    bi = [i for i in b["items"] if i["page"] in both]
    cmp_ = compare_items(ai, bi)
    all_pages = sorted(p for (pl_, p) in truth if pl_ == plate)
    return dict(plate=plate, pages_truth=all_pages, pages_both=both, pages_not_both=[p for p in all_pages if p not in both],
                off=dict(tally=tally(ai), bars=a["bars"], unplaced=a["unplaced"], not_covered=a["not_covered"]),
                on=dict(tally=tally(bi), bars=b["bars"], unplaced=b["unplaced"], not_covered=b["not_covered"]),
                **cmp_, answered_bars={str(p): len(truth[(plate, p)]) for p in all_pages})


def compare_naturals(off_hosts: Sequence[dict], on_hosts: Sequence[dict], plate: str, answers=None) -> Optional[Dict[str, Any]]:
    """The single-note answers OFF -> ON; None where Sean answered none on this plate."""
    answers = load_naturals() if answers is None else answers
    if not any(a.get("plate") == plate for a in answers):
        return None
    a = score_naturals(off_hosts, plate, answers)
    b = score_naturals(on_hosts, plate, answers)
    keep = lambda r, bad: [i for i in r["items"] if i["sub"].split()[-1] not in {str(x) for x in bad}]
    bad = set(a["not_covered"]) | set(b["not_covered"])
    cmp_ = compare_items(keep(a, bad), keep(b, bad))
    return dict(plate=plate, not_covered=sorted(bad), off=tally(keep(a, bad)), on=tally(keep(b, bad)), **cmp_, said=a.get("said"))


# ───────────────────────────── what it says ─────────────────────────────

def covered_lines(res: Dict[str, Any]) -> List[str]:
    """The gate names what it cannot see."""
    plate = res["plate"]
    L = ["bar truth (%s): Sean's answered bars on page(s) %s (%s bars)" % (
        plate, ", ".join(str(p) for p in res["pages_truth"]) or "none",
        "+".join(str(res["answered_bars"][str(p)]) for p in res["pages_truth"]) or "0")]
    L.append("  held by BOTH files and scored: page(s) %s%s" % (", ".join(map(str, res["pages_both"])) or "none",
                                                              "" if not res["pages_not_both"] else
                                                              " | NOT SEEN (a truth page one of the files does not hold): %s" % ", ".join(map(str, res["pages_not_both"]))))
    L.append("  cannot see: every bar he has not answered; stems/beams/flags/dots as their own kind; clef/key/meter where his bars carry none; pitch where his answer "
             "left a bar a question; marks where his answer did not sweep marks")
    return L


SEEN_WORDS = (("hidden", "HIDDEN"), ("marked", "in a marked bar"), ("blue", "blue"), ("red", "red"))


def _split_text(v: Dict[str, int], move: str, sep: str = "@") -> str:
    """`hidden 2, in a marked bar 27, blue 9` -- hidden first; a part that is 0 is left out. `v` holds `<move>@<seen>` counts (a tally's
    `wrong@hidden` uses the same words)."""
    return ", ".join("%s %d" % (w, v["%s%s%s" % (move, sep, k)]) for k, w in SEEN_WORDS if v.get("%s%s%s" % (move, sep, k)))


def _sum_split(counts: Dict[str, Dict[str, int]], moves: Sequence[str]) -> Dict[str, int]:
    return {k: sum(v.get("%s@%s" % (m, k), 0) for v in counts.values() for m in moves) for k, _ in SEEN_WORDS}


def _split_phrase(parts: Dict[str, int]) -> str:
    return "%d HIDDEN, %d in a marked bar, %d blue, %d red" % tuple(parts[k] for k, _ in SEEN_WORDS)


def moves_table(res: Dict[str, Any], kinds: Optional[Sequence[str]] = None) -> List[str]:
    c = res["counts"]
    L = []
    for k in (kinds or [k for k in ALL_KINDS if k in c]):
        v = c.get(k)
        if not v:
            continue

        def sp(m):
            n = v.get(m, 0)
            if not n:
                return "%3d" % 0
            return "%3d (%s)" % (n, _split_text(v, m))
        L.append("  %-14s right->wrong %s | wrong->right %s | unwritten->wrong %s | right->gone %s" % (
            k, sp("right->wrong"), sp("wrong->right"), sp("unwritten->wrong"), sp("right->gone")))
    return L


NOT_CHECKED_WHY = "likely the file has no rg stamps: use the traced export (lane_report arm / export_saved *-all.musicxml) and pass the symbols files"


def not_checked_line(plate: Optional[str] = None) -> str:
    return "BAR TRUTH NOT CHECKED%s: no truth page is held by both files (%s)" % (" (%s)" % plate if plate else "", NOT_CHECKED_WHY)


def verdict_line(res: Dict[str, Any]) -> str:
    if not res["pages_both"]:
        return not_checked_line(res["plate"])
    c = res["counts"]
    rw = sum(v.get("right->wrong", 0) for v in c.values())
    uw = sum(v.get("unwritten->wrong", 0) for v in c.values())
    pages = ", ".join(map(str, res["pages_both"]))
    miss = "; NOT SEEN: page(s) %s" % ", ".join(map(str, res["pages_not_both"])) if res["pages_not_both"] else ""
    if rw == 0 and uw == 0:
        return "BAR TRUTH CHECK (%s): right->wrong 0, unwritten->wrong 0 on page(s) %s%s" % (res["plate"], pages, miss)
    return "BAR TRUTH CHECK FAILS (%s): right->wrong %d (%s), unwritten->wrong %d (%s) on page(s) %s%s -- must be 0 to land" % (
        res["plate"], rw, _split_phrase(_sum_split(c, ("right->wrong",))), uw, _split_phrase(_sum_split(c, ("unwritten->wrong",))), pages, miss)


def landing_line(results: Dict[str, Dict[str, Any]]) -> str:
    """One line for the lane report's foot: the check on every plate that ran, and what it did not see. A plate whose files share no truth
    page is NOT CHECKED, never a zero."""
    ran = {p: r for p, r in results.items() if r and "counts" in r}
    seen_p = {p: r for p, r in ran.items() if r["pages_both"]}
    if not seen_p:
        return not_checked_line()
    rw = sum(sum(v.get("right->wrong", 0) for v in r["counts"].values()) for r in seen_p.values())
    uw = sum(sum(v.get("unwritten->wrong", 0) for v in r["counts"].values()) for r in seen_p.values())
    seen = "; ".join("%s p%s" % (p, ",".join(map(str, r["pages_both"]))) for p, r in seen_p.items())
    miss = "; ".join("%s p%s" % (p, ",".join(map(str, r["pages_not_both"]))) for p, r in seen_p.items() if r["pages_not_both"])
    none = ", ".join(p for p in results if p not in seen_p)
    tail = " (scored: %s%s%s)" % (seen, "; NOT SEEN: " + miss if miss else "", "; NOT CHECKED: " + none if none else "")
    if rw == 0 and uw == 0:
        return "BAR TRUTH CHECK: right->wrong 0, unwritten->wrong 0" + tail
    parts = {k: 0 for k, _ in SEEN_WORDS}
    for r in seen_p.values():
        for k, n in _sum_split(r["counts"], ("right->wrong", "unwritten->wrong")).items():
            parts[k] += n
    return "BAR TRUTH CHECK FAILS: right->wrong %d, UNWRITTEN->WRONG %d against Sean's answered bars (%s) -- must be 0 to land%s" % (
        rw, uw, _split_phrase(parts), tail)


def moves_for_arms(plate: str, off_xml: pathlib.Path, on_xml: pathlib.Path, off_hosts: Optional[Sequence[dict]] = None,
                   on_hosts: Optional[Sequence[dict]] = None) -> Dict[str, Any]:
    """The lane report's call: two arms' written files and hosts -> the bar-truth moves (and the 12 naturals when the hosts are given).
    Never raises into the report: a failure is returned as `error` and printed by `lines_for_report`."""
    try:
        res = compare_files(pathlib.Path(off_xml).read_text(), pathlib.Path(on_xml).read_text(), plate)
        if off_hosts is not None and on_hosts is not None and NATURALS_PATH.exists():
            res["naturals"] = compare_naturals(off_hosts, on_hosts, plate)      # None on a plate he answered none for
        return res
    except Exception as e:      # a gate that cannot run says so; it is never silently clean
        return dict(plate=plate, error="%s: %s" % (type(e).__name__, e))


def lines_for_report(res: Optional[Dict[str, Any]]) -> List[str]:
    if not res:
        return []
    if "error" in res:
        return ["  BAR TRUTH CHECK COULD NOT RUN: " + res["error"]]
    L = ["  " + x for x in covered_lines(res)]
    L.append("  Sean's answered BARS (his pitches, values, rests, ties, slurs), OFF -> ON by kind -- right->wrong must be 0:")
    L.extend("  " + x for x in moves_table(res))
    L.extend(bad_rows(res))
    nat = res.get("naturals")
    if nat:
        n_ = nat["on"].get("natural", {})
        L.append("  Sean's 12 naturals (\"%s\"), ON writes: %d natural, %d at another pitch (%d plain), %d nothing%s; OFF -> ON %s" % (
            nat.get("said") or "", n_.get("right", 0), n_.get("wrong", 0), n_.get("wrong_plain", 0), n_.get("unread", 0),
            "; not in this run's pages: tile %s" % ", ".join(str(t) for t in nat["not_covered"]) if nat["not_covered"] else "",
            ", ".join("%s %d" % (m, v) for m, v in sorted(nat["counts"].get("natural", {}).items()) if "->" in m and ":" not in m) or "unchanged"))
        L.extend("  " + x for x in bad_rows(nat))
    return L


def bad_rows(res: Dict[str, Any], moves: Sequence[str] = ("right->wrong", "unwritten->wrong")) -> List[str]:
    """Every case that went worse, HIDDEN first (2.485), then in a marked bar, blue, red."""
    order = {k: i for i, (k, _) in enumerate(SEEN_WORDS)}
    L = []
    for r in sorted((r for r in res["rows"] if r["move"] in moves), key=lambda r: order.get(r.get("seen") or "hidden", 0)):
        L.append("      %s  p%d %s [%s] %s: Sean %s | OFF %s -> ON %s (%s%s)" % (
            r["move"].upper(), r["page"], r["where"], r["kind"], r["sub"], r["truth"], r["off"] or "-", r["on"] or "-",
            dict(SEEN_WORDS).get(r.get("seen") or "hidden"), " -- " + "; ".join(r["bar_marks"][:2]) if r.get("bar_marks") else ""))
    return L


def render(res: Dict[str, Any], nat: Optional[Dict[str, Any]] = None, list_moves: bool = True) -> str:
    L = covered_lines(res)
    L.append("  OFF -> ON, by kind (moved items only; every other item of his bars is the same in both):")
    L.extend(moves_table(res))
    L.append("  " + verdict_line(res))
    if list_moves:
        L.extend(bad_rows(res))
    if nat is not None:
        L.append("  Sean's single-note answers (%s%s): %s" % (
            nat.get("said") and '"%s"' % nat["said"] or "", "", "not seen: tile %s" % ", ".join(str(t) for t in nat["not_covered"]) if nat["not_covered"] else "all held"))
        L.extend(moves_table(nat, ("natural",)))
    return "\n".join(L)


# ───────────────────────────── refresh from the session's branch ─────────────────────────────

def refresh(branch: str = SESSION_BRANCH, dest: Optional[pathlib.Path] = None, fetch: bool = True) -> List[str]:
    """Re-copy the answered bars from the 2.448 session's branch with `git show` -- read-only: nothing is fetched into the work tree, the
    branch is never checked out, merged or written to. Run after each batch of Sean's answers."""
    dest = dest or TRUTH_DIR
    g = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    if fetch:
        g("fetch", "origin", branch.split("/", 1)[1])
    ls = g("ls-tree", "-r", "--name-only", branch, "data/hand-truth/bars")
    if ls.returncode != 0:
        raise SystemExit("cannot list %s: %s" % (branch, ls.stderr.strip()))
    changed = []
    for name in ls.stdout.split():
        rel = pathlib.Path(name).relative_to("data/hand-truth/bars")
        if rel.suffix != ".json":
            continue
        blob = g("show", "%s:%s" % (branch, name))
        if blob.returncode != 0:
            raise SystemExit("git show %s:%s failed" % (branch, name))
        target = dest / rel
        old = target.read_text() if target.exists() else None
        if old != blob.stdout:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(blob.stdout)
            changed.append(str(rel))
    (dest / "SOURCE.txt").write_text(g("rev-parse", branch).stdout)
    return changed


# ───────────────────────────── the command ─────────────────────────────

def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("file")
    s.add_argument("--plate", required=True)
    s.add_argument("--page", type=int, action="append")
    s.add_argument("--legacy-chord-tie", action="store_true")
    s.add_argument("--json")
    c = sub.add_parser("compare")
    c.add_argument("off")
    c.add_argument("on")
    c.add_argument("--plate", required=True)
    c.add_argument("--page", type=int, action="append")
    c.add_argument("--legacy-chord-tie", action="store_true")
    c.add_argument("--off-symbols", help="the OFF arm's symbols.json (hosts with boxes), to score the single-note answers")
    c.add_argument("--on-symbols")
    c.add_argument("--json")
    n = sub.add_parser("naturals")
    n.add_argument("symbols")
    n.add_argument("--plate", default="brahms")
    r = sub.add_parser("refresh")
    r.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "refresh":
        ch = refresh(fetch=not a.no_fetch)
        print("bar truth refreshed from %s: %s" % (SESSION_BRANCH, ", ".join(ch) or "no change"))
        return 0
    if a.cmd == "score":
        res = score_file(pathlib.Path(a.file).read_text(), a.plate, a.page, legacy_chord_tie=a.legacy_chord_tie)
        t = tally(res["items"])
        print("bar truth, %s, page(s) held %s (not held: %s); bars found by place %s; %d measures, %d with no glyph"
              % (a.plate, res["covered"], res["not_covered"], res["bars"], res["measures"], res["unplaced"]))
        print("  (wrong = HIDDEN: written plain in a bar with no red mark | in a marked bar: plain, but the file marks that bar red | blue | red;"
              " unread = nothing written, split the same way)")
        for k in ALL_KINDS:
            if k in t:
                v = t[k]
                print("  %-14s wrong %4d (%s)  unread %4d (%s)  right %4d" % (
                    k, v.get("wrong", 0), _split_text(v, "wrong") or "-", v.get("unread", 0), _split_text(v, "unread") or "-", v.get("right", 0)))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(res, default=str))
        return 0
    if a.cmd == "compare":
        res = compare_files(pathlib.Path(a.off).read_text(), pathlib.Path(a.on).read_text(), a.plate, a.page, legacy_chord_tie=a.legacy_chord_tie)
        nat = None
        if a.off_symbols and a.on_symbols:
            nat = compare_naturals(json.loads(pathlib.Path(a.off_symbols).read_text())["hosts"], json.loads(pathlib.Path(a.on_symbols).read_text())["hosts"], a.plate)
        print(render(res, nat))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(dict(res, naturals=nat), default=str))
        return 0 if res["pages_both"] else 1
    if a.cmd == "naturals":
        hosts = json.loads(pathlib.Path(a.symbols).read_text())["hosts"]
        r_ = score_naturals(hosts, a.plate)
        t = tally(r_["items"])
        print("Sean: %r | not held: %s | %s" % (r_["said"], r_["not_covered"], t.get("natural")))
        for i in r_["items"]:
            print("  p%d %s  %-6s %s (written %s)" % (i["page"], i["sub"], i["verdict"].upper(), i["flag"] or "-", i["got"] or "nothing"))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
