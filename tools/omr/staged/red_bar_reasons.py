"""ROADMAP 2.464 -- EVERY RED BAR, WITH THE REASON IT WAS FIRST LOST. A COUNTER: it reads the export's own per-bar lists and the
record, writes nothing into the file, and changes no exported byte. (STAGED path.)

The export marks a bar red in THREE ways, counted in three places (2.457, `benchmarks/red-bars-by-cause-2026-12/FINDINGS.md`):
  unread   a bar we read NOTHING in, written empty and marked UNREAD            (`unread_empty_bars`; counter `empty_bars_padded`)
  red      a bar written with every note red because it does not add up        (`bars_written_red`)
  partial  a bar written with its read part kept and a red unread gap           (`partial_bars`, status "partial")
Only the first two were printed, and neither said why. Here every one names the stage and reason of its FIRST loss, walking the
stages in the order the page goes through them (the first stage that lost something names the bar):

  no_box_drawn                          GATHER: the detector drew no head or rest box in the bar's cell
  box_refused:<reason>                  ADJUDICATE/EXPORT: a head box was refused (`too_narrow`, `claimed_by:barline`, ...)
  rest_box_refused:<reason>             the same for a rest box
  value_narrowed                        ADJUDICATE: a box was accepted but its length stayed narrowed or undecided
  bar_sum_long_with_guessed_value       the bar adds up LONG and a note in it carries a guessed value
  bar_sum_long_all_read                 the bar adds up LONG with every value read
  bar_sum_short_with_guessed_value / bar_sum_short_all_read
  bar_sum_mixed                         two voices, one long and one short
  doubled_staff_copy                    an unread bar that is a doubled staff's copy (not a loss of its own)
  only_pieces_of_other_marks            an unread bar whose every box is a clipped piece / duplicate of another mark (not a mark of its own)
  boxes_written_bar_not_placed          boxes were written but the bar still has no event (a placement fault: look)
  not_classified                        none of the above (a gap in this module, never a guess)

Boxes that are not a mark of their own (a duplicate box, a clipped piece of the next staff, another staff's copy:
`export._NOT_A_GAP_REASONS`) are ignored: they lose nothing. `claimed_by:*` is NOT ignored (2.462: the barline eats a head).

The key a bar is found by is CLAUDE s5's: (page, system, staff, cell) -- a cell index restarts per system.
"""
from __future__ import annotations

import collections
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

#: the fates `export._place_notes` gives a box that DID reach the file
WRITTEN_FATES = (None, "written", "written_relocated")

KINDS = ("unread", "red", "partial")


def cell_key(subject: Optional[str]) -> Optional[Tuple[int, int, int, int]]:
    """`glyph/<page>/<system>/<staff>/<cell>/<n>` -> (page, system, staff, cell); anything else None."""
    p = (subject or "").split("/")
    if len(p) >= 5 and p[0] == "glyph":
        try:
            return (int(p[1]), int(p[2]), int(p[3]), int(p[4]))
        except ValueError:
            return None
    return None


def _bar_key(b: Dict[str, Any]) -> Tuple[int, int, int, int]:
    return (b["page"], b["system"], b["staff"], b["cell"])


def refused_fates(fates: Dict[str, str]) -> Dict[str, str]:
    """The boxes `_place_notes` did NOT write, with the reason: all the classifier needs from the placement (small to carry)."""
    return {s: f for s, f in fates.items() if f not in WRITTEN_FATES}


def index_cells(observations: Iterable[Dict[str, Any]]) -> Dict[Tuple[int, int, int, int], Dict[str, List[str]]]:
    """Per cell, the glyph boxes of the two classes that make a bar: heads and rests."""
    out: Dict[Tuple[int, int, int, int], Dict[str, List[str]]] = collections.defaultdict(lambda: {"head": [], "rest": []})
    for o in observations:
        if o.get("quantity") != "glyph_box":
            continue
        k = cell_key(o.get("subject"))
        if k is None:
            continue
        cls = ((o.get("value") or [""])[0] or "")
        if cls.startswith("notehead"):
            out[k]["head"].append(o["subject"])
        elif cls.startswith("rest"):
            out[k]["rest"].append(o["subject"])
    return out


#: placement fates that are not a refused BOX but a LENGTH left undecided: the head was read and accepted, its value stayed narrowed
NARROWED_FATES = frozenset({"duration_narrowed", "duration_abstained", "rest_duration_narrowed", "rest_duration_abstained",
                            "chord_value_undecided"})


#: refusals that are NOT a loss of this bar's own mark (2.457 `rb.py`'s own "scrap" list): a clipped piece of the next staff's ink, a head
#: drawn on a dynamic letter, a duplicate box, a head that belongs to a nearer staff. `claimed_by:*` is NOT here (2.462: the barline eats a head).
PIECE_FATES = ("clipped_fragment", "on_a_dynamic_letter", "is_a_duplicate_box", "_duplicate_box", "belongs_to_a_nearer_staff")


def _is_piece(reason: str) -> bool:
    return any(p in reason for p in PIECE_FATES)


def _strip(reason: str) -> str:
    for pre in ("not_a_notehead:", "not_a_rest:"):
        if reason.startswith(pre):
            return reason[len(pre):]
    return reason


def _refusals(subs: Sequence[str], fates: Dict[str, str], not_a_gap: frozenset) -> List[str]:
    """The real refusal reasons among `subs`, in the order of the boxes (x order is the glyph's own index within the cell)."""
    out = []
    for s in sorted(subs, key=lambda s: int(s.rsplit("/", 1)[-1]) if s.rsplit("/", 1)[-1].isdigit() else 0):
        f = fates.get(s)
        if f is None or f in WRITTEN_FATES or f in not_a_gap or f.startswith("owned_by"):
            continue
        out.append(f)
    return out


#: a box another staff owns, or one refused as a head, is abstained BY CONSTRUCTION (its length was never the bar's to read): not this bar's note
_NOT_THIS_BARS_NOTE_REASONS = ("owned_by_another_staff", "not_a_note_mark")


def _narrowed(subs: Sequence[str], verdict_of, fates: Optional[Dict[str, str]] = None) -> bool:
    """ROADMAP 2.597: a note or rest THE BAR OWNS had its length left open. A box another staff owns, one refused as a head or a rest (a refused box
    or a piece of another mark) is no note of this bar, so its open length is not this bar's loss (2.596: 43 of 60 Litolff and 34 of 47 Brahms
    `value_narrowed` bars rested on such a box alone)."""
    fates = fates or {}
    for s in subs:
        f = fates.get(s)
        if f is not None and f not in WRITTEN_FATES and f not in NARROWED_FATES:
            continue                                    # refused / a piece / owned elsewhere: not this bar's
        v = verdict_of(s)
        if v is not None and v.get("outcome") in ("narrowed", "abstained") and v.get("reason") not in _NOT_THIS_BARS_NOTE_REASONS:
            return True
    return False


def _sum_reason(bar: Dict[str, Any]) -> str:
    cq, want = bar.get("counted_quarters") or [], bar.get("want_quarters")
    guessed = any(r.get("status") == "GUESSED" for r in bar.get("rows") or ())
    if want is None or not cq:
        return "bar_sum_unknown"
    delta = [round(x - want, 4) for x in cq]
    sign = "long" if min(delta) > 0 else "short" if max(delta) < 0 else "mixed"
    if sign == "mixed":
        return "bar_sum_mixed"
    return "bar_sum_%s_%s" % (sign, "with_guessed_value" if guessed else "all_read")


def first_loss(kind: str, bar: Dict[str, Any], cells: Dict[Tuple[int, int, int, int], Dict[str, List[str]]],
               fates: Dict[str, str], verdict_of, not_a_gap: frozenset) -> str:
    """The stage and reason a bar was first lost (see the module docstring). `kind` is unread / red / partial."""
    if kind == "unread" and bar.get("doubled_staff_copy"):
        return "doubled_staff_copy"
    c = cells.get(_bar_key(bar)) or {"head": [], "rest": []}
    if not c["head"] and not c["rest"]:
        return "no_box_drawn"
    heads = [f for f in _refusals(c["head"], fates, not_a_gap)]
    pieces = [f for f in heads if _is_piece(f)]
    real = [f for f in heads if f not in NARROWED_FATES and not _is_piece(f)]
    if real:
        return "box_refused:" + _strip(real[0])
    # a partial bar names its own unplaced glyphs: the export already filed the reason of each one it left in the gap
    unplaced = [str(u) for u in bar.get("unread_glyphs") or () if u and u not in not_a_gap and not str(u).startswith("owned_by")]
    real_unplaced = [u for u in unplaced if u not in NARROWED_FATES and not _is_piece(u)]
    if real_unplaced:
        u0 = real_unplaced[0]
        return ("rest_box_refused:" if u0.startswith("not_a_rest:") else "box_refused:") + _strip(u0)
    rests = _refusals(c["rest"], fates, not_a_gap)
    real_rests = [f for f in rests if f not in NARROWED_FATES and not _is_piece(f)]
    pieces += [f for f in rests if _is_piece(f)]
    if real_rests:
        return "rest_box_refused:" + _strip(real_rests[0])
    # ROADMAP 2.597: the word is said only for a note or rest the bar OWNS whose length was left open -- not for a piece of another mark, a
    # box another staff owns or a box refused as a head (`len(real) < len(heads)` counted every piece beside the narrowed fates)
    if (any(u in NARROWED_FATES for u in unplaced) or any(f in NARROWED_FATES for f in heads) or any(f in NARROWED_FATES for f in rests)
            or _narrowed(c["head"] + c["rest"], verdict_of, fates)):
        return "value_narrowed"
    if kind == "unread":
        return "only_pieces_of_other_marks" if pieces else "boxes_written_bar_not_placed"
    if kind == "red":
        return _sum_reason(bar)
    return "not_classified"


def classify(rec, report: Dict[str, Any], refused: Dict[str, str]) -> Dict[str, Any]:
    """`report` is the export report so far (its three bar lists), `rec` the `export.Record`, `refused` the boxes placement did not
    write (`refused_fates`). Returns, per kind, the bars with their reason and a count by reason."""
    from . import export as E
    from .record import Q
    cells = index_cells(rec.observations)
    not_a_gap = E._NOT_A_GAP_REASONS

    def verdict_of(sub):
        return rec.verdict(Q.DURATION, sub)

    lists = {
        "unread": (report.get("unread_empty_bars") or {}).get("list") or [],
        "red": (report.get("bars_written_red") or {}).get("bars_list") or [],
        "partial": [b for b in ((report.get("partial_bars") or {}).get("bars") or []) if b.get("status") == "partial"],
    }
    out: Dict[str, Any] = {}
    for kind in KINDS:
        rows = []
        for b in lists[kind]:
            rows.append({"page": b["page"], "system": b["system"], "staff": b["staff"], "cell": b["cell"],
                         "measure": b.get("measure"), "reason": first_loss(kind, b, cells, refused, verdict_of, not_a_gap)})
        out[kind] = {"bars": len(rows), "by_reason": dict(collections.Counter(r["reason"] for r in rows).most_common()), "list": rows}
    return out


def restrict(reasons: Dict[str, Any], pages: Iterable[int]) -> Dict[str, Any]:
    """The same table counted on `pages` only (the sample's counted pages; context pages are loaded, never counted)."""
    pg = set(pages)
    out: Dict[str, Any] = {}
    for kind in KINDS:
        rows = [r for r in (reasons.get(kind) or {}).get("list", []) if r["page"] in pg]
        out[kind] = {"bars": len(rows), "by_reason": dict(collections.Counter(r["reason"] for r in rows).most_common()), "list": rows}
    return out
