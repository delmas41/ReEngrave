"""A whole PDF: every page read, movements parted, staves named, and a count of what was not read."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction as F

from . import glyphs, marks, music, page as pages, parts


NOT_WRITTEN = "a line of music with no barlines: it is NOT in the file"


@dataclass
class Movement:
    parts: list
    bars: list = field(default_factory=list)  # each bar's `staves` follows `parts`; None where a staff is hidden
    tempo: str = ""
    number: int = 1
    numbers: list = field(default_factory=list)  # the printed number of each bar


@dataclass
class Score:
    movements: list
    header: list
    report: dict


def _labelled(label_rows):
    return [parts.Part(t) for t in label_rows]


def _match(system_parts, movement):
    """Which part each staff of a later line is: the same staves in the same order, or by their names."""
    if len(system_parts) == len(movement.parts):
        return list(range(len(system_parts)))
    out, j = [], 0
    for p in system_parts:
        while j < len(movement.parts) and (not p.instrument or movement.parts[j].key() != p.key()):
            j += 1
        if j == len(movement.parts):
            return None
        out.append(j)
        j += 1
    return out


def read(path, page_numbers=None, progress=None):
    """Reads from the first page whatever is asked for, so a page in the middle knows its meter and its parts."""
    import fitz
    fitz.TOOLS.set_subset_fontnames(True)
    doc = fitz.open(str(path))
    fonts = glyphs.Fonts(doc)
    status, why, notes, unused, header, numbers = Counter(), [], [], Counter(), [], []
    movements, meter, sign, carry = [], None, None, {}
    before = None
    wanted = set(range(len(doc)) if page_numbers is None else page_numbers)
    for n in range(min(len(doc), max(wanted, default=-1) + 1)):
        if progress:
            progress(n)
        p = pages.read_page(doc, n, fonts)
        for j, system in enumerate(p.systems):
            names = _labelled(parts.labels(p, system))
            fresh = not movements
            carry.setdefault("clef", {})
            carry.setdefault("slurs", {})
            carry.setdefault("ties", {})
            reader = music.SystemReader(p, system, j, carry)
            reader.used.update(id(g) for g in reader.glyphs if g.right < system.staves[0].x0)
            bars = reader.read()
            if not bars:
                notes.append((n + 1, j + 1, NOT_WRITTEN))
                continue
            sp, top = system.staves[0].sp, system.staves[0].ys[0]
            tempo = any(w.size > 2.2 * sp and top - 14 * sp < w.y0 < top and not w.text.strip().isdigit() and w.x0 > system.x0 - sp
                        for w in p.words)
            closed = before is not None and bars[0].meter and (before.final or (before.repeat_end and tempo))
            trio = any(w.text.strip().lower().startswith("trio") and w.y0 < top for w in p.words)  # part of its minuet
            if fresh or (closed and not trio):
                if not fresh:
                    notes += [(n + 1, j + 1, f"staff with no name printed, taken as before: {t}")
                              for t in parts.fill_blanks(names, movements[0].parts)]
                notes += [(n + 1, j + 1, f"the key of a transposing instrument is not known: {t.label}")
                          for t in names if t.instrument in parts.CROOKED and not t.notes]
                movements.append(Movement(names, number=len(movements) + 1))
                carry["slurs"], carry["ties"] = {}, {}
            m = movements[-1]
            where = _match(names, m)
            if where is None:
                notes.append((n + 1, j + 1, "staves that could not be matched to instruments"))
                where = list(range(min(len(names), len(m.parts))))
            for i, b in enumerate(bars):
                if b.meter:
                    meter, sign = F(4 * b.meter[0], b.meter[1]), (b.meter, b.time_symbol)
                b.signature = sign
                follows = m.bars[-1] if not i and m.bars else bars[i - 1] if i else None
                edge = follows is None or b.repeat_start or b.repeat_end or b.double or b.final \
                    or follows.repeat_end or follows.double or follows.final or follows.repeat_start
                music.time_bar(b, meter or F(4), edge)
                if meter is None:
                    for s in b.staves:
                        s.status, s.why = "red", "no meter has been printed yet"
                m.bars.append(b)
            marks.read_curves(reader, bars, carry)
            numbers += [(len(m.bars) - len(bars), len(movements), n + 1, t) for t, _, _ in
                        marks.read_directions(reader, bars, header if fresh else [])]
            for i, b in enumerate(bars if n in wanted else []):
                for k, s in enumerate(b.staves):
                    status[s.status] += 1
                    if s.status != "read":
                        why.append((n + 1, j + 1, i + 1, k + 1, s.status, s.why))
            notes += [(n + 1, j + 1, t) for _, t in reader.notes]
            for g in reader.glyphs:
                if id(g) not in reader.used and g.name not in ("brace", "paren_open", "paren_close"):
                    unused[g.name] += 1
                    notes.append((n + 1, j + 1, f"a {g.name} that was given to nothing (x {g.x:.0f}, y {g.y:.0f})"))
            for b in p.beams:
                if reader.y0 <= b.y0 < reader.y1 and id(b) not in reader.used:
                    unused["beam"] += 1
                    notes.append((n + 1, j + 1, f"a beam with no notes (x {b.x0:.0f}, y {b.y0:.0f})"))
            for b in bars:  # one list entry per part, None where the staff is not printed
                row = [None] * len(m.parts)
                for k, s in enumerate(b.staves[:len(where)]):
                    row[where[k]] = s
                b.staves = row
            before = bars[-1]
    for m in movements:
        _hold_ties(m)
        _drums(m)
        _curves_between_two_pitches(m)
        _trills_over_a_line_end(m)
        m.tempo = next((d[2] for b in m.bars[:1] for s in b.staves if s for d in s.directions if d[1] == "tempo"), "")
    for k, left in list(carry.get("slurs", {}).items()):
        notes += [(0, 0, "a slur that never ends")] * len(left)
    from .musicxml import bar_numbers
    for m in movements:
        m.numbers = bar_numbers(m.bars)
        kept = [(b, t) for b, t in zip(m.bars, m.numbers) if b.page in wanted]
        gone = {id(e) for b in m.bars if b.page not in wanted for s in b.staves if s for e in s.events}
        for b, _ in kept:
            for s in b.staves:
                for e in (s.events if s else []):
                    e.slurs = [c for c in e.slurs if c.stop is not None and id(c.stop) not in gone]
        m.bars, m.numbers = [b for b, _ in kept], [t for _, t in kept]
    movements = [m for m in movements if m.bars]
    notes = [x for x in notes if x[0] == 0 or x[0] - 1 in wanted]
    return Score(movements, [h[2] for h in sorted(header, key=lambda h: (-h[3], h[0]))],
                 {"staff_bars": dict(status), "bars": [len(m.bars) for m in movements], "why": why, "notes": notes,
                  "unused": dict(unused), "numbers": numbers})


def _hold_ties(m):
    """An accidental holds through a tie into the next bar."""
    for k in range(len(m.parts)):
        held = {}
        for b in m.bars:
            s = b.staves[k]
            for e in (s.events if s else []):
                for h in e.heads:
                    key = (h.letter, h.octave)
                    if h.tie_stop and h.sign is None and key in held:
                        h.alter = held[key]
                    if h.tie_start:
                        held[key] = h.alter


def _notes(m):
    """Each part's notes in the order they sound."""
    for k in range(len(m.parts)):
        yield [e for b in m.bars if b.staves[k]
               for e in sorted(b.staves[k].events, key=lambda e: (e.onset or 0, e.x)) if e.heads]


def _curves_between_two_pitches(m):
    """A tie holds one pitch: a curve from C to C flat, or from F sharp to F, is a slur."""
    for events in _notes(m):
        held = {}
        for e in events:
            for h in e.heads:
                key = (h.letter, h.octave)
                a, g = held.pop(key, (None, None)) if h.tie_stop else (None, None)
                if g is not None and g.alter != h.alter:
                    g.tie_start = h.tie_stop = False
                    if not any(s.stop is e for s in a.slurs):
                        a.slurs.append(marks.Slur(a, e, a.stem != "up"))
                if h.tie_start:
                    held[key] = (e, h)


def _trills_over_a_line_end(m):
    """A wavy line that starts a new line of music with no "tr" goes on from the line above."""
    for events in _notes(m):
        for a, b in zip(events, events[1:]):
            if "wave_stop" in a.marks and "wave_start" in b.marks and "trill" not in b.marks:
                a.marks.remove("wave_stop")
                b.marks.remove("wave_start")


def _drums(m):
    """Drums written without their flats sound what the label names: "Timbales (Mi♭ y Si♭)"."""
    for k, part in enumerate(m.parts):
        if part.instrument != "Timpani" or not part.notes:
            continue
        heads = [h for b in m.bars if b.staves[k] for e in b.staves[k].events for h in e.heads]
        written = {h.letter for h in heads}
        named = dict(part.notes)
        if written and written <= set(named):
            for h in heads:
                if h.sign is None:
                    h.alter = named[h.letter]
