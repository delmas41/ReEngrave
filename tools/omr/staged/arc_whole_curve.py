"""ROADMAP 2.728 -- A SLUR IS ONE WHOLE CURVE AND ENDS WHERE ITS INK ENDS. PATH: STAGED only (ADJUDICATE, the last steps of the page arc pass
`ownership.adjudicate_page_arc_binding`). LEGACY is not touched. Four rules, one switch each; C and D default ON 2026-12-31 (Sean); A (the tip) and B (pieces) OFF.

SEAN (2026-12-29): *"Start the build on the four new slur rules"* (Probe DZ round 2, ROADMAP 2.725: "What about the other 50 slurs?").

THE CAUSE: a slur breaks where it runs into a hairpin arm, a barline or a staff line, and the piece is then written as a curve of its own beside the true slur; and a tip
read correctly is given to the neighbouring note.

RULE B, ONE CURVE IN PIECES (`OMR_ARC_IN_PIECES_IS_ONE_CURVE`): two pieces are one curve where the second goes on bending the way the first was bending, with only a small gap.
  NEVER where they meet in a corner: that is two curves. Also never: two curves each already bound whole; a piece two others could go on from.
  GUESSED (blue): how small a gap and how smooth a turn are sizes of OURS (Probe DZ: 249 pairs of complete neighbours all meet in a corner).
RULE A, THE END (`OMR_ARC_ENDS_ON_THE_NOTE_ITS_TIP_STANDS_OVER`): a slur ends on the note its tip stands over. Where the tip has not passed the middle of a note with its own
  staccato dot, it ends on the note before. NEVER where that leaves two neighbours of one pitch (a tie's place); never where the end stood between two notes, one of them a tie's; never where an end stands nearer another staff's note; never a curve with no bend; never an end that goes on in another curve.
  The first half is Sean's convention as it stands (the closest note where the ink ends) and is written PLAIN. Sean's answer on Litolff p3
  Violin I (2026-12-29: "On the second note") is of that half: the tip stands over the second note. The dot clause speaks only where the tip has left that note; it agrees with his
  answer one step wider, its sizes are OURS and rest on Litolff alone, and it is GUESSED (blue).
  HELD INK (ROADMAP 2.759): a curve ends only on a note that is written. NEVER an end the binder stopped at unread ink, and NEVER an end moved into a column holding a head that is
  held back from the arcs (`ownership._found_heads_withheld_from_arcs`): the curve is not given to that ink and not moved to the note beside it. It stays as the binder left it (a
  refused curve is written red). THE CAUSE: this pass builds its own list of a staff's heads (`chord_tie_pair._PageInk`), which never asked which heads are held back.
RULE C, TWO SLURS NEVER SHARE ONLY ONE END (`OMR_ARC_NEVER_SHARES_ONLY_ONE_END`): the shorter one inside is not a slur: it is a tie if its two notes are neighbours of one pitch,
  else a piece of the longer. NEVER the tie another curve already is; never where the two bend opposite ways, one for each player; never an inner curve printed whole over two different notes (Sean 2026-12-29, Brahms p1
  bar 18: Violin II *"It is"*, Viola *"Yes it is"*). NOTHING IS DROPPED: the piece is filed on the longer curve's own two notes, so EXPORT writes the two as one curve
  (`slur_bound_same_two_notes_as_another_reading`); a tie is written GUESSED.
RULE D, THE SAME OUTER NOTE IS A TIE (`OMR_ARC_SAME_OUTER_NOTE_IS_A_TIE`): between two neighbouring chords a curve above belongs to the top notes and one below to the bottom
  notes; if that note is the same at both ends it is a tie. NEVER where a sign changes the note. One publisher, two cases: GUESSED (blue).

HOW THEY SIT WITH WHAT IS LANDED: after 2.608 (open ends), 2.637 (tie or slur by ink), 2.697 (chord ties) and 2.726's three; 2.703 keeps every curve cut by a system end (`edge`);
  2.709 and 2.621 at EXPORT only see the runs still refused.
INK OR BOX: the curve's tips, line and bend, the heads' columns and places, the staccato dots (`Q.NOTE_MARK`) -- ink. A rest is not asked.
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .arc_with_its_neighbours import _Signs, blue, told_apart

ENV_PIECES = "OMR_ARC_IN_PIECES_IS_ONE_CURVE"
ENV_TIP = "OMR_ARC_ENDS_ON_THE_NOTE_ITS_TIP_STANDS_OVER"
ENV_ONE_END = "OMR_ARC_NEVER_SHARES_ONLY_ONE_END"
ENV_OUTER = "OMR_ARC_SAME_OUTER_NOTE_IS_A_TIE"

_ON = ("1", "true", "yes", "on")


def pieces_enabled() -> bool:
    """`OMR_ARC_IN_PIECES_IS_ONE_CURVE` (ROADMAP 2.728 rule B), default OFF (allow-list)."""
    return os.environ.get(ENV_PIECES, "").strip().lower() in _ON


def tip_enabled() -> bool:
    """`OMR_ARC_ENDS_ON_THE_NOTE_ITS_TIP_STANDS_OVER` (ROADMAP 2.728 rule A), ON by default since 2027-01-01 (Sean's standing rule); 0/false/no/off turns it off."""
    return os.environ.get(ENV_TIP, "").strip().lower() not in ("0", "false", "no", "off")


def one_end_enabled() -> bool:
    """`OMR_ARC_NEVER_SHARES_ONLY_ONE_END` (ROADMAP 2.728 rule C), default ON 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(ENV_ONE_END, "").strip().lower() not in ("0", "false", "no", "off")


def outer_enabled() -> bool:
    """`OMR_ARC_SAME_OUTER_NOTE_IS_A_TIE` (ROADMAP 2.728 rule D), default ON 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(ENV_OUTER, "").strip().lower() not in ("0", "false", "no", "off")


#: every size below is in the curve's own local staff spaces and is OURS (Probe DZ round 2), seen on two plates
GAP_SPACES = 3.5          # B: the widest gap between two pieces of one curve
OVERLAP_SPACES = 1.5          # B: the two traced pieces may lie over each other by this much
STEP_SPACES = 1.0          # B: how far up or down the second piece may take up the line
TURN_DEGREES = 25.0          # B: the most the line may turn, the way it bends, across the gap
CORNER_DEGREES = 5.0          # B: turning back by more than this is a corner
BENT_SPACES = 0.3          # A, C: a curve bent less than this shows no bend
DOT_SPACES = 2.2          # A: how far over or under its head a note's own staccato dot stands
NEXT_NOTE_SPACES = 2.0          # A: the dotted note stands this close after the note before
ON_LINE_SPACES = 0.5          # C: a piece of a curve meets that curve's own line within this much
AT_COLUMN_SPACES = 1.25          # C: a tip names a column within this reach across

RULE_PIECES, WORD_PIECES = "arc_in_pieces_is_one_curve", "slur: two pieces that go on bending the same way are one curve"
RULE_TIP, WORD_TIP = "arc_ends_on_the_note_its_tip_stands_over", "slur: its tip stands before the middle of a dotted note, so it ends on the note before"
RULE_ONE_END, WORD_ONE_END = "arc_never_shares_only_one_end", "tie: inside a longer slur, between two neighbours of one pitch"
RULE_OUTER, WORD_OUTER = "arc_same_outer_note_is_a_tie", "tie: the outer note on the curve's side is the same in both chords"
PIECES_KEY, TIP_KEY, ONE_END_KEY, OUTER_KEY = "one_curve_in_pieces", "tip_over_note", "one_end_shared", "same_outer_note"


# ───────────────────────────── columns and bends, from ink ─────────────────────────────

def columns(heads: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """A staff's printed heads as columns, left to right: heads on one stem, or whose ink overlaps across. `{"x0","x1","heads"}` (heads top first)."""
    cols: List[Dict[str, Any]] = []
    for h in sorted(heads, key=lambda h: h["x0"]):
        c = next((c for c in reversed(cols[-2:]) if any((h.get("note") and h["note"] == q.get("note"))
                                                       or min(h["x1"], q["x1"]) - max(h["x0"], q["x0"]) > 0.25 * min(h["x1"] - h["x0"], q["x1"] - q["x0"]) for q in c["heads"])), None)
        if c is None:
            cols.append({"x0": h["x0"], "x1": h["x1"], "heads": [h]})
        else:
            c["heads"].append(h)
            c["x0"], c["x1"] = min(c["x0"], h["x0"]), max(c["x1"], h["x1"])
    for c in cols:
        c["heads"].sort(key=lambda h: h["cy"])
    return cols


def line_between(points: Sequence[Sequence[float]], tips: Sequence[Sequence[float]]) -> List[Tuple[float, float]]:
    """The curve's traced line between its two ink tips."""
    a, b = float(tips[0][0]), float(tips[1][0])
    return [(float(q[0]), float(q[1])) for q in points if a <= float(q[0]) <= b]


def bend(line: Sequence[Tuple[float, float]], sp: float) -> float:
    """How far the line stands off the straight line between its ends, in spaces: negative bows up (a cap), positive down (a cup)."""
    if len(line) < 3:
        return 0.0
    (x0, y0), (x1, y1) = line[0], line[-1]
    off = [y - (y0 + (y1 - y0) * (x - x0) / max(x1 - x0, 1e-6)) for x, y in line]
    return max(off, key=abs) / sp


def _slope(line: Sequence[Tuple[float, float]], end: bool) -> float:
    n = max(4, len(line) // 3)
    q = line[-n:] if end else line[:n]
    mx, my = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)
    d = sum((p[0] - mx) ** 2 for p in q)
    return math.degrees(math.atan(sum((p[0] - mx) * (p[1] - my) for p in q) / d)) if d else 0.0


def goes_on(a: Dict[str, Any], b: Dict[str, Any], sp: float, never_corner: bool = True) -> Dict[str, Any]:
    """PURE. Rule B for two pieces, `a` left of `b`: `{"tips", "line"}` (page px, ink). `{"one": True, "gap", "turn"}`, or `{"refused": word}` (None: not end to end).
    `turn`: how the line turns from one piece to the next, positive the way it bends. `never_corner=False` drops that never (a control only)."""
    ta, tb = a["tips"], b["tips"]
    gap, step = (tb[0][0] - ta[1][0]) / sp, abs(tb[0][1] - ta[1][1]) / sp
    if not (-OVERLAP_SPACES <= gap <= GAP_SPACES and step <= STEP_SPACES and tb[0][0] > ta[0][0] + sp and tb[1][0] > ta[1][0] + sp):
        return {"refused": None}
    if min(len(a["line"]), len(b["line"])) < 4:
        return {"refused": "too_short_to_show_its_bend"}
    sa, sb = bend(a["line"], sp), bend(b["line"], sp)
    if sa * sb < 0 and min(abs(sa), abs(sb)) > 0.25:
        return {"refused": "they_bend_opposite_ways"}
    way = sa if abs(sa) >= abs(sb) else sb
    turn = (_slope(b["line"], False) - _slope(a["line"], True)) * (1 if way < 0 else -1)
    got = {"gap": round(gap, 2), "step": round(step, 2), "turn": round(turn, 1), "margin": round(min(GAP_SPACES - gap, STEP_SPACES - step), 2)}
    if turn < -CORNER_DEGREES and never_corner:
        return dict(got, refused="they_meet_in_a_corner")
    if turn > TURN_DEGREES:
        return dict(got, refused="the_line_turns_too_sharply")
    return dict(got, one=True)


# ───────────────────────────── rule A ─────────────────────────────

def end_by_tip(cols: Sequence[Dict[str, Any]], x: float, right: bool, dotted: Sequence[bool], sp: float) -> Tuple[Optional[int], Optional[str]]:
    """PURE. Rule A for one tip: the column its tip stands over (`"over"`), or the note before a dotted one whose middle the tip has not passed (`"before_a_dotted_note"`, a right
    end only); `(None, None)`: the tip stands over no one column -- the rule does not speak."""
    mid = lambda c: (c["x0"] + c["x1"]) / 2.0          # noqa: E731
    over = [j for j, c in enumerate(cols) if c["x0"] <= x <= c["x1"]]
    if right:
        j = next((j for j, c in enumerate(cols) if mid(c) > x), None)
        if over == [(j or 0) - 1]:
            return over[0], "over"          # the tip stands over the note before itself: the plain half says so, the dot is not asked (Sean 2026-12-29, "On the second note")
        if j and dotted[j] and not dotted[j - 1] and x > mid(cols[j - 1]) and cols[j]["x0"] - cols[j - 1]["x1"] < NEXT_NOTE_SPACES * sp:
            return j - 1, "before_a_dotted_note"
    return (over[0], "over") if len(over) == 1 else (None, None)


UNREAD_PITCH = "whether_its_two_notes_are_one_pitch_is_not_read"


def one_pitch(a: Sequence[Dict[str, Any]], b: Sequence[Dict[str, Any]]) -> Optional[bool]:
    """Whether two neighbouring columns hold a note of one place: True, False, or None where a note's place is unread and could be it (rule 8: unread is not "different")."""
    pa, pb = ({h.get("place") for h in x} for x in (a, b))
    return True if (pa & pb) - {None} else None if None in pa | pb else False


def moved_ends(cols: Sequence[Dict[str, Any]], tips: Sequence[Sequence[float]], today: Sequence[Optional[int]], dotted: Sequence[bool], bow: float, goes_on_: bool, sp: float,
               never_one_pitch: bool = True, never_no_bend: bool = True, never_goes_on: bool = True) -> Dict[str, Any]:
    """PURE. Rule A for one curve: `today` is each end's column as bound now (None = unbound). `{"ends": (i, j), "how": [...]}` or `{"refused": word}` (None: nothing to say)."""
    got = [end_by_tip(cols, float(tips[s][0]), s == 1, dotted, sp) for s in (0, 1)]
    ends = [got[s][0] if got[s][0] is not None else today[s] for s in (0, 1)]
    if ends[0] is None or ends[1] is None or ends[0] >= ends[1] or tuple(ends) == tuple(today):
        return {"refused": None}
    out = {"was": list(today), "how": [g[1] for g in got]}
    a, b = cols[ends[0]], cols[ends[1]]
    same = one_pitch(a["heads"], b["heads"]) if never_one_pitch and ends[1] - ends[0] == 1 else False
    if same is not False:
        return dict(out, refused="it_would_join_two_neighbours_of_one_pitch" if same else UNREAD_PITCH)
    if never_no_bend and abs(bow) < BENT_SPACES:
        return dict(out, refused="the_curve_shows_no_bend")
    if never_goes_on and goes_on_:
        return dict(out, refused="the_end_goes_on_in_another_curve")
    return dict(out, ends=tuple(ends))


# ───────────────────────────── rule C ─────────────────────────────

def apart(line: Sequence[Tuple[float, float]], other: Sequence[Tuple[float, float]], sp: float) -> float:
    """How far the nearest point of one traced line stands from another, in spaces."""
    return min((math.hypot(x - u, y - w) for x, y in line for u, w in other), default=float("inf")) / sp


def inner_of_one_end(short: Dict[str, Any], long: Dict[str, Any], never_opposite: bool = True, never_whole: bool = True,
                     never_off_line: bool = True) -> Dict[str, Any]:
    """PURE. Rule C for two curves of one staff: `{"cols": (i, j), "bow": spaces, "same_note": True where its two notes are neighbours of one pitch, None where that is not read}`, `short["apart"]` the
    distance between their lines.
    `{"is": "tie" | "piece"}` or `{"refused": word}` (None: they do not share exactly one end, the shorter inside)."""
    (a, b), (c, d) = short["cols"], long["cols"]
    if (a == c) == (b == d) or a < c or b > d:
        return {"refused": None}
    if never_opposite and abs(short["bow"]) >= BENT_SPACES and abs(long["bow"]) >= BENT_SPACES and (short["bow"] < 0) != (long["bow"] < 0):
        return {"refused": "they_bend_opposite_ways_one_for_each_player"}
    if short["same_note"]:
        return {"is": "tie"}
    if short["same_note"] is None:
        return {"refused": UNREAD_PITCH}
    if never_whole and abs(short["bow"]) >= BENT_SPACES:
        return {"refused": "the_inner_curve_is_printed_whole_over_two_different_notes"}
    if never_off_line and short["apart"] > ON_LINE_SPACES:
        return {"refused": "it_does_not_lie_on_the_longer_curves_line"}          # a hairpin's arm, another mark: not this curve's ink
    return {"is": "piece"}


# ───────────────────────────── the page ─────────────────────────────

class _Page:
    """The page's curves and columns once (`chord_tie_pair._PageInk`'s reads), and which staccato dot stands at which column."""

    def __init__(self, ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Any], reads: Dict[str, Any]):
        from . import chord_tie_pair as CTP
        self.ink, self.pick, self.out = CTP._PageInk(ev, page, out, items), CTP._pick, out
        self.dots = [[float(v) for v in r.detail["bbox_page_px"]] for r in reads["note_marks"]()
                     if r.value in ("staccato", "staccatissimo") and (r.detail or {}).get("standing") == "READ" and (r.detail or {}).get("bbox_page_px")] if self.ink.notes else []
        self.memo: Dict[Any, Any] = {}
        self.reads, self.signs = reads, None

    def curves(self) -> List[Dict[str, Any]]:
        if not self.ink.notes:
            return []
        cs = self.ink.curves()
        for c in cs:
            _r, dt = self.ink.dts[(c["entry"].get("row"), c["entry"].get("piece"))]
            c["line"] = line_between(dt.get("points") or (), c["tips"])
            c["bow"] = bend(c["line"], c["sp"])
            c["columns"] = self.columns(c["home"], c["own"], c["sp"])
        return cs

    def columns(self, home: str, own: Any, sp: float) -> List[Dict[str, Any]]:
        """`columns` of a staff; heads printed in one piece on a ledger line are told apart first (`told_apart`: BOX for those, ink for every other)."""
        k = (home, frozenset(own), sp)
        if k not in self.memo:
            self.memo[k] = columns(told_apart(self.ink.heads(home, own), self.ink.staff_of(home)["boxes"], sp))
        return self.memo[k]

    def dotted(self, c: Dict[str, Any]) -> List[bool]:
        """Which columns carry a staccato of their own: the dot's ink over or under the column's outer head, close to it."""
        sp, res = c["sp"], []
        for col in c["columns"]:
            top, bot = col["heads"][0], col["heads"][-1]
            res.append(any(h["x0"] - 0.1 * sp <= (d[0] + d[2]) / 2.0 <= h["x1"] + 0.1 * sp and (0 < h["cy"] - d[3] < (DOT_SPACES + 0.5) * sp if h is top else False)
                           or h["x0"] - 0.1 * sp <= (d[0] + d[2]) / 2.0 <= h["x1"] + 0.1 * sp and (0 < d[1] - h["cy"] < (DOT_SPACES + 0.5) * sp if h is bot else False)
                           for d in self.dots for h in ((top, bot) if top is not bot else (top,))))
        return res

    def sign_stops_the_tie(self, c: Dict[str, Any], p: Dict[str, Any], q: Dict[str, Any]) -> Optional[str]:
        """Sean 2026-12-29: *"I just mean an accidental that would make it different than what the first note was"* -- a sign that only repeats the first note does not stop a tie.
        The word of the refusal where the second note's sign changes the note, or where how either note stands is not read; None where no sign stops it."""
        from . import record as R
        if not set(q["keys"]) & self.ink.signed:
            return None
        if self.signs is None:
            self.signs = _Signs(self.reads)
        heads = [h for col in c["columns"] for h in col["heads"]]
        own, first = self.signs.own(q), self.signs.stands(p, heads, R.Subject.from_key(c["home"]))
        if own in (None, False) or first is None:
            return "whether_the_second_notes_sign_changes_it_is_not_read"
        return "the_second_notes_sign_changes_it" if own != first else None

    @staticmethod
    def col_of(c: Dict[str, Any], key: Any) -> Optional[int]:
        return next((j for j, col in enumerate(c["columns"]) if any(str(key) in h["keys"] for h in col["heads"])), None) if key else None

    def head_at(self, c: Dict[str, Any], j: int, e: Dict[str, Any], s: str) -> str:
        """The note of a column a curve is written on: the one the binder already named there, else the outer note on the curve's side."""
        hs = c["columns"][j]["heads"]
        bound = str(e.get("start" if s == "left" else "stop") or (e.get(s) or {}).get("head") or "")
        h = next((h for h in hs if bound in h["keys"]), hs[0] if c["side"] == "above" else hs[-1])
        return self.pick(h["keys"], e, s)

    def write(self, e: Dict[str, Any], kind: str, start: str, stop: str, rule: str, key: str, evidence: Dict[str, Any]) -> None:
        was = {k: e.pop(k) for k in ("why", "unbound", "kind_unread", "guessed_end", "relation", "start", "stop", "kind", "rule", "kind_evidence") if k in e}
        was["status"] = e.get("status")
        e.update(status="written", kind=kind, start=start, stop=stop, rule=rule, relation="same" if kind == "tie" else "different", closest=[])
        e[key] = dict(evidence, was=was)


def _slur_ends(c: Dict[str, Any], P: _Page, tips: bool) -> Optional[Tuple[int, int]]:
    """The two columns a curve joins: a written one's own notes; a refused one's from where its ink tips stand (`tips`), within `AT_COLUMN_SPACES` and only where one is nearest."""
    e = c["entry"]
    if e.get("status") == "written":
        a, b = P.col_of(c, e.get("start")), P.col_of(c, e.get("stop"))
    elif not tips:
        return None
    else:
        ends = []
        for t in c["tips"]:
            g = sorted((max(col["x0"] - t[0], 0.0, t[0] - col["x1"]) / c["sp"], j) for j, col in enumerate(c["columns"]))
            ends.append(g[0][1] if g and g[0][0] <= AT_COLUMN_SPACES and (len(g) < 2 or g[1][0] - g[0][0] >= 0.25) else None)
        a, b = ends
    return (a, b) if a is not None and b is not None and a < b else None


def join_pieces(ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Any], reads: Dict[str, Any]) -> None:
    """Rule B over a page's binding: both pieces are filed on the first piece's start and the last one's stop, so EXPORT writes them as ONE curve."""
    P = _Page(ev, page, out, items, reads)
    cs = P.curves()
    nxt: Dict[int, List[Tuple[int, Dict[str, Any]]]] = {}
    for i, a in enumerate(cs):
        for j, b in enumerate(cs):
            if i == j or a["home"] != b["home"] or a["tips"][0][0] >= b["tips"][0][0]:
                continue
            if a["status"] == b["status"] == "written" and not a["entry"].get("guessed_end") and not b["entry"].get("guessed_end"):
                continue          # two curves each bound whole are two curves
            v = goes_on(a, b, a["sp"])
            if v.get("one"):
                nxt.setdefault(i, []).append((j, v))
            elif v["refused"]:
                for q, o in ((a, b), (b, a)):
                    if q["status"] != "written":
                        q["entry"].setdefault(PIECES_KEY, {"refused": v["refused"], "candidates": [o["entry"].get("row")], "margin": v.get("margin"), "turn": v.get("turn")})
    prev: Dict[int, List[int]] = {}
    for i, js in nxt.items():
        for j, _v in js:
            prev.setdefault(j, []).append(i)
    for j, firsts in sorted(prev.items()):
        # one stretch of ink traced twice ends at one place: the longer trace holds the whole of it, the shorter one goes with it
        i = min(firsts, key=lambda k: cs[k]["tips"][0][0])
        a, b, v = cs[i], cs[j], next(v for k, v in nxt[i] if k == j)
        rivals = [k for k in firsts if abs(cs[k]["tips"][1][0] - a["tips"][1][0]) >= a["sp"] or abs(cs[k]["tips"][1][1] - a["tips"][1][1]) >= a["sp"]]
        if rivals or any(len(nxt[k]) > 1 for k in firsts):
            for q in [b] + [cs[k] for k in firsts]:
                if q["status"] != "written":
                    q["entry"][PIECES_KEY] = {"refused": "more_than_one_curve_could_go_on_from_here", "candidates": [cs[k]["entry"].get("row") for k in firsts] + [b["entry"].get("row")],
                                              "margin": v["margin"]}
            continue
        whole = dict(a, tips=[a["tips"][0], b["tips"][1]], own=a["own"] | b["own"])
        whole["columns"] = P.columns(a["home"], whole["own"], a["sp"])
        ends, named = [], []
        for s, c, side in ((0, a, "left"), (1, b, "right")):
            j_, _how = end_by_tip(whole["columns"], whole["tips"][s][0], s == 1, [False] * len(whole["columns"]), a["sp"])
            named.append(j_)
            e = c["entry"]
            ends.append(j_ if j_ is not None else P.col_of(whole, e.get("start" if s == 0 else "stop") or (e.get(side) or {}).get("head")))
        tie = next((q["entry"] for q in [cs[k] for k in firsts] + [b] if q["status"] == "written" and q["kind"] == "tie"), None)
        if tie is not None:
            # a piece already written as a tie stands, and the other pieces of its curve go with it -- never where the ink's own tip stands over another note than the tie's
            at = [P.col_of(whole, tie.get(k)) for k in ("start", "stop")]
            other = any(n is not None and n != t for n, t in zip(named, at))
            for q in [cs[k] for k in firsts] + [b]:
                if q["status"] == "written":
                    continue
                if other:
                    q["entry"][PIECES_KEY] = {"refused": "the_other_piece_is_a_written_tie_of_other_notes", "candidates": [tie.get("row")], "margin": v["margin"]}
                else:
                    P.write(q["entry"], "tie", str(tie["start"]), str(tie["stop"]), RULE_PIECES, PIECES_KEY, {"with": tie.get("row"), "gap": v["gap"], "turn": v["turn"], "margin": v["margin"]})
            continue
        if None in ends or ends[0] >= ends[1]:
            for q in (a, b):
                if q["status"] != "written":
                    q["entry"][PIECES_KEY] = {"refused": "an_end_of_the_whole_curve_names_no_note", "candidates": [b["entry"].get("row") if q is a else a["entry"].get("row")], "margin": v["margin"]}
            continue
        ca, cb = whole["columns"][ends[0]], whole["columns"][ends[1]]
        same = one_pitch(ca["heads"], cb["heads"]) if ends[1] - ends[0] == 1 else False
        if same is not False:
            for q in [cs[k] for k in firsts] + [b]:          # a tie's place: the pieces stay as they were read
                if q["status"] != "written":
                    q["entry"][PIECES_KEY] = {"refused": "it_would_join_two_neighbours_of_one_pitch" if same else UNREAD_PITCH, "candidates": ["tie", "slur"], "margin": v["margin"]}
            continue
        start, stop = P.head_at(whole, ends[0], a["entry"], "left"), P.head_at(whole, ends[1], b["entry"], "right")
        for q, o in [(cs[k], b) for k in firsts] + [(b, a)]:
            P.write(q["entry"], "slur", start, stop, RULE_PIECES, PIECES_KEY, {"with": o["entry"].get("row"), "gap": v["gap"], "turn": v["turn"], "margin": v["margin"]})
            q["entry"].pop("ink_judged_guessed", None)
            q["entry"].pop("open_end_guessed", None)
            blue(q["entry"], RULE_PIECES, WORD_PIECES, ["one slur", "two curves"], "how small the gap and how smooth the turn must be are sizes seen on two plates only")


def _nearer_another_staff(e: Dict[str, Any]) -> bool:
    """Whether the binder found a note of another staff nearer an end of this refused curve (Brahms p14 Clarinet, run 67: rule one of 2.726 moves it to its own staff; it is no curve of this one)."""
    return e.get("status") != "written" and any((e.get(s) or {}).get("unbound") == "nearer_note_on_another_staff" for s in ("left", "right"))


def _a_tie_may_stand_inside(P: _Page, c: Dict[str, Any], ends: Sequence[int]) -> bool:
    """Whether the binder left an end between two notes, one of them the other end's neighbour of one pitch: a tie and a slur that touch are traced as one curve (Brahms p1 Viola 17: his
    tie F3-F3 and the slur outside it meet at the left), and which of the two the tip belongs to is not read. Never where that tie has a curve of its own."""
    if c["entry"].get("status") == "written":
        return False
    for s, side in ((0, "left"), (1, "right")):
        u = c["entry"].get(side) or {}
        if u.get("unbound") != "two_columns_at_end":
            continue
        for k in {P.col_of(c, key) for pair in u.get("candidates") or () for key in ([pair] if isinstance(pair, str) else pair)} - {None, ends[s]}:
            i, j = (k, ends[1]) if s == 0 else (ends[0], k)
            own = any(x is not c["entry"] and x.get("status") == "written" and x.get("kind") == "tie" and (P.col_of(c, x.get("start")), P.col_of(c, x.get("stop"))) == (i, j)
                      for x in P.out)          # that tie has a curve of its own: this one is the slur
            if j - i == 1 and not own and one_pitch(c["columns"][i]["heads"], c["columns"][j]["heads"]):
                return True
    return False


HELD_INK = "the_tip_stands_over_ink_held_unread"


def held_ink(entry: Dict[str, Any], cols: Sequence[Dict[str, Any]], today: Sequence[Optional[int]], ends: Sequence[int], held: Any) -> List[str]:
    """PURE. Rule A's never (ROADMAP 2.759): the sides ("left"/"right") where rule A would name ink held back as unread, or step past it to another note. A side the binder
    stopped at unread ink; or a moved end whose column holds a head in `held` (the heads held back from the arcs)."""
    return [side for s, side in enumerate(("left", "right"))
            if (entry.get(side) or {}).get("unbound") == "unread_ink_at_end"
            or (ends[s] != today[s] and any(k in held for h in cols[ends[s]]["heads"] for k in h["keys"]))]


def ends_by_tips(ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Any], reads: Dict[str, Any]) -> None:
    """Rule A over a page's binding: every slur, and every refused curve whose two ends are then named."""
    from .adjudicators import ownership as OW
    P = _Page(ev, page, out, items, reads)
    held = OW._found_heads_withheld_from_arcs(ev, page.page) if P.ink.notes else {}
    for c in P.curves():
        e = c["entry"]
        if e.get("kind") == "tie" or e.get(PIECES_KEY, {}).get("with") or (e["status"] == "written" and e.get("kind") != "slur") or not c["columns"]:
            continue
        written = e["status"] == "written"
        today = [P.col_of(c, (e.get(k) if written else None) or (e.get(s) or {}).get("head")) for k, s in (("start", "left"), ("stop", "right"))]
        on = "continues_in_another_curve" in ((e.get("left") or {}).get("unbound"), (e.get("right") or {}).get("unbound"))
        dotted = P.dotted(c)
        v = moved_ends(c["columns"], c["tips"], today if written else [t if t is not None else None for t in today], dotted, c["bow"], on, c["sp"])
        if v.get("refused", "") is None and not written and None not in today and today[0] < today[1]:
            continue          # both its ends were named and it was refused for another reason: not this rule's question
        if v.get("ends") and _nearer_another_staff(e):
            v = dict(v, ends=None, refused="an_end_stands_nearer_another_staffs_note")
        if v.get("ends") and _a_tie_may_stand_inside(P, c, v["ends"]):
            v = dict(v, ends=None, refused="its_end_stood_between_a_tie_and_a_slur")
        if v.get("ends") and held_ink(e, c["columns"], today, v["ends"], held):
            v = dict(v, ends=None, refused=HELD_INK)
        if not v.get("ends"):
            if v.get("refused"):
                e[TIP_KEY] = {"refused": v["refused"], "candidates": v["was"], "how": v["how"], "margin": round(abs(c["bow"]) - BENT_SPACES, 3)}
            continue
        i, j = v["ends"]
        start, stop = P.head_at(c, i, e, "left"), P.head_at(c, j, e, "right")
        guessed = bool(e.get("ink_judged_guessed"))
        P.write(e, "slur", start, stop, RULE_TIP, TIP_KEY, {"how": v["how"], "margin": round(abs(c["bow"]) - BENT_SPACES, 3)})
        if "before_a_dotted_note" in v["how"] and not guessed:
            blue(e, RULE_TIP, WORD_TIP, ["the note before", "the dotted note"], "ours, on one publisher: a step wider than Sean's own case (On the second note)")


def _already_a_tie(out: List[Dict[str, Any]], e: Dict[str, Any], start: str, stop: str) -> bool:
    return any(x is not e and x.get("status") == "written" and x.get("kind") == "tie" and (x.get("start"), x.get("stop")) == (start, stop) for x in out)


def never_only_one_end(ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Any], reads: Dict[str, Any]) -> None:
    """Rule C over a page's binding, on every curve's final ends."""
    P = _Page(ev, page, out, items, reads)
    by_home: Dict[str, List[Dict[str, Any]]] = {}
    for c in P.curves():
        if c["entry"].get("kind") == "tie" and c["entry"]["status"] == "written":
            continue          # a tie inside a slur is not a slur sharing one end
        c["cols"] = _slur_ends(c, P, True)
        if c["cols"]:
            by_home.setdefault(c["home"], []).append(c)
    for cs in by_home.values():
        longs = [c for c in cs if c["entry"]["status"] == "written" and c["entry"].get("kind") == "slur"]
        done = []
        for c in cs:
            i, j = c["cols"]
            a, b = c["columns"][i]["heads"], c["columns"][j]["heads"]
            c["same"] = [(p, q) for p in a for q in b if j - i == 1 and p.get("place") is not None and p["place"] == q.get("place")]
            c["same_note"] = one_pitch(a, b) if j - i == 1 else False
            got = [(o, inner_of_one_end(dict(c, apart=apart(c["line"], o["line"], c["sp"])), o)) for o in longs if o is not c]
            fit = [(o, v) for o, v in got if v.get("is")]
            if not fit:
                w = next(((o, v) for o, v in got if v["refused"]), None)
                if w:
                    c["entry"][ONE_END_KEY] = {"refused": w[1]["refused"], "candidates": [w[0]["entry"].get("row")], "margin": round(abs(c["bow"]) - BENT_SPACES, 3),
                                               "apart": round(apart(c["line"], w[0]["line"], c["sp"]), 2)}
                continue
            done.append((c, max(fit, key=lambda t: t[0]["cols"][1] - t[0]["cols"][0])))
        for c, (o, v) in done:
            e = c["entry"]
            e.pop("ink_judged_guessed", None)
            ev_ = {"of": o["entry"].get("row"), "margin": round(BENT_SPACES - abs(c["bow"]), 3), "apart": round(apart(c["line"], o["line"], c["sp"]), 2)}
            if v["is"] == "tie":
                p, q = (c["same"][0] if c["side"] == "above" else c["same"][-1])
                stopped = P.sign_stops_the_tie(c, p, q)
                if stopped:
                    e[ONE_END_KEY] = {"refused": stopped, "candidates": [o["entry"].get("row")], "margin": ev_["margin"]}
                    continue
                start, stop = P.pick(p["keys"], e, "left"), P.pick(q["keys"], e, "right")
                if _already_a_tie(out, e, start, stop):
                    # that tie has its own curve already: this one is another note's of the chord (Brahms p1 Flute 12: the upper player's), and which is not read here
                    e[ONE_END_KEY] = {"refused": "another_curve_is_already_this_tie", "candidates": [start, stop], "margin": ev_["margin"]}
                    continue
                P.write(e, "tie", start, stop, RULE_ONE_END, ONE_END_KEY, dict(ev_, was_read="tie"))
                blue(e, RULE_ONE_END, WORD_ONE_END, ["tie", "slur"], "read from the longer slur it stands inside")
            else:
                P.write(e, "slur", str(o["entry"]["start"]), str(o["entry"]["stop"]), RULE_ONE_END, ONE_END_KEY, dict(ev_, was_read="piece"))
                if o["entry"].get("ink_judged_guessed"):
                    e["ink_judged_guessed"] = dict(o["entry"]["ink_judged_guessed"])


def same_outer_note(ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Any], reads: Dict[str, Any], never_sign: bool = True) -> None:
    """Rule D over a page's binding: a WRITTEN slur between two neighbouring chords whose outer note on the curve's side is the same becomes a tie, GUESSED."""
    P = _Page(ev, page, out, items, reads)
    for c in P.curves():
        e = c["entry"]
        if e["status"] != "written" or e.get("kind") != "slur" or e.get(ONE_END_KEY, {}).get("of"):
            continue
        cols = _slur_ends(c, P, False)
        if not cols or cols[1] - cols[0] != 1:
            continue
        a, b = (c["columns"][j]["heads"] for j in cols)
        if len(a) < 2 and len(b) < 2:
            continue          # single notes: the binder's own tie rule has spoken
        p, q = (a[0], b[0]) if c["side"] == "above" else (a[-1], b[-1])
        if p.get("place") is None or p["place"] != q.get("place"):
            continue
        stopped = P.sign_stops_the_tie(c, p, q) if never_sign else None
        if stopped:
            e[OUTER_KEY] = {"refused": stopped, "candidates": ["tie", "slur"], "margin": None}
            continue
        start, stop = P.pick(p["keys"], e, "left"), P.pick(q["keys"], e, "right")
        e.pop("ink_judged_guessed", None)
        P.write(e, "tie", start, stop, RULE_OUTER, OUTER_KEY, {"side": c["side"], "margin": None})
        blue(e, RULE_OUTER, WORD_OUTER, ["tie", "slur"], "seen on one publisher only")
