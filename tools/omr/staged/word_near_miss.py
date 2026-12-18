"""ROADMAP 2.588 round 2 -- a word the reader saw and the lexicon refused, written as the word a sibling staff READ.

STAGED only. Two flags, both default OFF, each named for what it does:
  `OMR_KEEP_REFUSED_WORD_READINGS`  GATHER records, in each refused text candidate's abstention, every string the OCR gave (recording only).
  `OMR_WORD_NEAR_MISS_SIBLING`      ADJUDICATE: such a candidate whose own reading is within ONE letter of a word READ on another staff of the
                                    same system at the same place is that word, GUESSED (blue).

THE RULE AS A MUSICIAN WOULD SAY IT: dynamics and words stand up and down a system at one place (Sean 2026-12-16). Where the reader saw, on a staff, almost the word the other staves read at that
place, it is that word -- written blue, never plain. NEVER from a neighbour's ink alone (the candidate's own reading is the near miss); never where two different sibling words fit; never a word of four
letters or fewer; never over a window that holds a note's flag or head; never a `pizz.` / `arco` or a tempo word (they are printed above their staff and go to the staff below -- not this rule's).
"One letter" is a measurement on Litolff p2 and Brahms p1, not a convention: it may only GUESS.
"""
from __future__ import annotations

import os
import re
import unicodedata
from typing import Iterable, List, Optional, Sequence

KEEP_ENV = "OMR_KEEP_REFUSED_WORD_READINGS"
NEAR_MISS_ENV = "OMR_WORD_NEAR_MISS_SIBLING"
#: letters of the sibling word, at least this many (a 4-letter word one letter off is another word: `arco`/`area`)
MIN_WORD_LETTERS = 5
MAX_EDITS = 1


def keep_readings_enabled() -> bool:
    return os.environ.get(KEEP_ENV, "0").strip().lower() in ("1", "true", "yes", "on")


def near_miss_enabled() -> bool:
    return os.environ.get(NEAR_MISS_ENV, "0").strip().lower() in ("1", "true", "yes", "on")


def fold(text: str) -> str:
    t = unicodedata.normalize("NFD", text or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", t.lower())


def edits(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def near_miss(readings: Iterable[str], word_core: str) -> Optional[str]:
    """The reading (as read) that holds `word_core` within one letter -- the whole reading or a run of its words (`Pp crese,` holds `crese,`; `Bassop cresc.` holds `cresc.`) -- else None."""
    w = fold(word_core)
    if len(w) < MIN_WORD_LETTERS:
        return None
    for r in readings or ():
        toks = [t for t in str(r).split() if fold(t)]
        for i in range(len(toks)):
            for j in range(i + 1, len(toks) + 1):
                f = fold(" ".join(toks[i:j]))
                if f and edits(f, w) <= MAX_EDITS and len(f) >= MIN_WORD_LETTERS - 1:
                    return str(r)
    return None
