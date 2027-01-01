"""Names in the margin: which instrument a staff is, and how far it sounds from what is written."""
from __future__ import annotations

import re

from tools.omr import instruments

#: Spanish names the shared instrument table does not hold, by the English name it does.
SPANISH = {"flauta": "flute", "flautas": "flute", "clarinete": "clarinet", "clarinetes": "clarinet", "fagot": "bassoon",
           "fagotes": "bassoon", "fagotts": "bassoon", "trompa": "horn", "trompas": "horn", "trompeta": "trumpet",
           "trompetas": "trumpet", "violoncelo": "cello", "violoncelos": "cello", "contrabajo": "contrabass",
           "contrabajos": "contrabass", "bajo": "contrabass", "violines": "violin", "trombón": "trombone",
           "trombones": "trombone", "bsn": "bassoon"}
NOTES = {"do": "C", "re": "D", "mi": "E", "fa": "F", "sol": "G", "la": "A", "si": "B"}
SEMITONE = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
#: how far the written note lies from the sounding one; horns always sound lower, trumpets the nearer way
DOWN = {"Horn", "English Horn"}
CROOKED = {"Clarinet", "Horn", "Trumpet"}


class Part:
    def __init__(self, label):
        self.label = re.sub(r"\ben(?=[A-Z])", "en ", " ".join(label.split()))
        label = re.sub(r"\b(Do|Re|Mi|Fa|Sol|La|Si|[A-G])b\b", r"\1♭", self.label)  # "Mib" and "Bb"
        words = label.replace("(", " ").replace(")", " ").replace("♭", "♭ ").split()
        english = " ".join(SPANISH.get(w.lower().strip(".,"), w) for w in words if w.lower() != "y")
        names = [SPANISH.get(w.lower().strip(".,")) for w in words]
        both = {"cello", "contrabass"} <= set(names)
        hit = instruments.lookup(english.replace("♭ ", "♭")) if english else None
        self.instrument = hit.instrument.name if hit else ""
        self.number = next((w for w in words if w in ("I", "II", "1", "2")), "")
        self.notes = []  # the pitches the label names: a crook, or a pair of drums
        flat = [w.endswith("♭") for w in words]
        for i, w in enumerate(words):
            bare = w.rstrip("♭").strip(",.")
            letter = NOTES.get(bare.lower()) or (bare if bare in SEMITONE else None)
            if letter and i + len(names) > 0:
                f = flat[i] or (i + 1 < len(words) and words[i + 1] == "♭")
                self.notes.append((letter, -1 if f else 0))
        self.shift = 0  # semitones, written to sounding
        self.letters = 0  # staff places, written to sounding
        self.octave = 0
        if self.instrument in CROOKED and self.notes:
            letter, alter = self.notes[0]
            up, steps = SEMITONE[letter] + alter, "CDEFGAB".index(letter)
            if up and (self.instrument in DOWN or up > 5):
                up, steps = up - 12, steps - 7
            self.shift, self.letters = up, steps
        elif self.instrument == "Contrabass" and not both:
            self.octave = -1
        name = {"1": "I", "2": "II"}.get(self.number, self.number)
        self.name = ("Cello and Contrabass" if both else " ".join(p for p in (self.instrument, name) if p)) or self.label
        if self.instrument in CROOKED and self.notes:
            self.name += " in " + self.notes[0][0] + ("♭" if self.notes[0][1] else "")

    def key(self):
        return self.instrument, {"1": "I", "2": "II"}.get(self.number, self.number)


def fill_blanks(names, earlier):
    """A staff with no name at a later movement is the instrument that stood in its place before."""
    filled = []
    for i, p in enumerate(names):
        if p.label or not i:
            continue
        keys = [q.key() for q in earlier]
        before, after = names[i - 1].key(), names[i + 1].key() if i + 1 < len(names) else None
        for j in range(1, len(keys)):
            if keys[j - 1] == before and (after is None or after in keys[j + 1:j + 2]):
                names[i] = earlier[j]
                filled.append(earlier[j].name)
    return filled


def labels(page, system):
    """What is printed left of each staff, flats included, in reading order."""
    out = []
    bits = [(w.y1, w.x0, w.text, w.y0) for w in page.words if w.x1 < system.x0 + 2]
    bits += [(g.y + 2, g.x, "♭", g.y - 2) for g in page.glyphs if g.name == "flat" and g.right < system.staves[0].x0 - 0.1]
    for s in system.staves:
        mid, sp = s.ys[2], s.sp
        mine = sorted(b for b in bits if abs((b[0] + b[3]) / 2 - mid) < 4.2 * sp)
        lines = []
        for b in mine:
            line = next((l for l in lines if abs(l[0][0] - b[0]) < 1.6 * sp), None)
            lines.append([b]) if line is None else line.append(b)
        text = " ".join("".join((" " if b[2] != "♭" else "") + b[2] for b in sorted(l, key=lambda b: b[1])) for l in lines)
        out.append(" ".join(text.split()))
    return out
