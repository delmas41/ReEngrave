"""A far head's staff position -- ROADMAP 2.56.

A notehead outside its staff's first space ALWAYS has ledger lines toward its
own staff (Sean, 2026-09-29: *"there is no such thing as a far note with no
ledger line"*), so its position is not the geometry's extrapolation of the
staff grid -- it is counted off the printed ledgers. `gather.gather_far_head_
ledger_positions` files that reading (`Q.FAR_HEAD_LEDGER_POSITION`, under its
own reader, as a second witness beside the geometry row); this decision turns
it into the head's position.

## Stage

ADJUDICATE: the answer is the one reader's own, so the decision adds no
geometry. It reads the ledger row and names the head's position; where the
reader could not say, it ABSTAINS -- the geometry position is NOT substituted
for a head that needed a ledger read (CLAUDE.md §2 rule 8). The geometry
position the reader saw rides on its own row (`geometry_position`) and is
copied to `detail`, so the verdict says whether the two witnesses agree.

Only far heads are in the domain (`subjects_from` is the ledger row, which
GATHER files on far heads alone). `restate_pitch` (EVALUATE) reads this
verdict ahead of the geometry row where one is DECIDED.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from ..adjudicate import Evidence, Mode, Ruling, decision
from ..record import ABSTAIN, Kind, Q, Scope

#: ROADMAP 2.635 (A) (flag `OMR_OFF_STAFF_BY_THE_NOTES_OWN_INK`, landed ON 2026-12-24): the reason a head's place carries where its OWN INK said whether it
#: stands on the first ledger line or in the first space (`Q.OFF_STAFF_BY_OWN_INK`); the place is written as a ledger reading is (plain)
OWN_INK_FIRST_LEDGER = "off_staff_by_the_notes_own_ink"


@decision(
    quantity=Q.NOTEHEAD_POSITION,
    scope=Kind.GLYPH,
    # ROADMAP 2.685 (switch `OMR_FAR_CHORD_STEM_WALK`, ON since landing run 11, 2026-12-27): the walk along a far chord's stem, and -- for the column's other boxes --
    # whether each is a head at all and the place the readers give it (read only with the switch on)
    wants=(Q.FAR_HEAD_LEDGER_POSITION, Q.OFF_STAFF_BY_OWN_INK, Q.FAR_CHORD_STEM_WALK, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
           Q.NOTEHEAD_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION_INK,
           # ROADMAP 2.752 (switch `OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS`, default ON 2027-01-01): the notes of this staff printed like it, and whose note each box is
           # (both read only with the switch on)
           Q.SAME_PRINT, Q.GLYPH_OWNER),
    # ROADMAP 2.635 (A): a head the box put in the first space whose own ink puts it on ledger 1 is in the domain by its fact row (filed
    # only ON, and only for that answer); unset, no such row exists and the domain is exactly today's
    subjects_from=(Q.FAR_HEAD_LEDGER_POSITION, Q.OFF_STAFF_BY_OWN_INK),
    reasons=("ledger_position", "off_staff_by_the_notes_own_ink", ABSTAIN.LEDGER_NOT_READ, ABSTAIN.NO_PAGE_SHAPE,
             ABSTAIN.NO_STAFF_GEOMETRY, ABSTAIN.NO_MASK, "far_chord_stem_walk_contests", "same_print_contests"),
    mode=Mode.ADDITIVE,
    composed_from=(Q.FAR_HEAD_LEDGER_POSITION, Q.OFF_STAFF_BY_OWN_INK),
)
def adjudicate_notehead_position(ev: Evidence) -> Ruling:
    """Where does this far head sit, counted off its printed ledgers?

    ROADMAP 2.635 (A), unless `OMR_OFF_STAFF_BY_THE_NOTES_OWN_INK` is switched off (0): a note at the staff's edge is on the first ledger line when a
    short line runs through its head and shows past it, in the first space when no such line is there -- read from the note's own ink
    (`Q.OFF_STAFF_BY_OWN_INK`, GATHER), never from the middle of its box. Where that reading speaks, the place follows it (a first-space
    note is no longer left to the ledger count's refusal; a ledger-1 note the box put in the first space is placed on its line); where it
    is silent or absent, the code below runs exactly as it always has.

    ROADMAP 2.685, only with `OMR_FAR_CHORD_STEM_WALK` on: the walk along the chord's stem (`Q.FAR_CHORD_STEM_WALK`) is heard as a second
    witness beside the ledger count (`far_chord_stem_walk.rule`: two written heads on one stem beyond the staff, the walk putting them a
    third apart and agreeing with the readers on the other head only). Where it contests this head the verdict is NARROWED -- the walk's
    place first, the readers' place beside it -- and EVALUATE / INFER write it GUESSED (blue). The two witnesses come off one raster and
    count once ([4.7]); where they agree, or the walk is silent, the ruling below stands untouched (rule 8).

    ROADMAP 2.752, only with `OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS` on, heard LAST and only where the walk did not contest: the notes of the same
    staff printed exactly like this one (`Q.SAME_PRINT`; `same_print.rule` holds the rule and its nevers). Where their own ledger lines say
    another place the verdict is NARROWED -- theirs first, this head's second -- and INFER writes it GUESSED (blue)."""
    base = _base_ruling(ev)
    from .. import far_chord_stem_walk as _FW
    if _FW.enabled():
        walked = _walk_contests(ev, base)
        if walked is not None:
            return walked
    from .. import same_print as _SP
    if _SP.enabled():
        alike = _same_print_contests(ev, base)
        if alike is not None:
            return alike
    return base


def _base_ruling(ev: Evidence) -> Ruling:
    """the far head's place as the ledger count (and 2.635 A's own-ink read at the staff's edge) gives it -- the ruling before ROADMAP 2.685"""
    own = _own_ink_first_ledger(ev)
    if own is not None:
        return own
    rows = ev.rows(Q.FAR_HEAD_LEDGER_POSITION)
    if rows:
        row = rows[-1]
        detail = row.detail or {}
        pos = int(round(float(row.value)))
        geo = detail.get("geometry_position")
        return Ruling(value=pos, reason="ledger_position", used=(row.id,),
                      detail=dict(
                          geometry_position=geo,
                          agrees_with_geometry=(None if geo is None
                                                else int(geo) == pos),
                          ledger_reason=detail.get("ledger_reason"),
                          box_source=detail.get("box_source"),
                          shape_source=detail.get("shape_source")))
    refusals = ev.refusals(Q.FAR_HEAD_LEDGER_POSITION)
    if refusals:
        why = (refusals[-1].detail or {}).get("ledger_reason")
        reason = refusals[-1].reason
        if reason == ABSTAIN.NO_PAGE_SHAPE:
            return Ruling.abstain(ABSTAIN.NO_PAGE_SHAPE, ledger_reason=why)
        if reason == ABSTAIN.NO_STAFF_GEOMETRY:
            return Ruling.abstain(ABSTAIN.NO_STAFF_GEOMETRY, ledger_reason=why)
        if reason == ABSTAIN.NO_MASK:
            return Ruling.abstain(ABSTAIN.NO_MASK, ledger_reason=why)
        return Ruling.abstain(ABSTAIN.LEDGER_NOT_READ, ledger_reason=why)
    return Ruling.abstain(ABSTAIN.LEDGER_NOT_READ)


def _own_ink_first_ledger(ev: Evidence) -> Optional[Ruling]:
    """ROADMAP 2.635 (A): the place the head's own ink names at the staff's edge (ledger 1 or the first space), or None -- the switch off,
    no reading, or the reading silent (then today's ruling stands, untouched: silence never becomes an answer)."""
    from ...annotate.ledger_grid import off_staff_by_own_ink_enabled
    if not off_staff_by_own_ink_enabled():
        return None
    rows = ev.rows(Q.OFF_STAFF_BY_OWN_INK)
    if not rows:
        return None
    row = rows[-1]
    d = row.detail or {}
    pos = d.get("position")
    if pos is None or row.value not in ("ledger_1", "first_space"):
        return None
    led = ev.rows(Q.FAR_HEAD_LEDGER_POSITION)
    led_pos = int(round(float(led[-1].value))) if led else None
    led_why = ((led[-1].detail or {}).get("ledger_reason") if led else
               ((ev.refusals(Q.FAR_HEAD_LEDGER_POSITION)[-1].detail or {}).get("ledger_reason") if ev.refusals(Q.FAR_HEAD_LEDGER_POSITION) else None))
    geo = d.get("box_position")
    return Ruling(value=int(pos), reason="off_staff_by_the_notes_own_ink", used=(row.id,) + ((led[-1].id,) if led else ()),
                  detail=dict(geometry_position=geo, agrees_with_geometry=(None if geo is None else int(geo) == int(pos)),
                              own_ink=row.value, own_ink_how=d.get("how"), ledger_count_position=led_pos,
                              ledger_reason=led_why))


def _readers_place(ev: Evidence, sub: Any) -> Optional[int]:
    """ROADMAP 2.685: the place the readers give a box of the column today, from GATHER rows (the box's own row read the way `restate_pitch`
    reads it): 2.635 A's own-ink place at the staff's edge where it speaks, else the ledger count, else -- where neither reads -- the box's
    shared place row (`head_place_ink.place_rows`: its ink place where filed). None where nothing places it."""
    from ...annotate.ledger_grid import off_staff_by_own_ink_enabled
    from .. import head_place_ink as _HPI
    if off_staff_by_own_ink_enabled():
        own = ev.rows(Q.OFF_STAFF_BY_OWN_INK, subject=sub)
        if own and (own[-1].detail or {}).get("position") is not None and own[-1].value in ("ledger_1", "first_space"):
            return int((own[-1].detail or {})["position"])
    led = ev.rows(Q.FAR_HEAD_LEDGER_POSITION, subject=sub)
    if led:
        return int(round(float(led[-1].value)))
    rows = _HPI.place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=sub), ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=sub))
    if not rows:
        return None
    return int(round(float(rows[-1].value)))


def _walk_contests(ev: Evidence, base: Ruling) -> Optional[Ruling]:
    """ROADMAP 2.685: the NARROWED ruling where the stem walk contests this head's place (`far_chord_stem_walk.rule`), else None (the base
    ruling stands). The column's boxes refused as heads (`Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` decided True) are not written heads and are left
    out; the base ruling's own place stands for this box where it decided one."""
    from ..record import Candidate, Outcome, Subject
    from .. import far_chord_stem_walk as _FW
    rows = ev.rows(Q.FAR_CHORD_STEM_WALK)
    if not rows:
        return None
    row = rows[-1]
    d = dict(row.detail or {})
    if d.get("why") or not d.get("heads"):
        return None
    me = row.subject.to_key()
    readers: Dict[str, Optional[int]] = {}
    for k in d.get("unit") or [me]:
        sub = row.subject if k == me else Subject.from_key(str(k))
        v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
        if v is not None and v.outcome == Outcome.DECIDED and v.value is True:
            continue
        readers[str(k)] = _readers_place(ev, sub)
    if me in readers and base.value is not None:
        readers[me] = int(base.value)
    got = _FW.rule(me, d, readers)
    if got is None:
        return None
    return Ruling.narrow(
        (Candidate(int(got["walk"]), 2.0), Candidate(int(got["readers"]), 1.0)),
        "far_chord_stem_walk_contests", used=(row.id,) + tuple(base.used or ()),
        walk_place=int(got["walk"]), readers_place=int(got["readers"]), agreed_head_place=int(got["partner_place"]),
        touching=bool(got["touching"]), ledger_ruling=base.reason, stem_how=(d.get("stem") or {}).get("how"),
        candidate_sources=list(_FW.SOURCES))


def _ledger_place(ev: Evidence, sub: Any) -> Optional[int]:
    """ROADMAP 2.752: the place a head's OWN ledger lines gave it (2.635 A's own-ink reading at the staff's edge, else the count), from GATHER
    rows; None where neither read it or the stem walk contests it. Never its box's place."""
    from ...annotate.ledger_grid import off_staff_by_own_ink_enabled
    from .. import far_chord_stem_walk as _FW
    place = None
    if off_staff_by_own_ink_enabled():
        own = ev.rows(Q.OFF_STAFF_BY_OWN_INK, subject=sub)
        if own and own[-1].value in ("ledger_1", "first_space"):
            place = (own[-1].detail or {}).get("position")
    if place is None:
        led = ev.rows(Q.FAR_HEAD_LEDGER_POSITION, subject=sub)
        place = int(round(float(led[-1].value))) if led else None
    if place is None:
        return None
    rows = ev.rows(Q.FAR_CHORD_STEM_WALK, subject=sub) if _FW.enabled() else ()
    d = dict(rows[-1].detail or {}) if rows else {}
    if d.get("heads") and not d.get("why"):
        from ..record import Subject
        me = sub.to_key()
        readers = {str(k): _readers_place(ev, Subject.from_key(str(k))) for k in d.get("unit") or [me]
                   if not _refused_head(ev, Subject.from_key(str(k)))}
        if me in readers and _FW.rule(me, d, dict(readers, **{me: int(place)})) is not None:
            return None
    return int(place)


def _refused_head(ev: Evidence, sub: Any) -> bool:
    from ..record import Outcome
    v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
    return v is not None and v.outcome == Outcome.DECIDED and v.value is True


def _same_print_contests(ev: Evidence, base: Ruling) -> Optional[Ruling]:
    """ROADMAP 2.752: the NARROWED ruling where the notes of this staff printed exactly like this head stand at another place (`same_print.rule`),
    else None (the base ruling stands). A box refused as a head, or decided to be another staff's note, neither votes nor is moved."""
    from ..record import Candidate, Outcome, Subject
    from .. import same_print as _SP
    rows = ev.rows(Q.SAME_PRINT)
    if not rows or not (base.value is not None or base.reason == ABSTAIN.LEDGER_NOT_READ):
        return None
    row = rows[-1]
    me = row.subject.to_key()
    used = [row.id]

    def row_of(k: str) -> Optional[Dict[str, Any]]:
        got = rows if k == me else ev.rows(Q.SAME_PRINT, subject=Subject.from_key(k))
        return dict(got[-1].detail or {}) if got else None

    def written(k: str) -> bool:
        sub = Subject.from_key(k)
        if _refused_head(ev, sub):
            return False
        o = ev.verdict(Q.GLYPH_OWNER, subject=sub)
        p = k.split("/")
        return o is None or o.outcome != Outcome.DECIDED or o.value is None or str(o.value) == "staff/" + "/".join(p[1:4])

    own_counted = base.value is not None
    own = int(base.value) if own_counted else _readers_place(ev, row.subject)
    got = _SP.rule(me, row_of, written, lambda k: _ledger_place(ev, Subject.from_key(k)), own, own_counted)
    if got is None:
        return None
    for k in got["voters"]:
        for q in (Q.OFF_STAFF_BY_OWN_INK, Q.FAR_HEAD_LEDGER_POSITION):
            r = ev.rows(q, subject=Subject.from_key(k))
            if r:
                used.append(r[-1].id)
                break
    return Ruling.narrow(
        (Candidate(int(got["place"]), 2.0), Candidate(int(got["own"]), 1.0)),
        "same_print_contests", used=tuple(used) + tuple(base.used or ()),
        same_print_place=int(got["place"]), readers_place=int(got["own"]), own_lines_counted=own_counted, printed_like=list(got["voters"]),
        least_alike=got["least_alike"], ledger_ruling=base.reason, candidate_sources=list(_SP.SOURCES))


#: ROADMAP 2.614 reasons
# the Ruling sites of `adjudicate_half_note_head_place` spell these reasons out (staged.brakes reads only literal reasons); the tests compare the returned reasons against these names
HALF_NOTE_READ = "half_note_head_read"
HALF_NOTE_SEEN_AGAIN = "half_note_head_seen_again"
HALF_NOTE_CONTESTED = "half_note_head_place_contested"
HALF_NOTE_SILENT = "half_note_head_reader_silent"
HALF_NOTE_NO_HEAD = "half_note_box_holds_no_read_head"
HALF_NOTE_HEAD_UNWRITTEN = "half_note_head_read_has_no_box_left"
HALF_NOTE_SECOND = "half_note_second_left_as_it_is"
HALF_NOTE_ACCIDENTAL_UNBOUND = "half_note_accidental_beside_it_unbound"
HALF_NOTE_FAR_HEAD = "half_note_far_head_left_to_its_ledgers"


def half_note_place_for_arcs(outcome: Any, value: Any, reason: Any, detail: Any) -> Optional[int]:
    """ROADMAP 2.614 r7: the place a half-note head stands at for a TIE OR SLUR -- the place read along its stem where it was decided, and
    where only an unbound accidental beside it held the pitch back (`place_read`); else None. Never a pitch: `restate_pitch` reads the decided
    verdict alone."""
    o = getattr(outcome, "value", outcome)
    if o == "decided" and value is not None:
        return int(value)
    if o == "abstained" and reason == HALF_NOTE_ACCIDENTAL_UNBOUND and (detail or {}).get("place_read") is not None:
        return int(detail["place_read"])
    return None


@decision(
    quantity=Q.HALF_NOTE_HEAD_PLACE,
    scope=Kind.GLYPH,
    wants=(Q.HALF_NOTE_HEADS_ALONG_STEM, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.ACCIDENTAL_OWNER, Q.NOTEHEAD_POSITION),
    subjects_from=Q.HALF_NOTE_HEADS_ALONG_STEM,
    reasons=(HALF_NOTE_READ, HALF_NOTE_SEEN_AGAIN, HALF_NOTE_CONTESTED, HALF_NOTE_SILENT, HALF_NOTE_NO_HEAD, HALF_NOTE_HEAD_UNWRITTEN,
             HALF_NOTE_SECOND, HALF_NOTE_ACCIDENTAL_UNBOUND, HALF_NOTE_FAR_HEAD),
    mode=Mode.ADDITIVE,
    composed_from=(Q.HALF_NOTE_HEADS_ALONG_STEM,),
)
def adjudicate_half_note_head_place(ev: Evidence) -> Ruling:
    """ROADMAP 2.614 (flag `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`; the row is filed only ON): where is this half-note head box's head,
    read along its stem? The reader's own answer (`half_note_heads_along_stem.read_page`), turned into this box's place: the step of the
    read head the box's ink lies in. Of the unit's boxes in one head, the first still standing as a head writes it (`half_note_head_read`);
    the rest are that head seen again (`half_note_head_seen_again`, detail `keeper`). ABSTAINS where the reader was silent, where the box
    holds no read head (it is left as it is), where a neighbouring line or space on the same side of the stem also looked like the page's
    own heads (which of two fitting places is the head is never chosen here), and -- for every box of the unit -- where a head it read
    would be left with no box standing (another reader refused every box of it: how many heads the unit holds is then left as it is)."""
    rows = ev.rows(Q.HALF_NOTE_HEADS_ALONG_STEM)
    if not rows:
        return Ruling.abstain("half_note_head_reader_silent")
    row = rows[-1]
    d = row.detail or {}
    if d.get("why"):
        return Ruling.abstain("half_note_head_reader_silent", why=d.get("why"))
    heads = d.get("heads") or []
    # every box of the unit: which head it is, and whether ADJUDICATE already refused it as a head
    from ..record import Outcome, Subject
    me = row.subject.to_key()
    unit = [str(k) for k in d.get("unit") or [me]]
    head_of, refused = {}, {}
    for k in unit:
        sub = row.subject if k == me else Subject.from_key(k)
        rr = ev.rows(Q.HALF_NOTE_HEADS_ALONG_STEM, subject=sub)
        head_of[k] = (rr[-1].detail or {}).get("head") if rr else None
        v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
        refused[k] = v is not None and v.outcome == Outcome.DECIDED and v.value is True
    far = [k for k in unit if ev.verdict(Q.NOTEHEAD_POSITION, subject=row.subject if k == me else Subject.from_key(k)) is not None]
    if far:
        # round 6: a box the far-head reader took (`Q.NOTEHEAD_POSITION`, decided or not) is placed by its ledger lines only (page-facts): the
        # unit is left as it is, never moved to the staff's edge from beyond it (full-size p8 Trumpet 252 and pocket p1: a ledger-unread head
        # lost its blue)
        return Ruling.abstain("half_note_far_head_left_to_its_ledgers", far=far)
    writer = {}
    for k in unit:                                   # the unit's order: the reader's keeper comes first among a head's boxes
        j = head_of[k]
        if j is not None and not refused[k] and j not in writer:
            writer[j] = k
    steps = sorted(int(h["step"]) for h in heads)
    second = None
    if any(b - a == 1 for a, b in zip(steps, steps[1:])):
        # round 6: a second on one stem is two notes (Sean 2026-12-22), but the file writes the head beside the stem as a LATER note
        # (the onset reader does not join it to its chord): moving its boxes turned a right note into a lost one (p2 Horns 49). Left as it is.
        # ROADMAP 2.625 (`OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, LANDED ON 2026-12-23, default ON): the onset readers now join the two heads of a second found
        # along ONE stem's ink, on opposite sides of it, the higher on the right ("stem shares seconds which put note heads on both sides
        # of the stem", Sean 2026-10-26; "Yes, always", 2026-11-13) -- `rhythm.adjudicate_event` and EXPORT `_group_chords` /
        # `_wind_columns` read the unit named here -- so for such a unit only the abstention is lifted and each box takes the place the
        # walk read (ink). NEVER the same side, the higher on the left, two stems, beyond the staff, a black head.
        second = _second_on_one_stem(d)
        if second is None:
            return Ruling.abstain("half_note_second_left_as_it_is", steps=steps)
    cell = Subject.from_key("cell/%d/%d/%d/%d" % (row.subject.page, row.subject.system, row.subject.staff, row.subject.cell))
    unbound = [v.subject.to_key() for v in ev.verdicts(Q.ACCIDENTAL_OWNER, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)
               if v.outcome is not Outcome.DECIDED]
    lost = [j for j in range(len(heads)) if j not in writer]
    i = head_of.get(me)
    hd = heads[int(i)] if i is not None and 0 <= int(i) < len(heads) else None
    if unbound:
        # round 6: the step would be read but an accidental beside it is not bound: the written pitch would be plain with an alteration
        # nobody read. Left as it is (marked as today).
        # round 7: the PLACE was still read along the stem -- where every other test below passes it is said (`place_read`), for a tie or
        # slur only: whether two heads stand at one place is asked of their stems' ink, whatever their alteration (full-size p2 Clarinets
        # 49-50: his G4 tie, the bar-49 head read at the G4 place, its box's centre a step off). The pitch is never written from it.
        # ROADMAP 2.625: which heads SOUND TOGETHER does not wait on an alteration -- a one-stem second's unit is said here too
        # (`second_on_one_stem`, read by the event and the grouping only; the pitch is never written from it)
        sec_x = {} if second is None or hd is None else {"second_on_one_stem": second["id"],
                                                         "second_lower": int(hd["step"]) == int(second["steps"][1]),
                                                         "second_heads_ink": second.get("heads_ink") or []}
        if not lost and hd is not None and not hd.get("contested"):
            return Ruling.abstain("half_note_accidental_beside_it_unbound", accidentals=unbound, place_read=int(hd["step"]), **sec_x)
        return Ruling.abstain("half_note_accidental_beside_it_unbound", accidentals=unbound, **sec_x)
    if lost:
        return Ruling.abstain("half_note_head_read_has_no_box_left", lost=[heads[j]["step"] for j in lost],
                              refused=[k for k in unit if refused[k]])
    if hd is None:
        return Ruling.abstain("half_note_box_holds_no_read_head")
    if hd.get("contested"):
        return Ruling.abstain("half_note_head_place_contested", step=hd["step"], also=list(hd["contested"]), margin=hd.get("margin"))
    # the reader's own keeper writes the head where it still stands; else the first box of the head still standing
    keeper = d.get("keeper")
    if not keeper or refused.get(keeper, True) or head_of.get(keeper) != i:
        keeper = writer[int(i)]
    # r2: the two heads' places as the walk read them on the ink (`second_heads_ink`), so a later reader can tell a box of the unit's own head by its ink
    extra = {} if second is None else {"second_on_one_stem": second["id"], "second_lower": int(hd["step"]) == int(second["steps"][1]),
                                       "second_heads_ink": second.get("heads_ink") or []}
    if keeper != me:
        return Ruling(value=int(hd["step"]), reason="half_note_head_seen_again", used=(row.id,),
                      detail=dict(keeper=keeper, side=hd.get("side"), margin=hd.get("margin"), **extra))
    return Ruling(value=int(hd["step"]), reason="half_note_head_read", used=(row.id,),
                  detail=dict(side=hd.get("side"), margin=hd.get("margin"), heads_in_unit=len(heads), boxes_in_unit=len(unit), **extra))


def _second_on_one_stem(d: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.625: the one-stem second GATHER's walk read in this unit (`second_on_one_stem.read_second`, the INK row) where the switch is
    on, else None. Never a black head: the walk reads heads only against the page's own HOLLOW heads and files only hollow boxes, so a black
    second is never a unit here (it is right by its boxes and left alone); a black box the walk gave no head is left as it is."""
    from .. import second_on_one_stem as _S1
    if not _S1.enabled():
        return None
    return _S1.read_second(d)
