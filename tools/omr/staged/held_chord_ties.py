"""ROADMAP 2.672 -- A HELD TWO-NOTE CHORD ON ONE STEM IS TIED ON BOTH NOTES OR ON NEITHER (switch `OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH`,
default ON, landed 2026-12-26; deny-list: only 0, false, no, off turn it off). PATH: STAGED (ADJUDICATE `adjudicators/held_chord_ties.adjudicate_held_chord_tie` files
`Q.HELD_CHORD_TIE`; EXPORT `export._held_chord_tie_pairs` writes each guessed tie blue through the existing tie path).

SEAN'S WORDS OWN IT (DECISIONS 2026-12-25 21:59 and 22:10; page-facts section 1). Asked whether the other note of a held two-note chord is always
tied when one is, and whether the second tie may be written in blue: *"it is one voice, then yes. But it may be 2 voices - in which case they can do
different things."* Asked whether two notes sharing one stem count as one voice on a wind staff too: *"2 notes sharing the same staff imply they are
playing the same rhythm. If there is only one stem in one direction they are playing together and in a similar fashion."* -- *"Not staff - I meant
stem"*. The convention behind it (page-facts, 2026-12-25 night, his statement of standard practice): two players share ONE STEM when their rhythm is
exactly the same, opposite stems whenever they are independent.

THE RULE, as a musician says it: two notes on one stem, held into the next chord on the same two lines or spaces -- if we read one of them plainly
tied across, the other is tied too, written blue (GUESSED, carrying its reason, its witness tie and the stem evidence).

NEVER: where the two heads stand on two stems (two players, who may do different things); where either chord's two heads are not on the same two
lines or spaces as the other chord's; from a tie we only guessed (blue) or refused; where neither tie was read; on a stemless (whole-note) chord;
across a rest or another note of that staff between the two chords; onto a note that already has a tie, or whose second note carries its own
accidental sign; never moving or removing a tie or slur already written; never changing a pitch (EXPORT writes the tie only where the two notes it
joins are already written at one pitch, so the tie carry has nothing to carry).

WHERE EACH VALUE IS READ (rule 4.9). The stem join: from the stem's own INK touching each head's ink (`stem_ink_join.join`, 2.375, on the cell's
stroke map), the same stroke or two pieces of one stem cut at the inner head (`same_stem`); where the ink join finds no stroke at all, the record's
box verdict (`Q.HEAD_STEM`) is used and the entry says `box`. Each head's line or space: the place the arc binding itself uses
(`ownership._head_step`: the far head's ledger reading, the half note's place along its stem, else its staff position), never a guessed place. The
plain tie: the arc binding's own written entry (`Q.PAGE_ARC_BINDING`, kind tie, no guess on it).

THE COUNT THAT OPENED IT (Trace DE round 3, his truth, ledger FINDINGS): held two-note chords on one stem tied on both 145, on one only 0, on
neither 271. CONVENTION CONFIRMED BY SEAN; the cut-offs below are structural (one stroke, one head height), not tuned.
"""
from __future__ import annotations

import os
from typing import Any, Optional, Sequence

ENV = "OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH"

#: the rule's name on the guess a note carries, and the words written with it
RULE = "held_chord_on_one_stem_ties_both"
WORD = "tie: the other note of a held chord on one stem is tied"

#: the status of an entry that writes a tie; every other status is the refusal's word
GUESSED = "guessed"

#: a candidate chord mate stands within this many of the witness head's widths of its centre (a second's heads stand side by side at one stem:
#: page-facts, "the higher note goes on the right side of the stem, and the lower note goes on the left"). Only where to look: the stem decides.
MATE_WINDOW_HEAD_WIDTHS = 1.6


def enabled() -> bool:
    """`OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH` (ROADMAP 2.672), default ON, landed 2026-12-26 (landing run 10): ON unless set to 0, false, no or off; unset and empty are ON."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _share(a0: float, a1: float, b0: float, b1: float) -> float:
    inter = min(a1, b1) - max(a0, b0)
    short = min(a1 - a0, b1 - b0)
    return inter / short if short > 0 and inter > 0 else 0.0


def same_stem(a: Any, b: Any, head_h: float) -> bool:
    """PURE. Two strokes the ink join gave two heads are ONE stem: the same stroke, or two upright pieces of one line cut where it passes the inner
    head (the stroke map cuts a stem at the heads it passes, `stem_ink_join.facing_heads`) -- they share the column (half the narrower width,
    `stem_ink_join.SAME_STROKE_MIN_SHARE`) and the paper between them is no taller than a head. Never two strokes side by side."""
    from . import stem_ink_join as SIJ
    if a.ordinal == b.ordinal:
        return True
    ax, ay, aw, ah = a.box
    bx, by, bw, bh = b.box
    if _share(ax, ax + aw, bx, bx + bw) < SIJ.SAME_STROKE_MIN_SHARE:
        return False
    gap = max(ay, by) - min(ay + ah, by + bh)
    return gap <= max(0.0, float(head_h))


def plain_tie(entry: dict) -> bool:
    """PURE. A run of the arc binding that is a plain tie: written, of kind tie, both ends bound to two notes, and carrying no guess of any reader
    (its kind followed a guessed head, an end was only carried or guessed open, its ink could not say tie or slur, its kind is unread)."""
    if entry.get("status") != "written" or entry.get("kind") != "tie":
        return False
    if not entry.get("start") or not entry.get("stop") or str(entry["start"]) == str(entry["stop"]):
        return False
    # `chord_pair_tie`: ROADMAP 2.697 rule TWO wrote the run GUESSED (`chord_tie_pair.RUN_KEY`; filed only with its switch on)
    for k in ("kind_follows_guessed_head", "open_end_guessed", "ink_judged_guessed", "kind_unread", "chord_pair_tie"):
        if entry.get(k):
            return False
    return True


def entry_pair(entry: dict) -> Optional[Sequence[str]]:
    """The guessed tie's two notes `(start, stop)` of a `Q.HELD_CHORD_TIE` entry that writes one, else None."""
    if entry.get("status") == GUESSED and entry.get("start") and entry.get("stop"):
        return (str(entry["start"]), str(entry["stop"]))
    return None
