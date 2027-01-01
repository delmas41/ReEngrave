"""Writes a read movement as MusicXML. What was not read is a red, empty bar; what is unsure is blue."""
from __future__ import annotations

from fractions import Fraction as F
from xml.etree.ElementTree import Element, SubElement, indent, tostring

DIV = 960  # per quarter
BLUE, RED = "#1F6FEB", "#D00000"
TYPES = {F(4): "whole", F(2): "half", F(1): "quarter", F(1, 2): "eighth", F(1, 4): "16th", F(1, 8): "32nd",
         F(1, 16): "64th", F(8): "breve"}
SIGNS = {"flat": "flat", "sharp": "sharp", "natural": "natural", "double_sharp": "double-sharp"}
XML_DYNAMICS = {"p", "pp", "f", "ff", "mp", "mf", "sf", "sfp", "fp", "fz", "sfz", "rf", "rfz", "sffz", "pf"}


def _sub(parent, tag, text=None, **attrs):
    e = SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})
    if text is not None:
        e.text = str(text)
    return e


def _units(q):
    n = q * DIV
    if F(n).denominator != 1:
        raise ValueError(f"a length the file cannot hold: {q}")
    return int(n)


def bar_numbers(bars):
    """Printed bar numbers: a pickup is 0, and the two halves of a bar cut by a repeat count once."""
    out, n, short = [], 0, None
    for i, b in enumerate(bars):
        part = b.length < b.meter_length
        if part and i == 0:
            out.append("0")
        elif part and short is not None and short + b.length == b.meter_length:
            out.append(f"{n}b")
            short = None
            continue
        else:
            n += 1
            out.append(str(n))
        short = b.length if part else None
    return out


def write(score, index):
    m = score.movements[index]
    root = Element("score-partwise", version="3.1")
    if score.header:
        _sub(_sub(root, "work"), "work-title", score.header[0])
    _sub(root, "movement-number", m.number)
    if m.tempo:
        _sub(root, "movement-title", m.tempo)
    _sub(_sub(root, "identification"), "encoding").append(_text("software", "ReEngrave, read from the PDF's own shapes"))
    plist = _sub(root, "part-list")
    for i, p in enumerate(m.parts):
        sp = _sub(plist, "score-part", id=f"P{i + 1}")
        _sub(sp, "part-name", p.name or f"Staff {i + 1}")
    numbers = m.numbers
    for i, p in enumerate(m.parts):
        _Part(root, i, p, m.bars, numbers).write()
    indent(root)
    return (b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 3.1 '
            b'Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">\n' + tostring(root, encoding="utf-8"))


def _text(tag, text):
    e = Element(tag)
    e.text = text
    return e


class _Part:
    def __init__(self, root, i, part, bars, numbers):
        self.el = _sub(root, "part", id=f"P{i + 1}")
        self.i, self.part, self.bars, self.numbers = i, part, bars, numbers
        self.clef, self.key, self.pending_clef = None, None, None
        self.slurs = {}  # open slur -> number

    def write(self):
        for b, n in zip(self.bars, self.numbers):
            self.measure(b, n)

    def measure(self, b, n):
        s = b.staves[self.i]
        el = _sub(self.el, "measure", number=n)
        if n == "0" or n.endswith("b"):
            el.set("implicit", "yes")
        if b.repeat_start:
            bl = _sub(el, "barline", location="left")
            _sub(bl, "bar-style", "heavy-light")
            _sub(bl, "repeat", direction="forward")
        self.attributes(el, b, s)
        if b.rehearsal and self.i == 0:
            _sub(_sub(_sub(el, "direction", placement="above"), "direction-type"), "rehearsal", b.rehearsal)
        if s is None:
            self.silent(el, b)
        elif s.status == "red":
            self.words(el, f"not read: {s.why}", RED)
            self.silent(el, b, RED)
        else:
            self.music(el, b, s)
        style = "light-heavy" if b.final or b.repeat_end else "light-light" if b.double else None
        if style:
            bl = _sub(el, "barline", location="right")
            _sub(bl, "bar-style", style)
            if b.repeat_end:
                _sub(bl, "repeat", direction="backward")

    def attributes(self, el, b, s):
        at = Element("attributes")
        first = self.key is None
        if first:
            _sub(at, "divisions", DIV)
        if s is not None and s.key != self.key:
            self.key = s.key
            _sub(_sub(at, "key"), "fifths", s.key)
        elif first:
            self.key = 0
            _sub(_sub(at, "key"), "fifths", 0)
        if (b.meter or first) and b.signature:
            (beats, unit), symbol = b.signature
            t = _sub(at, "time", **({"symbol": symbol} if symbol else {}))
            _sub(t, "beats", beats)
            _sub(t, "beat-type", unit)
        opening = self.pending_clef
        self.pending_clef = None
        if s is not None and s.events:
            x = s.events[0].x
            before = [c for cx, c in s.clefs if cx < x]
            opening = before[-1] if before else opening
        if opening and opening != self.clef:
            self.put_clef(at, opening)
        if first and (self.part.shift or self.part.octave):
            t = _sub(at, "transpose")
            _sub(t, "diatonic", self.part.letters)
            _sub(t, "chromatic", self.part.shift)
            if self.part.octave:
                _sub(t, "octave-change", self.part.octave)
        if len(at):
            el.append(at)

    def put_clef(self, at, clef):
        self.clef = clef
        c = _sub(at, "clef")
        _sub(c, "sign", clef[0])
        _sub(c, "line", clef[2] // 2 + 3)

    def silent(self, el, b, color=None):
        note = _sub(el, "note", **({"color": color} if color else {}))
        _sub(note, "rest", measure="yes")
        _sub(note, "duration", _units(b.length))
        _sub(note, "voice", 1)

    def words(self, el, text, color=None, kind="words", below=False):
        d = _sub(el, "direction", placement="below" if below else "above")
        w = _sub(_sub(d, "direction-type"), "words", text, **({"color": color} if color else {}))
        if kind == "tempo":
            w.set("font-weight", "bold")
        return d

    def direction(self, el, d, offset=F(0)):
        _, kind, text, below = d
        if kind == "dynamic":
            out = _sub(el, "direction", placement="below" if below else "above")
            dy = _sub(_sub(out, "direction-type"), "dynamics")
            _sub(dy, text) if text in XML_DYNAMICS else _sub(dy, "other-dynamics", text)
        else:
            out = self.words(el, text, kind=kind, below=below)
        if offset:
            _sub(out, "offset", _units(offset))

    def music(self, el, b, s):
        color = BLUE if s.status == "check" else None
        real = [e for e in s.events if not e.grace]
        graces = [e for e in s.events if e.grace]
        first = {id(e): [] for e in real}
        for g in graces:  # a grace note belongs to the note after it
            after = [e for e in real if e.x > g.x and e.heads]
            if after:
                near = min(after, key=lambda e: e.x)
                first[id(near)].append(g)
            else:
                self.words(el, "a grace note with no note after it", RED)
        voices = [sorted((e for e in real if e.voice == v), key=lambda e: e.onset) for v in (1, 2)]
        todo = sorted(s.directions, key=lambda d: d[0])
        onsets = {e.onset for e in real}
        clefs = [(x, c) for x, c in s.clefs if real and x > real[0].x]
        for x, c in clefs:  # a clef at the end of the bar is the next bar's
            if x > max(e.x for e in real):
                self.pending_clef = c
        clefs = [(x, c) for x, c in clefs if x <= max(e.x for e in real)]
        cursor = F(0)
        done = set()
        for v, events in enumerate(voices, 1):
            if not events:
                continue
            if v == 2 and cursor:
                _sub(_sub(el, "backup"), "duration", _units(cursor))
                cursor = F(0)
            beams = _beams(events, self)
            for e in events:
                if e.onset > cursor:
                    f = _sub(el, "forward")
                    _sub(f, "duration", _units(e.onset - cursor))
                    _sub(f, "voice", v)
                    cursor = e.onset
                while clefs and clefs[0][0] < e.x:
                    self.put_clef(_sub(el, "attributes"), clefs.pop(0)[1])
                for i, d in enumerate(todo):
                    if i in done:
                        continue
                    if d[0] == e.onset:
                        self.direction(el, d)
                        done.add(i)
                    elif d[0] not in onsets and e.onset < d[0] < e.onset + (b.length if e.bar_rest else e.dur):
                        self.direction(el, d, d[0] - e.onset)
                        done.add(i)
                gs = first[id(e)]
                gb = _beams(gs, self)
                for g in gs:
                    self.note(el, g, v, b, color, gb.get(id(g), []))
                self.note(el, e, v, b, color, beams.get(id(e), []))
                cursor += b.length if e.bar_rest else e.dur
        for i, d in enumerate(todo):
            if i not in done:
                self.direction(el, d)
        end = b.length
        if cursor < end:
            _sub(_sub(el, "forward"), "duration", _units(end - cursor))

    def note(self, el, e, voice, b, color, beams):
        for n, h in enumerate(e.heads or [None]):
            note = _sub(el, "note", **({"color": color} if color else {}))
            if e.grace:
                _sub(note, "grace")
            if n:
                _sub(note, "chord")
            if h is None:
                r = _sub(note, "rest")
                if e.bar_rest:
                    r.set("measure", "yes")
            else:
                p = _sub(note, "pitch")
                _sub(p, "step", h.letter)
                if h.alter:
                    _sub(p, "alter", h.alter)
                _sub(p, "octave", h.octave)
            if not e.grace:
                _sub(note, "duration", _units(b.length if e.bar_rest else e.dur))
            if h:
                if h.tie_stop:
                    _sub(note, "tie", type="stop")
                if h.tie_start:
                    _sub(note, "tie", type="start")
            _sub(note, "voice", voice)
            if not e.bar_rest:
                _sub(note, "type", TYPES[e.base])
            for _ in range(e.dots):
                _sub(note, "dot")
            if h and h.sign is not None:
                _sub(note, "accidental", SIGNS[h.sign.name])
            if e.ratio != 1:
                t = _sub(note, "time-modification")
                _sub(t, "actual-notes", e.ratio.denominator)
                _sub(t, "normal-notes", e.ratio.numerator)
            if e.stem and h:
                _sub(note, "stem", e.stem)
            if not n and not e.alternate:
                for level, kind in enumerate(beams, 1):
                    _sub(note, "beam", kind, number=level)
            self.notations(note, e, h, n)

    def notations(self, note, e, h, n):
        box = Element("notations")
        if h and h.tie_stop:
            _sub(box, "tied", type="stop")
        if h and h.tie_start:
            _sub(box, "tied", type="start")
        if not n:
            for s in [s for s in self.slurs if s.stop is e]:
                _sub(box, "slur", type="stop", number=self.slurs.pop(s))
            for s in e.slurs:
                if s.stop is not None:
                    num = next(k for k in range(1, 17) if k not in self.slurs.values())
                    self.slurs[s] = num
                    _sub(box, "slur", type="start", number=num, placement="above" if s.over else "below")
            if e.tuplet:
                _sub(box, "tuplet", type=e.tuplet, bracket="no")
            orn = Element("ornaments")
            if "trill" in e.marks:
                _sub(orn, "trill-mark")
                if {"wave_start", "wave_stop"} <= set(e.marks):  # the line says no more than the trill does
                    e.marks = [x for x in e.marks if not x.startswith("wave")]
            if "wave_start" in e.marks:
                _sub(orn, "wavy-line", type="start", number=1)
            if "wave_stop" in e.marks:
                _sub(orn, "wavy-line", type="stop", number=1)
            if e.tremolo:
                _sub(orn, "tremolo", e.tremolo, type="single")
            if e.alternate:
                _sub(orn, "tremolo", e.alternate, type=e.alternate_end)
            if len(orn):
                box.append(orn)
            art = Element("articulations")
            for name in ("staccato", "tenuto"):
                if name in e.marks:
                    _sub(art, name)
            if len(art):
                box.append(art)
            if "fermata" in e.marks:
                _sub(box, "fermata")
        if len(box):
            note.append(box)


def _beams(events, part):
    """MusicXML's begin/continue/end for each event, from the beam shapes its stem meets."""
    out = {}
    notes = [e for e in events if e.beams and e.heads]
    shared = lambda a, b: sum(any(x is y for y in b.beams) for x in a.beams)
    for i, e in enumerate(notes):
        left = shared(notes[i - 1], e) if i else 0
        right = shared(e, notes[i + 1]) if i + 1 < len(notes) else 0
        kinds = []
        for level in range(1, len(e.beams) + 1):
            l, r = level <= left, level <= right
            kinds.append("continue" if l and r else "begin" if r else "end" if l
                         else "backward hook" if left else "forward hook")
        if left or right:
            out[id(e)] = kinds
        if e.alternate:
            e.alternate_end = "start" if right and not left else "stop"
    return out
