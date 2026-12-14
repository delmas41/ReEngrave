"""ROADMAP 2.486 (flag `OMR_CROSS_STAFF_LETTER_DOUBT`, default OFF): a pitch whose accidental we never saw printed is GUESSED where
another instrument sounds the same letter at the same moment with a different accidental. STAGED EXPORT.

As a musician says it: in an orchestra, instruments that sound the same letter at the same moment sound it with the same accidental (a
cross-relation at one instant is almost never written). Where the file has two staves sounding, say, A and A-flat together, one of them
is misread; a note whose alteration rests on no sign of its own -- only the key signature, or nothing -- is the one in doubt, and it is
written blue with both alterations as candidates. Its pitch is never changed.

The NEVER: never a pitch moved; never blue on a note whose own accidental was READ on the page (a printed sign on it, or one carried from
earlier in its bar) -- that note is the other's witness; never a staff whose sounding pitch we cannot know (a staff printing no key
signature in a movement that has one -- horns, trumpets and timpani by convention -- and, in a movement with no key, a staff named a horn,
trumpet or timpani, whose crook the key cannot tell); never a note not printed (a unison copy) or a grace note.

What is compared: the sounding letter and pitch class, a transposing staff brought to sounding pitch by the difference between its key
signature and the movement's (the key most staves of that bar print; a transposing instrument prints its key transposed by its own
interval, so the difference in fifths IS the interval, modulo the octave, which a letter-and-accidental comparison does not need). Same
moment: the two notes sound together in the same bar of the document (their written spans overlap), read off the file as written.

A CONVENTION, not a cut-off: no number is tuned here. CONVENTION ASSUMED (ours, not yet put to Sean): instruments do not sound one letter
with two accidentals at one instant in this repertoire. WHAT WOULD FALSIFY IT: a printed cross-relation (a passing chromatic note in one
part against the diatonic note held in another) turning a right note blue; measured on Sean's Litolff p2 + p3: 16 hidden wrong pitches
marked, 0 right ones (ROADMAP 2.486 step 0).
"""
from __future__ import annotations

import collections
import json
import os
import re
import xml.etree.ElementTree as ET
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

ENV = "OMR_CROSS_STAFF_LETTER_DOUBT"
RULE = "cross_staff_letter_clash"
STAMP = "rgx"          # the temporary attribute that carries a written note's glyph key through the render; stripped before the file is written

_STEPS = "CDEFGAB"
_PC = (0, 2, 4, 5, 7, 9, 11)
_NO_CROOK_FROM_KEY = re.compile(r"\b(horn|corno|corni|hr|cor|trumpet|tromba|trombe|trp|tr|clarino|timpani|pauken|timp|pk)\b", re.I)
_STAMP_RE = re.compile(r' %s="[^"]*"' % STAMP)
#: The witness: any note of another staff (False), or only one whose own accidental was READ (True). Measured both ways (ROADMAP 2.486).
WITNESS_MUST_BE_READ = False


def enabled() -> bool:
    """Default OFF (ROADMAP 2.486; built OFF, never flipped by a lane): only an explicit 1/true/yes/on turns it on."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def glyphs_of(events: Sequence[Dict[str, Any]], unison_kind: str, head_order: Callable[[Dict[str, Any]], List[Dict[str, Any]]]
              ) -> List[Optional[str]]:
    """The glyph key of every `<note>` `_measure_events_xml` writes for `events`, in order (the same walk `lane_report.traced_export`
    makes): a rest's own key, every head of a chord, a unison copy's heads (not printed: stamped so the pass can skip them)."""
    out: List[Optional[str]] = []
    for ev in events:
        take = None
        if ev.get("kind") == unison_kind:
            take = ev.get("take")
            ev = ev["of"]
        if ev.get("kind") == "rest":
            out.append(ev.get("glyph") or (ev.get("rest") or {}).get("glyph"))
        elif take:
            heads = head_order(ev)
            out.extend(h.get("glyph") for h in (heads[:1] if take == "lower" else heads[-1:]))
        else:
            out.extend(h.get("glyph") for h in (ev.get("noteheads") or []))
    return out


def stamp(lines: List[str], glyphs: Sequence[Optional[str]], note_open: "re.Pattern[str]") -> List[str]:
    """Stamp each `<note` line with its glyph key; a count that does not agree stamps nothing (the pass then sees no key and marks
    nothing in that bar -- never a key on the wrong note)."""
    idx = [i for i, s in enumerate(lines) if note_open.match(s)]
    if len(idx) != len(glyphs):
        return lines
    out = list(lines)
    for i, g in zip(idx, glyphs):
        if g:
            out[i] = out[i].replace("<note", '<note %s="%s"' % (STAMP, g), 1)
    return out


def strip(text: str) -> str:
    return _STAMP_RE.sub("", text)


def _spell(step: str, alter: int, octave: int) -> str:
    return "%s%s%d" % (step, {-2: "bb", -1: "b", 0: "", 1: "#", 2: "##"}.get(alter, "?"), octave)


def _notes_of_part(part_xml: str) -> List[Dict[str, Any]]:
    """Every printed, pitched, stamped note of one rendered part: bar number, start and end in divisions, written step / alter / octave,
    the key in force, its glyph key."""
    try:
        root = ET.fromstring(part_xml)
    except ET.ParseError:
        return []
    out: List[Dict[str, Any]] = []
    fifths: Optional[int] = None
    for m in root.iter("measure"):
        for k in m.iter("fifths"):
            try:
                fifths = int(k.text or "")
            except ValueError:
                fifths = None
        cur = 0
        last_start = 0
        for el in m:
            if el.tag == "backup":
                cur -= int(el.findtext("duration") or 0)
                continue
            if el.tag == "forward":
                cur += int(el.findtext("duration") or 0)
                continue
            if el.tag != "note":
                continue
            if el.find("grace") is not None:
                continue
            dur = int(el.findtext("duration") or 0)
            chord = el.find("chord") is not None
            start = last_start if chord else cur
            p = el.find("pitch")
            if p is not None and el.get("print-object") != "no" and el.get(STAMP):
                step = p.findtext("step") or "C"
                alter = int(float(p.findtext("alter") or 0))
                out.append(dict(bar=m.get("number"), t0=start, t1=start + dur, step=step, alter=alter,
                                octave=int(p.findtext("octave") or 4), fifths=fifths, glyph=el.get(STAMP),
                                blue=bool(el.get("color"))))
            if not chord:
                last_start = cur
                cur += dur
    return out


def clashes(parts_notes: Sequence[List[Dict[str, Any]]], names: Sequence[str], own_sign: Callable[[str], bool]
            ) -> Dict[Tuple[int, str], Dict[str, Any]]:
    """`{(part index, glyph): guess}` for every note that rests on no sign of its own and sounds at the same moment as the same letter
    in another staff with a different accidental. Pure: the rule on what the file writes."""
    by_bar: Dict[str, List[Tuple[int, Dict[str, Any]]]] = collections.defaultdict(list)
    for i, notes in enumerate(parts_notes):
        for n in notes:
            by_bar[n["bar"]].append((i, n))
    out: Dict[Tuple[int, str], Dict[str, Any]] = {}
    for bar, ns in by_bar.items():
        keys = collections.Counter(n["fifths"] for _, n in ns if n["fifths"] is not None)
        if not keys:
            continue
        ref = keys.most_common(1)[0][0]
        use: List[Tuple[int, Dict[str, Any], int, int]] = []
        for i, n in ns:
            if n["fifths"] is None:
                continue
            if n["fifths"] == 0 and ref != 0:
                continue          # no key printed in a keyed movement: brass / timpani, crook unknown
            if ref == 0 and _NO_CROOK_FROM_KEY.search(names[i] if i < len(names) else ""):
                continue
            d = n["fifths"] - ref
            st = _STEPS.index(n["step"])
            letter = (st - 4 * d) % 7
            pc = (_PC[st] + n["alter"] - 7 * d) % 12
            use.append((i, n, letter, pc))
        for i, n, letter, pc in use:
            if own_sign(n["glyph"]):
                continue
            other = [(j, m, pm) for (j, m, lm, pm) in use
                     if j != i and lm == letter and pm != pc and m["t0"] < n["t1"] and n["t0"] < m["t1"]
                     and (not WITNESS_MUST_BE_READ or own_sign(m["glyph"]))]
            if not other:
                continue
            alts = []
            for j, m, pm in other:
                shift = (pm - pc + 6) % 12 - 6
                alt = _spell(n["step"], n["alter"] + shift, n["octave"])
                if alt not in alts:
                    alts.append(alt)
            chosen = _spell(n["step"], n["alter"], n["octave"])
            out[(i, n["glyph"])] = {
                "stage": "EXPORT", "rule": RULE, "quantity": "pitch",
                "candidates": [{"value": chosen, "source": "key_signature_only"}]
                              + [{"value": a, "source": "another_staff_same_moment"} for a in alts],
                "chosen": {"value": chosen},
                "witnesses": sorted({names[j] if j < len(names) else "P%d" % (j + 1) for j, _, _ in other}),
            }
    return out


_GUESS_COLOR_RE = re.compile(r'<note\b[^>]*\bcolor="')


def _mark_note(block: str, guess: Dict[str, Any], color: str) -> str:
    """One rendered `<note ...>...</note>` block flagged GUESSED: the colour a person sees and the carrier a program reads (the same two
    carriers as `export.mark_guessed_note_xml`, for a note whose open tag carries attributes)."""
    body = json.dumps(guess, sort_keys=True, separators=(",", ":")).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    carrier = '<other-notation type="single">reengrave:guessed ' + body + "</other-notation>"
    block = re.sub(r"<note\b", '<note color="%s"' % color, block, count=1)
    ind = re.match(r"(\s*)", block).group(1)
    if "</notations>" in block:
        return block.replace("</notations>", "  %s\n%s  </notations>" % (carrier, ind), 1)
    end = block.rindex("</note>")
    return block[:end].rstrip() + "\n%s  <notations>\n%s    %s\n%s  </notations>\n%s" % (ind, ind, carrier, ind, ind) + block[end:]


def mark(parts_xml: List[str], names: Sequence[str], own_sign: Callable[[str], bool], counters: Dict[str, int], color: str
         ) -> List[str]:
    """The pass: find the clashes on the rendered parts (stamped), mark each such note blue that is not already flagged, strip the
    stamps. A note already blue keeps its own guess (it is already shown; counted `cross_staff_letter_already_blue`)."""
    notes = [_notes_of_part(x) for x in parts_xml]
    found = clashes(notes, names, own_sign)
    by_part: Dict[int, Dict[str, Dict[str, Any]]] = collections.defaultdict(dict)
    for (i, g), guess in found.items():
        by_part[i][g] = guess
    out: List[str] = []
    for i, x in enumerate(parts_xml):
        todo = by_part.get(i) or {}
        if todo:
            def repl(mo: "re.Match[str]") -> str:
                block = mo.group(0)
                g = re.search(r'%s="([^"]*)"' % STAMP, block).group(1)
                guess = todo.get(g)
                if guess is None or 'print-object="no"' in block.split(">", 1)[0]:
                    return block        # a not-printed unison copy shares its printed note's key: only the printed one is marked
                if _GUESS_COLOR_RE.match(block.lstrip()):
                    counters["cross_staff_letter_already_blue"] += 1
                    return block
                counters["guessed_notes"] += 1
                counters["guessed_by_rule:" + RULE] += 1
                return _mark_note(block, guess, color)
            x = re.sub(r'[ \t]*<note %s="[^"]*".*?</note>' % STAMP, repl, x, flags=re.S)
        out.append(strip(x))
    return out
