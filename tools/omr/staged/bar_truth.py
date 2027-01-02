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
    cell; it is Sean's bar when (page, system, staff, cell) agree. Nothing is matched by measure number. ROADMAP 2.618: where the read's
    record stands beside the file (`X.mini-record.json`), his bar is the bar of ours whose notes STAND IN HIS BAR'S BOX on the page
    (`build_pairing`): a system our read cut into a bar too few or too many is reported (`cuts`), and every later bar of it is paired
    with the bar really standing there; without a record the cell numbers pair them, and the result says so (`paired_by`). A measure none of whose notes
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

    python3 -m tools.omr.staged.bar_truth score FILE.musicxml --plate litolff-fullsize|brahms [--page 2]
    python3 -m tools.omr.staged.bar_truth compare OFF.musicxml ON.musicxml --plate litolff-fullsize|brahms [--json OUT]
    python3 -m tools.omr.staged.bar_truth beats OFF.musicxml [ON.musicxml] --plate ...   # 2.715: dynamics and words at his BEAT (apart)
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
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[3]
TRUTH_DIR = ROOT / "data" / "hand-truth" / "bars"
NATURALS_PATH = ROOT / "benchmarks" / "brahms-pitch-moved-2026-12" / "answers.json"
SESSION_BRANCH = "origin/claude/bar-truth-2448-e2cf67"
BLUE = "#1F6FEB"
RED = "#D00000"
#: ROADMAP 2.593 r8: OUR OWN reason words, drawn blue beside a guess -- a flag of ours, never a word of the page, so never scored as a mark
#: (`head_place_ink.ARC_FOLLOWS_GUESS_WORD`, spelled here so the scorer reads no pipeline module).
OUR_BLUE_REASON_WORDS = frozenset({"tie or slur: follows a guessed note", "slur end: its curve carried on",
                                   "slur end: its tip just past this note",     # (2.608: `arc_open_end.GUESS_WORD`, `PASSED_WORD`)
                                   "arc: ends not joined",      # (2.621: `arc_seen_not_joined.WORD`, the words on an arc seen and not joined)
                                   "tie or slur: its ink does not say which",   # (2.637: `tie_or_slur_by_ink.GUESS_WORD`)
                                   "tie: the other note of a held chord on one stem is tied",  # (2.672: `held_chord_ties.WORD`)
                                   # (2.726: `arc_with_its_neighbours.WORD_WHOSE_NOTES`, `WORD_PAIR`)
                                   "slur or tie: the notes of this staff stand at both its ends",
                                   "slur: one above and one below between the same two chords, one per player",
                                   # ROADMAP 2.728, four rules (built OFF): the words `arc_whole_curve` writes on a curve it GUESSED
                                   "slur: two pieces that go on bending the same way are one curve",
                                   "slur: its tip stands before the middle of a dotted note, so it ends on the note before",
                                   "tie: inside a longer slur, between two neighbours of one pitch",
                                   "tie: the outer note on the curve's side is the same in both chords"})
#: ROADMAP 2.628 r2: the blue words that FLAG a guessed header fact -- "clef" (2.481 / 2.628) and "key" (2.380's guessed key change, 2.628 r2's filled key).
#: Ours, never printed on the page: not a word of his, so neither right nor wrong nor extra; counted on their own line (`guess_flags_in`).
GUESS_FLAG_WORDS = frozenset({"clef", "key"})
#: A plate is named by the truth it scores against (`data/hand-truth/bars/<edition>/`). ROADMAP 2.606 / 2.689: `litolff-fullsize` is
#: the full-size Litolff scan (imslp575951, ~31 px a staff space), his seven pages carried there by place; `litolff` is the POCKET scan
#: of the same engraving (imslp984073, ~16 px; full-size pdf page N = pocket page N+1), which is dropped (Sean 2026-12-26: "Drop it
#: entirely"): its name stays for the fixtures cut from it, and the command line refuses it.
EDITION_OF = {"litolff": "imslp984073", "brahms": "imslp317803", "litolff-fullsize": "imslp575951"}
PLATE_OF_EDITION = {v: k for k, v in EDITION_OF.items()}
#: plates the command line refuses, with what to say instead
DROPPED_PLATES = {"litolff": "--plate litolff names Sean's bars on the POCKET Litolff scan (imslp984073), which is dropped (Sean 2026-12-26: "
                             "\"Drop it entirely\"; ROADMAP 2.689); a file read from the full-size scan (imslp575951) is scored with "
                             "--plate litolff-fullsize"}


def refuse_dropped(plate: str) -> Optional[str]:
    """The plain refusal for a plate no command scores any more (None = the plate is scored)."""
    return DROPPED_PLATES.get(plate)

#: the kinds, in the order a report lists them
EVENT_KINDS = ("pitch", "value", "rest", "extra", "tie", "slash")
MARK_KINDS = ("dynamic", "word", "hairpin", "fermata", "slur", "staccato", "accent", "clef", "grace", "trill", "rehearsal")
ALL_KINDS = EVENT_KINDS + ("slur",) + tuple("mark:" + k for k in MARK_KINDS if k != "slur") + ("natural",)

# ───────────────────────────── the note grammar (2.448 session's fill.py, copied) ─────────────────────────────

TYPES = {1: "whole", 2: "half", 4: "quarter", 8: "eighth", 16: "16th"}
STEP_ALT = {"": None, "#": 1, "b": -1, "n": 0, "x": 2, "bb": -2}
DYNAMICS = {"ppp", "pp", "p", "mp", "mf", "f", "ff", "fff", "sf", "sfz", "fz", "fp", "sfp", "rf", "rfz"}
CLEFS = {"tenor": ("C", 4), "alto": ("C", 3), "bass": ("F", 4), "treble": ("G", 2)}
CLEF_NAME = {("C", "4"): "tenor", ("C", "3"): "alto", ("F", "4"): "bass", ("G", "2"): "treble"}


def _pitch(tok: str) -> Tuple[str, int, int, bool]:
    # a trailing '!' (Ab5!) is a sign the page PRINTS though the key already gives it -- a courtesy flat or sharp
    # (Sean, Litolff p4 tile 81: "the very last eighth note should have a flat sign in front of it"). Kept in step with
    # the 2.448 session's `benchmarks/bar-truth-2026-12/fill.py:_pitch`, which this grammar is a copy of: the scorer's copy
    # had fallen behind and raised on Litolff p4 (2026-12-18). The pitch is scored as spelled; the flag says a sign is printed.
    m = re.fullmatch(r"([A-G])(bb|b|#|x|n)?(\d)(!?)", tok)
    if not m:
        raise ValueError("bad pitch %r" % tok)
    acc = m.group(2) or ""
    alt = STEP_ALT[acc]
    return m.group(1), int(m.group(3)), (alt if alt is not None else 0), acc == "n" or m.group(4) == "!"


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


#: ROADMAP 2.617. A word printed as a MODIFIER of the dynamic after it: `più f` is ONE dynamic marking (Sean 2026-12-22, page-facts "`più f` is ONE
#: dynamic"). His truth spells it `<modifier>-<dynamic>` (`piu-f`); only `piu` is his so far (`poco f`, `sempre f` are ours by likeness, not built).
MODIFIER_WORDS = frozenset({"piu"})
_QUOTES = re.compile(r"[\s'\"`\u2018\u2019\u201c\u201d\u00b4]+")


def _unaccent(w: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", w) if not unicodedata.combining(c))


def norm_word(w: str) -> str:
    """ROADMAP 2.617. How a printed word is compared, the same for his truth and our file: lower case, no accents or diacritics (`pesant\u00e9` =
    `pesante`), no spaces anywhere in the string (`a 2` = `a2`, `pesan te` = `pesante`), no quote marks (`'cresc.'`), no final stop. NEVER another
    letter: `pesant` is not `pesante`, `a3` is not `a2`, `cresc.` is not `dim.`; nothing inside the word is dropped but a space or a quote."""
    return _QUOTES.sub("", _unaccent((w or "").strip().lower())).rstrip(".")


def modifier_dynamic(direction: ET.Element) -> Optional[Tuple[str, str]]:
    """ROADMAP 2.617. `(modifier, dynamic)` when ONE `<direction>` holds a modifier word (`piu`) and exactly one plain dynamic letter -- how
    `export._place_markings` writes the pair EVALUATE's `Q.MARKING` made (`<words>piu</words>` + `<dynamics><f/></dynamics>` in one direction):
    that is one marking, the dynamic `piu-f`. NEVER a lone word, a lone dynamic, a word and a dynamic in two directions (two marks that
    happen to share an onset), a red word, or a direction with more than one dynamic or more than one word."""
    words = direction.findall("direction-type/words")
    dyns = direction.findall("direction-type/dynamics/*")
    if len(words) != 1 or len(dyns) != 1:
        return None
    w = words[0]
    if (w.get("color") or "").upper() == RED.upper():
        return None
    mod, dyn = norm_word(w.text or ""), norm_mark(dyns[0].tag)
    if mod in MODIFIER_WORDS and dyn in DYNAMICS:
        return mod, dyn
    return None


def norm_mark(w: str) -> Optional[str]:
    w = _unaccent((w or "").strip().lower())
    w = re.sub(r"['\"`\u2018\u2019\u201c\u201d\u00b4]+", "", w).strip()      # ROADMAP 2.617: a quoted `'cresc.'` is `cresc.`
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
                                                 type=el.findtext("type"), dots=len(el.findall("dot")), tie=False, trem=False, rg=el.get("rg")))
            continue
        p = el.find("pitch")
        if p is None:
            continue
        tie = any(t.get("type") == "start" for t in el.findall("tie"))
        pit = dict(step=p.findtext("step"), octave=int(p.findtext("octave")), alter=int(float(p.findtext("alter") or 0)),
                   natural=False, flag=fl)
        if not legacy_chord_tie:
            pit["tie"] = tie
        if any(flag_of(a) == "blue" and a.get("type") == "start" for a in el.findall("notations/tied") + el.findall("notations/slur")):
            pit["arc_blue"] = True          # ROADMAP 2.593 r8: the note STARTS a tie or slur the file wrote GUESSED
        if any(_seen_arc_drawn(a) and a.get("type") == "start" for a in el.findall("notations/slur")):
            pit["arc_seen"] = True          # ROADMAP 2.621: the note STARTS an arc seen and not joined (kind open)
        last = voices.get(v) and voices[v][-1]
        if el.find("chord") is not None and last:
            if last.get("hidden"):      # a visible head on an invisible one's time: it takes that time
                last.update(rest=False, hidden=False, pitches=[pit], flag=fl, type=el.findtext("type"), dots=len(el.findall("dot")), tie=tie,
                            rg=el.get("rg"))
                last["dur_q"] = _type_q(el.findtext("type") or "", len(el.findall("dot"))) or last["dur_q"]
                continue
            last["pitches"].append(pit)
            last["tie"] = last["tie"] or tie
            last["trem"] = max(last.get("trem") or 0, trem)
            continue
        voices.setdefault(v, []).append(dict(rest=False, whole=False, pitches=[pit], flag=fl,
                                             dur_q=_type_q(el.findtext("type") or "", len(el.findall("dot"))),
                                             type=el.findtext("type"), dots=len(el.findall("dot")), tie=tie, trem=trem, rg=el.get("rg")))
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


def _drawn_unread_arc(note: ET.Element, sl: ET.Element) -> bool:
    """ROADMAP 2.595 r3 (`OMR_ARC_UNREAD_KIND_DRAWN`): a slur end the file drew DASHED in the unread red (`export.UNREAD_BAR_MARK_COLOR`; both its start and
    its stop carry it) is an arc whose kind was not read -- scored as MARKED (its bar carries `arc: tie or slur unread`), never as a slur right or wrong.
    A file with no such arc scores byte-identical."""
    from .export import UNREAD_BAR_MARK_COLOR
    return sl.get("line-type") == "dashed" and (sl.get("color") or "").upper() == UNREAD_BAR_MARK_COLOR.upper()


def _seen_arc_drawn(sl: ET.Element) -> bool:
    """ROADMAP 2.621 (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`): a slur end the file drew DASHED in the guess BLUE is an arc line we saw and could not join -- its
    kind left open (tie or slur). Scored apart (`seen`), never right and never a plain extra. A file with no such curve scores byte-identical."""
    return sl.get("line-type") == "dashed" and (sl.get("color") or "").upper() == BLUE.upper()


def _carries(el: ET.Element, articulation: str) -> bool:
    """Whether one written `<note>` carries the articulation. His truth has ONE kind for a dot and a wedge (`stacc...` is `staccato`, `canon`),
    and the exporter writes a wedge as `<staccatissimo/>` (ROADMAP 2.131), so both tags are a staccato here; no other kind has a second tag."""
    tags = ("staccato", "staccatissimo") if articulation == "staccato" else (articulation,)
    return any(el.find("notations/articulations/" + t) is not None for t in tags)


def accent_onsets_of(m: ET.Element, divisions: Optional[int] = None, articulation: str = "accent") -> List[float]:
    """(ROADMAP 2.617 r3: `articulation="staccato"` gives a staccato's onsets by the same code, never a second one.)
    ROADMAP 2.617 r2 (ACCENT ON ITS OWN NOTE). The onset (quarters, the SAME time frame as `slur_ends_of` and `written_events`) of every note
    or chord that carries a written `<accent/>`, one per onset (a chord's members share one). A staccato, a strong-accent (marcato) or a
    tenuto is never an accent. A note printed `print-object="no"` is not read."""
    div = _divisions_of(m, divisions)
    vt: Dict[str, float] = {}
    last_on: Dict[str, float] = {}
    cur = "1"
    out: List[float] = []
    for el in m:
        if el.tag == "forward":
            v = el.findtext("voice") or cur
            dur = el.findtext("duration")
            if div and dur:
                vt[v] = vt.get(v, 0.0) + float(dur) / div
            continue
        if el.tag != "note":
            continue
        v = el.findtext("voice") or "1"
        cur = v
        chord = el.find("chord") is not None
        r = el.find("rest")
        if el.get("print-object") == "no":
            if chord:
                continue
            if r is not None and r.get("measure") == "yes":
                q = float(el.findtext("duration")) / div if div and el.findtext("duration") else 0.0
            else:
                q = _type_q(el.findtext("type") or "", len(el.findall("dot"))) or (
                    float(el.findtext("duration")) / div if div and el.findtext("duration") else 0.0)
            vt[v] = vt.get(v, 0.0) + (q or 0.0)
            continue
        q = 0.0 if (r is not None and r.get("measure") == "yes") else (_type_q(el.findtext("type") or "", len(el.findall("dot"))) or 0.0)
        on = last_on.get(v, vt.get(v, 0.0)) if (chord and r is None and v in last_on) else vt.get(v, 0.0)
        if r is None and _carries(el, articulation) and round(on, 4) not in out:
            out.append(round(on, 4))
        if not chord or r is not None:
            last_on[v] = vt.get(v, 0.0)
            vt[v] = vt.get(v, 0.0) + q
    return out


def slur_ends_of(m: ET.Element, divisions: Optional[int] = None) -> List[dict]:
    """ROADMAP 2.507 round 2. Every slur END the file wrote in one bar: type (start / stop), number, onset `t` (quarters, in the SAME time
    frame as `written_events`: each voice counts its own written values, so a slur end and the note it sits on agree), the note's pitch
    (None on a rest) and voice. A chord's ends are each on their own note."""
    div = _divisions_of(m, divisions)
    vt: Dict[str, float] = {}
    last_on: Dict[str, float] = {}
    cur = "1"
    out: List[dict] = []
    for el in m:
        if el.tag == "forward":
            v = el.findtext("voice") or cur
            dur = el.findtext("duration")
            if div and dur:
                vt[v] = vt.get(v, 0.0) + float(dur) / div
            continue
        if el.tag != "note":
            continue
        v = el.findtext("voice") or "1"
        cur = v
        chord = el.find("chord") is not None
        r = el.find("rest")
        if el.get("print-object") == "no":
            if chord:
                continue
            if r is not None and r.get("measure") == "yes":
                q = float(el.findtext("duration")) / div if div and el.findtext("duration") else 0.0
            else:
                q = _type_q(el.findtext("type") or "", len(el.findall("dot"))) or (
                    float(el.findtext("duration")) / div if div and el.findtext("duration") else 0.0)
            vt[v] = vt.get(v, 0.0) + (q or 0.0)
            continue
        q = 0.0 if (r is not None and r.get("measure") == "yes") else (_type_q(el.findtext("type") or "", len(el.findall("dot"))) or 0.0)
        on = last_on.get(v, vt.get(v, 0.0)) if (chord and r is None and v in last_on) else vt.get(v, 0.0)
        p = el.find("pitch")
        if p is not None:
            for sl in el.findall("notations/slur"):
                if sl.get("type") in ("start", "stop") and not _drawn_unread_arc(el, sl):
                    out.append(dict(type=sl.get("type"), number=sl.get("number") or "1", t=round(on, 4), voice=v,
                                    pitch=pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0)))))
                    if flag_of(sl) == "blue":
                        out[-1]["blue"] = True          # ROADMAP 2.593 r8: the file wrote this slur GUESSED (the element's own colour)
                    if _seen_arc_drawn(sl):
                        out[-1]["seen"] = True          # ROADMAP 2.621: an arc seen and not joined, its kind open
        if not chord or r is not None:
            last_on[v] = vt.get(v, 0.0)
            vt[v] = vt.get(v, 0.0) + q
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
            pair = modifier_dynamic(el)
            if pair:        # ROADMAP 2.617: `piu` + `f` written as one marking is the one dynamic `piu-f`
                out.append(("%s-%s" % pair, round(t / divisions, 4)))
                continue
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
        elif kl == "accent":
            out.append("accent")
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
            # ROADMAP 2.617 r2: `cre sc`, `cresc`, `'cresc.'` are his `cresc.` (spaces, quotes and the stop are ignored; `dim.` likewise)
            out.append(norm_mark(kl) or norm_mark(norm_word(kl)) or norm_word(kl))
    return out


def _hyphenless(w: str) -> str:
    """ROADMAP 2.617 r2. A word with its hyphens taken out, for comparing two words only. His hyphen between the words of a phrase is our
    space (`sempre-piu` is `sempre piu`): his truth keeps its spelling, ours is joined to it where only a hyphen differs. NEVER another
    letter: `sempre-piu` is not `sempre`, not `piu`, not `sempre-poco`."""
    return w.replace("-", "")


def _join_hyphens(truth_names: Counter, got: Counter, flags: Dict[str, str]) -> Counter:
    """ROADMAP 2.617 r2. A word the file wrote that differs from one of his words ONLY by hyphens is his word, spelled as he spells it (the
    same row, the same blue flag). Only a word with no exact twin on his side is joined, and each of his words is joined once."""
    out: Counter = Counter()
    free = Counter(truth_names - got)            # his words still lacking a match
    for g_, n in got.items():
        for _ in range(n):
            name = g_
            if free.get(g_, 0) <= 0:
                for t_ in sorted(free):
                    if free[t_] > 0 and t_ != g_ and _hyphenless(t_) == _hyphenless(g_):
                        name = t_
                        break
            if name != g_:
                free[name] -= 1
                if g_ in flags and name not in flags:
                    flags[name] = flags[g_]
            out[name] += 1
    return +out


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
    if k == "accent":
        return "accent"
    # ROADMAP 2.617: `piu-f` is ONE dynamic (`<modifier>-<dynamic>`), not a word and a dynamic
    mod, _, dyn = k.partition("-")
    if mod in MODIFIER_WORDS and dyn in DYNAMICS:
        return "dynamic"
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


def guess_flags_in(xml: str) -> Dict[str, int]:
    """ROADMAP 2.628 r2: how many of OUR guess-flag words (blue "clef" / "key", `GUESS_FLAG_WORDS`) the file wrote, by word: counted on their own
    line, never scored as a word of his. The whole file (every page it holds)."""
    n: Counter = Counter()
    for w in ET.fromstring(xml).iter("words"):
        if (w.get("color") or "").upper() == BLUE.upper() and (w.text or "").strip() in GUESS_FLAG_WORDS:
            n[(w.text or "").strip()] += 1
    return dict(n)


def part_marks(part: ET.Element) -> List[List[str]]:
    """The names of `part_marks_timed`, per bar (what a bar's marks are scored on)."""
    return [[k for k, _t in ms] for ms in part_marks_timed(part)]


def part_marks_timed(part: ET.Element) -> List[List[Tuple[str, Optional[float]]]]:
    """ROADMAP 2.618: each mark with the onset it is written at (quarters from the bar's start, the voice time of `_program_marks`; None for a
    slur still open over the whole bar), so a bar of ours that holds two of his can give each of his bars the marks written inside it.
    Every mark the file wrote, per bar of one part IN ORDER (a list aligned with the part's measures), spelled as the truth names
    them: dynamics, words, fermatas, trills (`tr`), each `<slur>` start/stop (one per slur number and onset), a slur still open over a whole bar =
    slur-through, one staccato per event, each wedge's start, a clef change. (2.448 `program_part_marks`, keyed by position, not number.)"""
    out: List[List[Tuple[str, Optional[float]]]] = []
    open_: set = set()
    clef_now = None
    div = 1
    for m in part.findall("measure"):
        d_ = m.find("attributes/divisions")
        if d_ is not None:
            div = int(d_.text)
        ks: List[Tuple[str, Optional[float]]] = list(_program_marks(m, div))
        slurs, stacc, trills, t, last = set(), set(), set(), 0, 0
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
                        ks.append(("clef-" + nm, round(t / div, 4)))
                    clef_now = nm
            elif el.tag == "direction":
                paired = modifier_dynamic(el) is not None          # ROADMAP 2.617: its word is part of the one `piu-f` dynamic
                for w in el.findall("direction-type/words"):
                    if paired:
                        continue
                    txt = (w.text or "").strip()
                    col = (w.get("color") or "").upper()
                    if col == RED.upper():
                        if txt.startswith("arc") or txt.startswith("slur"):
                            ks.append(("slur?", round(t / div, 4)))
                        continue
                    if col == BLUE.upper() and txt.lower().startswith("dyn"):
                        ks.append(("dyn?", round(t / div, 4)))
                        continue
                    if col == BLUE.upper() and (txt in OUR_BLUE_REASON_WORDS or txt in GUESS_FLAG_WORDS):
                        continue
                    if txt and not norm_mark(txt):
                        ks.append((txt, round(t / div, 4)))
                for rh in el.findall("direction-type/rehearsal"):
                    ks.append(("rehearsal-" + (rh.text or "").strip(), round(t / div, 4)))
                for wd in el.findall("direction-type/wedge"):
                    if wd.get("type") in ("crescendo", "diminuendo"):
                        ks.append(("hairpin-" + ("cresc" if wd.get("type") == "crescendo" else "dim"), round(t / div, 4)))
            elif el.tag == "note":
                on = last if el.find("chord") is not None else t
                for sl in el.findall("notations/slur"):
                    if _drawn_unread_arc(el, sl):
                        continue          # ROADMAP 2.595 r3: an arc with its kind unread is a MARK, not a slur reading
                    key = (sl.get("type"), sl.get("number") or "1", on)
                    if key not in slurs:
                        slurs.add(key)
                        touched.add(key[1])
                        if sl.get("type") == "start":
                            ks.append(("slur-start", round(on / div, 4)))
                            open_.add(key[1])
                        elif sl.get("type") == "stop":
                            ks.append(("slur-stop", round(on / div, 4)))
                            open_.discard(key[1])
                if _carries(el, "staccato") and on not in stacc:
                    stacc.add(on)
                    ks.append(("staccato", round(on / div, 4)))
                # ROADMAP 2.617 (ACCENT): a written `<accent/>` is the truth's `accent`, one per onset (a chord's members share one) -- the
                # same way a staccato is read; a staccato, a strong-accent (marcato) or a tenuto is never an accent.
                if el.find("notations/articulations/accent") is not None and ("accent", on) not in stacc:
                    stacc.add(("accent", on))
                    ks.append(("accent", round(on / div, 4)))
                # ROADMAP 2.507 round 3 (TRILL): a written `<trill-mark/>` is the truth's `tr`, one per onset (a chord's members share one).
                # Not read, because Sean's truth has no kind for them: strong-accent, tenuto, turn, inverted-turn, mordent
                # (the other marks `_MXL_ARTICULATION` / `_MXL_ORNAMENT` write); `<tremolo>` is read as the slash.
                if el.find("notations/ornaments/trill-mark") is not None and on not in trills:
                    trills.add(on)
                    ks.append(("tr", round(on / div, 4)))
                if el.find("chord") is None:
                    last = t
                    t += int(el.findtext("duration") or 0)
        ks += [("slur-through", None)] * len([n for n in open_ if n not in touched])
        out.append([(name, t_) for k, t_ in ks for name in canon([k])])
    return out


def part_mark_flags(part: ET.Element) -> List[Dict[str, str]]:
    """ROADMAP 2.485 round 2 (BLUE AS PLAIN): per bar of one part, the marks the file wrote BLUE (a GUESSED word: `<words color=blue>` with its
    `reengrave:guessed` label -- the only mark the exporter draws blue; slurs, ties, staccato and wedges carry no colour), spelled as
    `part_marks` spells them. `score_marks` read a mark as plain whatever its colour (a guessed `a pizz.` was counted hidden)."""
    out: List[Dict[str, str]] = []
    for m in part.findall("measure"):
        fl: Dict[str, str] = {}
        for d in m.findall("direction"):
            pair = modifier_dynamic(d)
            if pair:        # ROADMAP 2.617: a guessed `piu` written with its dynamic is a guessed `piu-f`
                if any((w.get("color") or "").upper() == BLUE.upper() for w in d.findall("direction-type/words")):
                    fl["%s-%s" % pair] = "blue"
                continue
            for w in d.findall("direction-type/words"):
                if (w.get("color") or "").upper() != BLUE.upper():
                    continue
                txt = (w.text or "").strip()
                if txt in OUR_BLUE_REASON_WORDS or txt in GUESS_FLAG_WORDS:
                    continue
                if txt.lower().startswith("dyn"):
                    fl["dyn?"] = "blue"
                elif txt:
                    fl[canon([txt])[0]] = "blue"
        out.append(fl)
    return out


_RG = re.compile(r"glyph/(-?\d+)/(\d+)/(\d+)/(\d+)/")
#: ROADMAP 2.522 (2). A whole-bar rest EXPORT wrote from a cell's verdict (no glyph of its own) carries the stamp of its CELL: the bar's own place.
_CELL_RG = re.compile(r"cell/(-?\d+)/(\d+)/(\d+)/(\d+)$")


def cell_of_rg(rg: Optional[str]) -> Optional[Tuple[int, int, int, int]]:
    """`glyph/<page>/<system>/<staff>/<cell>/<n>` -> (page, system, staff, cell): the written note's own place on the page."""
    m = _RG.match(rg or "")
    return tuple(int(x) for x in m.groups()) if m else None


def cell_of_cell_rg(rg: Optional[str]) -> Optional[Tuple[int, int, int, int]]:
    """ROADMAP 2.522 (2). `cell/<page>/<system>/<staff>/<cell>` -> (page, system, staff, cell): the place of a bar that is a whole-bar rest
    with no glyph stamp. The stamp is the staff's OWN cell (never a neighbouring staff's, as a padded part's rest has none)."""
    m = _CELL_RG.match(rg or "")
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
        self.cell_stamped = 0     # ROADMAP 2.522 (2): measures placed by their cell stamp (a whole-bar rest with no glyph)
        self.measures = 0
        self.multi_cell = 0
        self.glyphs: Dict[str, Tuple[int, int, int, int]] = {}     # ROADMAP 2.618: every written note's glyph stamp -> its (page, system, staff, cell)
        self.ncells: Dict[Tuple[int, int], int] = {}              # (page, system) -> bars the file holds there: the systems the READ holds
        self.pairing: Optional["Pairing"] = None                   # set by `score_file` when the read's record gives the notes' places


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
        cseq: List[Optional[Tuple[int, int, int, int]]] = []
        for m in ms:
            w.measures += 1
            cells: Counter = Counter()
            for el in m.iter("note"):
                c = cell_of_rg(el.get("rg"))
                if c:
                    cells[c] += 1
                    w.pages.add(c[0])
                    w.glyphs[el.get("rg")] = c
            if len(cells) > 1:
                w.multi_cell += 1
            cell = cells.most_common(1)[0][0] if cells else None
            if cell:
                ncells[cell[:2]] = max(ncells.get(cell[:2], 0), cell[3] + 1)
                nsys[cell[0]] = max(nsys.get(cell[0], 0), cell[1] + 1)
            seq.append(cell)
            # ROADMAP 2.522 (2): a bar with no glyph of its own whose notes carry the CELL's stamp (a whole-bar rest from a cell verdict) is
            # placed by it, exactly -- before, only a guess from its neighbours (`_fill_gaps`) could place it, and none could at a run's end.
            cc: Counter = Counter(c for c in (cell_of_cell_rg(el.get("rg")) for el in m.iter("note")) if c)
            cseq.append(cc.most_common(1)[0][0] if (cc and not cells) else None)
        parts.append((part, ms, marks, seq, mflags, cseq))
    w.ncells = dict(ncells)
    for part, ms, marks, seq, mflags, cseq in parts:
        tmarks = None
        full = _fill_gaps([g if g is not None else c for g, c in zip(seq, cseq)], ncells, nsys, w.pages)
        div_now: Optional[int] = None
        time_now: Optional[str] = None          # ROADMAP 2.773: the `<time>` in force in this part, and the page that first wrote it
        time_page: Optional[int] = None
        for mi, m in enumerate(ms):
            d_ = m.find("attributes/divisions")
            if d_ is not None:
                div_now = int(d_.text)
            t_ = m.find("attributes/time")
            if t_ is not None:
                shown = "%s/%s" % (t_.findtext("beats"), t_.findtext("beat-type"))
                if shown != time_now:
                    time_now, time_page = shown, None
            cell = full[mi]
            if time_now is not None and time_page is None and cell is not None:
                time_page = cell[0]
            if cell is None:
                w.unplaced += 1
                continue
            if seq[mi] is None and cseq[mi] is not None:
                w.cell_stamped += 1
            elif seq[mi] is None:
                w.filled += 1
            voices = written_events(m, legacy_chord_tie, div_now)
            # two parts' measures can carry one cell (a part the system does not hold is padded with a rest stamped from a neighbouring
            # staff): the bar is the one with the most stamped PITCHED notes of this cell, then the most stamped marks of it, then events
            stamped = [e for e in m.iter("note") if cell in (cell_of_rg(e.get("rg")), cell_of_cell_rg(e.get("rg")))]
            rank = (sum(1 for e in stamped if e.find("pitch") is not None), len(stamped), sum(len(v) for v in voices))
            keep = w.bars.get(cell)
            if keep is None or rank > keep["rank"]:
                if tmarks is None:
                    tmarks = part_marks_timed(part)
                w.bars[cell] = dict(voices=voices, marks=marks[mi], part=part.get("id"), rank=rank, number=m.get("number"), filled=seq[mi] is None,
                                    red_marks=red_marks_of(m), mark_flags=mflags[mi], slur_ends=slur_ends_of(m, div_now),
                                    accent_t=accent_onsets_of(m, div_now), staccato_t=accent_onsets_of(m, div_now, "staccato"),
                                    marks_t=tmarks[mi], meter=None if time_now is None else (time_now, time_page))
    return w


def meter_of_page(w: "Written", page: int) -> Dict[str, Any]:
    """ROADMAP 2.773: did the file have a time signature in force on `page`? {bars, without, meter: "2/4" | None, from_page}."""
    ms = [b.get("meter") for c, b in w.bars.items() if c[0] == page]
    have = [x for x in ms if x]
    first = min(have, key=lambda x: (x[1] if x[1] is not None else page, x[0])) if have else None
    return dict(bars=len(ms), without=len(ms) - len(have), meter=first[0] if first else None, from_page=first[1] if first else None)


def meter_line(page: int, m: Dict[str, Any], arm: str = "") -> str:
    head = "p%d%s: " % (page, " (%s)" % arm if arm else "")
    if m["meter"] is None:
        return head + "NO METER -- bar rests and bar sums are not judged fairly on this page"
    part = "" if not m["without"] else (" | NO METER on %d of %d bars -- bar rests and bar sums there are not judged fairly" % (m["without"], m["bars"]))
    return head + "meter: known from page %s (%s)%s" % (m["from_page"], m["meter"], part)


def _no_meter_rest_wrong(items: Sequence[dict]) -> int:
    return sum(1 for i in items if i.get("no_meter") and i["verdict"] == "wrong")


# ───────────────────────────── ROADMAP 2.618: his bar found by its PLACE on the page ─────────────────────────────

#: ROADMAP 2.618 (Sean 2026-12-22, "Start those other 3 lanes"; Probe AV). His bar is the bar printed inside the box he answered; ours is his
#: only when its own notes and rests stand at that place on the page. Before, his bar was paired with ours by CELL NUMBER, so where our read
#: cut a system into one bar too few (a barline missed) or too many (a barline invented) every later bar of that system was scored against
#: the wrong bar (full-size Litolff p7 system 0, p8 system 1 on 12-21). The place of a written note is its glyph's box on the page (the
#: read's record, `glyph_box` -> `bbox_page_px`): a box only says where the note was found; it decides nothing about the note. A cut is the
#: SYSTEM's (every staff of a system holds the same bars); each note is located on its OWN staff's bar box, never another staff's.
#: The notes of a bar of ours that holds two of his (MERGED) or of his bar we wrote as two (SPLIT) are scored each at its own place, against
#: the bar of his it stands in -- so a mark printed, read and written right at its place is right; every lost item of such a bar hangs on
#: ONE first loss per staff, the barline (`name_first_losses`). (Lane 2.618's dry run also tried holding the whole bar as "cut wrong":
#: on the 12-21 full-size p8 it turned 36 more items right->not-right than placing them did, every one a note or mark of his bar 268
#: written right at its place; on p7 it left 10 notes of his bar 219 unscored that stand right at their place.)
CUT_WORDS = {"merged": "barline missed", "split": "barline invented"}


def glyph_boxes(record: Any, pages: Iterable[int], wanted: Iterable[str]) -> Dict[str, Tuple[float, float, float, float]]:
    """The page box of every written note's glyph (`wanted`: the file's glyph stamps) on `pages`, streamed from the read's record (never
    loaded whole)."""
    from .judged import iter_array
    keep, want = set(pages), set(wanted)
    out: Dict[str, Tuple[float, float, float, float]] = {}
    for o in iter_array(pathlib.Path(record), "observations"):
        if o.get("quantity") != "glyph_box" or o.get("subject") not in want:
            continue
        c = cell_of_rg(o["subject"])
        bb = (o.get("detail") or {}).get("bbox_page_px")
        if c and c[0] in keep and isinstance(bb, list) and len(bb) == 4:
            out[o["subject"]] = tuple(float(v) for v in bb)
    return out


def sibling_record(xml_path: Any) -> Optional[pathlib.Path]:
    """`X.musicxml` -> `X.mini-record.json` beside it (`lane_report.run_arm`), else None."""
    p = pathlib.Path(xml_path)
    r = p.with_name(p.name[:-len(".musicxml")] + ".mini-record.json") if p.name.endswith(".musicxml") else None
    return r if r is not None and r.exists() else None


class Pairing:
    """ROADMAP 2.618. Per page and system: which bar of ours stands in each of his bar boxes.
    `his[(page, system, his_cell)]` = dict(rel, ours, group): rel `same` (one bar of ours, standing in this box only), `merged` (one bar of
    ours whose notes stand in this box AND the next: a barline missed; `group` = his cells it holds), `split` (two or more bars of ours stand
    in this box: a barline invented; `ours` in order), or None (no bar of ours stands there). `loc[rg]` = the his cell a written note's
    glyph centre stands in, on its own staff. `ours[(page, system, our_cell)]` = his cells that bar of ours stands in."""

    def __init__(self) -> None:
        self.his: Dict[Tuple[int, int, int], dict] = {}
        self.ours: Dict[Tuple[int, int, int], List[int]] = {}
        self.loc: Dict[str, int] = {}
        self.cut_systems: List[dict] = []
        self.identity: set = set()          # (page, system) whose every bar of ours stands in his bar of the same number
        self.stray = 0                      # written notes standing in a box another bar of ours owns (reported, never moved)
        self.no_box = 0                     # written notes whose glyph has no box in the record
        self.outside = 0                    # written notes standing in none of his boxes on their staff

    def same_cell(self, page: int, system: int) -> bool:
        return (page, system) in self.identity


def build_pairing(w: "Written", boxes: Dict[str, Tuple[float, float, float, float]], truth_pages: Dict[int, List[dict]]) -> Pairing:
    P = Pairing()
    for page, tbars in truth_pages.items():
        hbox: Dict[Tuple[int, int], List[Tuple[int, float, float]]] = defaultdict(list)
        hcells: Dict[int, set] = defaultdict(set)
        hbar: Dict[Tuple[int, int], str] = {}
        for b in tbars:
            pl = b["place"]
            bb = pl.get("cell_box_page_px")
            hcells[pl["system"]].add(pl["cell"])
            hbar.setdefault((pl["system"], pl["cell"]), str(pl.get("bar")))
            if bb:
                hbox[(pl["system"], pl["staff"])].append((pl["cell"], float(bb[0]), float(bb[2])))
        edges: Dict[int, Dict[int, Counter]] = defaultdict(lambda: defaultdict(Counter))
        for rg, (pg, sy, st, ce) in w.glyphs.items():
            if pg != page or sy not in hcells:
                continue
            bb = boxes.get(rg)
            if bb is None:
                P.no_box += 1
                continue
            cx = (bb[0] + bb[2]) / 2
            hit = [h for h, x0, x1 in hbox.get((sy, st), ()) if x0 <= cx < x1]
            if not hit:
                P.outside += 1
                continue
            P.loc[rg] = hit[0]
            edges[sy][ce][hit[0]] += 1
        for sy in sorted(hcells):
            by_o = edges[sy]
            home = {o: max(c.items(), key=lambda kv: (kv[1], -kv[0]))[0] for o, c in by_o.items()}
            owner: Dict[int, set] = defaultdict(set)
            for o, h in home.items():
                owner[h].add(o)
            span = {o: sorted({home[o]} | {h for h in by_o[o] if not owner.get(h)}) for o in by_o}
            P.stray += sum(n for o in by_o for h, n in by_o[o].items() if h not in span[o])
            # a bar of ours with no glyph of its own (whole-bar rests stamped by their cell on every staff) stands where its neighbours say,
            # only when the bars of ours and his between them run one for one
            placed = sorted(span)
            for o in range(w.ncells.get((page, sy), 0)):
                if o in span:
                    continue
                lo = [a for a in placed if a < o]
                hi = [b for b in placed if b > o]
                h = None
                if lo and hi and (hi[0] - lo[-1]) == (span[hi[0]][0] - span[lo[-1]][-1]):
                    h = span[lo[-1]][-1] + (o - lo[-1])
                elif lo and not hi:
                    h = span[lo[-1]][-1] + (o - lo[-1])
                elif hi and not lo:
                    h = span[hi[0]][0] - (hi[0] - o)
                if h is not None and h in hcells[sy] and not owner.get(h):
                    span[o] = [h]
                    owner[h].add(o)
            for o, hs in span.items():
                P.ours[(page, sy, o)] = hs
            ident = True
            cuts = []
            for h in sorted(hcells[sy]):
                os_ = sorted(o for o, hs in span.items() if h in hs)
                if not os_:
                    rel = None
                    group: List[int] = []
                elif len(os_) == 1 and len(span[os_[0]]) == 1:
                    rel, group = "same", [h]
                elif len(os_) == 1:
                    rel, group = "merged", list(span[os_[0]])
                else:
                    rel, group = "split", [h]
                P.his[(page, sy, h)] = dict(rel=rel, ours=os_, group=group, bars=[hbar.get((sy, g)) for g in group])
                if rel != "same" or os_ != [h]:
                    ident = False
                if rel == "split" or (rel == "merged" and not any(c["kind"] == "merged" and c["ours"] == os_ for c in cuts)):
                    cuts.append(dict(page=page, system=sy, kind=rel, ours=os_, his_cells=list(group),
                                     his_bars=[hbar.get((sy, g)) for g in group]))
            extra_ours = sorted(o for o in range(w.ncells.get((page, sy), 0)) if o not in span)
            if ident:           # every bar of his is the bar of ours of its own number (a bar of ours he did not answer stands in no box of his)
                P.identity.add((page, sy))
            else:
                off_ = [h for h in sorted(hcells[sy]) if P.his[(page, sy, h)]["rel"] != "same" or P.his[(page, sy, h)]["ours"] != [h]]
                first_off = off_[0] if off_ else None
                P.cut_systems.append(dict(page=page, system=sy, ours=w.ncells.get((page, sy), 0), his=len(hcells[sy]), cuts=cuts,
                                          from_bar=hbar.get((sy, first_off)) if first_off is not None else None, unplaced_ours=extra_ours,
                                          his_unplaced=[hbar.get((sy, h)) for h in sorted(hcells[sy]) if P.his[(page, sy, h)]["rel"] is None]))
    return P


def _voice_len(v: List[dict]) -> float:
    return sum(e["dur_q"] or 0.0 for e in v)


def _piece_of_merged(w: "Written", page: int, system: int, staff: int, o: int, group: List[int], h: int) -> Optional[dict]:
    """ROADMAP 2.618 (MERGED, scored by place). His bar `h` of the bars `group` that our bar `o` holds: the written notes and rests of `o` that
    stand inside his box `h` (each by its own glyph; a note with no glyph of its own -- an invisible time-keeper -- goes with the note before
    it in its voice, else the one after), timed from where his bar starts in ours (the earliest onset of a note standing in it); the marks,
    slur ends and accents written inside that time span. A voice none of whose notes has a place goes to none of his bars."""
    B = w.bars.get((page, system, staff, o))
    if B is None:
        return None
    loc = w.pairing.loc
    placed_voices = []
    for v in B["voices"]:
        pl = [loc.get(e.get("rg")) if e.get("rg") else None for e in v]
        for i in range(len(pl)):
            if pl[i] is None and i > 0:
                pl[i] = pl[i - 1]
        for i in range(len(pl) - 2, -1, -1):
            if pl[i] is None:
                pl[i] = pl[i + 1]
        placed_voices.append((v, pl, onsets(v)))
    start: Dict[int, Optional[float]] = {}
    for g in group:
        ts = [t for v, pl, on in placed_voices for e, p_, t in zip(v, pl, on) if p_ == g and not e.get("hidden")]
        start[g] = min(ts) if ts else None
    start[group[0]] = 0.0
    if start.get(h) is None:
        return dict(B, voices=[], marks=[], marks_t=[], slur_ends=[], accent_t=[], staccato_t=[], piece_of=o)
    T0 = start[h]
    later = [start[g] for g in group if g > h and start.get(g) is not None]
    T1 = min(later) if later else float("inf")
    voices = []
    for v, pl, on in placed_voices:
        evs = [(e, t) for e, p_, t in zip(v, pl, on) if p_ == h]
        if not evs:
            continue
        lead = evs[0][1] - T0
        voices.append(([_hidden_event(round(lead, 4))] if lead > 1e-6 else []) + [e for e, _t in evs])
    inside = lambda t: t is None or (T0 - 1e-6 <= t < T1 - 1e-6)      # noqa: E731
    mt = [(k, t) for k, t in B.get("marks_t") or [] if inside(t)]
    return dict(B, voices=voices, marks=[k for k, _t in mt], marks_t=[(k, None if t is None else round(t - T0, 4)) for k, t in mt],
                slur_ends=[dict(e, t=round(e["t"] - T0, 4)) for e in B["slur_ends"] if inside(e["t"])],
                accent_t=[round(t - T0, 4) for t in B["accent_t"] if inside(t)],
                staccato_t=[round(t - T0, 4) for t in B["staccato_t"] if inside(t)], piece_of=o)


def _join_split(w: "Written", page: int, system: int, staff: int, ours: List[int]) -> Optional[dict]:
    """ROADMAP 2.618 (SPLIT). His one bar that our bars `ours` divide: our bars played one after the other, each later one timed from where
    the one before it ends (its longest voice); marks and slur ends likewise."""
    bars = [w.bars.get((page, system, staff, o)) for o in ours]
    if all(b is None for b in bars):
        return None
    voices: List[List[dict]] = []
    marks, marks_t, slur_ends, acc, sta, red, flags = [], [], [], [], [], [], {}
    off = 0.0
    for B in bars:
        if B is None:
            continue
        for k, v in enumerate(B["voices"]):
            if k >= len(voices):
                voices.append([])
            gap = off - _voice_len(voices[k])
            if gap > 1e-6:
                voices[k].append(_hidden_event(round(gap, 4)))
            voices[k].extend(v)
        marks += B["marks"]
        marks_t += [(m_, None if t is None else round(t + off, 4)) for m_, t in B.get("marks_t") or []]
        slur_ends += [dict(e, t=round(e["t"] + off, 4)) for e in B["slur_ends"]]
        acc += [round(t + off, 4) for t in B["accent_t"]]
        sta += [round(t + off, 4) for t in B["staccato_t"]]
        red += B["red_marks"]
        flags.update(B["mark_flags"])
        off += max([_voice_len(v) for v in B["voices"]] or [0.0])
    first = next(b for b in bars if b is not None)
    return dict(first, voices=voices, marks=marks, marks_t=marks_t, slur_ends=slur_ends, accent_t=acc, staccato_t=sta, red_marks=red,
                mark_flags=flags, joined=list(ours))


def bar_at(w: "Written", page: int, system: int, staff: int, cell: int) -> Tuple[Optional[dict], Optional[dict]]:
    """ROADMAP 2.618. (the written bar that stands in his bar box (page, system, staff, cell), how it was paired). With no pairing (no record
    beside the file) or where the system's cut agrees bar for bar, the bar of the same cell number, exactly as before."""
    P = w.pairing
    if P is None or P.same_cell(page, system):
        return w.bars.get((page, system, staff, cell)), None
    pr = P.his.get((page, system, cell))
    if pr is None or pr["rel"] is None:
        return None, dict(rel=None, ours=[], group=[], bars=[])
    if pr["rel"] == "same":
        return w.bars.get((page, system, staff, pr["ours"][0])), pr
    key = (page, system, staff, cell)
    cache = w.__dict__.setdefault("_pieces", {})
    if key not in cache:
        cache[key] = (_piece_of_merged(w, page, system, staff, pr["ours"][0], pr["group"], cell) if pr["rel"] == "merged"
                      else _join_split(w, page, system, staff, pr["ours"]))
    return cache[key], pr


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


_PN = re.compile(r"([A-G])(bb|b|#|x)?(-?\d+)")
_ALT = {"": 0, "b": -1, "bb": -2, "#": 1, "x": 2}
_STEP_I = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
_STEP_SEMI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def pitch_distance(a: str, b: str) -> Tuple[int, int]:
    """(diatonic steps apart, semitones apart) of two spelled pitches ('Eb5', 'F#4'); a name that is not a pitch is (99, 99)."""
    ma, mb = _PN.fullmatch(a or ""), _PN.fullmatch(b or "")
    if not ma or not mb:
        return 99, 99
    da = int(ma.group(3)) * 7 + _STEP_I[ma.group(1)]
    db = int(mb.group(3)) * 7 + _STEP_I[mb.group(1)]
    sa = int(ma.group(3)) * 12 + _STEP_SEMI[ma.group(1)] + _ALT[ma.group(2) or ""]
    sb = int(mb.group(3)) * 12 + _STEP_SEMI[mb.group(1)] + _ALT[mb.group(2) or ""]
    return abs(da - db), abs(sa - sb)


def score_bar(truth: List[List[dict]], got: List[List[dict]], page: int, pl: dict, string_staff: bool, out: List[dict]) -> None:
    """The 2.448 scorer's bar matching, each outcome an item. ROADMAP 2.507 (CHORD PAIRING): a truth note is paired to the written note
    of ITS OWN pitch and onset first, for the whole bar; only then is a leftover truth note paired with a leftover written note at its
    onset -- the NEAREST in pitch, never the first in order. (Before, a chord with one member unwritten paired the truth note with the
    chord's other written member, which the next truth note then lacked: one missing member scored as one wrong note and one unwritten.)
    Rests, extras and the item list are as before; each item also carries its onset `t` (and a written note's `wt`) for `name_first_losses`."""
    bar = pl.get("bar")
    tn, tr = _items_of(truth)
    longest: Dict[float, float] = {}
    for (t, p, q, *_r) in tn:
        longest[t] = max(longest.get(t, 0), q)
    gn, gr = _items_of(got)
    gn_left, gr_left = list(gn), list(gr)
    # ROADMAP 2.593 r8: the written notes (onset, pitch) that start a tie or slur the file wrote GUESSED: a truth tie on such a note that the
    # file did not write as a tie is seen BLUE (the file wrote a guessed arc there), never hidden
    arc_blue = {(round(t_, 4), pname(p_["step"], p_["octave"], p_["alter"])) for v_ in got for t_, e_ in zip(onsets(v_), v_)
                if not e_["rest"] for p_ in e_["pitches"] if p_.get("arc_blue")}
    # ROADMAP 2.621: the written notes that start an arc seen and not joined (kind open): his tie there, not written as a tie, is SEEN, never wrong
    arc_seen = {(round(t_, 4), pname(p_["step"], p_["octave"], p_["alter"])) for v_ in got for t_, e_ in zip(onsets(v_), v_)
                if not e_["rest"] for p_ in e_["pitches"] if p_.get("arc_seen")}
    n0 = len(out)

    def add(kind, sub, verdict, flag, tru, gt, t=None, **kw):
        it = _item(kind, page, pl, sub, verdict, flag, tru, gt, bar)
        it["t"] = t
        it["q"] = _TQ.get((kind, sub, t))
        it.update(kw)
        out.append(it)
        return it

    _TQ = {}
    for (t, p, q, *_r) in tn:
        for k_ in ("pitch", "value", "tie", "slash"):
            _TQ[(k_, "beat %g %s" % (t, p), t)] = q
    for (t, q) in [(x[0], x[1]) for x in tr]:
        _TQ[("rest", "beat %g rest" % t, t)] = q if isinstance(q, (int, float)) else None
    pair: Dict[int, Optional[tuple]] = {}
    for i, (t, p, q, *_r) in enumerate(tn):                  # pass 1: the note's own pitch at its own onset
        for g in gn_left:
            if g[0] == t and g[1] == p:
                gn_left.remove(g)
                pair[i] = g
                break
    left = [i for i in range(len(tn)) if i not in pair]       # pass 2: a leftover with a leftover at its onset, nearest pitch first
    cand = sorted(((pitch_distance(tn[i][1], g[1]), i, k, g) for i in left for k, g in enumerate(gn_left) if g[0] == tn[i][0]),
                  key=lambda c: (c[0], c[1], c[2]))
    taken = set()
    for _d, i, _k, g in cand:
        if i in pair or id(g) in taken:
            continue
        taken.add(id(g))
        pair[i] = g
    gn_left = [g for g in gn_left if id(g) not in taken]
    exact = {i for i in pair if pair[i][1] == tn[i][1]}

    for i, (t, p, q, tie, sl, _) in enumerate(tn):
        sub = "beat %g %s" % (t, p)
        g = pair.get(i)
        if g is not None and i in exact:
            chord_ok = string_staff and q < g[2] == longest.get(t)
            add("pitch", sub, "right", g[5], p, g[1], t)
            if g[2] == q or chord_ok:
                add("value", sub, "right", g[5], "%g" % q, "%g" % g[2], t)
            else:
                add("value", sub, "wrong", g[5], "%g" % q, "%g" % g[2], t)
            if tie and not g[3] and (g[0], g[1]) in arc_seen:
                add("tie", sub, "seen", "blue", "tied", "seen arc (kind open)", t, seen_how="on his note")
            elif tie or g[3]:
                add("tie", sub, "right" if tie == g[3] else "wrong", "blue" if (tie != g[3] and (g[0], g[1]) in arc_blue) else g[5],
                    "tied" if tie else "not tied", "tied" if g[3] else "not tied", t)
            if sl:
                ts, ws = int(sl), int(g[4] or 0)      # strokes: Sean's `*` count against the file's `<tremolo>`
                add("slash", sub, "right" if ws == ts else "wrong" if ws else "unread", g[5] if ws else None,
                    "%d stroke%s" % (ts, "" if ts == 1 else "s"), ("%d stroke%s" % (ws, "" if ws == 1 else "s")) if ws else "", t)
            continue
        if g is not None:
            add("pitch", sub, "wrong", g[5], p, g[1], t)
            add("value", sub, "right" if g[2] == q else "wrong", g[5], "%g" % q, "%g" % g[2], t)
        else:
            rest_there = [r for r in gr_left if r[0] == t]
            if rest_there:
                gr_left.remove(rest_there[0])
                add("pitch", sub, "wrong", rest_there[0][2], p, "a rest", t)
            else:
                add("pitch", sub, "unread", None, p, "", t)
                add("value", sub, "unread", None, "%g" % q, "", t)
        if tie:
            add("tie", sub, "unread", "blue" if (g is not None and (g[0], g[1]) in arc_blue) else None, "tied", "", t)
        if sl:
            add("slash", sub, "unread", None, "slash", "", t)
    for (t, q) in [(x[0], x[1]) for x in tr]:
        sub = "beat %g rest" % t
        same = [r for r in gr_left if r[0] == t]
        if same:
            r = same[0]
            gr_left.remove(r)
            add("rest", sub, "right" if r[1] == q else "wrong", r[2], "%s" % q, "%s" % r[1], t)
            continue
        note_there = [g for g in gn_left if g[0] == t]
        if note_there:
            for g in note_there:
                gn_left.remove(g)
            add("rest", sub, "wrong", note_there[0][5], "a rest", "+".join(g[1] for g in note_there), t)
        else:
            add("rest", sub, "unread", None, "a rest", "", t)
    for g in gn_left:
        add("extra", "beat %g %s" % (g[0], g[1]), "wrong", g[5], "none", g[1], g[0], wq=g[2])
    for r in gr_left:
        add("extra", "beat %g rest" % r[0], "wrong", r[2], "none", "rest", r[0], wq=r[1])
    _shifted_overlay(tn, tr, pair, exact, out[n0:])


def _ikey(it: dict) -> tuple:
    return (it["kind"], it["page"], it["system"], it["staff"], it["cell"], it["sub"])


def _shifted_overlay(tn: list, tr: list, pair: Dict[int, tuple], exact: set, local: List[dict]) -> None:
    """ROADMAP 2.507 (SHIFTED). One early wrong event in a bar -- a rest boxed over a head, a meter digit read as a head, an extra note --
    moves every later event of its voice by its own length, and the old pairing (by time slot) then scores each later note that was
    written RIGHT as 'unwritten' (or 'wrong' against the note that now stands in its slot) plus one 'extra'. A truth note or rest that is
    not right, and a written note or rest that no truth note claimed (a leftover, or one paired 'wrong'), are paired here by sequence: the
    same pitch (or a rest) and the same value, at a time that differs by ONE amount d for the whole run. A run of two or more such pairs
    is shifted; a run of one only where the truth note is wholly unwritten and the written note is a plain extra (nothing else claims
    either). The verdicts are NOT changed (`score` counts what it always counted); each member item gets `via="shifted"`, `shift=d` and
    `hang` = the key of the one early event the run hangs on (the earliest leftover event of the bar before the run; a second run hangs
    on the latest leftover event before it); no early event found = the run's first note is its own first loss (`hang` absent)."""
    by = {(i["kind"], i["sub"]): i for i in local}
    T: List[dict] = []
    W: List[dict] = []
    for i, n in enumerate(tn):
        if i in exact:
            # the right pitch at the right onset but another VALUE is a coincidence of the slot when a shift explains it better (a note
            # of a repeated pitch lands where the shifted one stands): its value, tie and slash may join a run; its pitch stays right
            vi = by.get(("value", "beat %g %s" % (n[0], n[1])))
            if vi is not None and vi["verdict"] == "wrong":
                T.append(dict(t=n[0], name=n[1], q=n[2], item=vi, kinds=("value", "tie", "slash"), sub=vi["sub"], whole=False))
                W.append(dict(t=pair[i][0], name=pair[i][1], q=pair[i][2], extra=None))
            continue
        T.append(dict(t=n[0], name=n[1], q=n[2], item=by.get(("pitch", "beat %g %s" % (n[0], n[1]))), kinds=("pitch", "value", "tie", "slash"),
                      sub="beat %g %s" % (n[0], n[1]), whole=False))
    for r in tr:
        it = by.get(("rest", "beat %g rest" % r[0]))
        if it is not None and it["verdict"] != "right":
            T.append(dict(t=r[0], name="rest", q=r[1], item=it, kinds=("rest",), sub="beat %g rest" % r[0], whole=False))
    for i, g in pair.items():
        # a written note that stands one accidental from its own truth note's pitch (Bb3 written B3) is that note's wrong spelling, not
        # a note of the run
        if i not in exact and pitch_distance(tn[i][1], g[1])[0] != 0:
            W.append(dict(t=g[0], name=g[1], q=g[2], extra=None))
    for it in local:
        if it["kind"] == "extra":
            nm = "rest" if it["got"] == "rest" else it["got"]
            W.append(dict(t=it["t"], name=nm, q=it.get("wq"), extra=it))
    # candidate pairs of NOTES, grouped by the one shift that explains them; rests only join a run notes have already made (a bar of
    # eighth rests pairs with itself at any distance)
    groups: Dict[float, List[Tuple[int, int]]] = defaultdict(list)
    for a, x in enumerate(T):
        for b, y in enumerate(W):
            if x["name"] != "rest" and x["name"] == y["name"] and x["q"] == y["q"] and round(y["t"] - x["t"], 4) != 0:
                groups[round(y["t"] - x["t"], 4)].append((a, b))
    used_t, used_w = set(), set()
    chains: List[Tuple[float, List[Tuple[int, int]]]] = []
    for d, _g in sorted(groups.items(), key=lambda kv: (-len(kv[1]), abs(kv[0]))):
        got: List[Tuple[int, int]] = []
        ut, uw = set(), set()
        for a, b in sorted(_g, key=lambda ab: (T[ab[0]]["t"], ab[0], ab[1])):
            if a in used_t or b in used_w or a in ut or b in uw:
                continue
            got.append((a, b))
            ut.add(a)
            uw.add(b)
        solo_ok = len(got) == 1 and (T[got[0][0]]["item"] or {}).get("verdict") == "unread" and W[got[0][1]]["extra"] is not None
        if len(got) >= 2 or solo_ok:
            for a, x in enumerate(T):
                if x["name"] != "rest" or a in used_t or a in ut:
                    continue
                for b, y in enumerate(W):
                    if y["name"] == "rest" and b not in used_w and b not in uw and y["q"] == x["q"] and round(y["t"] - x["t"], 4) == d:
                        got.append((a, b))
                        ut.add(a)
                        uw.add(b)
                        break
            chains.append((d, got))
            used_t |= ut
            used_w |= uw
    if not chains:
        return
    member_ids = set()
    for d, got in chains:
        for a, b in got:
            member_ids.add(id(T[a]["item"]))
            if W[b]["extra"] is not None:
                member_ids.add(id(W[b]["extra"]))
    cands = []
    for it in local:
        if id(it) in member_ids or it["verdict"] == "right":
            continue
        if it["kind"] == "pitch" and it["verdict"] == "wrong" and by.get(("value", it["sub"]), {}).get("verdict") == "right":
            continue            # the wrong note has the right length: it moves nothing after it
        if it["kind"] in ("pitch", "rest", "extra") or (it["kind"] == "value" and by.get(("pitch", it["sub"]), {}).get("verdict") == "right"):
            cands.append(it)
    chains.sort(key=lambda c: min(min(T[a]["t"], W[b]["t"]) for a, b in c[1]))
    prev_first = None
    last_top = None
    for d, got in chains:
        first = min(min(T[a]["t"], W[b]["t"]) for a, b in got)
        before = [c for c in cands if c["t"] is not None and c["t"] < first] or [c for c in cands if c["t"] is not None and c["t"] <= first]
        root = None
        if before:
            if prev_first is not None:
                later = [c for c in before if c["t"] >= prev_first]
                root = max(later, key=lambda c: c["t"]) if later else min(before, key=lambda c: c["t"])
            else:
                root = min(before, key=lambda c: c["t"])
        order = sorted(got, key=lambda ab: (T[ab[0]]["t"], ab[0]))
        occupier = None
        if root is None:
            # no early event of its own: the first truth note of the run, when ANOTHER written note (a rest, a note) stands in its slot, is
            # the early event itself -- the head that was boxed or read as something else is the one that moved the rest of the voice
            for a, b in order:
                it = T[a]["item"]
                if T[a]["t"] == first and it is not None and it["kind"] == "pitch" and it["verdict"] == "wrong":
                    occupier = it
                    break
        prev_first = first
        top = _ikey(root) if root is not None else (_ikey(occupier) if occupier is not None else last_top)
        last_top = top if top is not None else last_top
        for n_, (a, b) in enumerate(order):
            x, y = T[a], W[b]
            first_no_root = top is None and n_ == 0
            for it in local:
                if it["sub"] == x["sub"] and it["kind"] in x["kinds"]:
                    if it is occupier or (occupier is not None and _ikey(it) == top):
                        continue
                    it["via"], it["shift"] = "shifted", d
                    if top is not None and not (_ikey(it) == top):
                        it["hang"] = top
            if y["extra"] is not None:
                y["extra"]["via"], y["extra"]["shift"] = "shifted", d
                if top is not None:
                    y["extra"]["hang"] = top
        if top is None:
            for a, b in order[:1]:
                for it in local:
                    if it["sub"] == T[a]["sub"] and it["kind"] in T[a]["kinds"]:
                        it.pop("hang", None)


def score_accents(marks: str, got_t: Sequence[float], page: int, pl: dict, out: List[dict], bar, kind: str = "accent") -> None:
    """ROADMAP 2.617 r2 (Sean, 2026-12-22: "Getting accents correct is important. Those need to fall in the correct notes"). His `accent@<beat>`
    is RIGHT only when the file wrote an accent on the note or chord that STARTS at his beat (`_same_t`, the slur ends' tolerance, in the same
    time frame); each written accent answers one of his. His accent with no written accent at its beat is `unread` and a written accent no
    accent of his answers is an `extra accent`: both show. NEVER by count, never a staccato, never another staff's (a bar is one staff's).
    An accent of his with no beat (`accent` without `@`) takes any written accent left over.
    ROADMAP 2.617 r3 (Sean, 2026-12-22: "Stacato and accents need to be attached to a specific note. It doesn't matter what pitch they are or
    how many heads are on the stem."): `kind="staccato"` is the same rule, by this same code, for his `staccato@<beat>` and the file's
    `<staccato/>`; a chord takes the mark once, whatever its pitches or heads; an accent is never a staccato and a staccato never an accent."""
    truth = [t for k, t in parse_marks(marks) if canon([k]) == [kind]]
    free = list(got_t)
    match: Dict[int, bool] = {}
    for n, t in enumerate(truth):
        if t is None:
            continue
        hit = next((g for g in free if _same_t(g, t)), None)
        if hit is not None:
            free.remove(hit)
            match[n] = True
    for n, t in enumerate(truth):
        if t is None and free:
            free.pop(0)
            match[n] = True
    for n in range(len(truth)):
        if match.get(n):
            out.append(_item("mark:" + kind, page, pl, "%s #%d" % (kind, n), "right", "plain", kind, kind, bar))
        else:
            out.append(_item("mark:" + kind, page, pl, "%s #%d" % (kind, n), "unread", None, kind, "", bar))
    for j in range(len(free)):
        out.append(_item("mark:" + kind, page, pl, "extra %s #%d" % (kind, j), "wrong", "plain", "none", kind, bar))


def score_marks(truth: List[str], got: List[str], page: int, pl: dict, out: List[dict], kinds: Sequence[str],
                flags: Optional[Dict[str, str]] = None) -> None:
    """Marks in a bar, matched by what they are (2.448): same mark = right; another mark of the same kind (fff for ff) = wrong; a truth mark
    the file lacks = unread; one the truth lacks = wrong. A mark the file saw and could not name stands as unread, never wrong."""
    bar = pl.get("bar")
    flags = flags or {}
    for kind in kinds:
        tc = Counter(k for k in truth if mark_kind(k) == kind)
        gc = Counter(k for k in got if mark_kind(k) == kind)
        if kind == "word":
            flags = dict(flags)
            gc = _join_hyphens(tc, gc, flags)      # ROADMAP 2.617 r2: his hyphen is our space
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
            # ROADMAP 2.594 r3: a dynamic the file wrote BLUE as `dyn.` with its candidates (a narrowed dynamic, `export._dynamic_guess`) is SEEN
            # blue, never hidden (Litolff p2 Violin II bar 26 p); a red `slur?` word is unchanged
            u_ = unk.pop(0)
            t_ = tl.pop(0)
            out.append(_item("mark:" + kind, page, pl, sub_of(t_, "t"), "unread", "blue" if u_ == "dyn?" else None, t_, "", bar))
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


# ───────────────────────────── ROADMAP 2.668: an arc whose OTHER END WAS NOT LOADED is not counted in the test ─────────────────────────────

#: ROADMAP 2.668 (Sean 2026-12-25, "any arc leaving the last system of a test is not counted in the test"; the rule's wording is OURS). The daytime
#: reads load chosen pages, never a whole movement. A tie or slur of his that leaves the last bar of a system whose FOLLOWING system (this page's
#: next system, else the next page's first) the read does not hold can never be joined by the reader: it is counted neither right nor lost, in
#: either direction, and printed as its own count (`other_end_not_loaded`), never hidden. The same holds for the arc's other half: one that
#: ENTERS the first bar of a system whose PRECEDING system the read does not hold. NEVER where that system IS in the read; NEVER silently; a slur
#: that passes the barline and ends inside a loaded bar is not this case. Which systems a read holds comes from the written file itself
#: (`Written.ncells`: the systems whose notes it stamps), never from a list. A tie is his mark on its START note, so only the "leaves" half has
#: a tie item; a slur's two halves are the unpaired start and stop of `_truth_slurs`.


def _last_cells(truth: Dict[Tuple[str, int], List[dict]], plate: str) -> Dict[Tuple[int, int], int]:
    """{(page, system): his last answered cell} for the pages of `plate`: the print's own last bar of a system (a cell index restarts per system)."""
    out: Dict[Tuple[int, int], int] = {}
    for (pl_, pg), tb in truth.items():
        if pl_ != plate:
            continue
        for b in tb:
            k = (pg, b["place"]["system"])
            out[k] = max(out.get(k, -1), b["place"]["cell"])
    return out


def arc_edge(w: "Written", page: int, system: int, cell: int, last_cells: Dict[Tuple[int, int], int]) -> Tuple[bool, bool]:
    """ROADMAP 2.668. (leaves, enters) for his bar (page, system, cell): `leaves` = it is the last bar of its system and the system after it
    (the next of this page, else the next page's first) is not in the read; `enters` = it is the first bar of its system and the system before it
    (the previous of this page, else the last of the previous page) is not in the read."""
    held = w.ncells

    def last_system(pg: int) -> int:
        """The page's last system: the print's (his answered systems) or the file's, whichever runs further."""
        return max([sy for (p_, sy) in last_cells if p_ == pg] + [sy for (p_, sy) in held if p_ == pg] + [-1])

    after = (page, system + 1) if system < last_system(page) else (page + 1, 0)
    before = (page, system - 1) if system > 0 else (page - 1, last_system(page - 1))
    # the system's last bar is the further of his last answered cell and the file's own last bar there: a truth cut short inside a system, while the
    # file holds the next bar of it, leaves nothing (that bar is in the read). The first bar is cell 0 in both, so `enters` has no such weakness.
    last = max(last_cells.get((page, system), cell), held.get((page, system), 0) - 1)
    return cell >= last and after not in held, cell == 0 and before not in held


def _leaving_ties(truth_bar: dict) -> set:
    """The `sub` of every tie item of his bar whose tie leaves the bar: a note he ties with no later note of its pitch in the bar to tie to."""
    tn, _tr = _items_of(parse_bar(truth_bar["events"]))
    return {"beat %g %s" % (t, p) for (t, p, _q, tie, *_r) in tn if tie and not any(p2 == p and t2 > t for (t2, p2, *_x) in tn)}


def score_file(xml: str, plate: str, pages: Optional[Iterable[int]] = None, truth: Optional[Dict[Tuple[str, int], List[dict]]] = None,
               legacy_chord_tie: bool = False, record: Any = None) -> Dict[str, Any]:
    """Score one written file against Sean's answered bars of `plate` (the pages he answered, or `pages`). Returns {items, covered,
    not_covered, bars, unplaced}: a truth page the file holds no note of is `not_covered` and gets no items.
    ROADMAP 2.618: `record` (the read's `.mini-record.json`) gives each written note's place on the page; his bar is then paired with the
    bar of ours that stands in its box (`build_pairing`, `bar_at`), and a system we cut otherwise is reported (`cuts`). With no record the
    bars are paired by cell number, as before, and `paired_by` says so."""
    truth = load_truth(plate) if truth is None else truth
    w = read_written(xml, legacy_chord_tie)
    if record is not None:
        want = set(pages) if pages is not None else None
        tp = {page: tb for (pl_, page), tb in truth.items() if pl_ == plate and (want is None or page in want) and page in w.pages}
        w.pairing = build_pairing(w, glyph_boxes(record, tp, w.glyphs), tp)
    items: List[dict] = []
    covered, not_covered, bars = [], [], {}
    aside_ties: List[dict] = []       # ROADMAP 2.668: his ties that leave a system whose following system the read does not hold: no item
    last_cells = _last_cells(truth, plate)
    for (pl_, page), tbars in sorted(truth.items()):
        if pl_ != plate or (pages is not None and page not in set(pages)):
            continue
        if page not in w.pages:
            not_covered.append(page)
            continue
        covered.append(page)
        clef_judged = any(mark_kind(k) == "clef" for b_ in tbars for k in canon([x for x, _ in parse_marks(b_.get("marks") or "")]))
        mk = tuple(k for k in MARK_KINDS if k != "slur" and (clef_judged or k != "clef"))      # slurs are scored whole, below (2.507 r2)
        n_found = 0
        for b in tbars:
            pl = b["place"]
            got, pr = bar_at(w, page, pl["system"], pl["staff"], pl["cell"])
            n_found += got is not None
            n0 = len(items)
            score_bar(parse_bar(b["events"]), got["voices"] if got else [], page, pl, is_string_staff(pl.get("staff_name")), items)
            if got is not None and not got.get("meter"):      # ROADMAP 2.773: his bar rest on a bar with no `<time>` in force is counted apart
                for i_ in items[n0:]:
                    if i_["kind"] == "rest" and i_["truth"] == "bar" and i_["verdict"] == "wrong" and i_["got"] == "4.0":      # a plain whole rest
                        i_["no_meter"] = True
            if arc_edge(w, page, pl["system"], pl["cell"], last_cells)[0]:
                gone = _leaving_ties(b)
                if gone:
                    aside_ties.extend(dict(page=page, system=pl["system"], staff=pl["staff"], cell=pl["cell"], where=i["where"], sub=i["sub"],
                                           verdict=i["verdict"], side="leaves") for i in items[n0:] if i["kind"] == "tie" and i["truth"] == "tied" and i["sub"] in gone)
                    items[n0:] = [i for i in items[n0:] if not (i["kind"] == "tie" and i["truth"] == "tied" and i["sub"] in gone)]
            if "marks" in (b.get("kinds_complete") or []):
                n1 = len(items)
                tmarks = canon([k for k, _ in parse_marks(b.get("marks") or "")])
                gmarks = got["marks"] if got else []
                for art in ("accent", "staccato"):      # ROADMAP 2.617 r2/r3: an accent or a staccato is scored by its own note below, never by count
                    if art in mk:
                        tmarks, gmarks = [k for k in tmarks if k != art], [k for k in gmarks if k != art]
                score_marks(tmarks, gmarks, page, pl, items, mk, got["mark_flags"] if got else None)
                for art in ("accent", "staccato"):
                    if art in mk:
                        score_accents(b.get("marks") or "", got[art + "_t"] if got else [], page, pl, items, pl.get("bar"), art)
                _mark_onsets(b.get("marks") or "", items[n1:])
            _stamp(items, n0, got["red_marks"] if got else [])
            if pr is not None:
                _stamp_cut(items[n0:], pr)
        bars[page] = dict(answered=len(tbars), found=n_found)
    sl_items, unpaired, sl_counts = score_slurs(truth, w, plate, covered)
    items.extend(sl_items)
    name_first_losses(items)
    P = w.pairing
    aside_slurs = [u for u in unpaired if u.get("edge")]
    return dict(plate=plate, items=items, covered=covered, meter={page: meter_of_page(w, page) for page in covered},
                other_end_not_loaded=dict(ties=aside_ties, slurs=aside_slurs, n=len(aside_ties) + len(aside_slurs)), not_covered=not_covered, bars=bars, unplaced=w.unplaced, measures=w.measures,
                multi_cell=w.multi_cell, unpaired_slurs=unpaired, slur_counts=sl_counts, guess_flags=guess_flags_in(xml),
                paired_by="place" if P is not None else "cell number (no record beside the file)",
                cuts=P.cut_systems if P is not None else [],
                place_counts=dict(no_box=P.no_box, outside=P.outside, stray=P.stray) if P is not None else None,
                our_to_his={"%d/%d/%d" % k: v for k, v in sorted(P.ours.items()) if not P.same_cell(k[0], k[1])} if P is not None else {})


def _stamp_cut(items: List[dict], pr: dict) -> None:
    """ROADMAP 2.618: the items of his bar paired with a bar of ours of ANOTHER number carry `our_cells`; those of a cut bar (our bar holds
    two of his: merged; his bar is two of ours: split; no bar of ours stands in his box: not placed) carry `cut` and the bars it joins."""
    for it in items:
        it["our_cells"] = list(pr["ours"])
        if pr["rel"] != "same":
            it["cut"] = pr["rel"] or "not placed"
            it["cut_group"] = list(pr["group"])
            it["cut_bars"] = list(pr.get("bars") or [])


# ───────────────────────────── ROADMAP 2.507 round 2: a SLUR is one item, paired by its two ends ─────────────────────────────

#: The slur row counted slur ENDS matched within a bar by name only: a slur over three bars three times, a slur written with a wrong end
#: inside its bar right, an extra mark never on the note it sat on, "hidden" stamped per end. A slur is ONE thing now: its start and stop
#: paired through the truth by staff and order (Sean's marks name no voice), and through the written file by staff and the slur number the
#: file gave it (MusicXML's own pairing); then the two are compared end by end.
SLUR_TOL = 0.01
#: What a kind prints as. `slur` counts SLURS (one per start-and-stop pair); before ROADMAP 2.507 r2 the printed `mark:slur` counted slur ENDS.
KIND_LABEL = {"slur": "slur (each)"}


def _same_t(a: Optional[float], b: Optional[float]) -> bool:
    return a is not None and b is not None and abs(a - b) < SLUR_TOL


def _adjacent(a: dict, b: dict) -> bool:
    """Is truth bar `b` the bar right after `a` on one staff: the next cell, the next system's first, the next page's first."""
    pa, pb = a["place"], b["place"]
    if a["page"] == b["page"]:
        return (pb["system"] == pa["system"] and pb["cell"] == pa["cell"] + 1) or (pb["system"] == pa["system"] + 1 and pb["cell"] == 0)
    return b["page"] == a["page"] + 1 and pb["system"] == 0 and pb["cell"] == 0


def _cellkey(b: dict) -> tuple:
    p = b["place"]
    return (b["page"], p["system"], p["staff"], p["cell"])


def _truth_slurs(chain: List[dict]) -> Tuple[List[dict], List[dict]]:
    """One staff's answered bars in order -> (slurs, unpaired). A stop closes the NEWEST open start of the staff (his marks name no voice;
    two slurs open at once nest, as two voices' slurs do, and the pair is flagged `ambiguous`; oldest-first let one stray start of his
    carry every later slur of the staff one pair off: Brahms Violin bar 8). A stop with nothing open, a start never stopped
    before the answered bars end or break (a bar whose marks he did not answer, a page he did not answer), a `slur-through` with nothing
    open: UNPAIRED IN THE TRUTH -- the truth cannot say, so it is never our error and never right."""
    slurs: List[dict] = []
    unpaired: List[dict] = []
    i = 0
    while i < len(chain):
        if "marks" not in (chain[i].get("kinds_complete") or []):
            i += 1
            continue
        seg = [i]
        while i + 1 < len(chain) and "marks" in (chain[i + 1].get("kinds_complete") or []) and _adjacent(chain[i], chain[i + 1]):
            i += 1
            seg.append(i)
        i += 1
        ev: List[tuple] = []
        for pos in seg:
            for n, (tok, t) in enumerate(parse_marks(chain[pos].get("marks") or "")):
                for nm in canon([tok]):
                    if nm in ("slur-start", "slur-stop") and t is not None:
                        ev.append((pos, t, 0 if nm == "slur-stop" else 1, n, nm))
                    elif nm == "slur-through":
                        ev.append((pos, -1.0, 2, n, nm))
        ev.sort()
        open_: List[tuple] = []
        for pos, t, _o, _n, nm in ev:
            if nm == "slur-start":
                open_.append((pos, t))
            elif nm == "slur-stop":
                if open_:
                    s = open_.pop()
                    slurs.append(dict(start=s, stop=(pos, t), ambiguous=bool(open_)))
                else:
                    unpaired.append(dict(pos=pos, t=t, what="a stop with no start"))
            elif not open_:
                unpaired.append(dict(pos=pos, t=None, what="a slur through the bar with no start"))
        for s in open_:
            unpaired.append(dict(pos=s[0], t=s[1], what="a start with no stop"))
    for a in slurs:      # two slurs one inside the other: LIFO pairs them as nested, which is what two voices usually print; it is a choice, so say so
        a["ambiguous"] = any(b is not a and (b["start"], b["stop"]) != (a["start"], a["stop"]) and (
            (b["start"] <= a["start"] and a["stop"] <= b["stop"]) or (a["start"] <= b["start"] and b["stop"] <= a["stop"])) for b in slurs)
    return slurs, unpaired


def _written_slurs(chain: List[dict], wbars: List[Optional[dict]]) -> List[dict]:
    """The file's slurs on one staff in the answered bars: a start waits for the stop of the same number. An end the file left open, or a
    stop with no start, is a slur with one end None. A bar whose marks he did not answer is not judged: its ends are left out."""
    ev: List[tuple] = []
    for pos, wb in enumerate(wbars):
        if wb is None or "marks" not in (chain[pos].get("kinds_complete") or []):
            continue
        for n, e in enumerate(wb.get("slur_ends") or []):
            ev.append((pos, e["t"], 0 if e["type"] == "stop" else 1, n, e))
    ev.sort(key=lambda x: x[:4])
    open_: Dict[str, tuple] = {}
    out: List[dict] = []
    # ROADMAP 2.593 r8 / 2.608 r5: a slur is blue where either of ITS OWN ends is drawn blue -- by the slur number it was paired on, never by the note: two
    # arcs may start (or stop) on one note and only the guessed arc's element is blue (Brahms p1 Viola bar 18)
    # ROADMAP 2.621: a slur is SEEN (kind open) where either of its own ends is drawn dashed blue, by its number like the blue above
    def _f(b_: bool, s_: bool) -> dict:
        return dict(**({"blue": True} if b_ else {}), **({"seen": True} if s_ else {}))
    seen_open: Dict[str, bool] = {}
    for pos, t, _o, _n, e in ev:
        end = (pos, t, e.get("pitch"))
        isb = bool(e.get("blue"))
        iss = bool(e.get("seen"))
        if e["type"] == "start":
            if e["number"] in open_:
                s_, b_ = open_.pop(e["number"])
                out.append(dict(start=s_, stop=None, **_f(b_, seen_open.pop(e["number"], False))))
            open_[e["number"]] = (end, isb)
            seen_open[e["number"]] = iss
        elif e["number"] in open_:
            s_, b_ = open_.pop(e["number"])
            out.append(dict(start=s_, stop=end, **_f(b_ or isb, seen_open.pop(e["number"], False) or iss)))
        else:
            out.append(dict(start=None, stop=end, **_f(isb, iss)))
    out.extend(dict(start=s_, stop=None, **_f(b_, seen_open.get(num, False))) for num, (s_, b_) in open_.items())
    return out


def _end_score(a: Optional[tuple], b: Optional[tuple]) -> int:
    """2 = the same bar and beat, 1 = the same bar at another beat, 0 = elsewhere, or an end that is not there."""
    if a is None or b is None:
        return 0
    return 2 if (a[0] == b[0] and _same_t(a[1], b[1])) else 1 if a[0] == b[0] else 0


def _match_slurs(tslurs: List[dict], wslurs: List[dict]) -> List[Tuple[int, int, Tuple[int, int]]]:
    """Truth slur <-> written slur, the most alike first (both ends the same, then one end the same, then both ends in the right bars at the
    wrong beats). One end alone, in the right bar at the wrong beat, is another slur. ROADMAP 2.621: a plain (read) slur is paired first; an arc
    seen and not joined (`seen`, drawn blue with its kind open) takes only a slur of his no plain slur took, so it never moves a plain slur's verdict
    (a file with no such curve pairs exactly as before)."""
    cand = []
    for i, ts in enumerate(tslurs):
        for j, ws in enumerate(wslurs):
            a, b = _end_score(ts["start"], ws["start"]), _end_score(ts["stop"], ws["stop"])
            if a + b >= 2:
                cand.append((1 if ws.get("seen") else 0, -(a + b), i, j, (a, b)))
    cand.sort()
    used_i, used_j, out = set(), set(), []
    for _seen, _s, i, j, sc in cand:
        if i in used_i or j in used_j:
            continue
        used_i.add(i)
        used_j.add(j)
        out.append((i, j, sc))
    return out


def _written_pitch(ws: dict, end: str) -> Optional[str]:
    e = ws["start"] if end == "start" else ws["stop"]
    return e[2] if e else None


def _his_onsets(chain: List[dict]) -> List[Tuple[int, float]]:
    """ROADMAP 2.621: every onset (chain position, beat) at which his bars print a note, in order."""
    out = []
    for pos, b in enumerate(chain):
        notes, _r = _items_of(parse_bar(b["events"]))
        out.extend((pos, t) for t in sorted({n[0] for n in notes}))
    return out


def _one_note_off(chain: List[dict], ws: dict, ts: dict, end: str) -> bool:
    """ROADMAP 2.621: the written end stands on the note NEXT to his (no note of his strictly between the two)."""
    w_ = ws["start"] if end == "start" else ws["stop"]
    t_ = ts["start"] if end == "start" else ts["stop"]
    if w_ is None or t_ is None:
        return False
    a, b = sorted([(w_[0], w_[1]), (t_[0], t_[1])])
    return not any(a < o < b and not (o[0] == a[0] and _same_t(o[1], a[1])) and not (o[0] == b[0] and _same_t(o[1], b[1])) for o in _his_onsets(chain))


def _truth_tie_at(chain: List[dict], e: tuple) -> bool:
    """ROADMAP 2.621: does his bar print a TIED note at this written end's bar and beat?"""
    notes, _r = _items_of(parse_bar(chain[e[0]]["events"]))
    return any(n[3] and _same_t(n[0], e[1]) for n in notes)


def _names_an_arc(red_mark: str) -> bool:
    """A red mark that NAMES an arc (an unread arc's bracket, `arc: tie or slur unread`, `slur to unread note`, `tie from unread note`), as
    against one that marks the bar (`unread`, `unread note`, `does not add up`). Kept beside `seen` (any red mark in the bar) as `named_seen`."""
    x = (red_mark or "").lower()
    return x == "bracket" or x.startswith(("arc", "slur", "tie"))


def _staves_by_name(tbars: List[dict]) -> Dict[tuple, set]:
    out: Dict[tuple, set] = defaultdict(set)
    for b in tbars:
        out[(b["place"]["system"], b["place"].get("staff_name"))].add(b["place"]["staff"])
    return out


def score_slurs(truth: Dict[Tuple[str, int], List[dict]], w: "Written", plate: str, pages: Iterable[int]) -> Tuple[List[dict], List[dict], Dict[str, int]]:
    """ROADMAP 2.507 round 2. Every slur of Sean's answered bars as ONE item: right / wrong (an end at another bar or beat; `lost` names the
    end) / unread (the file wrote none); and every slur the file wrote where he printed none, a wrong item with truth `none`. A slur the
    truth cannot pair (`_truth_slurs`) is returned in `unpaired` and is no item; a written slur that crosses one of those places and
    matches no slur of his is that slur's written side, not an extra. `seen`: hidden only if NEITHER bar of the slur (his, and the file's)
    carries a red mark. Returns (items, unpaired, counts)."""
    pages = set(pages)
    last_cells = _last_cells(truth, plate)
    chains: Dict[tuple, List[dict]] = defaultdict(list)
    for (pl_, pg), tb in sorted(truth.items()):
        if pl_ == plate and pg in pages:
            # A staff is the same staff on the next line by its NAME (a staff index shifts where a line drops a tacet staff); two staves of
            # one name on one line (Brahms: two Violin, two Horn) are told apart by their order on the line.
            rank = {(sy, nm, ix): k for (sy, nm), ixs in
                    ((key, sorted(ixs)) for key, ixs in _staves_by_name(tb).items()) for k, ix in enumerate(ixs)}
            for b in tb:
                p = b["place"]
                chains[(p.get("staff_name"), rank[(p["system"], p.get("staff_name"), p["staff"])])].append(dict(b, page=pg))
    items: List[dict] = []
    unpaired: List[dict] = []
    cnt: Counter = Counter()
    dup: Counter = Counter()

    for chain in chains.values():
        chain.sort(key=lambda b: (b["page"], b["place"]["system"], b["place"]["cell"]))
        wbars = [bar_at(w, *_cellkey(b))[0] for b in chain]

        def d(s, e):
            """`bar 48 beat 0 -> bar 50 beat 0.5` for a start and an end given as (pos, t, ...), either may be None."""
            f = lambda x: "bar %s beat %g" % (chain[x[0]]["place"]["bar"], x[1]) if x else "no end"      # noqa: E731
            return "%s -> %s" % (f(s) if s else "no start", f(e))

        def make(b, sub, verdict, truth_s, got_s, red_bars, t, blue=False, **kw):
            p = b["place"]
            k = (b["page"], p["system"], p["staff"], p["cell"], sub)
            dup[k] += 1
            it = _item("slur", b["page"], p, sub if dup[k] == 1 else "%s #%d" % (sub, dup[k]), verdict,
                       ("blue" if blue else "plain") if verdict != "unread" else None, truth_s, got_s, p.get("bar"))
            red = [x for rb in red_bars for x in (bar_at(w, *_cellkey(rb))[0] or {}).get("red_marks", [])]
            # ROADMAP 2.593 r8: a slur the file wrote GUESSED (blue on the element) is seen blue, as a guessed note is
            it.update(t=t, seen=None if verdict == "right" else ("blue" if blue else "marked" if red else "hidden"), bar_marked=bool(red),
                      bar_marks=sorted(set(red)),
                      named_seen=None if verdict == "right" else (
                          "marked" if any(_names_an_arc(x) for x in red) else "hidden"), **kw)
            items.append(it)
            return it

        tslurs, un = _truth_slurs(chain)
        wslurs = _written_slurs(chain, wbars)
        matched = {i: (j, sc) for i, j, sc in _match_slurs(tslurs, wslurs)}
        used_w = {j for j, _sc in matched.values()}
        for i, s in enumerate(tslurs):
            b0, b1 = chain[s["start"][0]], chain[s["stop"][0]]
            sub = "slur beat %g -> bar %s beat %g" % (s["start"][1], b1["place"]["bar"], s["stop"][1])
            tru = "slur " + d(s["start"], s["stop"])
            ends = [dict(cell=_cellkey(b0), t=s["start"][1], end="start"), dict(cell=_cellkey(b1), t=s["stop"][1], end="stop")]
            if i not in matched:
                make(b0, sub, "unread", tru, "", [b0, b1], s["start"][1], lost="both", ends=ends, ambiguous=s["ambiguous"])
                cnt["not written"] += 1
                continue
            j, sc = matched[i]
            ws = wslurs[j]
            red_bars = [b0, b1] + [chain[e[0]] for e in (ws["start"], ws["stop"]) if e]
            if ws.get("seen"):
                # ROADMAP 2.621: his arc, seen -- drawn blue with its kind open: never right, never a plain wrong
                off = [e for e, x in zip(ends, sc) if x != 2]
                how = ("both ends his notes" if not off else "one note off" if len(off) == 1 and _one_note_off(chain, ws, s, off[0]["end"])
                       else "further")
                make(b0, sub, "seen", tru, "seen arc " + d(ws["start"], ws["stop"]), red_bars, s["start"][1], blue=True, lost=None, ends=off,
                     ambiguous=s["ambiguous"], seen_how=how)
                cnt["seen, kind open: " + how] += 1
                continue
            if sc == (2, 2):
                # Sean, 2026-12-27 (page facts, ties and slurs): a slur is right when its ends land on the right BEATS, on any note of the
                # chord there; a wrong pitch under an end is that note's own loss. (Replaces 2.522 (1)'s `on_note`.) Only a tie needs pitch.
                make(b0, sub, "right", tru, "slur " + d(ws["start"], ws["stop"]), red_bars, s["start"][1], lost=None, ends=[], ambiguous=s["ambiguous"])
                cnt["right"] += 1
                continue
            lost = "start" if sc[0] != 2 and sc[1] == 2 else "stop" if sc[1] != 2 and sc[0] == 2 else "both"
            make(b0, sub, "wrong", tru, "slur " + d(ws["start"], ws["stop"]), red_bars, s["start"][1], blue=bool(ws.get("blue")), lost=lost,
                 ends=[e for e, x in zip(ends, sc) if x != 2], ambiguous=s["ambiguous"])
            cnt["wrong end: " + lost] += 1
        for j, ws in enumerate(wslurs):
            if j in used_w:
                continue
            poss = [e[0] for e in (ws["start"], ws["stop"]) if e]
            lo = 0 if ws["start"] is None else ws["start"][0]
            hi = len(chain) - 1 if ws["stop"] is None else ws["stop"][0]
            claimed = [u for u in un if lo <= u["pos"] <= hi]
            if claimed:                  # it crosses a place the truth cannot pair: that slur's written side, never an extra
                for u in claimed:
                    u.setdefault("written", []).append("slur " + d(ws["start"], ws["stop"]))
                continue
            e0 = ws["start"] or ws["stop"]
            b0 = chain[e0[0]]
            if ws.get("seen"):
                # ROADMAP 2.621: an arc seen where he prints no slur -- his TIE at its first note (scored on the tie), or none: apart from plain extras
                beside = any(_end_score(ts["start"], ws["start"]) + _end_score(ts["stop"], ws["stop"]) >= 2 for ts in tslurs)
                how = ("beside his arc (already given to a plain slur)" if beside else "his tie at its first note" if _truth_tie_at(chain, e0)
                       else "he has none")
                sub = "seen arc beat %g" % e0[1] + (" -> bar %s beat %g" % (chain[ws["stop"][0]]["place"]["bar"], ws["stop"][1]) if ws["start"] and ws["stop"] else "")
                make(b0, sub, "seen", {"he has none": "none", "his tie at its first note": "tie"}.get(how, "slur"), "seen arc " + d(ws["start"], ws["stop"]), [chain[p] for p in poss], e0[1],
                     blue=True, lost=None, ends=[], ambiguous=False, seen_how=how)
                cnt["seen, kind open: " + how] += 1
                continue
            sub = "extra slur beat %g" % e0[1] + (" -> bar %s beat %g" % (chain[ws["stop"][0]]["place"]["bar"], ws["stop"][1]) if ws["start"] and ws["stop"] else "")
            make(b0, sub, "wrong", "none", "slur " + d(ws["start"], ws["stop"]), [chain[p] for p in poss], e0[1], blue=bool(ws.get("blue")), lost=None,
                 ends=[], ambiguous=False,
                 wends=[dict(cell=_cellkey(chain[e[0]]), t=e[1], pitch=e[2]) for e in (ws["start"], ws["stop"]) if e])
            cnt["written where none is printed"] += 1
        for u in un:
            b = chain[u["pos"]]
            pb = b["place"]
            leaves, enters = arc_edge(w, b["page"], pb["system"], pb["cell"], last_cells)
            # ROADMAP 2.668: a start he printed in the last bar of a system whose following system the read does not hold, or a stop in the first bar
            # of a system whose preceding system it does not hold, has its other end outside the read: it is no item and is counted as such
            edge = "leaves" if (u["what"] == "a start with no stop" and leaves) else "enters" if (u["what"] == "a stop with no start" and enters) else None
            unpaired.append(dict(page=b["page"], staff=pb.get("staff_name"), staff_index=pb["staff"], bar=pb.get("bar"),
                                 t=u["t"], what=u["what"], written=u.get("written", []), edge=edge))
    cnt["unpaired in the truth"] = len(unpaired)
    cnt["other end not loaded"] = sum(1 for u in unpaired if u["edge"])
    return items, unpaired, dict(cnt)


# ───────────────────────────── ROADMAP 2.507: each error's FIRST LOSS ─────────────────────────────

def _mark_onsets(marks: str, items: List[dict]) -> None:
    """Sean's marks carry the beat they hang on (`slur-stop@0.5`, `p@0`). `score_marks` matches by name and numbers the repeats (`name #i`);
    the i-th of a name is given the i-th onset of that name in his bar, so a lost mark knows the event it hangs on. A mark with no `@` has
    none (a word over the bar)."""
    ons: Dict[str, List[Optional[float]]] = defaultdict(list)
    for tok, t in parse_marks(marks):
        for name in canon([tok]):
            ons[name].append(t)
    for it in items:
        m = re.fullmatch(r"(?:extra )?(.*) #(\d+)", it["sub"])
        it["t"] = None
        if m and not it["sub"].startswith("extra ") and m.group(1) in ons and int(m.group(2)) < len(ons[m.group(1)]):
            it["t"] = ons[m.group(1)][int(m.group(2))]


ROW_ORDER = ("note written as a rest", "note one step off", "note two or more steps off", "note: accidental only", "chord member missing",
             "note missing alone", "rest or value", "extra note", "shifted: no early event found", "tie's own", "slur's own", "slash's own",
             "dynamic's own", "word's own", "other mark's own")


def _category(it: dict) -> str:
    """The first loss's own kind, in the words of the ranking. An item that hangs on a shifted run with no early event is the run's own."""
    k = it["kind"]
    if it.get("cut_root"):
        return CUT_WORDS.get(it["cut"], "bar not found by place")
    if it.get("via") == "shifted" and "hang" not in it:
        return "shifted: no early event found"
    if k == "pitch":
        if it["verdict"] == "wrong":
            if it["got"] == "a rest":
                return "note written as a rest"
            ds, dm = pitch_distance(it["truth"], it["got"])
            if ds == 0 and dm != 0:
                return "note: accidental only"
            return "note one step off" if ds == 1 else "note two or more steps off"
        return "chord member missing" if it.get("partner_written") else "note missing alone"
    if k in ("value", "rest"):
        return "rest or value"
    if k == "extra":
        return "extra note"
    if k == "tie":
        return "tie's own"
    if k == "slash":
        return "slash's own"
    if k == "slur":
        return "slur's own"
    if k in ("mark:dynamic",):
        return "dynamic's own"
    if k in ("mark:word", "mark:rehearsal"):
        return "word's own"
    return "other mark's own"


def name_first_losses(items: List[dict]) -> None:
    """ROADMAP 2.507. For every wrong or unwritten item set `root` (the key of the ONE item the error first happens at: itself, or the
    note or event it hangs on), `loss` (the root's kind, `_category`), `hangs_on` (the immediate parent) and `root_seen`. A tie, a slash, a
    value, a slur end, a staccato or a dynamic is not an error of its own when the note it hangs on is itself wrong or unwritten:
      * value, tie, slash: the same note's pitch, when that is not right;
      * a tie also hangs on the note it ENDS on (the next note of its pitch, where this one's value runs out -- over the barline into the
        next bar, or the next line's first bar on the same staff) when that note is not right; a tie whose end note is not in Sean's truth
        is its own (`stop_unseen`);
      * a mark with a beat (`slur-stop@0.5`, `p@0`): the event at that beat of its bar when every note of it is not right (or its rest);
      * an accidental-only pitch error hangs on an earlier one of the same letter, octave and accidental in its bar (a sign carries to the
        bar's end: the first unbound sign is the loss, the later notes read from it);
      * a run shifted by one early event (see `_shifted_overlay`): that event.
    `partner_written`: a chord member that is unwritten while another note of its chord is written (`chord member missing`)."""
    idx: Dict[tuple, List[dict]] = defaultdict(list)
    byk: Dict[tuple, dict] = {}
    for it in items:
        idx[(it["page"], it["system"], it["staff"], it["cell"])].append(it)
        byk[_ikey(it)] = it
    last_cell: Dict[tuple, int] = {}
    for (pg, sy, sf, ce) in idx:
        last_cell[(pg, sy, sf)] = max(last_cell.get((pg, sy, sf), -1), ce)

    def pitch_of(it):
        return byk.get(("pitch", it["page"], it["system"], it["staff"], it["cell"], it["sub"]))

    # chord members unwritten while another note of the chord is written
    for it in items:
        if it["kind"] == "pitch" and it["verdict"] == "unread":
            same_t = [j for j in idx[(it["page"], it["system"], it["staff"], it["cell"])]
                      if j["kind"] == "pitch" and j["t"] == it["t"] and j is not it]
            it["partner_written"] = any(j["verdict"] != "unread" for j in same_t)

    def stop_of(it) -> Optional[dict]:
        """The truth pitch item a tie ends on, or None when Sean's truth has none to look at."""
        q = it.get("q")
        if q is None or it.get("t") is None:
            return None
        p = it["sub"].split()[-1]
        cell = (it["page"], it["system"], it["staff"], it["cell"])
        end = round(it["t"] + q, 4)
        bar_end = max([(j["t"] or 0) + (j.get("q") or 0) for j in idx[cell] if j["kind"] in ("pitch", "rest") and j.get("q")] or [0])
        if end < round(bar_end, 4) - 1e-6:
            return byk.get(("pitch",) + cell + ("beat %g %s" % (end, p),))
        nxt = None
        if it["cell"] < last_cell.get(cell[:3], -1):
            nxt = (it["page"], it["system"], it["staff"], it["cell"] + 1)
        elif (it["page"], it["system"] + 1, it["staff"], 0) in idx:
            nxt = (it["page"], it["system"] + 1, it["staff"], 0)
        return byk.get(("pitch",) + nxt + ("beat 0 %s" % p,)) if nxt else None

    # ROADMAP 2.618: every lost item of a bar we cut otherwise (merged, split, not placed) hangs on ONE first loss per staff and cut: the
    # barline, carried by the first lost item of the cut (in bar, beat and kind order)
    cut_root: Dict[tuple, dict] = {}
    for it in sorted((i for i in items if i.get("cut") and i["verdict"] != "right"),
                     key=lambda i: (i["cell"], i.get("t") if i.get("t") is not None else 1e9, i["kind"], i["sub"])):
        g = (it["page"], it["system"], it["staff"], it["cut"], tuple(it.get("our_cells") or ()), tuple(it.get("cut_group") or ()))
        if g not in cut_root:
            cut_root[g] = it
            it["cut_root"] = True

    def parent(it) -> Optional[dict]:
        if it.get("cut") and it["verdict"] != "right":
            if it.get("cut_root"):
                return None
            return cut_root.get((it["page"], it["system"], it["staff"], it["cut"], tuple(it.get("our_cells") or ()), tuple(it.get("cut_group") or ())))
        if "hang" in it:
            return byk.get(it["hang"])
        k = it["kind"]
        if k in ("value", "tie", "slash"):
            pi = pitch_of(it)
            if pi is not None and pi["verdict"] != "right":
                return pi
            if k == "tie":
                st = stop_of(it)
                if st is None:
                    it["stop_unseen"] = True
                elif st["verdict"] != "right":
                    return st
            return None
        if k == "pitch" and it["verdict"] == "wrong" and it["got"] != "a rest":
            tm, gm = _PN.fullmatch(it["truth"]), _PN.fullmatch(it["got"])
            if tm and gm and tm.group(1) == gm.group(1) and tm.group(3) == gm.group(3):
                for j in idx[(it["page"], it["system"], it["staff"], it["cell"])]:
                    jm, jg = _PN.fullmatch(j["truth"]), _PN.fullmatch(j["got"] or "")
                    if (j is not it and j["kind"] == "pitch" and j["verdict"] == "wrong" and (j["t"] or 0) < (it["t"] or 0) and jm and jg
                            and (jm.group(1), jm.group(3), jm.group(2) or "", jg.group(2) or "") == (tm.group(1), tm.group(3), tm.group(2) or "", gm.group(2) or "")):
                        return j
            return None
        if k == "slur" and it["verdict"] != "right":
            # ROADMAP 2.507 r2; Sean 2026-12-27: a slur's pitch does not matter. A slur lost at an end hangs on the note at that end only when
            # NO note is written at that beat (unwritten, or a rest written there); an EXTRA slur hangs on an extra note the file wrote it on.
            for e in it.get("ends") or []:
                ev = [j for j in idx[e["cell"]] if j["kind"] in ("pitch", "rest") and j.get("t") is not None and abs(j["t"] - e["t"]) < 1e-6]
                if ev and all(j["verdict"] == "unread" or (j["kind"] == "pitch" and j["got"] == "a rest") for j in ev):
                    return sorted(ev, key=lambda j: j["sub"])[0]
            for e in it.get("wends") or []:
                here = [j for j in idx[e["cell"]] if j.get("t") is not None and abs(j["t"] - e["t"]) < 1e-6]
                on = [j for j in here if j["kind"] == "extra" and j["got"] == e["pitch"]]
                if on and all(j["verdict"] != "right" for j in on):
                    return sorted(on, key=lambda j: (j["kind"], j["sub"]))[0]
                # the arc he prints here is a TIE whose note (this chord member, or the one it ends on) is not right: the file read that
                # arc as a slur on the member beside it. The slur is that note's loss. A lost tie with no note behind it (its own loss) is not.
                for j in sorted(here, key=lambda j: j["sub"]):
                    if j["kind"] == "tie" and j["verdict"] != "right":
                        up = parent(j)
                        if up is not None:
                            return up
            return None
        if k.startswith("mark:") and it.get("t") is not None and it["verdict"] != "right" and not it["sub"].startswith("extra "):
            cell = idx[(it["page"], it["system"], it["staff"], it["cell"])]
            ev = [j for j in cell if j["kind"] in ("pitch", "rest") and j.get("t") is not None and abs(j["t"] - it["t"]) < 1e-6]
            if ev and all(j["verdict"] != "right" for j in ev):
                return sorted(ev, key=lambda j: j["sub"])[0]
        return None

    for it in items:
        if it["verdict"] == "right":
            continue
        cur, seen_ids = it, set()
        up = None
        while True:
            if id(cur) in seen_ids:
                break
            seen_ids.add(id(cur))
            nxt = parent(cur)
            if nxt is None:
                break
            cur = nxt
        it["hangs_on"] = None if cur is it else list(_ikey(parent(it))) if parent(it) is not None else None
        it["root"] = list(_ikey(cur))
        it["loss"] = _category(cur)
        it["root_seen"] = cur.get("seen") or "hidden"


def first_losses(items: Sequence[dict]) -> Dict[str, Dict[str, int]]:
    """{category: {hidden, marked, hangs, bar, blue, red}} (marked = bar + blue + red): every first loss counted ONCE (a root item), split HIDDEN / MARKED (a note in a bar the file marks
    red, a blue guess and a red unread all count as marked: Sean sees them); `hangs` = the other items that hang on those roots."""
    roots: Dict[tuple, dict] = {}
    hangs: Counter = Counter()
    for it in items:
        if it["verdict"] == "right" or "root" not in it:
            continue
        r = tuple(it["root"])
        if r == _ikey(it):
            roots[r] = it
        else:
            hangs[r] += 1
    out: Dict[str, Dict[str, int]] = {}
    for r, it in roots.items():
        c = out.setdefault(it["loss"], dict(hidden=0, marked=0, hangs=0, bar=0, blue=0, red=0))
        seen = it.get("seen") or "hidden"
        c["hidden" if seen == "hidden" else "marked"] += 1
        if seen != "hidden":      # ROADMAP 2.522: what the `marked` ones are -- the bar's red mark, the note's own blue, the note's own red
            c["bar" if seen == "marked" else seen] += 1
        c["hangs"] += hangs.get(r, 0)
    return out


def ranking_lines(items: Sequence[dict], title: str = "") -> List[str]:
    """The ranking printed by FIRST LOSS, largest first, hidden and marked split. Items that hang on another are counted under it, once."""
    fl = first_losses(items)
    tot_h = sum(v["hidden"] for v in fl.values())
    tot_m = sum(v["marked"] for v in fl.values())
    bad = sum(1 for i in items if i["verdict"] != "right")
    L = ["  FIRST LOSSES%s: %d errors counted once (HIDDEN %d, marked %d) out of %d wrong or unwritten items"
         % (" " + title if title else "", tot_h + tot_m, tot_h, tot_m, bad)]
    for name, v in sorted(fl.items(), key=lambda kv: (-(kv[1]["hidden"] + kv[1]["marked"]), kv[0])):
        L.append("    %-32s %4d  (HIDDEN %3d, marked %3d = bar %d + blue %d + red %d)%s" % (
            name, v["hidden"] + v["marked"], v["hidden"], v["marked"], v["bar"], v["blue"], v["red"],
            "  + %d more items hang on these" % v["hangs"] if v["hangs"] else ""))
    return L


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
    if "seen" in (a, b):
        # ROADMAP 2.621: an arc seen and drawn blue with its kind open is its own verdict, counted apart from right and wrong
        nm = {"unread": "unwritten"}
        return "%s->%s" % (nm.get(a, a), nm.get(b, b))
    return {("right", "wrong"): "right->wrong", ("wrong", "right"): "wrong->right", ("unread", "wrong"): "unwritten->wrong",
            ("right", "unread"): "right->gone", ("wrong", "unread"): "wrong->gone", ("unread", "right"): "unwritten->right"}[(a, b)]


MOVES = ("right->wrong", "wrong->right", "unwritten->wrong", "right->gone", "wrong->gone", "unwritten->right")
#: ROADMAP 2.621: the moves to and from an arc seen and drawn blue, kind open (only in a file that draws one)
SEEN_MOVES = ("unwritten->seen", "wrong->seen", "right->seen", "seen->right", "seen->wrong", "seen->unwritten")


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
        rows.append(dict(move=tr, kind=kind, page=k[1], system=k[2], staff=k[3], cell=k[4], where=ref.get("where", ""), sub=ref["sub"],
                         truth=ref.get("truth", ""), off=(a or {}).get("got", "") if a else "(absent)", on=(b or {}).get("got", "") if b else "(absent)",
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


def _aside_counts(res: Dict[str, Any], pages: Optional[Iterable[int]] = None) -> Dict[str, int]:
    """ROADMAP 2.668: how many ties and slurs of his the scorer set aside (their other end is outside the read), on `pages` (default all)."""
    o = res.get("other_end_not_loaded") or dict(ties=[], slurs=[])
    pg = set(pages) if pages is not None else None
    t = [x for x in o["ties"] if pg is None or x["page"] in pg]
    sl = [x for x in o["slurs"] if pg is None or x["page"] in pg]
    return dict(ties=len(t), slurs=len(sl), n=len(t) + len(sl))


def other_end_line(c: Dict[str, int], tag: str = "") -> str:
    return "other end not loaded%s: %d (ties %d, slurs %d) -- set aside, counted neither right nor lost" % (tag, c["n"], c["ties"], c["slurs"])


def compare_files(off_xml: str, on_xml: str, plate: str, pages: Optional[Iterable[int]] = None, truth=None,
                  legacy_chord_tie: bool = False, off_record: Any = None, on_record: Any = None) -> Dict[str, Any]:
    """Score both files, keep the pages BOTH hold, compare item by item (ROADMAP 2.618: each file's bars found by place where its record is
    given)."""
    truth = load_truth(plate) if truth is None else truth
    a = score_file(off_xml, plate, pages, truth, legacy_chord_tie, record=off_record)
    b = score_file(on_xml, plate, pages, truth, legacy_chord_tie, record=on_record)
    both = sorted(set(a["covered"]) & set(b["covered"]))
    ai = [i for i in a["items"] if i["page"] in both]
    bi = [i for i in b["items"] if i["page"] in both]
    cmp_ = compare_items(ai, bi)
    all_pages = sorted(p for (pl_, p) in truth if pl_ == plate)
    return dict(plate=plate, pages_truth=all_pages, pages_both=both, pages_not_both=[p for p in all_pages if p not in both],
                meter=dict(off={p: a["meter"][p] for p in both}, on={p: b["meter"][p] for p in both}),
                no_meter_bar_rests_wrong=dict(off=_no_meter_rest_wrong(ai), on=_no_meter_rest_wrong(bi)),
                off=dict(tally=tally(ai), bars=a["bars"], unplaced=a["unplaced"], not_covered=a["not_covered"], unpaired_slurs=a["unpaired_slurs"],
                         other_end_not_loaded=_aside_counts(a, both)),
                on=dict(tally=tally(bi), bars=b["bars"], unplaced=b["unplaced"], not_covered=b["not_covered"], unpaired_slurs=b["unpaired_slurs"],
                        other_end_not_loaded=_aside_counts(b, both)),
                **cmp_, answered_bars={str(p): len(truth[(plate, p)]) for p in all_pages},
                paired_by=dict(off=a["paired_by"], on=b["paired_by"]), cuts=dict(off=a["cuts"], on=b["cuts"]),
                guess_flags=dict(off=a["guess_flags"], on=b["guess_flags"]))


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

def meter_lines(res: Dict[str, Any]) -> List[str]:
    """ROADMAP 2.773: per scored page, whether the read had the movement's meter -- printed first. Then the bar rests of his counted apart."""
    m = res.get("meter") or {}
    off, on = m.get("off") or {}, m.get("on") or {}
    L = []
    for p in sorted(on):
        if off.get(p) == on[p]:
            L.append(meter_line(p, on[p]))
        else:
            L += [meter_line(p, off[p], "OFF")] if p in off else []
            L.append(meter_line(p, on[p], "ON"))
    n = res.get("no_meter_bar_rests_wrong") or {}
    if n.get("off") or n.get("on"):
        L.append("bar rests of his on bars with no meter, written as a plain whole rest (NOT JUDGED, not a reading fault; inside the rest counts below): "
                 "OFF %d -> ON %d" % (n["off"], n["on"]))
    return L


def covered_lines(res: Dict[str, Any]) -> List[str]:
    """The gate names what it cannot see."""
    plate = res["plate"]
    L = meter_lines(res) + ["bar truth (%s): Sean's answered bars on page(s) %s (%s bars)" % (
        plate, ", ".join(str(p) for p in res["pages_truth"]) or "none",
        "+".join(str(res["answered_bars"][str(p)]) for p in res["pages_truth"]) or "0")]
    L.append("  held by BOTH files and scored: page(s) %s%s" % (", ".join(map(str, res["pages_both"])) or "none",
                                                              "" if not res["pages_not_both"] else
                                                              " | NOT SEEN (a truth page one of the files does not hold): %s" % ", ".join(map(str, res["pages_not_both"]))))
    pb = res.get("paired_by") or {}
    if pb:
        L.append("  his bar found: OFF by %s, ON by %s%s" % (pb.get("off"), pb.get("on"), "".join(
            " | %s: %s" % (arm.upper(), "; ".join(cut_line(c) for c in cs)) for arm, cs in sorted((res.get("cuts") or {}).items()) if cs)))
    L.append("  cannot see: every bar he has not answered; stems/beams/flags/dots as their own kind; clef/key/meter where his bars carry none; pitch where his answer "
             "left a bar a question; marks where his answer did not sweep marks")
    return L


def cut_line(c: dict) -> str:
    """ROADMAP 2.618: one system we cut otherwise than the print, in words."""
    parts = []
    for k in c["cuts"]:
        if k["kind"] == "merged":
            parts.append("his bars %s written as ONE bar of ours (a barline missed)" % " and ".join(map(str, k["his_bars"])))
        else:
            parts.append("his bar %s written as %d bars of ours (a barline invented)" % (k["his_bars"][0], len(k["ours"])))
    if c.get("his_unplaced"):
        parts.append("no bar of ours stands in his bar(s) %s" % ", ".join(map(str, c["his_unplaced"])))
    return "p%d system %d: ours %d bars, his %d; %s; from his bar %s on, each of his bars is paired with the bar of ours standing in its box" % (
        c["page"], c["system"], c["ours"], c["his"], "; ".join(parts) or "bars numbered otherwise", c.get("from_bar"))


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
        # ROADMAP 2.507 round 3: `unwritten->right` (a note or mark the OFF arm left out and the ON arm wrote right) is counted by `compare_items` and
        # was left out of this table (2.511 round 1 read "0" from it when 2 notes had come right). Printed last, with the same split.
        L.append("  %-14s right->wrong %s | wrong->right %s | unwritten->wrong %s | right->gone %s | unwritten->right %s" % (
            KIND_LABEL.get(k, k), sp("right->wrong"), sp("wrong->right"), sp("unwritten->wrong"), sp("right->gone"), sp("unwritten->right")))
        if any(v.get(m) for m in SEEN_MOVES):
            # ROADMAP 2.621: an arc seen and drawn blue, kind open -- its own line, only where a file draws one
            L.append("  %-14s seen (drawn blue, kind open): " % "" + " | ".join("%s %s" % (m, sp(m)) for m in SEEN_MOVES if v.get(m)))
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
        res = compare_files(pathlib.Path(off_xml).read_text(), pathlib.Path(on_xml).read_text(), plate,
                            off_record=sibling_record(off_xml), on_record=sibling_record(on_xml))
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
    L.append("  Sean's answered BARS (his pitches, values, rests, ties, slurs), OFF -> ON by kind -- right->wrong must be 0 (`slur (each)` counts "
             "slurs, not their ends, since 2.507 round 2):")
    L.extend("  " + x for x in moves_table(res))
    aside = (res.get("on") or {}).get("other_end_not_loaded")
    if aside is not None:      # ROADMAP 2.668: always printed, even at 0, so a set-aside is never silent
        off_aside = (res.get("off") or {}).get("other_end_not_loaded")
        L.append("  " + (other_end_line(aside) if off_aside in (None, aside) else other_end_line(off_aside, " OFF") + " | " + other_end_line(aside, " ON")))
    n_un = len([u for u in res.get("on", {}).get("unpaired_slurs") or [] if not u.get("edge")])
    if n_un:
        L.append("  slurs UNPAIRED IN THE TRUTH (his marks cannot pair a start with a stop; counted apart, never right or wrong): %d" % n_un)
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
            r["move"].upper(), r["page"], r["where"], KIND_LABEL.get(r["kind"], r["kind"]), r["sub"], r["truth"], r["off"] or "-", r["on"] or "-",
            dict(SEEN_WORDS).get(r.get("seen") or "hidden"), " -- " + "; ".join(r["bar_marks"][:2]) if r.get("bar_marks") else ""))
    return L


def render(res: Dict[str, Any], nat: Optional[Dict[str, Any]] = None, list_moves: bool = True) -> str:
    L = covered_lines(res)
    L.append("  OFF -> ON, by kind (moved items only; every other item of his bars is the same in both):")
    L.extend(moves_table(res))
    L.append("  " + verdict_line(res))
    if (res.get("on") or {}).get("other_end_not_loaded") is not None:
        L.append("  " + other_end_line(res["on"]["other_end_not_loaded"], " (ON)"))
    gf = res.get("guess_flags")
    if gf:
        # ROADMAP 2.628 r2: OUR blue "clef" / "key" words are flags, not words of his: not scored, counted here
        L.append("  guess flags (blue words of ours, not scored; the whole file): OFF %d -> ON %d  %s" % (
            sum(gf["off"].values()), sum(gf["on"].values()), "; ".join("%s %d -> %d" % (k, gf["off"].get(k, 0), gf["on"].get(k, 0)) for k in sorted(set(gf["off"]) | set(gf["on"])))))
    if list_moves:
        L.extend(bad_rows(res))
    if nat is not None:
        L.append("  Sean's single-note answers (%s%s): %s" % (
            nat.get("said") and '"%s"' % nat["said"] or "", "", "not seen: tile %s" % ", ".join(str(t) for t in nat["not_covered"]) if nat["not_covered"] else "all held"))
        L.extend(moves_table(nat, ("natural",)))
    return "\n".join(L)


# ───────────────────────────── ROADMAP 2.715: is a dynamic or word written AT THE BEAT he gave it? (read-only, apart) ─────────────────────────────

#: ROADMAP 2.715. `score_marks` matches a dynamic or a word by its NAME in its bar and never asks at which beat it stands, so a file that writes
#: every one of them before the bar's first note scored them right. This asks the beat, APART: it reads the same written file and the same truth,
#: adds nothing to `score_file` / `compare_files` (their results stay byte-identical) and is run by its own command (`beats`).
BEAT_KINDS = ("dynamic", "word")


def _times_of(voices: List[List[dict]], notes_only: bool = False) -> List[float]:
    """The onsets of a bar's notes and rests (or of its notes alone), every voice, in order, each once."""
    out: List[float] = []
    for v in voices:
        for e, t in zip(v, onsets(v)):
            if not e.get("hidden") and not (notes_only and e["rest"]) and not any(_same_t(t, o) for o in out):
                out.append(t)
    return sorted(out)


def _beat_cause(his: List[List[dict]], ours: List[List[dict]], t: float, g: float) -> str:
    """Why a mark stands at the wrong beat: `bar_lengths` where it stands at the same note as his (the same one counted among the bar's onsets, or among
    its sounding notes) and only that note's time differs -- a length or a rest before it is wrong --, or where his bar has a note or rest at his beat and
    the file has none; else `place`."""
    nth = lambda ts, x: next((k for k, o in enumerate(ts) if _same_t(x, o)), None)      # noqa: E731
    notes = lambda vs: _times_of(vs, True)      # noqa: E731
    if nth(_times_of(his), t) is None:
        return "place"                 # printed along a held note: no note of his own bar stands there
    if nth(_times_of(ours), t) is None:
        return "bar_lengths"
    for f in (_times_of, notes):
        i, j = nth(f(his), t), nth(f(ours), g)
        if i is not None and i == j:
            return "bar_lengths"
    return "place"


def score_mark_beats(xml: str, plate: str, pages: Optional[Iterable[int]] = None, truth: Optional[Dict[Tuple[str, int], List[dict]]] = None,
                     record: Any = None) -> List[dict]:
    """ROADMAP 2.715. One row for each of his dynamics and words on the pages the file holds: `verdict` is `right` (a mark of that name written in
    his bar at his beat), `wrong` (written in his bar at another beat; `cause`), `not_written`, or `no_beat` (his answer names no beat: counted,
    never judged). A name written more often than he gives it takes the nearest beats first; an extra mark is `score_marks`' business, not this."""
    truth = load_truth(plate) if truth is None else truth
    w = read_written(xml)
    want = set(pages) if pages is not None else None
    tp = {pg: tb for (pl_, pg), tb in truth.items() if pl_ == plate and (want is None or pg in want) and pg in w.pages}
    if record is not None:
        w.pairing = build_pairing(w, glyph_boxes(record, tp, w.glyphs), tp)
    rows: List[dict] = []
    for page in sorted(tp):
        for b in tp[page]:
            if "marks" not in (b.get("kinds_complete") or []):
                continue
            pl = b["place"]
            his_m = [(n, t) for tok, t in parse_marks(b.get("marks") or "") for n in canon([tok]) if mark_kind(n) in BEAT_KINDS]
            if not his_m:
                continue
            got, _pr = bar_at(w, page, pl["system"], pl["staff"], pl["cell"])
            ours_m = [(n, t) for n, t in (got.get("marks_t") or [] if got else []) if mark_kind(n) in BEAT_KINDS and not n.endswith("?")]
            joined = {_hyphenless(n): n for n, _t in his_m}
            ours_m = [(joined.get(_hyphenless(n), n), t) for n, t in ours_m]
            hv, ov = parse_bar(b["events"]), got["voices"] if got else []
            take: Dict[int, Optional[float]] = {}
            pairs = sorted((abs((t or 0.0) - g), i, k) for i, (n, t) in enumerate(his_m) for k, (m, g) in enumerate(ours_m) if m == n and g is not None)
            used: set = set()
            for _d, i, k in pairs:
                if i not in take and k not in used:
                    take[i] = ours_m[k][1]
                    used.add(k)
            for i, (n, t) in enumerate(his_m):
                g = take.get(i)
                verdict = "not_written" if g is None else "no_beat" if t is None else "right" if _same_t(t, g) else "wrong"
                rows.append(dict(kind=mark_kind(n), name=n, page=page, system=pl["system"], staff=pl["staff"], cell=pl["cell"], bar=pl.get("bar"),
                                 staff_name=pl.get("staff_name"), n=sum(1 for m, _t in his_m[:i] if m == n), his=t, ours=g, verdict=verdict,
                                 cause=_beat_cause(hv, ov, t, g) if verdict == "wrong" else None, red_bar=bool(got and got.get("red_marks"))))
    return rows


def beat_lines(rows: Sequence[dict], before: Optional[Sequence[dict]] = None) -> List[str]:
    """The table of `score_mark_beats`: dynamics, words and "a 2" apart; with `before`, each mark right->wrong is named."""
    group = lambda r: "a 2" if r["name"] == "a2" else "dynamics" if r["kind"] == "dynamic" else "words"      # noqa: E731
    out = []
    for g in ("dynamics", "words", "a 2"):
        for label, rs in ([("before", before)] if before is not None else []) + [("after" if before is not None else "file", rows)]:
            c = Counter(r["verdict"] if r["verdict"] != "wrong" else "wrong:" + r["cause"] for r in rs if group(r) == g)
            out.append("  %-9s %-6s right beat %3d | wrong beat %3d (the bar's own lengths %d, the place %d) | not written %3d | he gave no beat %d" % (
                g, label, c["right"], c["wrong:bar_lengths"] + c["wrong:place"], c["wrong:bar_lengths"], c["wrong:place"], c["not_written"], c["no_beat"]))
    if before is not None:
        key = lambda r: (r["page"], r["system"], r["staff"], r["cell"], r["name"], r["n"])      # noqa: E731
        was = {key(r): r for r in before}
        for r in rows:
            o = was.get(key(r))
            if o and o["verdict"] == "right" and r["verdict"] != "right":
                out.append("  RIGHT->%s p%d %s bar %s (system %d staff %d cell %d) %s: his beat %g, now %s [%s]" % (
                    r["verdict"].upper(), r["page"], r["staff_name"], r["bar"], r["system"], r["staff"], r["cell"], r["name"], r["his"],
                    "-" if r["ours"] is None else "%g" % r["ours"], r["cause"]))
    return out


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
    s.add_argument("--record", help="the read's .mini-record.json (default: the one beside FILE): each written note's place on the page")
    s.add_argument("--no-record", action="store_true", help="pair his bars with ours by cell number (before 2.618)")
    c = sub.add_parser("compare")
    c.add_argument("off")
    c.add_argument("on")
    c.add_argument("--plate", required=True)
    c.add_argument("--page", type=int, action="append")
    c.add_argument("--legacy-chord-tie", action="store_true")
    c.add_argument("--off-symbols", help="the OFF arm's symbols.json (hosts with boxes), to score the single-note answers")
    c.add_argument("--on-symbols")
    c.add_argument("--json")
    c.add_argument("--no-record", action="store_true", help="pair his bars with ours by cell number (before 2.618)")
    n = sub.add_parser("naturals")
    n.add_argument("symbols")
    n.add_argument("--plate", default="brahms")
    e = sub.add_parser("beats", help="ROADMAP 2.715: is each of his dynamics and words written at the beat he gave it? (apart from every other score)")
    e.add_argument("file")
    e.add_argument("on", nargs="?", help="a second file: before -> after, every right->wrong named")
    e.add_argument("--plate", required=True)
    e.add_argument("--page", type=int, action="append")
    e.add_argument("--json")
    r = sub.add_parser("refresh")
    r.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args(argv)
    if refuse_dropped(getattr(a, "plate", None) or ""):      # ROADMAP 2.689: never a pocket score, and never a full-size file against pocket truth
        print("REFUSED: %s" % refuse_dropped(a.plate), file=sys.stderr)
        return 2
    if a.cmd == "refresh":
        ch = refresh(fetch=not a.no_fetch)
        print("bar truth refreshed from %s: %s" % (SESSION_BRANCH, ", ".join(ch) or "no change"))
        return 0
    if a.cmd == "score":
        rec = None if a.no_record else (a.record or sibling_record(a.file))
        res = score_file(pathlib.Path(a.file).read_text(), a.plate, a.page, legacy_chord_tie=a.legacy_chord_tie, record=rec)
        for p_ in res["covered"]:
            print(meter_line(p_, res["meter"][p_]))
        n_nm = _no_meter_rest_wrong(res["items"])
        t = tally([i for i in res["items"] if not i.get("no_meter")])
        print("bar truth, %s, page(s) held %s (not held: %s); bars found by place %s; %d measures, %d with no glyph"
              % (a.plate, res["covered"], res["not_covered"], res["bars"], res["measures"], res["unplaced"]))
        print("  his bar paired with ours by %s%s" % (res["paired_by"], "" if not res["place_counts"] else
              " (written notes with no box in the record %(no_box)d, standing in none of his boxes %(outside)d, in a box another bar of ours owns %(stray)d)" % res["place_counts"]))
        for c in res["cuts"]:
            print("  CUT OTHERWISE " + cut_line(c))
        print("  (wrong = HIDDEN: written plain in a bar with no red mark | in a marked bar: plain, but the file marks that bar red | blue | red;"
              " unread = nothing written, split the same way)")
        for k in ALL_KINDS:
            if k in t:
                v = t[k]
                print("  %-14s wrong %4d (%s)  unread %4d (%s)  right %4d" % (
                    KIND_LABEL.get(k, k), v.get("wrong", 0), _split_text(v, "wrong") or "-", v.get("unread", 0), _split_text(v, "unread") or "-", v.get("right", 0)))
        if n_nm:
            print("  bar rests on a page with no meter: %d written as a plain whole rest -- counted apart, NOT in `rest wrong` above" % n_nm)
        if res.get("guess_flags"):
            print("  guess flags (blue words of ours, not scored): %s" % ("; ".join("%s %d" % kv for kv in sorted(res["guess_flags"].items()))))
        seen_ = Counter("%s %s" % (i["kind"], i.get("seen_how")) for i in res["items"] if i["verdict"] == "seen")
        if seen_:
            # ROADMAP 2.621: arcs seen and drawn blue with their kind open -- never right, counted apart (his arc: both ends his notes / one note off / further;
            # a curve where he prints no slur: his tie at its first note / he has none)
            print("  seen (drawn blue, kind open): " + "; ".join("%s %d" % (k, n) for k, n in sorted(seen_.items())))
        print("  (slur (each) counts SLURS, one per start-and-stop pair; before 2.507 round 2 `mark:slur` counted slur ENDS. wrong = a wrong end "
              "(or an end at his beat on a pitch he did not print there: it hangs on that note) or a slur written where none is printed. A slur he printed without a pair the truth can pair is counted apart: %d, never an error.)"
              % len(res["unpaired_slurs"]))
        o_ = res["other_end_not_loaded"]
        print("  " + other_end_line(dict(ties=len(o_["ties"]), slurs=len(o_["slurs"]), n=o_["n"])) + " (the slurs are among the unpaired below, marked)")
        for u in res["unpaired_slurs"]:
            print("    UNPAIRED IN THE TRUTH p%d %s bar %s beat %s: %s%s" % (
                u["page"], u["staff"], u["bar"], "-" if u["t"] is None else "%g" % u["t"], u["what"] + (" (other end not loaded)" if u.get("edge") else ""),
                "; the file wrote %s" % " and ".join(u["written"]) if u["written"] else ""))
        for pg in sorted(set(i["page"] for i in res["items"])) if len(set(i["page"] for i in res["items"])) > 1 else []:
            for x in ranking_lines([i for i in res["items"] if i["page"] == pg], "p%d" % pg):
                print(x)
        for x in ranking_lines(res["items"], "(all pages held)"):
            print(x)
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(res, default=str))
        return 0
    if a.cmd == "compare":
        res = compare_files(pathlib.Path(a.off).read_text(), pathlib.Path(a.on).read_text(), a.plate, a.page, legacy_chord_tie=a.legacy_chord_tie,
                            off_record=None if a.no_record else sibling_record(a.off), on_record=None if a.no_record else sibling_record(a.on))
        nat = None
        if a.off_symbols and a.on_symbols:
            nat = compare_naturals(json.loads(pathlib.Path(a.off_symbols).read_text())["hosts"], json.loads(pathlib.Path(a.on_symbols).read_text())["hosts"], a.plate)
        print(render(res, nat))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(dict(res, naturals=nat), default=str))
        return 0 if res["pages_both"] else 1
    if a.cmd == "beats":
        rows = [score_mark_beats(pathlib.Path(f).read_text(), a.plate, a.page, record=sibling_record(f)) for f in (a.file, a.on) if f]
        print("\n".join(beat_lines(rows[-1], rows[0] if a.on else None)))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(rows))
        return 0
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
