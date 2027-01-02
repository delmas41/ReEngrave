"""ROADMAP 2.697 -- A CHORD'S TWO TIES ARE READ AS A PAIR. PATH: STAGED only (ADJUDICATE: both rules are the LAST step of the page arc pass,
`ownership.adjudicate_page_arc_binding` -> `read_chords` here, after every other rule of the binding; their entries are made in
`adjudicators/held_chord_ties.adjudicate_held_chord_tie`; EXPORT reads them through `export._held_chord_tie_pairs`). LEGACY is not touched.

Switch `OMR_CHORD_TWO_TIES_READ_AS_A_PAIR`, default ON since landing run 11, 2026-12-27 (deny-list: `0`, `false`, `no`, `off` turn BOTH rules off;
`one` / `two` keep ONE rule on alone, for the replay of each rule alone; unset, empty, `1` and anything else are both ON). With it off the record and
the written file are byte for byte what they were before it.

SEAN (2026-12-26): *"We need a fable on ties on half note chords. I know we have done lots of rounds on this, but we need to figure it out."* -- and
*"Yes"* to building this rule (DECISIONS).

THE CAUSE (Trace DP, ledger FINDINGS "TRACE DP, ROUND 1"): each tie of a two-note chord was decided ALONE -- each end bound to one head by itself, tie or
slur from the two heads' separately read places -- so one tie needed four head readings and two bindings to be right. The chord was never asked.

THE RULE, as a musician says it (the numbers stand beside the rule, never in it):
  ONE: on one stem, when one note of a two-note chord is tied into the very next two-note chord, the other note is tied too.
       NEVER across two stems; NEVER when the next event is not that chord.
  TWO: two curves between two neighbouring two-note chords, one over the top notes and one under the bottom notes, are the chord's two ties when the
       two chords are the same two notes or each curve runs level.
       NEVER one curve alone; NEVER where a note moves and the curve tilts.

HOW TWO IS BUILT (this module). Asked per curve, which is what "the same two notes or each curve runs level" says note by note: each of the two curves
either joins two notes whose own ink reads ONE line or space, or runs level, or is already written a tie on those two notes. The further nevers, each a
refusal word on the run (`chord_pair.refused`): a curve another reader DECIDED a slur is never changed (`a_curve_is_read_a_slur`); a tie already written
is never moved (`a_written_tie_joins_other_notes`); a third curve between the same two chords (`more_than_two_curves_between_the_chords`); two notes another curve already ties
(`the_two_notes_are_already_tied_by_another_curve`); a head or a
rest standing between the chords (`something_stands_between`); a column of one head or of three (`an_end_reaches_no_two_note_chord`); the second note printing its
own accidental sign (`second_note_prints_its_own_sign`); a refusal for an accidental the binder could not read stays a refusal
(`the_binder_could_not_read_the_accidental`); a curve that leaves the system (`system_edge`) is not asked.

WHAT IT WRITES: a run the binder REFUSED (`step_conflict`, `step_unread`, `step_between`, `end_unbound` ...) becomes a written TIE on its own note of
each chord, GUESSED -- `chord_pair_tie` on the run carries the partner curve, each end's ink evidence, the level and the refusal it had; EXPORT draws the
tie and its two notes blue (`#1F6FEB`), candidates `tie` / `no tie`. WHY GUESSED, NOT PLAIN: "runs level" is a cut-off (less than one line or space
between the two tips: the staff's own half space, `tie_or_slur_by_ink.LEVEL_STEPS`, structural but checked on two publishers only), and the binder's own
readers could not tell -- the answer is the BEST one, not a forced one (CLAUDE.md 3.3, 4.7). A run already written is never touched.

INK OR BOX, per value (rule 4.9):
  * each curve's two ends, its side (over / under) and its level -- INK (the traced line's own `core_ends` / `tip_ends` and its trace);
  * which chord an end reaches, and which note of it -- INK (the distance from the curve's ink end to each head's own ink: the head claim's oval, 2.290,
    or the strokes centred in the head, `arc_open_end.notes_of_page`; a chord is the heads on one stem by ink, or stacked in one column of ink);
  * top and bottom note of a chord -- INK (the line or space the head's ink reads plainly where one is read, else the middle of its ink);
  * "the same two notes" -- INK (each head's plainly read line or space, `ownership._plain_ink_place`: ledger count, the half note's place along its
    stem, the first look at the head; never the rounded box position);
  * "nothing stands between" -- heads by their INK extents; RESTS BY BOX (no reader files a rest's own ink; a rest box between only makes the rule
    abstain, it never writes);
  * the unit of every size -- the curve's own staff space (`space_page_px` of its `Q.PAGE_ARC` row). The staff's tilt between the two tips of one curve
    is not read (no local line row exists at ADJUDICATE).

HOW ONE IS BUILT (this module, `partner_reading` / `_read_partners`). Asked of every PLAIN tie the binding wrote (never of a guessed one: a guess
never proves a guess): its two heads are each one note of a two-note chord ON ONE STEM -- the stem read from the PAGE's ink (a vertical stroke whose
ink touches the head's, `arc_open_end.notes_of_page`) or the rule abstains; never the box verdict -- nothing stands between the two chords, and the
second partner note prints no sign of its own. A PRINTED head is asked, not a box (`printed_heads`): a box with no ink of its own is no head; one
hollow head boxed twice, or as two halves, is one. The partner tie is GUESSED (page-facts, Sean 2026-12-25: the second tie is blue; its own curve
was not read). Where a curve the binder refused is bound at the partner's two notes it becomes that tie (`chord_pair_tie`); else the witness run
carries `chord_partner` and the entry is made after the binding, where the ties the FILE writes are known (never a second tie on a note). EXPORT
writes it only where the two notes are written at one pitch -- "held" is checked at the file, never a pitch changed by the tie.

A PAIR BETWEEN TWO STAVES: the under-curve of low ledger notes is filed with the staff below. The two curves of one system on neighbouring staves are
asked against each staff's heads BY INK and must fit exactly one (`the_pair_fits_two_staves` otherwise).

NEVER A DECIDED TIE MADE A GUESS: where a standing `Q.TIE_PAIR` whose curve was bound at both ends already names the very two notes, the tie was
written plain before this rule and stays plain (`export._held_chord_tie_pairs` drops the guess; asked at EXPORT because EVALUATE restates the
pairing after ADJUDICATE and the page pass may not read it: `ownership._witnesses_a_tie`).

CONTROLS THAT MUST KEEP FAILING WITHOUT THE NEVERS (tests, from his judged rows): his double slurs on Litolff page 2 Bassoons 69, 71, 79, 81 -- two
curves, one over and one under, a note moves and a curve tilts -- are ties under `pair_reading(..., never_tilt=False)` and refused with the never (bar 73 is the test's real row; 71 and 81 are refused before it:
a written slur is never overturned). Rule ONE: Brahms page 1 Bassoon bar 10 (B3 a half note tied, B2 an eighth not tied) -- on the ink each never
stops it alone (two stems; other notes stand between), and with both dropped `partner_reading` names a tie on B2.
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_CHORD_TWO_TIES_READ_AS_A_PAIR"
#: ROADMAP 2.763's switch (default ON 2027-01-01): rule ONE asks again where a hairline hid a chord's stem, and then only with the curve's ink seen
SLIVER_ENV = "OMR_CHORD_TIE_WHERE_A_HAIRLINE_HID_THE_STEM_AND_THE_CURVE_IS_IN_THE_INK"
#: how far beyond its two heads a tie's ink is looked for, and how much nearer the heads its two tips stand than its middle (staff spaces)
CURVE_DEPTH_SPACES = 4.0
CURVE_BOW_SPACES = 0.25

#: the rule names an entry carries, and the words EXPORT writes with the blue tie
RULE_ONE = "chord_one_tied_note_ties_its_partner"
RULE_TWO = "chord_two_curves_are_its_two_ties"
WORD_TWO = "tie: two curves between two neighbouring two-note chords, one over the top notes and one under the bottom notes"
#: the key a run of the page binding carries when rule TWO wrote it (the run is a GUESSED tie; `held_chord_ties.plain_tie` never takes it as plain)
RUN_KEY = "chord_pair_tie"
#: the key a run carries when rule TWO looked at it with a partner and refused (the word, the partner)
REFUSED_KEY = "chord_pair"
#: the key a plain written tie carries when rule ONE asked it for its partner: `{"fails": [...]}`, with the partner's heads where none failed
PARTNER_KEY = "chord_partner"
WORD_ONE = "tie: on one stem, one note of a two-note chord is tied into the very next two-note chord, so the other note is tied too"

_ON = ("1", "true", "yes", "on")


def _value() -> str:
    return os.environ.get(ENV, "").strip().lower()


_OFF = ("0", "false", "no", "off")


def one_enabled() -> bool:
    """Rule ONE: default ON, landed 2026-12-27 (landing run 11). `OMR_CHORD_TWO_TIES_READ_AS_A_PAIR` unset, empty, 1/true/yes/on or any
    other word: ON; `one` (rule ONE alone): ON; `two` (rule TWO alone) or 0/false/no/off: OFF."""
    v = _value()
    return v not in _OFF and v != "two"


def two_enabled() -> bool:
    """Rule TWO: default ON, landed 2026-12-27 (landing run 11). `OMR_CHORD_TWO_TIES_READ_AS_A_PAIR` unset, empty, 1/true/yes/on or any
    other word: ON; `two` (rule TWO alone): ON; `one` (rule ONE alone) or 0/false/no/off: OFF."""
    v = _value()
    return v not in _OFF and v != "one"


def enabled() -> bool:
    """Either rule on."""
    return one_enabled() or two_enabled()


# ───────────────────────────── ink held back as unread (ROADMAP 2.759) ─────────────────────────────

#: ROADMAP 2.759 (default ON 2027-01-01). Some heads are held back from the arc binder as unread ink (`ownership._found_heads_withheld_from_arcs`); the list of heads below
#: (`_PageInk`), which every later curve rule reads, never asked. THE RULE: a curve ends only on a note that is written -- no curve rule writes a curve (or a partner
#: tie) onto held ink, and none moves it to the note beside it: the curve is left as it stood before that rule (the binder's red where refused). The held head STAYS
#: in the list, so a column never shrinks to its other note; what the list knows (`_PageInk.held_keys`) is asked of what each rule wrote (`HeldInk.run`), in one place.
ENV_HELD = "OMR_ARC_NEVER_WRITTEN_ON_INK_HELD_UNREAD"

HELD_KEY = "held_ink"
HELD_WORD = "a_curve_is_never_written_on_ink_held_unread"


def held_enabled() -> bool:
    """`OMR_ARC_NEVER_WRITTEN_ON_INK_HELD_UNREAD` (ROADMAP 2.759), ON by default since 2027-01-01 (Sean's standing rule); 0/false/no/off turns it off."""
    return os.environ.get(ENV_HELD, "").strip().lower() not in ("0", "false", "no", "off")


def _named(e: Dict[str, Any]) -> List[str]:
    """The notes an entry of the binding puts a curve on: its own ends, the ends it hands EVALUATE, the note a system-edge piece leaves, a partner tie's two heads."""
    ke, mark = e.get("kind_evidence") or {}, e.get(PARTNER_KEY) or {}
    out = [e.get("start"), e.get("stop"), e.get("edge_head"), ke.get("start"), ke.get("stop")]
    if mark and not mark.get("fails"):
        out += list(mark.get("start_keys") or ()) + list(mark.get("stop_keys") or ())
    return [str(k) for k in out if k]


def keep_off_held_ink(out: List[Dict[str, Any]], before: Sequence[Dict[str, Any]], held: Sequence[str],
                      mates: Optional[Dict[str, Sequence[str]]] = None) -> List[int]:
    """PURE. After one curve rule: every entry it newly put on a held note goes back to how it stood (`before`, the same entries in the same order), carrying
    `held_ink = {refused, candidates}`. A note the entry already named is not this rule's doing and is left. NEVER the neighbour: where what it goes back to
    is WRITTEN on the note that shares the held head's stem (`mates`, held key -> keys), the binder gave the held note's curve to the note beside it -- it is not
    written; red (`kind_unread`, the shape the binder's own held kinds have). Returns the indexes put back."""
    held, done = set(held), []
    for i, (e, was) in enumerate(zip(out, before)):
        new = sorted(held & (set(_named(e)) - set(_named(was))))
        if not new:
            continue
        mark = e.get(PARTNER_KEY)
        e.clear()
        e.update(was)
        e[HELD_KEY] = {"refused": HELD_WORD, "candidates": new, "margin": None}
        beside = {m for h in new for m in (mates or {}).get(h, ())}
        if e.get("status") == "written" and beside & {str(e.get("start")), str(e.get("stop"))}:
            e.update(status="abstained", why=HELD_WORD, kind_unread=True)
            for k in ("kind", "rule", "relation", "closest"):
                e.pop(k, None)
        if mark and not mark.get("fails") and not was.get(PARTNER_KEY):
            e[PARTNER_KEY] = dict({k: v for k, v in mark.items() if k != "written_on"}, fails=[HELD_WORD])          # the partner tie is not filed either
        done.append(i)
    return done


class HeldInk:
    """One page's binding, guarded: `run(rule)` calls a curve rule and puts back whatever it wrote on held ink. With the switch off it only calls the rule."""

    def __init__(self, ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Any]):
        self.ev, self.page, self.out, self.items, self._held, self._mates = ev, page, out, items, None, {}

    def run(self, rule: Any, *args: Any) -> None:
        if not held_enabled():
            rule(*args)
            return
        before = [dict(e) for e in self.out]
        rule(*args)
        if any(a != b for a, b in zip(self.out, before)):
            if self._held is None:
                ink = _PageInk(self.ev, self.page, self.out, self.items)
                self._held, self._mates = ink.held_keys(), ink.held_mates()
            keep_off_held_ink(self.out, before, self._held, self._mates)


# ───────────────────────────── ROADMAP 2.763: a hairline inside a chord is no stem, and the partner's curve is in the ink ─────────────────────

def sliver_enabled() -> bool:
    """`OMR_CHORD_TIE_WHERE_A_HAIRLINE_HID_THE_STEM_AND_THE_CURVE_IS_IN_THE_INK` (ROADMAP 2.763), ON by default since 2027-01-01; 0, false, no or off turn it OFF."""
    return os.environ.get(SLIVER_ENV, "").strip().lower() not in _OFF


def stemmed_notes(notes: Dict[str, Any], sp: float) -> Dict[str, str]:
    """PURE. `{glyph key: note id}` read again from the page's note ink (`arc_open_end.notes_of_page`), keeping only stems that STAND OUT: a
    stem is a line that goes past the heads it touches by at least one staff space, above the highest or below the lowest. A hairline lying inside
    the heads of a chord (the side of a hollow head, a crumb of a ledger line) is no second stem, and must not make a one-stem chord look like
    two. Heads' extents are their own ink's (the strokes they own); a stem on a head with no ink of its own is kept (nothing to say)."""
    strokes, owner = notes.get("strokes") or {}, notes.get("owner") or {}
    extent: Dict[int, List[float]] = {}
    for o, who in owner.items():
        b = strokes[o]["box"] if o in strokes and strokes[o].get("kind") != "vertical" else None
        if b is None:
            continue
        for i in who:
            e = extent.setdefault(int(i), [b[1], b[3]])
            e[0], e[1] = min(e[0], b[1]), max(e[1], b[3])
    note_of_head: Dict[int, str] = {}
    for sid, hl in (notes.get("stem_heads") or {}).items():
        pieces = [strokes[o]["box"] for o, s_ in (notes.get("stem_of") or {}).items() if s_ == sid and o in strokes]
        ys = [extent[i] for i in hl if i in extent]
        if not hl or not pieces:
            continue
        if ys and max(min(y[0] for y in ys) - min(b[1] for b in pieces), max(b[3] for b in pieces) - max(y[1] for y in ys)) < sp:
            continue          # a hairline inside the heads
        nid = "stem:%d" % sid
        for i in hl:
            if note_of_head.setdefault(i, nid) != nid:
                note_of_head[i] = "head:%d" % i          # a head on two stems stays its own note, as before
    out: Dict[str, str] = {}
    for i, h in enumerate(notes.get("heads") or ()):
        for k in (h.get("members") or ()):
            out[str(k)] = note_of_head.get(i, "head:%d" % i)
    return out


def curve_in_ink(first: Dict[str, Any], second: Dict[str, Any], below: bool, strokes: Dict[int, Dict[str, Any]], taken: Sequence[int],
                 sp: float) -> Optional[Dict[str, Any]]:
    """PURE. Is the curve of the partner tie there in the page's ink, whether or not any reader traced it as a curve? `first` / `second`: the two
    partner heads (printed heads with ink extents). On the far side of them (under for the lower note, over for the upper), pieces of ink that are
    no head's and no stem's: a climbing tip (a curve or blob piece, never a flat stroke: a ledger stub is flat) beside the first head and another
    beside the second, each nearer the heads than the middle of the line between them, and the pieces inking at least half of the way
    (`arcs_system.MIN_COVER`, the arc follower's own share). `None` where any of it is missing -- then no tie is written."""
    from .arcs_system import MIN_COVER
    x_lo, x_hi = first["cx"], second["cx"]
    sgn = 1.0 if below else -1.0
    head_y = max(first["cy"] * sgn, second["cy"] * sgn)
    taken = set(taken)
    pieces = []
    for o, s in strokes.items():
        if o in taken or s.get("kind") not in ("horizontal", "curve", "blob"):
            continue
        b = s["box"]
        cx, depth = (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0 * sgn - head_y
        if first["x0"] <= cx <= second["x1"] and 0.5 * sp <= depth <= CURVE_DEPTH_SPACES * sp:
            pieces.append((b, depth, s.get("kind"), o))
    pieces.sort(key=lambda p: p[0][0])
    tips = [p for p in pieces if p[2] != "horizontal"]
    left = [p for p in tips if p[0][0] <= first["x1"] + sp]
    right = [p for p in tips if p[0][2] >= second["x0"] - sp]
    if not left or not right:
        return None
    a, z = min(left, key=lambda p: p[0][0]), max(right, key=lambda p: p[0][2])
    mid_x0, mid_x1 = x_lo + 0.25 * (x_hi - x_lo), x_hi - 0.25 * (x_hi - x_lo)
    chain = [p for p in pieces if a[0][0] <= p[0][0] and p[0][2] <= z[0][2]]
    middle = [p for p in chain if mid_x0 <= (p[0][0] + p[0][2]) / 2.0 <= mid_x1]
    if not middle:
        return None
    deep = max(p[1] for p in middle)
    if deep - a[1] < CURVE_BOW_SPACES * sp or deep - z[1] < CURVE_BOW_SPACES * sp:
        return None          # a straight line (a beam, a hairpin's side, a staff-line crumb) is no curve
    covered, edge = 0.0, x_lo
    for b, _d, _k, _o in chain:
        covered += max(0.0, min(b[2], x_hi) - max(b[0], edge))
        edge = max(edge, min(b[2], x_hi))
    if covered / max(x_hi - x_lo, 1.0) < MIN_COVER:
        return None
    return {"side": "below" if below else "above", "strokes": [int(p[3]) for p in chain], "cover": round(covered / max(x_hi - x_lo, 1.0), 2),
            "bow_spaces": round(min(deep - a[1], deep - z[1]) / sp, 2)}


# ───────────────────────────── the chord an end of a curve reaches (ink) ─────────────────────────────

def _dist_box(x: float, y: float, b: Sequence[float]) -> float:
    dx = max(float(b[0]) - x, 0.0, x - float(b[2]))
    dy = max(float(b[1]) - y, 0.0, y - float(b[3]))
    return math.hypot(dx, dy)


def printed_heads(heads: Sequence[Dict[str, Any]], share: float = 0.25) -> List[Dict[str, Any]]:
    """PURE. One entry per PRINTED head from the staff's read head boxes (`{key, group, ink: [extents], place, box_cy, note}`): boxes of one group
    (a head boxed twice, the head claim's members) are one head. A box with NO ink of its own is no printed head and is left out (a box drawn on
    ledger lines between two real heads holds only the ledger lines' ink). Each: `{keys, ink, x0, y0, x1, y1, cx, cy, place, note}` -- `cy` the
    middle of the head's own ink; where two heads are ONE piece of ink (a second printed touching), that ink's height is shared out between them,
    the higher first (by their read line or space, else by where their boxes look). `place` the one line or space its boxes agree on (None where
    none or two); `note` its stem by ink (`stem:<id>`) or None. Nothing here is measured against the staff. `share`: how much of the narrower
    two inks must overlap across to lie one over the other (the binder's own column share, `tie_or_slur_by_ink.COLUMN_OVERLAP_SHARE`)."""
    out: List[Dict[str, Any]] = []
    seen: Dict[str, Dict[str, Any]] = {}
    for h in sorted(heads, key=lambda h: str(h["key"])):
        ink = [list(b) for b in (h.get("ink") or ())]
        keys = sorted(set(h.get("group") or ()) | {h["key"]})
        hit = next((seen[k] for k in keys if k in seen), None)
        if hit is None:
            hit = {"keys": set(), "ink": [], "places": set(), "box": [], "notes": set()}
            out.append(hit)
        hit["keys"] |= set(keys)
        for k in keys:
            seen[k] = hit
        for b in ink:
            if b not in hit["ink"]:
                hit["ink"].append(b)
        if h.get("place") is not None:
            hit["places"].add(int(h["place"]))
        if h.get("box_cy") is not None:
            hit["box"].append(float(h["box_cy"]))
        if h.get("note"):
            hit["notes"].add(str(h["note"]))
    done = []
    for p in out:
        if not p["ink"]:
            continue
        x0, y0 = min(b[0] for b in p["ink"]), min(b[1] for b in p["ink"])
        x1, y1 = max(b[2] for b in p["ink"]), max(b[3] for b in p["ink"])
        done.append({"keys": tuple(sorted(p["keys"])), "ink": p["ink"], "x0": x0, "y0": y0, "x1": x1, "y1": y1, "cx": (x0 + x1) / 2.0,
                     "cy": (y0 + y1) / 2.0, "place": next(iter(p["places"])) if len(p["places"]) == 1 else None,
                     "note": next(iter(p["notes"])) if len(p["notes"]) == 1 else None,
                     "_box": (sum(p["box"]) / len(p["box"])) if p["box"] else None})
    # ONE hollow head boxed as two halves: two boxes on one stem that read the SAME line or space and whose inks lie one over the other (they
    # overlap across by more than `share` of the narrower, and up and down) are one printed head. Never two heads side by side (a unison)
    merged = True
    while merged:
        merged = False
        for a in done:
            b = next((b for b in done if b is not a and a["note"] and a["note"] == b["note"] and a["place"] is not None and a["place"] == b["place"]
                      and min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]) > share * max(min(a["x1"] - a["x0"], b["x1"] - b["x0"]), 1e-6)
                      and min(a["y1"], b["y1"]) - max(a["y0"], b["y0"]) > 0), None)
            if b is None:
                continue
            a["keys"] = tuple(sorted(set(a["keys"]) | set(b["keys"])))
            a["ink"] = a["ink"] + [x for x in b["ink"] if x not in a["ink"]]
            a["x0"], a["y0"], a["x1"], a["y1"] = min(a["x0"], b["x0"]), min(a["y0"], b["y0"]), max(a["x1"], b["x1"]), max(a["y1"], b["y1"])
            a["cx"], a["cy"] = (a["x0"] + a["x1"]) / 2.0, (a["y0"] + a["y1"]) / 2.0
            done.remove(b)
            merged = True
            break
    # boxes on the very SAME ink: one head boxed twice where both read one line or space (or, where one reads none, their boxes look at one
    # height -- BOX, within a sixth of the ink's height: half of how far apart the two heads of a second printed in one piece stand)
    same: Dict[Tuple[float, float, float, float], List[Dict[str, Any]]] = {}
    for h in done:
        same.setdefault((h["x0"], h["y0"], h["x1"], h["y1"]), []).append(h)
    for (_x0, y0, _x1, y1), hs in list(same.items()):
        kept: List[Dict[str, Any]] = []
        for h in hs:
            twin = next((k for k in kept if k["note"] == h["note"] and (
                (k["place"] == h["place"]) if (k["place"] is not None and h["place"] is not None) else
                (k["_box"] is not None and h["_box"] is not None and abs(k["_box"] - h["_box"]) < (y1 - y0) / 6.0))), None)
            if twin is None:
                kept.append(h)
            else:
                twin["keys"] = tuple(sorted(set(twin["keys"]) | set(h["keys"])))
                twin["place"] = twin["place"] if twin["place"] is not None else h["place"]
                done.remove(h)
        same[(_x0, y0, _x1, y1)] = kept
    # heads printed as ONE piece of ink: the piece's height shared out, the higher head first
    for (_x0, y0, _x1, y1), hs in same.items():
        if len(hs) < 2:
            continue
        if all(h["place"] is not None for h in hs) and len({h["place"] for h in hs}) == len(hs):
            hs.sort(key=lambda h: h["place"])
        elif all(h["_box"] is not None for h in hs):
            hs.sort(key=lambda h: h["_box"])          # BOX: which of two fused heads is the higher, where their ink reads no line or space
        else:
            continue
        for i, h in enumerate(hs):
            h["cy"] = y0 + (i + 0.5) * (y1 - y0) / len(hs)
            h["fused"] = True
    for h in done:
        h.pop("_box", None)
    return done


def _one_column(a: Dict[str, Any], b: Dict[str, Any], share: float) -> bool:
    """Two printed heads of one chord: on one stem by ink; never where each is on a stem of its own that the ink reads as two; else (a head with
    no stem, a whole note) their inks stacked in one column -- overlapping across by more than `share` of the narrower."""
    sa, sb = str(a["note"] or ""), str(b["note"] or "")
    if sa.startswith("stem:") and sb.startswith("stem:"):
        return sa == sb
    return min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]) > share * max(min(a["x1"] - a["x0"], b["x1"] - b["x0"]), 1e-6)


def end_column(end: Sequence[float], heads: Sequence[Dict[str, Any]], sp: float, look: float, margin: float, share: float, same_level: float
               ) -> Tuple[Optional[List[Dict[str, Any]]], str]:
    """PURE. The two-note chord the curve's ink end `(x, y)` reaches: the printed head whose own ink is nearest the end, with every head of its
    chord (`_one_column`) -- `[top, bottom]`, or `(None, why)`: no head ink near; two chords about equally near (`margin` spaces, the binder's own
    margin); a column of one head or of three (`an_end_reaches_no_two_note_chord`); its two heads standing on one level."""
    ex, ey = float(end[0]), float(end[1])
    near = []
    for h in heads:
        if abs(h["cx"] - ex) > look * sp:
            continue
        near.append((min(_dist_box(ex, ey, b) for b in h["ink"]), h))
    if not near:
        return None, "no_head_ink_near"
    near.sort(key=lambda t: (t[0], t[1]["keys"]))
    best = near[0][1]
    col = [h for _d, h in near if h is best or _one_column(h, best, share)]
    rest = [d for d, h in near if not any(h is c for c in col)]
    if rest and rest[0] - near[0][0] < margin * sp:
        return None, "two_chords_about_equally_near"
    if len(col) != 2:
        return None, "not_a_two_note_chord"
    col.sort(key=lambda h: h["cy"])
    if col[1]["cy"] - col[0]["cy"] < same_level * sp:
        return None, "the_two_heads_stand_on_one_level"
    return col, ""


def level_steps(tips: Optional[Sequence[Sequence[float]]], sp: float) -> Optional[float]:
    """PURE. How many lines-or-spaces apart the curve's two ink tips stand, in the curve's own staff space (a line or space is half of it)."""
    if not tips or len(tips) != 2 or sp <= 0:
        return None
    return abs(float(tips[0][1]) - float(tips[1][1])) / (sp / 2.0)


#: the binder refusals neither rule turns into a tie: it could not read the accidental (cannot tell stays cannot tell), or the curve leaves the system
NEVER_WHYS = ("same_pitch_accidental_unknown", "system_edge")


def _between(L: Sequence[Dict[str, Any]], Rt: Sequence[Dict[str, Any]], heads: Sequence[Dict[str, Any]], rests: Sequence[Sequence[float]]
             ) -> Optional[List[str]]:
    """What stands between two chords, left then right: other printed heads by their INK, rests by their BOX. None where the two chords are one
    chord or do not stand left and right of each other."""
    lk = {k for h in L for k in h["keys"]}
    rk = {k for h in Rt for k in h["keys"]}
    lx1, rx0 = max(h["x1"] for h in L), min(h["x0"] for h in Rt)
    if lk & rk or not lx1 < rx0:
        return None
    out = [list(h["keys"])[0] for h in heads if not (set(h["keys"]) & (lk | rk)) and lx1 < h["cx"] < rx0]
    out += ["rest@%d" % int((b[0] + b[2]) / 2.0) for b in rests if lx1 < (float(b[0]) + float(b[2])) / 2.0 < rx0]
    return out


def pair_reading(cap: Dict[str, Any], cup: Dict[str, Any], heads: Sequence[Dict[str, Any]], sp: float, rests: Sequence[Sequence[float]] = (),
                 signed: Sequence[str] = (), never_tilt: bool = True, consts: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """PURE. Rule TWO for ONE upper curve (`cap`, drawn over its notes) and ONE lower curve (`cup`, under them) of one staff. Each curve:
    `{ends: [(x, y), (x, y)] its ink's own ends left then right, tips: the same for its level, status: written | abstained, kind, start, stop, why}`.
    `heads`: `printed_heads(...)` of the staff. `rests`: the staff's rest boxes (page px; BOX). `signed`: head keys an accidental sign is given to.
    Returns `{"ok": True, "write": [{"which": "cap"|"cup", "start_keys", "stop_keys", evidence...}], ...}` -- the refused curves that are ties --
    or `{"ok": False, "why": word}`. `never_tilt=False` drops the rule's last never (a control: his double slurs must then be read as ties)."""
    c = dict(look=12.0, margin=0.5, share=0.25, same_level=0.1, reach=4.0, level=1.0)
    c.update(consts or {})
    cols: List[List[Dict[str, Any]]] = []
    for i in (0, 1):
        a, why_a = end_column(cap["ends"][i], heads, sp, c["look"], c["margin"], c["share"], c["same_level"])
        b, why_b = end_column(cup["ends"][i], heads, sp, c["look"], c["margin"], c["share"], c["same_level"])
        if a is None or b is None:
            return {"ok": False, "why": "an_end_reaches_no_two_note_chord", "end": "left" if i == 0 else "right", "cap": why_a, "cup": why_b}
        if [h["keys"] for h in a] != [h["keys"] for h in b]:
            return {"ok": False, "why": "the_two_curves_end_at_different_chords", "end": "left" if i == 0 else "right"}
        cols.append(a)
    L, Rt = cols
    between = _between(L, Rt, heads, rests)
    if between is None:
        return {"ok": False, "why": "one_chord_at_both_ends"}
    ev_: Dict[str, Any] = {"left": [list(h["keys"]) for h in L], "right": [list(h["keys"]) for h in Rt]}
    # one curve over the top notes, one under the bottom notes: at each chord the upper curve's end is the higher, each end is nearer its own note
    # than the other, and within the ink's reach of its own note's ink
    dist: Dict[str, List[float]] = {"cap": [], "cup": []}
    for i, col in ((0, L), (1, Rt)):
        top, bot = col
        (xc, yc), (xu, yu) = cap["ends"][i][:2], cup["ends"][i][:2]
        if not float(yc) < float(yu):
            return {"ok": False, "why": "the_upper_curve_is_not_above_the_lower"}
        if not (abs(yc - top["cy"]) < abs(yc - bot["cy"]) and abs(yu - bot["cy"]) < abs(yu - top["cy"])):
            return {"ok": False, "why": "a_curve_is_not_at_its_own_note"}
        dc = min(_dist_box(float(xc), float(yc), b) for b in top["ink"])
        du = min(_dist_box(float(xu), float(yu), b) for b in bot["ink"])
        if dc > c["reach"] * sp or du > c["reach"] * sp:
            return {"ok": False, "why": "a_curve_ends_beyond_the_inks_reach_of_its_note"}
        dist["cap"].append(round(dc / sp, 3))
        dist["cup"].append(round(du / sp, 3))
    if between:
        return {"ok": False, "why": "something_stands_between", "between": between[:6]}          # NEVER two chords that are not neighbours
    write = []
    for name, curve, a, b in (("cap", cap, L[0], Rt[0]), ("cup", cup, L[1], Rt[1])):
        lv = level_steps(curve.get("tips"), sp)
        rec = {"which": name, "start_keys": list(a["keys"]), "stop_keys": list(b["keys"]), "places": [a["place"], b["place"]],
               "level_steps": None if lv is None else round(lv, 3), "end_ink_spaces": dist[name]}
        if curve.get("status") == "written":
            if curve.get("kind") != "tie":
                return {"ok": False, "why": "a_curve_is_read_a_slur"}          # NEVER a decided answer overturned
            if not (str(curve.get("start")) in a["keys"] and str(curve.get("stop")) in b["keys"]):
                return {"ok": False, "why": "a_written_tie_joins_other_notes"}          # NEVER a written tie moved
            ev_[name] = dict(rec, how="already_a_tie")
            continue
        if curve.get("why") in NEVER_WHYS:
            return {"ok": False, "why": "the_binder_could_not_read_the_accidental" if curve.get("why") != "system_edge" else "system_edge"}
        same = a["place"] is not None and a["place"] == b["place"]
        level = lv is not None and lv < c["level"]
        if never_tilt and not (same or level):
            # NEVER where a note moves and the curve tilts: neither the two notes' own ink reads one line or space, nor does the curve run level
            return {"ok": False, "why": "a_note_moves_or_the_curve_tilts", "curve": name, "places": rec["places"], "level_steps": rec["level_steps"]}
        if set(b["keys"]) & set(signed):
            return {"ok": False, "why": "second_note_prints_its_own_sign"}
        rec["how"] = "one_line_or_space" if same else ("runs_level" if level else "never_dropped")
        ev_[name] = rec
        write.append(rec)
    if not write:
        return {"ok": False, "why": "both_already_ties"}
    return dict(ev_, ok=True, write=write)


def _stem_chord(head: Dict[str, Any], heads: Sequence[Dict[str, Any]], one_stem: bool, share: float) -> Tuple[Optional[List[Dict[str, Any]]], str]:
    """The two-note chord a printed head stands in: the printed heads on its own stem, the stem read from INK (a vertical stroke whose ink touches
    the head's, `arc_open_end.notes_of_page`). `(None, why)`: the ink reads no stem at the head; the head alone on it; three or more on it.
    `one_stem=False` (a control only) takes the heads stacked in one column whatever their stems."""
    if one_stem:
        if not str(head["note"] or "").startswith("stem:"):
            return None, "stem_not_read_by_ink"
        col = [h for h in heads if h["note"] == head["note"]]
    else:
        col = [h for h in heads if h is head or min(h["x1"], head["x1"]) - max(h["x0"], head["x0"])
               > share * max(min(h["x1"] - h["x0"], head["x1"] - head["x0"]), 1e-6)]
    if len(col) < 2:
        return None, "no_second_head_on_the_stem"
    if len(col) > 2:
        return None, "more_than_two_heads_on_the_stem"
    return sorted(col, key=lambda h: h["cy"]), ""


def partner_reading(start: str, stop: str, heads: Sequence[Dict[str, Any]], rests: Sequence[Sequence[float]] = (), signed: Sequence[str] = (),
                    never_two_stems: bool = True, never_not_next: bool = True, share: float = 0.25) -> Dict[str, Any]:
    """PURE. Rule ONE for ONE plain tie the page binding wrote between head `start` and head `stop`: each is one note of a two-note chord on one
    stem, the second chord is the very next event, so the other note of the first chord is tied to the other note of the second.
    `{"ok": True, "start_keys", "stop_keys", ...}` (the partner tie's two printed heads) or `{"ok": False, "fails": [words]}` -- every never that
    holds, in order. `never_two_stems=False` / `never_not_next=False` drop one never each (controls only: the tests show each never is what stops
    a real case)."""
    a1 = next((h for h in heads if start in h["keys"]), None)
    b1 = next((h for h in heads if stop in h["keys"]), None)
    if a1 is None or b1 is None:
        return {"ok": False, "fails": ["witness_head_has_no_ink_of_its_own"]}
    ca, wa = _stem_chord(a1, heads, never_two_stems, share)
    cb, wb = _stem_chord(b1, heads, never_two_stems, share)
    fails = (["first_chord_" + wa] if ca is None else []) + (["second_chord_" + wb] if cb is None else [])          # NEVER across two stems
    out: Dict[str, Any] = {"stem": {"first": a1["note"], "second": b1["note"], "how": "ink" if never_two_stems else "column"}}
    if ca is None or cb is None:
        return dict(out, ok=False, fails=fails)
    a2 = next(h for h in ca if h is not a1)
    b2 = next(h for h in cb if h is not b1)
    if (a2["cy"] < a1["cy"]) != (b2["cy"] < b1["cy"]):
        fails.append("the_tied_note_is_the_upper_of_one_chord_and_the_lower_of_the_other")
    between = _between(ca, cb, heads, rests)
    if between is None:
        fails.append("the_two_chords_do_not_stand_side_by_side")
    elif between and never_not_next:
        fails.append("something_stands_between")          # NEVER when the next event is not that chord
        out["between"] = between[:6]
    if set(b2["keys"]) & set(signed):
        fails.append("second_note_prints_its_own_sign")
    out.update(start_keys=list(a2["keys"]), stop_keys=list(b2["keys"]), places=[a2["place"], b2["place"]],
               chords={"left": [list(h["keys"]) for h in ca], "right": [list(h["keys"]) for h in cb]})
    return dict(out, ok=not fails, fails=fails)


# ───────────────────────────── the page binding's last step (reads the record; called from ONE place) ─────────────────────────────

def _staff_key(key: Any) -> Optional[str]:
    """`glyph/p/s/st/c/g` or `staff/p/s/st` -> `staff/p/s/st`."""
    parts = str(key or "").split("/")
    return "staff/" + "/".join(parts[1:4]) if len(parts) >= 4 and parts[0] in ("glyph", "staff") else None


class _PageInk:
    """What both rules read of one page, once: each staff's printed heads with their own ink, the curves of the binding's runs with their ink ends.
    Every read is one of the page binding's own declared `wants` (the caller is `ownership.adjudicate_page_arc_binding`)."""

    def __init__(self, ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Tuple[Any, Dict[str, Any]]]):
        from .adjudicators import ownership as OW
        from . import page_arc_bind as PB
        from . import tie_or_slur_by_ink as TSI
        from .record import Outcome, Q, Scope
        self.ev, self.page, self.out, self.OW, self.PB = ev, page, out, OW, PB
        self.notes = OW._open_end_notes(ev, page) if getattr(ev, "log", None) is not None else None
        self.consts = dict(look=TSI.LOOK_SPACES, margin=TSI.COLUMN_MARGIN_SPACES, share=TSI.COLUMN_OVERLAP_SHARE, same_level=TSI.SAME_LEVEL_SPACES,
                           reach=PB.END_REACH_SPACES, level=TSI.LEVEL_STEPS)
        if not self.notes:
            return          # a page with no stroke map holds no head's ink: neither rule is asked (nothing changed)
        notes = self.notes
        self.dts: Dict[Tuple[Any, Any], Tuple[Any, Dict[str, Any]]] = {}
        for r, dt in items:
            self.dts[(r.id, dt.get("piece") if dt.get("trimmed") else None)] = (r, dt)
        self.strokes = notes.get("strokes") or {}
        self.ink_of: Dict[str, List[int]] = {}
        for o, who in (notes.get("owner") or {}).items():
            for i in who:
                for k in (notes["heads"][i].get("members") or ()):
                    self.ink_of.setdefault(str(k), []).append(int(o))
        self.note_of: Dict[str, str] = {}
        for i, h in enumerate(notes.get("heads") or ()):
            nid = (notes.get("note_of_head") or {}).get(i)
            for k in (h.get("members") or ()):
                if nid:
                    self.note_of[str(k)] = str(nid)
        self.oval_of: Dict[str, List[float]] = {}
        self.claim_of: Dict[str, Tuple[str, ...]] = {}
        for crow in ev.rows(Q.CLAIMED_AREA, subject=page):
            cd_ = crow.detail or {}
            if cd_.get("standing", "READ") != "READ" or cd_.get("owner") != "head" or not cd_.get("members"):
                continue
            mem_ = tuple(sorted(str(k) for k in cd_["members"]))
            ov = cd_.get("oval")
            for k in mem_:
                self.claim_of[k] = mem_
                if ov and len(ov) == 4:
                    self.oval_of[k] = [float(v) for v in ov]
        self.signed = set()
        for v in ev.verdicts(Q.ACCIDENTAL_OWNER, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
            if v.outcome is Outcome.DECIDED and isinstance(v.value, str):
                self.signed.add(v.value)
        from . import arc_named_after as _ANA
        if _ANA.enabled() and Q.SIGN_BEFORE_NOTE in ev._spec.wants:          # ROADMAP 2.734: the second sign reader is heard here too, read or only seen
            self.signed |= {v.subject.to_key() for v in ev.verdicts(Q.SIGN_BEFORE_NOTE, scope=Scope.SELF_AND_DESCENDANTS, subject=page) if v.outcome in (Outcome.DECIDED, Outcome.NARROWED)}
        self.staff_memo: Dict[str, Dict[str, Any]] = {}

    def held_keys(self) -> set:
        """ROADMAP 2.759: every box of a printed head held back as unread ink -- the withheld boxes and the other boxes of the same head (its claim's members)."""
        if not self.notes:
            return set()
        held = set(self.OW._found_heads_withheld_from_arcs(self.ev, self.page.page))
        return held | {k for h in held for k in self.claim_of.get(h, ())}

    def held_mates(self) -> Dict[str, set]:
        """ROADMAP 2.759: each held box -> every box of the note that shares its stem (the withheld list's own `mate`)."""
        if not self.notes:
            return {}
        out: Dict[str, set] = {}
        for h, v in self.OW._found_heads_withheld_from_arcs(self.ev, self.page.page).items():
            m = v.get("mate") or v.get("stem_mate_step_unread")
            if m:
                mates = {str(m)} | set(self.claim_of.get(str(m), ()))
                for k in (h,) + tuple(self.claim_of.get(h, ())):
                    out.setdefault(k, set()).update(mates)
        return out

    def staff_of(self, home: str) -> Dict[str, Any]:
        from . import record as R
        from .record import Outcome, Q, Scope
        if home in self.staff_memo:
            return self.staff_memo[home]
        ev, OW = self.ev, self.OW
        st = R.Subject.from_key(home)
        boxes: Dict[str, List[float]] = {}
        rests: List[List[float]] = []
        group: Dict[str, Tuple[str, ...]] = {}
        gid: Dict[str, List[str]] = {}
        for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=st):
            dd = row.detail or {}
            bb = dd.get("bbox_page_px")
            if not bb or len(bb) != 4:
                continue
            if dd.get("category") == "rest":
                rests.append([float(v) for v in bb])          # BOX: a rest between the chords only makes a rule abstain
            elif dd.get("category") == "notehead" and row.subject.to_key() not in boxes:
                k = row.subject.to_key()
                ov = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
                if ov is not None and ov.outcome is Outcome.DECIDED and isinstance(ov.value, str) and ov.value != home:
                    continue          # a head another staff owns is that staff's note
                boxes[k] = [float(v) for v in bb]
                mg = ev.rows(Q.MARK_GROUP, subject=row.subject)
                if mg and (mg[-1].detail or {}).get("identity") == "page_head":
                    gid.setdefault(str(mg[-1].value), []).append(k)
        for mem in gid.values():
            for k in mem:
                group[k] = tuple(sorted(mem))
        for k in boxes:
            if k in self.claim_of:
                group[k] = tuple(sorted((set(group.get(k, (k,))) | set(self.claim_of[k])) & set(boxes)))
        read = sorted(k for k in boxes if OW._head_usable(ev, k) and OW._head_read(ev, k))
        places = {k: OW._plain_ink_place(ev, k)[0] for k in read}
        self.staff_memo[home] = dict(boxes=boxes, rests=rests, group=group, read=read, places=places)
        return self.staff_memo[home]

    def heads(self, home: str, own: Sequence[int] = ()) -> List[Dict[str, Any]]:
        """`printed_heads` of one staff. `own`: the strokes of the curve(s) being asked -- a head printed in one piece with its tie keeps only the
        part of that stroke inside its box (STILL BOX there: the box says how much of the fused stroke is the head -- 2.637's own rule)."""
        S, strokes, own = self.staff_of(home), self.strokes, set(own)
        hs = []
        for k in S["read"]:
            if k in self.oval_of:
                ink = [self.oval_of[k]]
            else:
                ink = [strokes[o]["box"] for o in self.ink_of.get(k, ()) if o in strokes and o not in own]
                if not ink:
                    bb = S["boxes"][k]
                    for o in self.ink_of.get(k, ()):
                        if o in strokes and o in own:
                            sb = strokes[o]["box"]
                            cut = [max(sb[0], bb[0]), max(sb[1], bb[1]), min(sb[2], bb[2]), min(sb[3], bb[3])]
                            if cut[2] > cut[0] and cut[3] > cut[1]:
                                ink.append(cut)
            bb = S["boxes"][k]
            hs.append({"key": k, "group": S["group"].get(k, (k,)), "ink": ink, "place": S["places"].get(k), "note": self.note_of.get(k),
                       "box_cy": (bb[1] + bb[3]) / 2.0})
        return printed_heads(hs, self.consts["share"])

    def curves(self) -> List[Dict[str, Any]]:
        """Every run of the binding that is one traced curve of one staff -- written or refused -- with its ink's own two ends, its tips and side."""
        from . import arc_claim as AC
        PB = self.PB
        cs = []
        for e in self.out:
            if e.get("status") not in (PB.WRITTEN, PB.ABSTAINED) or not e.get("home") or e.get("edge") or e.get("why") == "system_edge":
                continue
            got = self.dts.get((e.get("row"), e.get("piece")))
            if got is None:
                continue
            r, dt = got
            sp = float(dt.get("space_page_px") or 0.0)
            cd = PB.curve_detail(dt, sp) if sp > 0 else None
            side = AC.curve_side(cd.get("trace"), sp) if cd else None
            if side not in ("above", "below") or not dt.get("points"):
                continue
            core = dt.get("core_ends") or [dt["points"][0][:2], dt["points"][-1][:2]]
            rd = r.detail or {}
            te = rd.get("tip_ends")
            tips = []
            for k_ in (0, 1):
                pp, rp = dt.get("points") or [], rd.get("points") or []
                run_end = (not dt.get("trimmed")) or (pp and rp and abs(float(rp[-k_][0]) - float(pp[-k_][0])) < 0.5)
                tips.append(te[k_] if (te and len(te) == 2 and run_end) else core[k_])
            cs.append(dict(entry=e, side=side, sp=sp, home=str(e["home"]),
                           ends=[[float(core[0][0]), float(core[0][1])], [float(core[1][0]), float(core[1][1])]],
                           tips=[[float(t[0]), float(t[1])] for t in tips], own={int(o) for o in ((rd.get("tip_ink") or {}).get("own") or ())},
                           status=e.get("status"), kind=e.get("kind"), start=e.get("start"), stop=e.get("stop"), why=e.get("why")))
        return cs


def _write_run(e: Dict[str, Any], rule: str, word: str, start: str, stop: str, home: str, evidence: Dict[str, Any]) -> None:
    """A run the binder refused becomes a written TIE between `start` and `stop`, GUESSED: `chord_pair_tie` carries the rule and what it was."""
    from . import page_arc_bind as PB
    was = {k: e.pop(k) for k in ("why", "unbound", "kind_unread", "guessed_end", "relation") if k in e}
    was["status"] = e.get("status")
    if e.get("home") != home:
        was["home"] = e.get("home")          # the curve stands between two staves: it is at the notes its ink reaches
    e.pop(REFUSED_KEY, None)
    e.update(status=PB.WRITTEN, kind="tie", start=start, stop=stop, home=home, rule=rule, closest=[])
    e[RUN_KEY] = dict(evidence, rule=rule, word=word, candidates=["tie", "no tie"], was=was)


def _pick(keys: Sequence[str], e: Dict[str, Any], side: str) -> str:
    """The binder's own head for this end where it is a box of this printed head, else the head's first read box."""
    bound = e.get("start" if side == "left" else "stop") or (e.get(side) or {}).get("head")
    return str(bound) if (bound and str(bound) in keys) else sorted(keys)[0]


def read_chords(ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Tuple[Any, Dict[str, Any]]]) -> None:
    """ROADMAP 2.697, the LAST step of `ownership.adjudicate_page_arc_binding` (after every other rule of the pass, ties and slurs judged by ink
    included); each rule behind its own half of the switch. Rule TWO first (`_read_pairs`): a tie it writes is GUESSED and is never rule ONE's
    witness. Then rule ONE (`_read_partners`). NEVER a run already written changed. Every value is read from ink -- see the module docstring."""
    if not enabled():
        return
    I = _PageInk(ev, page, out, items)
    if not I.notes:
        return
    curves = I.curves()
    if two_enabled():
        _read_pairs(I, curves)
    if one_enabled():
        _read_partners(I, curves)


def _read_pairs(I: _PageInk, curves: List[Dict[str, Any]]) -> None:
    """RULE TWO over one page: every upper curve and lower curve that run between the same two neighbouring two-note chords (`pair_reading`). A
    run the binder REFUSED that the pair reads a tie is set written, kind tie, on its own note of each chord, carrying `chord_pair_tie`. A run looked
    at and refused carries the word in `chord_pair`. Curves are paired within one staff, and across two neighbouring staves (a curve under low
    ledger notes is often filed with the staff below): the pair is asked against each staff's own heads and must fit exactly one. Two runs of the
    binding on the SAME ink (the same two ends) are one curve."""
    PB = I.PB
    # one curve per piece of ink: runs with the same side and the same two ink ends
    reps: List[Dict[str, Any]] = []
    for c in sorted(curves, key=lambda c: (c["status"] != PB.WRITTEN, str(c["entry"].get("row")))):
        twin = next((r for r in reps if r["side"] == c["side"] and all(abs(r["ends"][i][j] - c["ends"][i][j]) < 1.0 for i in (0, 1) for j in (0, 1))),
                    None)
        if twin is None:
            c["same_ink"] = [c]
            reps.append(c)
        else:
            twin["same_ink"].append(c)
    by_sys: Dict[str, List[Dict[str, Any]]] = {}
    for c in reps:
        by_sys.setdefault(c["home"].rsplit("/", 1)[0], []).append(c)
    good: List[Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any], str]] = []

    def refuse_pair(c: Dict[str, Any], other: Dict[str, Any], word: str, more: Optional[Dict[str, Any]] = None) -> None:   # named apart from arc_strip's `refuse` so `meaning`'s frame survey does not confuse the two
        for t in c["same_ink"]:
            if t["status"] == PB.ABSTAINED and not t["entry"].get(REFUSED_KEY):
                t["entry"][REFUSED_KEY] = dict(more or {}, refused=word, partner=other["entry"].get("row"))

    for _sys, cs in sorted(by_sys.items()):
        caps = [c for c in cs if c["side"] == "above"]
        cups = [c for c in cs if c["side"] == "below"]
        for cap in caps:
            for cup in cups:
                if cap["status"] != PB.ABSTAINED and cup["status"] != PB.ABSTAINED:
                    continue          # NEVER a written run changed: a pair of two written runs is not asked
                homes = sorted({cap["home"], cup["home"]})
                if len(homes) == 2 and abs(int(homes[0].rsplit("/", 1)[1]) - int(homes[1].rsplit("/", 1)[1])) != 1:
                    continue
                a0, a1 = cap["ends"][0][0], cap["ends"][1][0]
                b0, b1 = cup["ends"][0][0], cup["ends"][1][0]
                if min(a1, b1) - max(a0, b0) <= 0.5 * min(a1 - a0, b1 - b0):
                    continue          # where to look only: two curves that do not run side by side are no pair
                sp = (cap["sp"] + cup["sp"]) / 2.0
                res = {h: pair_reading(cap, cup, I.heads(h, cap["own"] | cup["own"]), sp, I.staff_of(h)["rests"], sorted(I.signed),
                                       consts=I.consts) for h in homes}
                oks = [h for h in homes if res[h].get("ok")]
                if len(oks) == 1:
                    good.append((cap, cup, res[oks[0]], oks[0]))
                    continue
                for me, other in ((cap, cup), (cup, cap)):
                    if oks:
                        refuse_pair(me, other, "the_pair_fits_two_staves")
                    else:
                        r_ = res[me["home"]]
                        refuse_pair(me, other, str(r_.get("why")), {k: v for k, v in r_.items() if k != "ok"})
    # the plain ties the binding itself wrote before this step, by their two notes
    tied = {(str(e.get("start")), str(e.get("stop"))) for e in I.out
            if e.get("status") == PB.WRITTEN and e.get("kind") == "tie" and e.get("start") and e.get("stop") and not e.get(RUN_KEY)}
    n_of: Dict[int, int] = {}
    for cap, cup, _res, _h in good:
        n_of[id(cap)] = n_of.get(id(cap), 0) + 1
        n_of[id(cup)] = n_of.get(id(cup), 0) + 1
    for cap, cup, res, home in good:
        if n_of[id(cap)] > 1 or n_of[id(cup)] > 1:
            # NEVER a third curve between the same two chords: which two are the chord's ties is not this rule's to choose
            refuse_pair(cap, cup, "more_than_two_curves_between_the_chords")
            refuse_pair(cup, cap, "more_than_two_curves_between_the_chords")
            continue
        for w in res["write"]:
            me, other = (cap, cup) if w["which"] == "cap" else (cup, cap)
            if any((a, b) in tied for a in w["start_keys"] for b in w["stop_keys"]):
                # NEVER a second tie on two notes another curve already ties, and never a plain tie made a guess: the binding wrote a tie between
                # these very two notes from another curve (Litolff p1 Horns 45-46 C5: a second traced curve at the same notes)
                refuse_pair(me, other, "the_two_notes_are_already_tied_by_another_curve")
                continue
            for t in me["same_ink"]:
                if t["status"] != PB.ABSTAINED:
                    continue
                e = t["entry"]
                _write_run(e, RULE_TWO, WORD_TWO, _pick(w["start_keys"], e, "left"), _pick(w["stop_keys"], e, "right"), home, dict(
                    partner=other["entry"].get("row"), partner_status=other["status"], which="upper" if w["which"] == "cap" else "lower",
                    how=w["how"], places=w["places"], level_steps=w["level_steps"], end_ink_spaces=w["end_ink_spaces"],
                    start_keys=w["start_keys"], stop_keys=w["stop_keys"], chords={"left": res["left"], "right": res["right"]}))
                t["status"], t["kind"], t["start"], t["stop"] = PB.WRITTEN, "tie", e["start"], e["stop"]


def _ask_past_hairlines(I: _PageInk, e: Dict[str, Any], home: str, own: Sequence[int], S: Dict[str, Any], was: Dict[str, Any],
                        curves: List[Dict[str, Any]]) -> Dict[str, Any]:
    """ROADMAP 2.763 (STAGED ADJUDICATE; `sliver_enabled`). Rule ONE found no stem at a chord: ask again with hairlines inside the heads set
    aside (`stemmed_notes`) -- and where that reads the two chords, take it ONLY if the other note's curve is there in the ink
    (`curve_in_ink`). Else the first answer stands, unchanged. It can only add a partner, never take one away."""
    sp = max((c["sp"] for c in curves if c["home"] == home), default=0.0)
    if sp <= 0:
        return was
    note_of, I.note_of = I.note_of, stemmed_notes(I.notes, sp)
    try:
        heads = I.heads(home, own)
    finally:
        I.note_of = note_of
    res = partner_reading(str(e["start"]), str(e["stop"]), heads, S["rests"], sorted(I.signed), share=I.consts["share"])
    if not res.get("ok"):
        return was
    first = next(h for h in heads if set(res["start_keys"]) <= set(h["keys"]))
    second = next(h for h in heads if set(res["stop_keys"]) <= set(h["keys"]))
    tied = next(h for h in heads if str(e["start"]) in h["keys"])
    taken = {o for c in curves for o in c["own"]} | {int(o) for o in (I.notes.get("owner") or {})} | set(I.notes.get("stem_of") or {})
    seen = curve_in_ink(first, second, first["cy"] > tied["cy"], I.strokes, taken, sp)
    if seen is None:
        return was
    return dict(res, curve_in_ink=seen)


def _read_partners(I: _PageInk, curves: List[Dict[str, Any]]) -> None:
    """RULE ONE over one page: for every PLAIN tie the binding wrote (never one only guessed, rule TWO's included), `partner_reading` over its
    staff's printed heads. Where the partner tie follows:
      * a run the binder REFUSED whose two ends it had found at those very two notes becomes the written tie (`chord_pair_tie`, GUESSED) -- the
        curve was seen, so the file draws it once, not a tie and an unread arc;
      * else the witness run carries `chord_partner` (the partner's two heads and the evidence): `adjudicate_held_chord_tie` files the guess and
        EXPORT adds the tie, blue.
    NEVER where the partner notes already carry a written tie or slur of the binding (`the_other_note_already_tied`, `..._tied_elsewhere`,
    `the_other_notes_are_read_slurred`); never where the binder could not read the partner curve's accidental. A refusal is written on the witness
    run as `chord_partner = {"fails": [...]}`."""
    from . import held_chord_ties as H
    PB = I.PB
    out = I.out
    own_of = {id(c["entry"]): c["own"] for c in curves}
    written = [e for e in out if e.get("status") == PB.WRITTEN and e.get("start") and e.get("stop")]
    for e in sorted(out, key=lambda e: (str(e.get("row")), str(e.get("piece")))):
        if not H.plain_tie(e) or e.get(RUN_KEY):
            continue
        home = _staff_key(e["start"])
        if home is None or home != _staff_key(e["stop"]):
            continue
        S = I.staff_of(home)
        res = partner_reading(str(e["start"]), str(e["stop"]), I.heads(home, own_of.get(id(e), ())), S["rests"], sorted(I.signed),
                              share=I.consts["share"])
        if sliver_enabled() and any(str(f).endswith("stem_not_read_by_ink") for f in res.get("fails") or ()):
            res = _ask_past_hairlines(I, e, home, own_of.get(id(e), ()), S, res, curves)          # ROADMAP 2.763
        fails = list(res.get("fails") or ())
        mark: Dict[str, Any] = {k: v for k, v in res.items() if k not in ("ok", "fails")}
        convert = None
        if res.get("start_keys"):
            sk, tk = set(res["start_keys"]), set(res["stop_keys"])
            for w in written:
                a, b = str(w["start"]), str(w["stop"])
                if w is e or not (a in sk or b in tk):
                    continue
                if a in sk and b in tk:
                    fails.append("the_other_note_already_tied" if w.get("kind") == "tie" else "the_other_notes_are_read_slurred")
                elif w.get("kind") == "tie":
                    fails.append("the_other_note_tied_elsewhere")          # NEVER a second tie on a note; never a written tie moved
            seen = [r for r in out if r.get("status") == PB.ABSTAINED and not r.get("edge")
                    and str(r.get("start") or (r.get("left") or {}).get("head")) in sk
                    and str(r.get("stop") or (r.get("right") or {}).get("head")) in tk]
            if any(r.get("why") in NEVER_WHYS for r in seen):
                fails.append("the_binder_could_not_read_the_accidental")
            convert = seen
        fails = list(dict.fromkeys(fails))
        if fails:
            e[PARTNER_KEY] = dict(mark, fails=fails)
            continue
        if convert:
            for r in convert:
                _write_run(r, RULE_ONE, WORD_ONE, _pick(res["start_keys"], r, "left"), _pick(res["stop_keys"], r, "right"), home,
                           dict(mark, witness=e.get("row")))
            written.extend(convert)
            e[PARTNER_KEY] = dict(mark, fails=[], written_on=[r.get("row") for r in convert])
        else:
            e[PARTNER_KEY] = dict(mark, fails=[])
