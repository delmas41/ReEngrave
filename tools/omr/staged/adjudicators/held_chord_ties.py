"""ROADMAP 2.672 -- the other note of a held chord on one stem is tied too (STAGED ADJUDICATE; switch `OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH`, default
ON, landed 2026-12-26: files nothing with the switch at 0).

The rule, Sean's words, the nevers and where each value is read are `held_chord_ties`'s docstring. This module reads, for each plain tie the arc
binding wrote on a page, the two chords it joins: each witness note's one chord mate on ITS STEM (read from the stem's ink), the four heads' lines
or spaces, and what stands between the chords; and files one verdict per page. It never rewrites the binding's verdict (its own quantity).
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from ..adjudicate import Checkable, Evidence, Mode, Ruling, decision
from .. import record as R
from ..record import Kind, Outcome, Q, Scope


def _decided(v: Any) -> bool:
    return v is not None and v.outcome is Outcome.DECIDED


class _Page:
    """What one page's decision reads, each asked once (the cell stroke map is the dear one)."""

    def __init__(self, ev: Evidence):
        self.ev = ev
        self.views: Dict[str, List[Any]] = {}
        self.heads: Dict[str, List[Any]] = {}          # cell key -> kept head GLYPH_BOX rows
        self.rests: Dict[str, List[List[float]]] = {}   # staff key -> kept rest page boxes
        self.joins: Dict[str, Dict[str, Any]] = {}
        self.places: Dict[str, Tuple[Optional[int], str]] = {}
        self.place_src: Dict[str, Dict[str, bool]] = {}

    # -- heads ----------------------------------------------------------------------------------------------------------------------------
    def kept_heads(self, cell: Any) -> List[Any]:
        k = cell.to_key()
        if k not in self.heads:
            from . import rhythm as _R
            out = []
            for r in _R._heads_in(self.ev, cell):
                nv = self.ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
                # a head is kept unless it was DECIDED not a notehead (the exporter writes an undecided head; so does this rule's mate)
                if not (_decided(nv) and nv.value is True) and (r.detail or {}).get("bbox_page_px"):
                    out.append(r)
            self.heads[k] = out
        return self.heads[k]

    def row_of(self, key: str) -> Optional[Any]:
        sub = R.Subject.from_key(key)
        for r in self.kept_heads(sub.at(Kind.CELL)):
            if r.subject.to_key() == key:
                return r
        return None

    def owned_here(self, row: Any) -> bool:
        """The head's decided owner, where one was decided, is the staff it was boxed on (a head owned by another staff is that staff's note)."""
        ov = self.ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
        if not _decided(ov) or not isinstance(ov.value, str):
            return True
        return ov.value == row.subject.at(Kind.STAFF).to_key()

    # -- the stem, from ink first ---------------------------------------------------------------------------------------------------------
    def ink_join(self, row: Any) -> Dict[str, Any]:
        key = row.subject.to_key()
        if key in self.joins:
            return self.joins[key]
        from .. import stem_ink_join as SIJ
        from . import stem_value as SV
        cell = row.subject.at(Kind.CELL)
        ck = cell.to_key()
        if ck not in self.views:
            self.views[ck] = SV._ink_join_views(self.ev, cell)
        views = self.views[ck]
        head = SV._head_xywh(row.value)
        got: Dict[str, Any]
        if not views or head is None:
            # why there is no stroke map: the cell has no stroke rows, or its strokes have no decided owner (the refusal names which)
            strokes = self.ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)
            owner = self.ev.verdict(Q.STROKE_OWNER, subject=cell)
            got = {"state": "refused", "why": "no_stroke_map",
                   "map": "no_head_box" if head is None else ("no_stroke_rows" if not strokes else
                                                               ("no_stroke_owner" if not _decided(owner) else "no_owned_stroke"))}
        else:
            dirv = self.ev.verdict(Q.STEM_DIRECTION, subject=row.subject)
            side = dirv.value if (_decided(dirv) and dirv.value in ("up", "down")) else None
            others = [SV._head_xywh(r.value) for r in self.kept_heads(cell) if r.subject != row.subject]
            got = dict(SIJ.join(views, head, side, [b for b in others if b is not None]), head_h=head[3], side=side)
        self.joins[key] = got
        return got

    def box_stem(self, row: Any) -> Tuple[Optional[str], str]:
        v = self.ev.verdict(Q.HEAD_STEM, subject=row.subject)
        if v is None:
            return None, "no_verdict"
        return (str(v.value) if _decided(v) and v.value else None), str(v.reason)

    def one_stem(self, a: Any, b: Any, ink_only: bool = False) -> Tuple[Optional[bool], Dict[str, Any]]:
        """`(True | False | None, evidence)`: are heads `a` and `b` on ONE stem. Ink first: both heads joined by their ink -- one stem when the
        strokes are one stem (`held_chord_ties.same_stem`), two when they are not; a head whose ink names two stems, or a stem that only comes
        near, says no. Only where the ink join finds no stroke for a head (the cell has no stroke map, or no stroke at the head) is the record's
        box verdict asked (`how` = box). None: neither can say."""
        from .. import held_chord_ties as H
        from .. import stem_ink_join as SIJ
        ja, jb = self.ink_join(a), self.ink_join(b)
        ba, bb = self.box_stem(a), self.box_stem(b)
        ev_ = {"box": [list(ba), list(bb)],
               "ink": [ja.get("why") or ja.get("how"), jb.get("why") or jb.get("how")]}
        if ja.get("state") == "joined" and jb.get("state") == "joined":
            sa, sb = ja["stroke"], jb["stroke"]
            ev_.update(how="ink", strokes=[sa.ordinal, sb.ordinal], sides=[ja.get("side"), jb.get("side")])
            if ja.get("side") and jb.get("side") and ja["side"] != jb["side"]:
                return False, dict(ev_, why="two_directions")
            return H.same_stem(sa, sb, max(float(ja.get("head_h") or 0), float(jb.get("head_h") or 0))), ev_
        no_stroke = ("no_stroke_map", SIJ.REFUSE_NONE)
        if any(j.get("state") != "joined" and j.get("why") not in no_stroke for j in (ja, jb)):
            # the ink reader REFUSED at a head (two stem strokes near it, or stem ink only near it): it cannot tell, so neither can we --
            # never "two stems", never the box's answer instead (a box overlap is not read where the ink was looked at and could not tell)
            ev_["how"] = "ink"
            return None, dict(ev_, why="ink_refuses")
        if ink_only:
            # ROADMAP 2.697 rule ONE (rule 4.9: ink or abstain): where the ink join finds no stroke at a head, the box verdict is NOT asked
            ev_["how"] = "ink"
            return None, dict(ev_, why="stem_not_read_by_ink")
        # the ink found no stroke at one head or both: the record's box verdict answers, and the entry says so
        ev_["how"] = "box"
        if ba[0] and bb[0]:
            return ba[0] == bb[0], ev_
        if (ba[0] or bb[0]) and "no_stem" in (ba[1], bb[1]):
            return False, ev_          # one head on a stem, the other on none by box and by ink: not one stem
        return None, ev_

    # -- one head, several boxes ----------------------------------------------------------------------------------------------------------
    def group(self, row: Any) -> Optional[str]:
        rows = self.ev.rows(Q.MARK_GROUP, subject=row.subject)
        return str(rows[-1].value) if rows else None

    def same_head(self, a: Any, b: Any) -> bool:
        """One printed head read by two boxes: the record's own `Q.MARK_GROUP` (2.58b), or two kept head boxes over one ink (each covers half the
        smaller box or more). Such boxes are one note of a chord, never two."""
        ga, gb = self.group(a), self.group(b)
        if ga is not None and ga == gb:
            return True
        x0, y0, x1, y1 = (float(v) for v in a.detail["bbox_page_px"])
        u0, v0, u1, v1 = (float(v) for v in b.detail["bbox_page_px"])
        iw, ih = min(x1, u1) - max(x0, u0), min(y1, v1) - max(y0, v0)
        if iw <= 0 or ih <= 0:
            return False
        small = min((x1 - x0) * (y1 - y0), (u1 - u0) * (v1 - v0))
        if small > 0 and iw * ih >= 0.5 * small:
            return True
        # two touching boxes that read ONE line or space are one head: a stem never carries two heads on one line or space
        pa, pb = self.place(a)[0], self.place(b)[0]
        return pa is not None and pa == pb

    # -- places ---------------------------------------------------------------------------------------------------------------------------
    def place(self, row: Any) -> Tuple[Optional[int], str]:
        key = row.subject.to_key()
        if key not in self.places:
            from . import ownership as OW
            self.places[key] = (None, "place_guessed") if OW._guessed_steps(self.ev, row) else tuple(OW._head_step(self.ev, row))
            # what the head's place could be read from, so the entry says ink or box for it (rule 4.9): the head's own ink reading, the
            # half-note place along its stem, the far head's ledger place, and the box's raw position
            sub = row.subject
            self.place_src[key] = {
                "ink": bool(self.ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=sub)),
                "half_note_along_stem": _decided(self.ev.verdict(Q.HALF_NOTE_HEAD_PLACE, subject=sub)),
                "far_head_ledgers": _decided(self.ev.verdict(Q.NOTEHEAD_POSITION, subject=sub)),
                "box": bool(self.ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=sub)),
            }
        return self.places[key]

    # -- what stands between --------------------------------------------------------------------------------------------------------------
    def staff_rests(self, staff: Any) -> List[List[float]]:
        k = staff.to_key()
        if k not in self.rests:
            out = []
            for r in self.ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
                d = r.detail or {}
                if d.get("category") != "rest" or not d.get("bbox_page_px"):
                    continue
                nv = self.ev.verdict(Q.REST_IS_NOT_A_REST, subject=r.subject)
                if _decided(nv) and nv.value is True:
                    continue
                out.append([float(v) for v in d["bbox_page_px"]])
            self.rests[k] = out
        return self.rests[k]

    def between(self, chord_a: List[Any], chord_b: List[Any]) -> List[str]:
        """Every kept head or rest of the staff standing in time between the two chords (page x between chord A's right edge and chord B's left
        edge), in the cells from A's to B's."""
        x0 = max(float(r.detail["bbox_page_px"][2]) for r in chord_a)
        x1 = min(float(r.detail["bbox_page_px"][0]) for r in chord_b)
        sa, sb = chord_a[0].subject, chord_b[0].subject
        mine = {r.subject.to_key() for r in chord_a + chord_b}
        out = []
        both = chord_a + chord_b
        for c in range(int(sa.cell or 0), int(sb.cell or 0) + 1):
            cell = R.Subject(Kind.CELL, sa.page, sa.system, sa.staff, c)
            for r in self.kept_heads(cell):
                b = r.detail["bbox_page_px"]
                cx = (float(b[0]) + float(b[2])) / 2.0
                if r.subject.to_key() not in mine and x0 < cx < x1 and not any(self.same_head(r, x) for x in both):
                    out.append(r.subject.to_key())
        for b in self.staff_rests(sa.at(Kind.STAFF)):
            cx = (b[0] + b[2]) / 2.0
            if x0 < cx < x1:
                out.append("rest@%d" % int(cx))
        return out


def _mates(P: _Page, row: Any) -> List[Any]:
    """The kept heads of the cell near enough to be on `row`'s stem (where to look only: the stem decides)."""
    from .. import held_chord_ties as H
    b = row.detail["bbox_page_px"]
    w = float(b[2]) - float(b[0])
    cx = (float(b[0]) + float(b[2])) / 2.0
    out = []
    for r in P.kept_heads(row.subject.at(Kind.CELL)):
        if r.subject == row.subject:
            continue
        rb = r.detail["bbox_page_px"]
        if abs((float(rb[0]) + float(rb[2])) / 2.0 - cx) <= H.MATE_WINDOW_HEAD_WIDTHS * w:
            out.append(r)
    return out


def _chord_mate(P: _Page, row: Any, ink_only: bool = False) -> Tuple[Optional[List[Any]], str, Dict[str, Any]]:
    """`row`'s ONE other head on its stem -- every box of that head (a head boxed twice is one head) -- or None with the refusal word. A stem
    holding three heads or more is not a two-note chord. Boxes of `row`'s own head are not its mate."""
    heads: List[List[Any]] = []
    unsure, ev_ = [], {}
    own = P.place(row)[0]
    for m in _mates(P, row):
        if P.same_head(row, m):
            continue
        # a stem never carries two heads on one line or space: a box beside `row` that reads `row`'s own line or space is `row` boxed
        # again or a stray, never its chord mate (and a unison of two players is one head on two stems, not a chord on one)
        if own is not None and P.place(m)[0] == own:
            continue
        same, e = P.one_stem(row, m, True) if ink_only else P.one_stem(row, m)
        ev_[m.subject.to_key()] = dict(e, one_stem=same)
        if same is True:
            for h in heads:
                if any(P.same_head(m, x) for x in h):
                    h.append(m)
                    break
            else:
                heads.append([m])
        elif same is None:
            unsure.append(m)
    unsure = [m for m in unsure if not any(P.same_head(m, x) for h in heads for x in h)]
    if len(heads) == 1 and not unsure:
        return heads[0], "", ev_
    if len(heads) > 1:
        return None, "more_than_two_heads_on_the_stem", ev_
    if unsure:
        return None, "stem_not_read", ev_
    if any(e.get("one_stem") is False for e in ev_.values()):
        return None, "two_stems", ev_
    return None, "no_second_head_on_the_stem", ev_


@decision(
    quantity=Q.HELD_CHORD_TIE,
    checkable=Checkable.MIXED,
    checked_by=(
        "Sean's bar truth: his held two-note chords on one stem are tied on both notes or on neither (Trace DE round 3: 145 / 0 / 271)",
        "the tie it writes is checkable at the file: its two notes are written at one pitch, or it is not written",
    ),
    implicates=(Q.HELD_CHORD_TIE,),
    composed_from=(Q.PAGE_ARC_BINDING, Q.HEAD_STEM, Q.STROKE, Q.NOTEHEAD_STAFF_POSITION),
    scope=Kind.PAGE,
    wants=(Q.PAGE_ARC_BINDING, Q.TIE_PAIR, Q.GLYPH_BOX, Q.GLYPH_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST,
           Q.STROKE, Q.STROKE_OWNER, Q.STEM_DIRECTION, Q.HEAD_STEM,
           Q.NOTEHEAD_POSITION, Q.HALF_NOTE_HEAD_PLACE, Q.NOTEHEAD_STAFF_POSITION_INK, Q.NOTEHEAD_STAFF_POSITION,
           Q.ACCIDENTAL_OWNER, Q.SIGN_BEFORE_NOTE, Q.MARK_GROUP),
    subjects_from=Q.PAGE_ARC,
    reasons=("held_chord_ties_guessed", "no_held_chord_tie_to_add", "no_plain_tie"),
    mode=Mode.ADDITIVE,
)
def adjudicate_held_chord_tie(ev: Evidence) -> Ruling:
    """ONE verdict per page, AFTER `Q.PAGE_ARC_BINDING` and `Q.HEAD_STEM`: for each plain tie the binding wrote, the chord it starts on and the chord
    it stops on, each read as the witness note and its one mate ON ITS STEM; where both chords are two notes on one stem, on the same two lines or
    spaces, nothing stands between them, and the mates are not tied and the second mate prints no sign of its own: the mates' tie, GUESSED. `value`
    = `{"chords": n, "guessed": n}`; `detail["ties"]` one entry per plain tie that starts on a chord (see `Q.HELD_CHORD_TIE`)."""
    from .. import held_chord_ties as H
    page = ev.subject
    bv = ev.verdict(Q.PAGE_ARC_BINDING, subject=page)
    runs = list(((bv.detail or {}).get("runs") or ())) if _decided(bv) else []
    ties_written = [r for r in runs if r.get("status") == "written" and r.get("kind") == "tie" and r.get("start") and r.get("stop")
                    and str(r["start"]) != str(r["stop"])]
    if not ties_written:
        return Ruling(value={"chords": 0, "guessed": 0}, reason="no_plain_tie", detail={"ties": []})
    # every note a tie already starts or stops on: the binding's written ties (plain or guessed) and the record's decided tie pairs
    starts, stops = set(), set()
    for r in ties_written:
        starts.add(str(r["start"]))
        stops.add(str(r["stop"]))
    for v in ev.verdicts(Q.TIE_PAIR, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        if _decided(v) and isinstance(v.value, dict):
            starts.add(str(v.value.get("start")))
            stops.add(str(v.value.get("stop")))
    signed = set()          # notes a sign is given to: the sign's decided owner, or the sign read before the note
    for v in ev.verdicts(Q.ACCIDENTAL_OWNER, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        if _decided(v) and isinstance(v.value, str):
            signed.add(v.value)
    for v in ev.verdicts(Q.SIGN_BEFORE_NOTE, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        if v.outcome in (Outcome.DECIDED, Outcome.NARROWED):
            signed.add(v.subject.to_key())
    P = _Page(ev)
    # READ FIRST, THEN DECIDE: every piece of evidence the chords need is read here, once, into the page's cache -- the kept heads of each
    # cell from the first chord's to the second's, the staff's rests, and for every kept head its mark group, its place, its stem by the ink
    # and by the box. The logic below reads only that cache.
    for r in ties_written:
        a_, b_ = R.Subject.from_key(str(r["start"])), R.Subject.from_key(str(r["stop"]))
        if a_.at(Kind.STAFF) != b_.at(Kind.STAFF):
            continue
        P.staff_rests(a_.at(Kind.STAFF))
        for c in range(int(a_.cell or 0), int(b_.cell or 0) + 1):
            for h in P.kept_heads(R.Subject(Kind.CELL, a_.page, a_.system, a_.staff, c)):
                P.group(h)
                P.place(h)
                P.ink_join(h)
                P.box_stem(h)
    out: List[Dict[str, Any]] = []
    made = set()
    from .. import chord_tie_pair as CTP
    if CTP.two_enabled():
        # ROADMAP 2.697 rule TWO (built OFF): each run the page binding wrote as a tie because two curves, one over the top notes and one under
        # the bottom notes, run between two neighbouring two-note chords (`chord_tie_pair.read_pairs`, the run's `chord_pair_tie`) is GUESSED --
        # its entry here is what EXPORT's one reader draws blue. The run itself is the tie: nothing is added to the file by this entry.
        for r in runs:
            cp = r.get(CTP.RUN_KEY)
            if cp and r.get("status") == "written" and r.get("start") and r.get("stop"):
                out.append({"witness": {"run": r.get("row"), "partner": cp.get("partner"), "rule": CTP.RULE_TWO, "how": cp.get("how"),
                                        "level_steps": cp.get("level_steps"), "places": cp.get("places")},
                            "fails": [], "rule": CTP.RULE_TWO, "start": str(r["start"]), "stop": str(r["stop"]), "status": H.GUESSED})
                made.add((str(r["start"]), str(r["stop"])))
    for r in (ties_written if H.enabled() else ()):
        e = _held_chord(P, r, starts, stops, signed)
        out.append(e)
        # each never is asked of every chord (`fails`, in the order below); the first is the entry's status
        if not e["fails"]:
            if (e["start"], e["stop"]) in made:
                e["fails"] = ["named_by_another_witness"]
            else:
                made.add((e["start"], e["stop"]))
        e["status"] = e["fails"][0] if e["fails"] else H.GUESSED
    if CTP.one_enabled():
        # ROADMAP 2.697 rule ONE (built OFF), after 2.672's own entries: the same witness ties, asked without 2.672's three demands
        file_pairs, file_starts, file_stops = _ties_the_file_writes(ev, page, runs)
        for r in ties_written:
            e = _tied_chord_one(P, r, file_pairs, file_starts, file_stops, signed)
            if not e["fails"] and (e["start"], e["stop"]) in made:
                continue          # 2.672 or rule TWO already named this very tie: one entry, theirs
            out.append(e)
            if not e["fails"]:
                made.add((e["start"], e["stop"]))
            e["status"] = e["fails"][0] if e["fails"] else H.GUESSED
    n = sum(1 for e in out if e.get("status") == H.GUESSED)
    value = {"chords": sum(1 for e in out if "start" in e), "guessed": n}
    if n:
        return Ruling(value=value, reason="held_chord_ties_guessed", detail={"ties": out})
    return Ruling(value=value, reason="no_held_chord_tie_to_add", detail={"ties": out})


def _already_tied(g2: List[Any], h2: List[Any], starts: set, stops: set) -> bool:
    """NEVER onto a note that already has a tie: a box of the first mate starts one, or a box of the second mate stops one."""
    return any(x.subject.to_key() in starts for x in g2) or any(x.subject.to_key() in stops for x in h2)


def _prints_its_own_sign(h2: List[Any], signed: set) -> bool:
    """NEVER where the second note carries its own accidental sign (a sign owned by it, or read before it)."""
    return any(x.subject.to_key() in signed for x in h2)


def _held_chord(P: _Page, r: Dict[str, Any], starts: set, stops: set, signed: set) -> Dict[str, Any]:
    """One written tie of the binding, read as the witness of a held chord: the entry with every never that holds against it in `fails`
    (empty: the mates' tie is GUESSED). The chord mates must be found before the later nevers can be asked; each later never is asked of every
    chord whose mates were found, so a chord stopped by one is counted under each."""
    from .. import held_chord_ties as H
    s1k, t1k = str(r["start"]), str(r["stop"])
    e: Dict[str, Any] = {"witness": {"run": r.get("row"), "start": s1k, "stop": t1k}, "fails": []}
    fails = e["fails"]
    if not H.plain_tie(r):
        fails.append("witness_tie_not_plain")          # NEVER from a tie we only guessed (blue) or whose kind is unread
    s1, t1 = P.row_of(s1k), P.row_of(t1k)
    if s1 is None or t1 is None:
        fails.append("witness_note_not_kept")
        return e
    if s1.subject.at(Kind.STAFF) != t1.subject.at(Kind.STAFF):
        fails.append("witness_across_staves")
        return e
    g2, why_a, eva = _chord_mate(P, s1)
    h2, why_b, evb = _chord_mate(P, t1)
    e["stem"] = {"first": eva, "second": evb}
    if g2 is None:
        fails.append("first_chord_" + why_a)            # NEVER on two stems, a stemless chord, three heads on a stem
    if h2 is None:
        fails.append("second_chord_" + why_b)
    if g2 is None or h2 is None:
        return e
    if not all(P.owned_here(x) for x in [s1, t1] + g2 + h2):
        fails.append("a_head_owned_by_another_staff")
    p_s1, p_t1 = P.place(s1), P.place(t1)
    ps2 = [(x, P.place(x)) for x in g2]
    pt2 = [(x, P.place(x)) for x in h2]
    e["place_sources"] = {x.subject.to_key(): P.place_src.get(x.subject.to_key()) for x in [s1, t1] + g2 + h2}
    e["places"] = {"witness": [list(p_s1), list(p_t1)], "first_mate": {x.subject.to_key(): list(p) for x, p in ps2},
                   "second_mate": {x.subject.to_key(): list(p) for x, p in pt2}}
    # the mate's line or space: the one place a box of the first mate and a box of the second mate share (a head boxed twice may read two
    # places; one shared place is the held note, none or two say nothing)
    shared = sorted({p[0] for _x, p in ps2 if p[0] is not None} & {p[0] for _x, p in pt2 if p[0] is not None})
    if p_s1[0] is None or p_t1[0] is None or all(p[0] is None for _x, p in ps2) or all(p[0] is None for _x, p in pt2):
        fails.append("a_place_not_read")
    elif p_s1[0] != p_t1[0] or len(shared) != 1:
        fails.append("not_the_same_two_lines_or_spaces")    # NEVER where the two chords are not on the same two lines or spaces
    elif shared[0] == p_s1[0]:
        fails.append("a_unison_not_two_lines_or_spaces")    # one head with two stems is not a two-note chord on one stem
    if len(shared) == 1:
        s2 = next(x for x, p in ps2 if p[0] == shared[0])
        t2 = next(x for x, p in pt2 if p[0] == shared[0])
    else:
        s2, t2 = g2[0], h2[0]
    e.update(start=s2.subject.to_key(), stop=t2.subject.to_key())
    btw = P.between([s1] + g2, [t1] + h2)
    if btw:
        fails.append("something_stands_between")             # NEVER across a rest or another note between the two chords
        e["between"] = btw[:6]
    if _already_tied(g2, h2, starts, stops):
        fails.append("the_other_note_already_tied")          # NEVER onto a note that already has a tie
    if _prints_its_own_sign(h2, signed):
        fails.append("second_note_prints_its_own_sign")      # NEVER where the second note carries its own sign
    return e


def _ties_the_file_writes(ev: Evidence, page: Any, runs: List[Dict[str, Any]]) -> Tuple[set, set, set]:
    """ROADMAP 2.697 rule ONE: `(pairs, starts, stops)` of the ties the FILE will write on this page, as EXPORT's one reader composes them
    (`export._arc_reading`): every tie run the page binding wrote, and each decided `Q.TIE_PAIR` of the old reader whose arc box the binding does
    NOT replace (`page_arc_bind.plan_of`'s `replaced`: a box that witnesses a run the binding wrote or holds with its kind unread writes nothing).
    2.672 counted every decided `Q.TIE_PAIR` as "already tied"; where the binding's run on that curve is kind-unread the old pair is retired and
    the tie is in no file (Litolff page 2 Horns 53 C5) -- the three refusals Trace DP could not explain."""
    from .. import page_arc_bind as PB
    replaced = PB.plan_of([{"runs": runs}])["replaced"]
    pairs = set()
    for r in runs:
        if r.get("status") == "written" and r.get("kind") == "tie" and r.get("start") and r.get("stop"):
            pairs.add((str(r["start"]), str(r["stop"])))
    for v in ev.verdicts(Q.TIE_PAIR, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        if _decided(v) and isinstance(v.value, dict) and v.subject.to_key() not in replaced and v.value.get("start") and v.value.get("stop"):
            pairs.add((str(v.value["start"]), str(v.value["stop"])))
    return pairs, {a for a, _b in pairs}, {b for _a, b in pairs}


def _tied_chord_one(P: _Page, r: Dict[str, Any], file_pairs: set, file_starts: set, file_stops: set, signed: set) -> Dict[str, Any]:
    """ROADMAP 2.697 RULE ONE (`chord_tie_pair`'s docstring; switch `OMR_CHORD_TWO_TIES_READ_AS_A_PAIR`, built OFF): on one stem, when one note of a
    two-note chord is tied into the very next two-note chord, the other note is tied too -- GUESSED. NEVER across two stems; NEVER when the next
    event is not that chord. One plain tie of the binding is the witness; the entry carries every never that holds against it in `fails`.

    WHAT IT ASKS DIFFERENTLY FROM 2.672 (`_held_chord`), each demand that starved it (Trace DP: 17 + 8 + 5 of 67 lost):
      * the stem is read from INK or the rule abstains (`stem_not_read`): the box verdict is never asked (2.672 fell back to it);
      * the four heads' lines or spaces are NOT asked again here -- "held" is checked where it can be, at the file: EXPORT writes the tie only
        where the two notes it joins are written at one pitch (`held_chord_tie_pitches_differ` otherwise, counted, nothing changed);
      * "already tied" is asked of the ties the FILE writes (`_ties_the_file_writes`), not of every old pairing: the very pair already written
        (`the_other_note_already_tied`), or either note tied to another note (`the_other_note_tied_elsewhere`: never a second tie on a note).
    Kept: a plain witness, both chords two heads on one stem, nothing standing between them (the very next event), the second note printing no
    sign of its own, every head owned by this staff."""
    from .. import chord_tie_pair as CTP
    from .. import held_chord_ties as H
    s1k, t1k = str(r["start"]), str(r["stop"])
    e: Dict[str, Any] = {"witness": {"run": r.get("row"), "start": s1k, "stop": t1k}, "fails": [], "rule": CTP.RULE_ONE}
    fails = e["fails"]
    if not H.plain_tie(r):
        fails.append("witness_tie_not_plain")          # NEVER from a tie we only guessed (blue), rule TWO's included
    s1, t1 = P.row_of(s1k), P.row_of(t1k)
    if s1 is None or t1 is None:
        fails.append("witness_note_not_kept")
        return e
    if s1.subject.at(Kind.STAFF) != t1.subject.at(Kind.STAFF):
        fails.append("witness_across_staves")
        return e
    g2, why_a, eva = _chord_mate(P, s1, ink_only=True)
    h2, why_b, evb = _chord_mate(P, t1, ink_only=True)
    e["stem"] = {"first": eva, "second": evb}
    if g2 is None:
        fails.append("first_chord_" + why_a)            # NEVER across two stems; a stem the ink does not read is not read
    if h2 is None:
        fails.append("second_chord_" + why_b)
    if g2 is None or h2 is None:
        return e
    if not all(P.owned_here(x) for x in [s1, t1] + g2 + h2):
        fails.append("a_head_owned_by_another_staff")
    # which box of each mate: the one place a box of each shares where their places are read (a head boxed twice), else the first box
    ps2 = {x.subject.to_key(): P.place(x)[0] for x in g2}
    pt2 = {x.subject.to_key(): P.place(x)[0] for x in h2}
    shared = sorted({p for p in ps2.values() if p is not None} & {p for p in pt2.values() if p is not None})
    s2k = next((k for k in sorted(ps2) if shared and ps2[k] == shared[0]), sorted(ps2)[0])
    t2k = next((k for k in sorted(pt2) if shared and pt2[k] == shared[0]), sorted(pt2)[0])
    e.update(start=s2k, stop=t2k, places={"first_mate": ps2, "second_mate": pt2})
    btw = P.between([s1] + g2, [t1] + h2)
    if btw:
        fails.append("something_stands_between")             # NEVER when the next event is not that chord
        e["between"] = btw[:6]
    gk, hk = set(ps2), set(pt2)
    if any((a, b) in file_pairs for a in gk for b in hk):
        fails.append("the_other_note_already_tied")
    elif gk & file_starts or hk & file_stops:
        fails.append("the_other_note_tied_elsewhere")        # NEVER a second tie on a note; never a written tie moved
    if _prints_its_own_sign(h2, signed):
        fails.append("second_note_prints_its_own_sign")
    return e
