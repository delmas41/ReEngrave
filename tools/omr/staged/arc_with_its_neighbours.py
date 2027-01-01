"""ROADMAP 2.726 -- A CURVE IS JUDGED WITH ITS NEIGHBOURS. PATH: STAGED only (ADJUDICATE, inside the page arc pass
`ownership.adjudicate_page_arc_binding`; rule THREE's kind is settled at EVALUATE by `consequences.settle_page_arc_by_sounding`, unchanged). LEGACY is not
touched. Three rules, one switch each, all default OFF.

SEAN (2026-12-29): *"Start the builds on slurs and ledger line rules"*.

THE CAUSE (Probe DZ, ROADMAP 2.725): of 70 slurs lost with their notes right, GATHER traced a curve in 67. Each curve is then judged ALONE: the binder never asks whose
notes stand at its tips, whether a second player's curve runs beside it, or whether the second note prints a sign of its own.

RULE ONE, WHOSE NOTES (`OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES`). As a musician says it: a curve belongs to the staff whose notes stand at both its ends.
  NEVER where its own staff has notes about as near; NEVER by one end alone.
  Also never: a curve already bound on its own staff (nothing decided is overturned); two neighbouring staves that both fit; a head box near the tips on its own staff
  whose ink is not read (cannot tell whether a note stands there); two notes another curve already joins.
  The curve is then bound on that staff by the SAME binder and the same tie rule (`_page_binding`): this rule names the staff, never the notes and never the kind.
  WRITTEN GUESSED (blue): "stand at" and "about as near" are two sizes of OURS (`STAND_SPACES`, `FARTHER_SPACES`), seen on two plates only (CLAUDE.md 4.7). Read
  from ink on twelve truth pages, the curves it moves stand 0.0-1.6 spaces from the other staff's notes and 3.0 or more from their own staff's; none stands between.
  INK OR BOX: the tips -- the curve's own ink (`tip_ends`, the traced line's `core_ends` for a cut piece); the heads -- their own ink (`chord_tie_pair._PageInk`: the head
  claim's oval, 2.290, or the strokes centred in the head); the unit -- the curve's own staff space. BOX only where a head printed in one piece with the curve is cut out of
  that stroke (2.637's own rule), and for the never of a head with no ink read (a box there only makes the rule abstain).

RULE TWO, THE PAIR (`OMR_ARC_PAIR_ONE_SLUR_PER_PLAYER`). As a musician says it: where one slur runs above the staff and one below between the same two chords, each player
  has his own; both are written, the upper from top note to top note, the lower from bottom note to bottom note.
  NEVER where the outer notes on either side keep their place (that side may be a tie: his rule, a held chord is tied whole or not at all); NEVER where a tip stands nearer
  another staff's notes. Also never: an outer note whose place is not read; a second curve of the same side at the same place (cannot tell which is the pair); a tip between two columns; a curve
  already written, tie or slur (it stays as it is).
  WRITTEN GUESSED (blue): "side by side" is a size of OURS (`PAIR_TIPS_SPACES`). INK OR BOX: the tips -- ink; the heads, their places and which stand in one column -- ink
  (`_PageInk`; the box only where a head is cut out of the curve's own stroke); the box key only NAMES the written head to EXPORT.

RULE THREE, THE CHANGED SIGN (`OMR_ARC_TO_A_CHANGED_SIGN_IS_A_SLUR`). As a musician says it: a curve between two neighbouring notes on one line or space, where the second
  carries a sign that changes the note, is a slur -- over a barline and over a system break alike (Sean: a tie joins two neighbouring notes of ONE pitch, anything else is
  a slur; a curve cut by a system end is one curve).
  NEVER where the sign only repeats the note (then nothing is filed and today's reading stands); NEVER where the curve's first note is not named. Also never: a rest or
  another note between; a place, clef, key or owner of a sign not read; a piece picking up on the next system that goes on past its first note.
  THE STAGE: this step only NAMES the two notes and files the run `same_pitch_awaits_sounding`; whether the two sound one pitch is settled by EVALUATE's landed rule
  (`consequences.settle_page_arc_by_sounding`), from the two decided pitches and signs. WRITTEN PLAIN: no size of ours decides (his convention does).
  INK OR BOX: the notes' places, columns and the tip -- ink; the sign's kind and owner -- the DECIDED `Q.ACCIDENTAL_OWNER` (ADJUDICATE's, whatever it read); a rest between --
  its BOX, and it only makes the rule abstain. The next system is looked for on the SAME PAGE only (each page's binding reads its own page's ink).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Sequence

ENV_WHOSE_NOTES = "OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES"

ENV_PAIR = "OMR_ARC_PAIR_ONE_SLUR_PER_PLAYER"
ENV_CHANGED_SIGN = "OMR_ARC_TO_A_CHANGED_SIGN_IS_A_SLUR"

_ON = ("1", "true", "yes", "on")


def whose_notes_enabled() -> bool:
    """`OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES` (ROADMAP 2.726 rule one), default ON 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(ENV_WHOSE_NOTES, "").strip().lower() not in ("0", "false", "no", "off")


def pair_enabled() -> bool:
    """`OMR_ARC_PAIR_ONE_SLUR_PER_PLAYER` (ROADMAP 2.726 rule two), default ON 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(ENV_PAIR, "").strip().lower() not in ("0", "false", "no", "off")


def changed_sign_enabled() -> bool:
    """`OMR_ARC_TO_A_CHANGED_SIGN_IS_A_SLUR` (ROADMAP 2.726 rule three), default ON 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(ENV_CHANGED_SIGN, "").strip().lower() not in ("0", "false", "no", "off")


#: a note "stands at" a tip when its ink is within this many spaces of the tip's ink. OURS, two plates: the moved curves reach 1.6 at most.
STAND_SPACES = 2.0
#: the curve's own staff's notes are NOT "about as near" when they stand this many spaces farther than the other staff's. OURS, two plates: 3.0 and more.
FARTHER_SPACES = 1.5

RULE_WHOSE_NOTES = "arc_goes_to_the_staff_whose_notes_it_reaches"
WORD_WHOSE_NOTES = "slur or tie: the notes of this staff stand at both its ends"
STAFF_KEY = "staff_by_notes"


def staff_of_both_ends(own: Sequence[Dict[str, Any]], others: Dict[str, Sequence[Dict[str, Any]]], stand: float = STAND_SPACES, farther: float = FARTHER_SPACES,
                       never_own_near: bool = True, never_one_end: bool = True) -> Dict[str, Any]:
    """PURE. Rule ONE for one curve. `own`: for its left and its right tip, `{"ink": spaces to the nearest head's ink of its own staff or None, "unread": spaces to the nearest
    head BOX of that staff whose ink is not read or None, "head": the nearest printed head}`; `others`: the same two entries per neighbouring staff. Returns `{"to": staff, "reach": [..], "margin": m}` or
    `{"refused": word, ...}` (`None` word: no other staff's note stands at a tip -- the rule does not speak). `never_own_near` / `never_one_end` = False drop one never
    each (controls only: the tests show each never is what stops a real case)."""
    ends = (0, 1)
    fit, near_one, tight = [], [], []
    for staff, o in sorted(others.items()):
        at = [o[i].get("ink") is not None and float(o[i]["ink"]) <= stand for i in ends]
        if not any(at):
            continue
        one_note = o[0].get("head") is not None and o[0].get("head") == o[1].get("head")          # both tips at ONE printed note: one end's evidence, not two
        if (not all(at) or one_note) and never_one_end:
            near_one.append(staff)
            continue
        margins = []
        for i in ends:
            if not at[i]:
                continue
            mine = own[i].get("ink")
            margins.append(None if mine is None else float(mine) - float(o[i]["ink"]))
        m = min([v for v in margins if v is not None], default=None)
        rec = {"staff": staff, "reach": [None if o[i].get("ink") is None else round(float(o[i]["ink"]), 3) for i in ends], "margin": None if m is None else round(m, 3)}
        if m is not None and m < farther and never_own_near:
            tight.append(rec)
            continue
        unread = [own[i].get("unread") for i in ends if at[i]]
        if any(u is not None and float(u) - float(o[i]["ink"]) < farther for i, u in zip([i for i in ends if at[i]], unread)):
            tight.append(dict(rec, unread_head_of_its_own_staff_near=True))
            continue
        fit.append(rec)
    if len(fit) == 1:
        return {"to": fit[0]["staff"], "reach": fit[0]["reach"], "margin": fit[0]["margin"]}
    if len(fit) > 1:
        return {"refused": "two_staves_have_notes_at_both_ends", "candidates": fit}
    if tight:
        word = "a_head_of_its_own_staff_with_no_ink_read_stands_near" if tight[0].get("unread_head_of_its_own_staff_near") else "its_own_staff_has_notes_about_as_near"
        return {"refused": word, "candidates": tight}
    if near_one:
        return {"refused": "only_one_end_at_the_other_staffs_notes", "candidates": [{"staff": s} for s in near_one]}
    return {"refused": None}


def tip_to_heads(tip: Sequence[float], heads: Sequence[Dict[str, Any]], boxes: Dict[str, Sequence[float]], sp: float,
                 beside: Sequence[Dict[str, Any]] = ()) -> Dict[str, Any]:
    """How far, in the curve's own staff spaces, one ink tip stands from a staff's nearest head INK (`printed_heads`), and from its nearest head box no ink is read in.
    `beside`: the neighbouring staves' printed heads -- a box drawn on the ink of one of THOSE (its middle inside the box) is that note boxed a second time, not a note unread here."""
    from .chord_tie_pair import _dist_box
    x, y = float(tip[0]), float(tip[1])
    ink, head = min(((min(_dist_box(x, y, b) for b in h["ink"]), h["keys"]) for h in heads), default=(None, None))
    read = {k for h in heads for k in h["keys"]}
    unread = min((_dist_box(x, y, b) for k, b in boxes.items()
                  if k not in read and not any(b[0] <= h["cx"] <= b[2] and b[1] <= h["cy"] <= b[3] for h in beside)), default=None)
    return {"ink": None if ink is None else ink / sp, "unread": None if unread is None else unread / sp, "head": head}


def ink_tips(run_detail: Dict[str, Any], piece: Dict[str, Any]) -> List[List[float]]:
    """A curve's two ink ends, left then right: the run's own tips where this piece ends where the run does, else the traced line's end (`chord_tie_pair.curves`' rule)."""
    core = piece.get("core_ends") or [piece["points"][0][:2], piece["points"][-1][:2]]
    te = run_detail.get("tip_ends")
    out = []
    for k in (0, 1):
        pp, rp = piece.get("points") or [], run_detail.get("points") or []
        at_run_end = (not piece.get("trimmed")) or (pp and rp and abs(float(rp[-k][0]) - float(pp[-k][0])) < 0.5)
        t = te[k] if (te and len(te) == 2 and at_run_end) else core[k]
        out.append([float(t[0]), float(t[1])])
    return out


def blue(e: Dict[str, Any], rule: str, word: str, candidates: Sequence[str], why: str) -> None:
    """A WRITTEN run one of these rules made possible is GUESSED: the carrier EXPORT already draws blue (`export._arc_follows_guess_index`). Never over another guess."""
    if e.get("ink_judged_guessed") or e.get("kind_follows_guessed_head") or e.get("open_end_guessed") or e.get("chord_pair_tie"):
        return
    e["ink_judged_guessed"] = dict(chosen=e.get("kind"), candidates=list(candidates), word=word, rule=rule, why=why)


def finish(out: Sequence[Dict[str, Any]]) -> None:
    """The pass's last word: every WRITTEN run rule ONE moved is drawn blue, its candidates the kind here and the staff it was filed with."""
    for e in out:
        m = e.get(STAFF_KEY) or {}
        if m.get("to") and e.get("status") == "written":
            blue(e, RULE_WHOSE_NOTES, WORD_WHOSE_NOTES, [str(e.get("kind")), "%s on %s" % (e.get("kind"), m.get("was"))], "reach and margin are sizes seen on two plates only")


# ───────────────────────────── rule TWO: one slur above and one below, one per player ─────────────────────────────

#: the two curves' tips stand "side by side" within this many spaces, at each end. OURS (Probe DZ: 7 reads at 3.0, 6 at 1.6).
PAIR_TIPS_SPACES = 3.0
#: a tip names a column only where the next one stands at least this much farther across. OURS: it can only refuse.
COLUMN_CLEAR_SPACES = 0.5
RULE_PAIR = "arc_pair_one_slur_per_player"
WORD_PAIR = "slur: one above and one below between the same two chords, one per player"
PAIR_KEY = "pair_slur"


ONE_HEAD_SPACES = 2.2          # one head with its ledger line is never wider (ours: every head of its own ink on the two plates; 163-181 px = 5-6 spaces where a ledger line joins three)


def told_apart(heads: Sequence[Dict[str, Any]], boxes: Dict[str, Sequence[float]], sp: float) -> List[Dict[str, Any]]:
    """The heads, each with its own part of the ink. Neighbouring heads on one ledger line are printed in one piece: a stroke wider than any head is several heads', and each keeps
    the part of it across its own box (STILL BOX there -- the box says how much of the fused stroke is the head, ROADMAP 2.637's own rule). A head without such a stroke is
    returned as it is; one of whose fused stroke nothing lies in its box keeps no ink there and stays as it was."""
    res = []
    for h in heads:
        bb = next((boxes[k] for k in h["keys"] if k in boxes), None)
        if bb is None or all(b[2] - b[0] <= ONE_HEAD_SPACES * sp for b in h["ink"]):
            res.append(h)
            continue
        ink = [b if b[2] - b[0] <= ONE_HEAD_SPACES * sp else [max(b[0], bb[0]), b[1], min(b[2], bb[2]), b[3]] for b in h["ink"]]
        ink = [b for b in ink if b[2] > b[0]]
        res.append(dict(h, ink=ink, x0=min(b[0] for b in ink), x1=max(b[2] for b in ink), cx=(min(b[0] for b in ink) + max(b[2] for b in ink)) / 2.0, apart_by_box=True) if ink else h)
    return res


def column_at(heads: Sequence[Dict[str, Any]], tip: Sequence[float], sp: float) -> List[Dict[str, Any]]:
    """The printed heads of the column this tip stands over or under, else the nearest ACROSS the page (head ink; a slur outside the beams is as far from its own note's head as from
    its neighbour's, so the distance across tells them apart, not the straight line). Heads on one stem, or whose ink overlaps across, are one column. Top first.
    Empty where two columns are about equally near (`COLUMN_CLEAR_SPACES`; Sean: "Where two notes are about equally close, we don't choose")."""
    gap = lambda h: max(h["x0"] - float(tip[0]), 0.0, float(tip[0]) - h["x1"])          # noqa: E731
    if not heads:
        return []
    h0 = min(heads, key=lambda h: (gap(h), abs(h["cy"] - float(tip[1]))))
    col = [h for h in heads if h is h0 or (h.get("note") and h["note"] == h0.get("note")) or (h["x0"] < h0["x1"] and h["x1"] > h0["x0"])]
    rest = [gap(h) for h in heads if not any(h is c for c in col)]
    if rest and min(rest) - gap(h0) < COLUMN_CLEAR_SPACES * sp:
        return []
    return sorted(col, key=lambda h: h["cy"])


def pair_of_players(cap: Dict[str, Any], cup: Dict[str, Any], heads: Sequence[Dict[str, Any]], other_heads: Sequence[Dict[str, Any]], sp: float,
                    never_outer_kept: bool = True, never_other_staff: bool = True) -> Dict[str, Any]:
    """PURE. Rule TWO for one curve above and one below of one staff. `cap` / `cup`: `{"tips": [left, right]}` (page px, the curve's own ink); `heads`: the staff's printed
    heads (ink); `other_heads`: the neighbouring staves'. `{"upper": (head, head), "lower": (head, head), "margin": m}` or `{"refused": word}`; word None: not side by side.
    `never_*` = False drop one never each (controls only)."""
    from .chord_tie_pair import _dist_box
    apart = [abs(float(cap["tips"][i][0]) - float(cup["tips"][i][0])) / sp for i in (0, 1)]
    if max(apart) > PAIR_TIPS_SPACES or any(float(cap["tips"][i][1]) >= float(cup["tips"][i][1]) for i in (0, 1)):
        return {"refused": None}
    margin = round(PAIR_TIPS_SPACES - max(apart), 3)
    cols = []
    for i in (0, 1):
        a, b = column_at(heads, cap["tips"][i], sp), column_at(heads, cup["tips"][i], sp)
        if not a or not b:
            return {"refused": "a_tip_stands_between_two_columns", "margin": margin}
        if [h["keys"] for h in a] != [h["keys"] for h in b]:
            return {"refused": "the_two_curves_stand_at_different_notes", "margin": margin}
        cols.append(a)
    if [h["keys"] for h in cols[0]] == [h["keys"] for h in cols[1]]:
        return {"refused": "both_ends_at_one_chord", "margin": margin}
    if any(len(c) < 2 for c in cols):
        return {"refused": "not_two_notes_at_each_end", "margin": margin}
    outer = [(cols[0][j], cols[1][j]) for j in (0, -1)]
    if any(h.get("place") is None for pr in outer for h in pr):
        return {"refused": "an_outer_notes_place_is_not_read", "margin": margin}
    if never_outer_kept and any(a["place"] == b["place"] for a, b in outer):
        return {"refused": "an_outer_note_keeps_its_place", "margin": margin, "places": [[h["place"] for h in c] for c in cols]}
    if never_other_staff:
        near = lambda hs, t: min((_dist_box(float(t[0]), float(t[1]), b) for h in hs for b in h["ink"]), default=float("inf"))          # noqa: E731
        for c in (cap, cup):
            for t in c["tips"]:
                if near(other_heads, t) < near(heads, t):
                    return {"refused": "a_tip_stands_nearer_another_staffs_note", "margin": round((near(other_heads, t) - near(heads, t)) / sp, 3)}
    return {"upper": outer[0], "lower": outer[1], "margin": margin}


def write_pairs(ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Any]) -> None:
    """Rule TWO over a page's binding, after every other rule: a REFUSED curve with its partner on the other side of the same two chords is written as its player's slur."""
    from . import chord_tie_pair as CTP
    from . import record as R
    ink = CTP._PageInk(ev, page, out, items)
    if not ink.notes:
        return
    cs = ink.curves()
    got: Dict[int, List[Any]] = {}
    for a in cs:
        for b in cs:
            if a["side"] != "above" or b["side"] != "below" or a["home"] != b["home"] or "written" == a["status"] == b["status"]:
                continue
            own = a["own"] | b["own"]
            hs = R.Subject.from_key(a["home"])
            others: List[Dict[str, Any]] = []
            for nb in (hs.staff - 1, hs.staff + 1):
                if nb >= 0:
                    k = R.Subject(R.Kind.STAFF, hs.page, hs.system, nb).to_key()
                    if ink.staff_of(k)["boxes"]:
                        others += ink.heads(k, own)
            v = pair_of_players(a, b, told_apart(ink.heads(a["home"], own), ink.staff_of(a["home"])["boxes"], a["sp"]), others, a["sp"])
            if v.get("refused", "") is None:
                continue
            for c, o, side in ((a, b, "upper"), (b, a, "lower")):
                if c["status"] != "written":
                    got.setdefault(id(c["entry"]), []).append((c, o, side, v))
    for cands in got.values():
        fit = [x for x in cands if x[3].get(x[2])]
        c, o, side, v = (fit or cands)[0]
        e = c["entry"]
        if len(fit) != 1:
            e[PAIR_KEY] = {"refused": "two_curves_could_be_its_pair" if fit else v["refused"], "candidates": [x[1]["entry"].get("row") for x in (fit or cands)], "margin": v.get("margin")}
            continue
        start, stop = (CTP._pick(h["keys"], e, s) for h, s in zip(v[side], ("left", "right")))
        if any(x is not e and x.get("status") == "written" and (x.get("start"), x.get("stop")) == (start, stop) for x in out):
            e[PAIR_KEY] = {"refused": "another_curve_already_joins_those_notes", "candidates": [start, stop], "margin": v["margin"]}
            continue
        was = {k: e.pop(k) for k in ("why", "unbound", "kind_unread", "guessed_end", "relation", "start", "stop") if k in e}
        e.update(status="written", kind="slur", start=start, stop=stop, rule=RULE_PAIR, relation="different", closest=[])
        e[PAIR_KEY] = {"player": side, "partner": o["entry"].get("row"), "margin": v["margin"], "places": [h["place"] for h in v[side]], "was": was}
        blue(e, RULE_PAIR, WORD_PAIR, ["slur", "no slur"], "how close the two curves' tips must stand is a size seen on two plates only")


# ───────────────────────────── rule THREE: the second note carries a sign that changes it ─────────────────────────────

SIGN_KEY = "changed_sign"
_ALT = {"#": "#", "sharp": "#", "b": "b", "flat": "b", "##": "##", "double-sharp": "##", "bb": "bb", "double-flat": "bb", "natural": "", "n": ""}
_SHARPS = "FCGDAEB"


def key_alteration(letter: str, fifths: int) -> str:
    """What a key signature makes of a letter: "#", "b" or "" (natural)."""
    if fifths > 0 and letter in _SHARPS[:fifths]:
        return "#"
    return "b" if fifths < 0 and letter in _SHARPS[fifths:] else ""


def slur_by_changed_sign(first: Dict[str, Any], second: Dict[str, Any], never_repeats: bool = True) -> Dict[str, Any]:
    """PURE. `first`: `{"place", "alteration"}` (how it stands: its own sign, one before it in its bar, or the key; None = cannot tell); `second`: `{"place", "own_sign"}` (the
    alteration its OWN printed sign gives, None = it prints none). `{"changes": True, ...}` or `{"refused": word}`. `never_repeats=False` drops that never (a control only)."""
    if first.get("place") is None or first["place"] != second.get("place"):
        return {"refused": "not_on_one_line_or_space"}
    if second.get("own_sign") is None:
        return {"refused": "the_second_note_prints_no_sign"}
    if first.get("alteration") is None:
        return {"refused": "how_the_first_note_stands_is_not_read"}
    if never_repeats and first["alteration"] == second["own_sign"]:
        return {"refused": "the_sign_only_repeats_the_note"}
    return {"changes": True, "from": first["alteration"], "to": second["own_sign"]}


class _Signs:
    """The page's DECIDED signs, keys and clefs, and how a note stands before the curve leaves it."""

    def __init__(self, reads: Dict[str, Any]):
        """`reads`: the decision's own reads (`ownership._arc_neighbour_reads`)."""
        from .record import Outcome
        self.reads, self.of = reads, {}
        for v in reads["signs"]():
            if v.outcome is Outcome.DECIDED and isinstance(v.value, str):
                self.of.setdefault(v.value, set()).add(_ALT.get(str((v.detail or {}).get("alteration"))))
        for v in reads["signs_before"]():          # ROADMAP 2.734: the second sign reader (empty with its switch off); it never speaks where the first gave the note a sign
            if v.outcome is Outcome.DECIDED:
                self.of.setdefault(v.subject.to_key(), set()).add(_ALT.get(str((v.detail or {}).get("alteration"))))

    def own(self, head: Dict[str, Any]) -> Any:
        """The alteration this note's own printed sign gives; None where it prints none, `False` where its signs do not agree or are not read."""
        got = set().union(*[self.of.get(k, set()) for k in head["keys"]])
        return None if not got else (next(iter(got)) if len(got) == 1 and None not in got else False)

    def decided(self, what: str, staff: Any) -> Any:
        from .record import Outcome
        v = self.reads[what](staff)
        return v.value if v is not None and v.outcome is Outcome.DECIDED else None

    def stands(self, head: Dict[str, Any], heads: Sequence[Dict[str, Any]], staff: Any) -> Any:
        """How the note stands: its own sign; else the last sign before it on that line in its bar; else the key's. None = cannot tell."""
        from ..pitch_resolver import _pitch_from_position
        own = self.own(head)
        if own is not None:
            return None if own is False else own
        cell = lambda h: h["keys"][0].split("/")[4]          # noqa: E731
        for h in sorted((h for h in heads if h is not head and cell(h) == cell(head) and h["place"] == head["place"] and h["cx"] < head["cx"]), key=lambda h: -h["cx"]):
            got = self.own(h)
            if got is not None:
                return None if got is False else got
        clef, key = self.decided("clef", staff), self.decided("key", staff)
        name = _pitch_from_position(int(head["place"]), str(clef)) if clef is not None and head["place"] is not None else None
        return None if not name or not isinstance(key, int) else key_alteration(str(name)[0], key)


def _cell_of(h: Dict[str, Any]) -> int:
    return int(h["keys"][0].split("/")[4])


def _first_column(heads: Sequence[Dict[str, Any]], after: float) -> List[Dict[str, Any]]:
    """The heads of the first column whose ink starts right of `after`."""
    right = [h for h in heads if h["x0"] > after]
    if not right:
        return []
    h0 = min(right, key=lambda h: h["x0"])
    return [h for h in right if h is h0 or (h.get("note") and h["note"] == h0.get("note")) or (h["x0"] < h0["x1"] and h["x1"] > h0["x0"])]


def name_changed_signs(ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Any], reads: Dict[str, Any]) -> None:
    """Rule THREE over a page's binding, after every other rule: a REFUSED run whose first note is named and whose next note, on the same line or space, prints a sign that changes it
    is filed with both notes and left to EVALUATE's sounding rule. A piece that picks the curve up on the next system is filed with the same two notes (one curve, written once)."""
    from . import chord_tie_pair as CTP
    from . import record as R
    from .arc_claim import AWAITS_SOUNDING
    ink = CTP._PageInk(ev, page, out, items)
    if not ink.notes:
        return
    signs = _Signs(reads)
    n_staves: Dict[int, Dict[Any, Any]] = {}

    def file(e, first, second, why, extra):
        start = CTP._pick(first["keys"], dict(e, start=(e.get("left") or {}).get("head")), "left")
        stop = CTP._pick(second["keys"], e, "right")
        was = {k: e.pop(k) for k in ("why", "unbound", "kind_unread", "guessed_end", "relation", "start", "stop", "edge", "edge_head", "x_end", "kind_evidence") if k in e}
        e.update(status="abstained", why=AWAITS_SOUNDING, kind_evidence={"start": start, "stop": stop, "crosses_barline": _cell_of(first) != _cell_of(second) or extra.get("break", False),
                                                                         "accidental": "its_own_sign_changes_the_note"})
        e[SIGN_KEY] = dict(why, was=was, **extra)

    for e in out:
        lh = (e.get("left") or {}).get("head")
        if e.get("status") != "abstained" or not e.get("home") or not lh or e.get("edge") == "left" or e.get("why") == AWAITS_SOUNDING:
            continue
        got = ink.dts.get((e.get("row"), e.get("piece")))
        if got is None:
            continue
        r, dt = got
        rd = r.detail or {}
        own = {int(o) for o in ((rd.get("tip_ink") or {}).get("own") or ())}
        home = str(e["home"])
        hs = R.Subject.from_key(home)
        heads = told_apart(ink.heads(home, own), ink.staff_of(home)["boxes"], float(dt["space_page_px"]))
        first = next((h for h in heads if lh in h["keys"]), None)
        if first is None or first["place"] is None:
            continue
        S = ink.staff_of(home)
        if e.get("edge") == "right":
            if any(h["x0"] > first["x1"] for h in heads) or any(b[0] > first["x1"] for b in S["rests"]):
                continue          # another note or a rest of the staff stands after it: whether the curve leaves from this player's last note is not read
            if hs.system not in n_staves:
                nxt = {}
                for v in reads["slots"]():
                    if v.outcome is R.Outcome.DECIDED and v.subject.system == hs.system + 1:
                        nxt.setdefault(v.value, []).append(v.subject)
                n_staves[hs.system] = nxt
            there = n_staves[hs.system].get(signs.decided("slot", hs)) or []
            part = signs.decided("part", R.Subject(R.Kind.DOCUMENT)) or {}
            if len(there) != 1 or part.get("join") != "slot":
                continue          # the same part's staff on the next system of this page is not named
            home2 = there[0].to_key()
            S2 = ink.staff_of(home2)
            heads2 = told_apart(ink.heads(home2, own), S2["boxes"], float(dt["space_page_px"]))
            col = _first_column(heads2, float("-inf"))
            seen = {k for h in heads2 for k in h["keys"]}
            if not col or min(_cell_of(h) for h in heads2) != 0 or any(_cell_of(h) != 0 for h in col):
                continue
            x0 = min(h["x0"] for h in col)
            if any(b[2] < x0 for b in S2["rests"]) or any(b[2] < x0 for k, b in S2["boxes"].items() if k not in seen):
                continue          # a rest, or a head whose ink is not read, before it
            if signs.decided("clef", hs) is None or signs.decided("clef", hs) != signs.decided("clef", there[0]):
                continue
            same = [h for h in col if h["place"] == first["place"]]
            if len(same) != 1:
                continue
            v = slur_by_changed_sign({"place": first["place"], "alteration": signs.stands(first, heads, hs)}, {"place": same[0]["place"], "own_sign": signs.own(same[0])})
            pick = [p for p in out if p.get("status") == "abstained" and p.get("edge") == "left" and p.get("home") == home2]
            mine = [p for p in pick if str(p.get("edge_head")) in same[0]["keys"]]
            if v.get("changes") and pick and not mine and len(pick) >= len(_edges_right(out, home)):
                v = {"refused": "the_piece_on_the_next_system_ends_at_another_note"}
            if not v.get("changes"):
                if v["refused"] == "the_sign_only_repeats_the_note" or "piece" in v["refused"]:
                    e[SIGN_KEY] = v
                continue
            file(e, first, same[0], v, {"break": True, "next_staff": home2})
            for p in mine[:1]:
                p2 = dict(p, left={"head": e["kind_evidence"]["start"]})
                file(p2, first, same[0], v, {"break": True, "picks_up": e.get("row")})
                p.clear()
                p.update(p2)
            continue
        if e.get("edge") or (e.get("right") or {}).get("edge"):
            continue
        tips = ink_tips(rd, dt)
        col = _first_column(heads, first["x1"])
        if not col or {tuple(h["keys"]) for h in column_at(heads, tips[1], float(dt["space_page_px"]))} != {tuple(h["keys"]) for h in col}:
            continue          # the curve's far tip stands at some other note than the next one
        x0 = min(h["x0"] for h in col)
        seen = {k for h in heads for k in h["keys"]}
        if any(first["x1"] < b[0] and b[2] < x0 for b in S["rests"]) or any(first["x1"] < b[0] and b[2] < x0 for k, b in S["boxes"].items() if k not in seen):
            continue
        same = [h for h in col if h["place"] == first["place"]]
        if len(same) != 1:
            continue
        v = slur_by_changed_sign({"place": first["place"], "alteration": signs.stands(first, heads, hs)}, {"place": same[0]["place"], "own_sign": signs.own(same[0])})
        if v.get("changes"):
            file(e, first, same[0], v, {})
        elif v["refused"] == "the_sign_only_repeats_the_note":
            e[SIGN_KEY] = v


def _edges_right(out: Sequence[Dict[str, Any]], home: str) -> List[Dict[str, Any]]:
    return [e for e in out if e.get("status") == "abstained" and e.get("edge") == "right" and e.get("home") == home]
