"""ROADMAP 2.371 r2 -- WHO OWNS THIS INK? One question, asked of every place a claim on ink is recorded (STAGED, read-only; decides nothing).

    Sean 2026-11-29: "I want the ink claimed so that it cleans other readers up." North star (2026-10-26): all ink is accounted for one time.

CAUSE (2.371 round 1). A fact about ink is filed in THREE places, and each reader asked one of them:
  1. a PAGE-WIDE CLAIM (`Q.CLAIMED_AREA`): a barline / bracket / clef / key / meter / word / dynamic area, a tremolo slash or a page accidental's
     `page_ink` (`page_strokes`), an arc's or hairpin's traced ink (`page_strokes` where the page map was on);
  2. the ONE OWNER PER STROKE (`Q.STROKE_OWNER`, one verdict per cell): each cell stroke `decided` / `merged` for a box family (head, ledger,
     accidental, dot, dynamic, rest, flag, beam, tuplet ...), and a stroke every claim on which was released because it is a BEAM joining stem ends
     (2.365: `refused_claims` by "beam") -- the beam reading's own fact;
  3. a LATER READER's use: a written note's duration names the box it read as its dot (`used`) and the strokes its beam count hangs on
     (`one_beam_count.beam_rows`).
A reader that asks one of them calls the other two's ink "stray". LESSON: ask all three, through one function.

THE QUESTION, as a musician asks it: "this ink -- is it already some mark's?" `owners(page stroke)` lists every mark that owns it, with where the record
says so. A head's ink counts as a head's only where the notehead decider did not refuse that box (a refused box owns nothing). NEVER an answer from box
overlap: a page claim owns a page stroke it names, or one wholly inside its area (+1 px, the stroke owner's own area rule); a cell stroke reaches its
page stroke only through its own link (`page_stroke`), and only where the cell piece is a VIEW of that stroke (`page_ledger.LINK_SHARE_MIN`, `is_view`).

USE.
  * from a saved record (the census, a benchmark):  `InkOwners.from_record(rec, page)`
  * in ADJUDICATE (the arc binder):  `InkOwners.from_evidence(ev, page_subject)` -- the decision must declare `WANTS` and run after the stroke owner
    and the notehead decider (the ownership of a cell is a verdict).
  then `.page_stroke(o)` / `.cell_stroke(cell_key, o)` -> `[Owner]`, `.of_box(glyph_key)` -> the owners of the strokes under a box.

CONVENTION ASSUMED: one mark owns one piece of ink; the crossing of a tremolo slash and its stem belongs to both (Sean 2026-11-23) -- so a stroke may list
two owners, and the caller decides what two owners mean. WHAT WOULD FALSIFY IT: a stroke listed for a mark Sean says it is not. NOT CONFIRMED beyond the
two plates.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, NamedTuple, Optional, Sequence, Set, Tuple

DERIVED_CHECK = False

#: families that are a mark's own ink when the stroke owner settles them (`stroke_owner.STATES`)
OWNING_STATES = ("decided", "merged")
#: the page-claim owners that are not a mark's own ink but a spanner's trace over other marks (they MARK ink, never take it: CLAUDE section 3)
TRACE_OWNERS = ("arc", "hairpin", "arc_trace", "hairpin_trace")
#: ROADMAP 2.687: claim sources this gate never asks, because ONE rule of their own asks the box (a note stem's claim, `note_stems`: a box on a
#: stem's ink is refused by `family_precision._box_on_a_note_stem` under `box_is_the_ink_of_a_note_stem`, behind its own switch, by the share of the
#: box's ink on the stem's own columns and what is left beside it -- never by whole page strokes here, and never under a second reason). No row of
#: that source exists with `OMR_NOTE_STEMS_BY_INK` unset, so nothing changes then. (Found on the first page read: Litolff page 9, Violin bar 297 --
#: this gate took a natural for a stem's ink and the bar lost its natural.)
ASKED_BY_THEIR_OWN_RULE = ("note_stems",)


class Owner(NamedTuple):
    kind: str            # the mark: "barline", "clef", "tremolo", "accidental_ink", "head", "ledger", "dot", "beam", "arc" ...
    source: str          # "page_claim" | "stroke_owner" | "reader"
    ref: str             # the row / verdict id (a claim row, a cell's stroke-owner verdict, the reading note's duration verdict)
    trace: bool = False  # True: a spanner's trace (arc, hairpin) -- it marks the ink, it does not own it


def _key(s: Any) -> str:
    return s.to_key() if hasattr(s, "to_key") else str(s or "")


def _rows_of_record(rec: Dict[str, Any], page: int):
    """(observations, verdicts) of one page of a saved record, as plain dicts; superseded verdicts dropped."""
    def on_page(s: str) -> bool:
        p = s.split("/")
        return len(p) >= 2 and p[0] != "document" and p[1] == str(page)
    obs = [o for o in rec.get("observations") or () if on_page(str(o.get("subject") or ""))]
    sup = {v["supersedes"] for v in rec.get("verdicts") or () if v.get("supersedes")}
    ver = [v for v in rec.get("verdicts") or () if v.get("id") not in sup and on_page(str(v.get("subject") or ""))]
    return obs, ver


def _as_dict(r: Any) -> Dict[str, Any]:
    return {"id": r.id, "subject": _key(r.subject), "quantity": r.quantity, "value": r.value, "detail": dict(getattr(r, "detail", None) or {}),
            "used": tuple(getattr(r, "used", ()) or ())}


class InkOwners:
    """Every owner of every page stroke of ONE page (module doc). Build with `from_record` / `from_evidence`."""

    def __init__(self, obs: Iterable[Dict[str, Any]], ver: Iterable[Dict[str, Any]]):
        from .record import Q, STROKE_GLYPH_BASE
        from . import page_ledger as PL
        self._page: Dict[int, List[Owner]] = {}
        self._cell: Dict[Tuple[str, int], List[Owner]] = {}
        self.link: Dict[Tuple[str, int], int] = {}          # (cell key, cell ordinal) -> page stroke ordinal (a view)
        self.page_box: Dict[int, Tuple[float, float, float, float]] = {}
        self.box_strokes: Dict[str, List[Tuple[int, float]]] = {}      # glyph key -> [(cell ordinal, share inside the box)]
        stroke_row: Dict[str, Tuple[str, int]] = {}
        box_row: Dict[str, str] = {}
        claims: List[Dict[str, Any]] = []
        for o in obs:
            q, s, d = o["quantity"], o["subject"], o.get("detail") or {}
            if q == Q.PAGE_STROKE and "ordinal" in d and d.get("bbox_page_px"):
                self.page_box[int(d["ordinal"])] = tuple(float(v) for v in d["bbox_page_px"])
            elif q == Q.STROKE:
                p = s.split("/")
                if len(p) == 6 and STROKE_GLYPH_BASE <= int(p[5]) < 400_000:
                    ck, g = "/".join(["cell"] + p[1:5]), int(p[5]) - STROKE_GLYPH_BASE
                    stroke_row[o["id"]] = (ck, g)
                    ln = d.get("page_stroke")
                    if isinstance(ln, (list, tuple)) and len(ln) >= 2:
                        t = [float(x) for x in ln[:3]] + [1.0 if str(d.get("cut") or "") else 0.0]
                        if t[1] >= PL.LINK_SHARE_MIN and PL.is_view(t):
                            self.link[(ck, g)] = int(ln[0])
            elif q == Q.GLYPH_STROKES and isinstance(o.get("value"), list):
                sh = list(d.get("shares") or ())
                self.box_strokes[s] = [(int(x), float(sh[i]) if i < len(sh) else 1.0) for i, x in enumerate(o["value"])] + \
                    [(int(x), float(v)) for x, v in d.get("partial") or ()]
            elif q == Q.GLYPH_BOX:
                box_row[o["id"]] = s
            elif q == Q.CLAIMED_AREA and d.get("standing", "READ") == "READ" and d.get("owner"):
                claims.append(o)
        refused: Set[str] = set()
        for v in ver:
            if v["quantity"] == Q.NOTEHEAD_IS_NOT_A_NOTEHEAD and v.get("value") is True:
                refused.add(v["subject"])
        # 1. page-wide claims
        for c in claims:
            d = c.get("detail") or {}
            owner = str(d["owner"])
            own = Owner(owner, "page_claim", c["id"], owner in TRACE_OWNERS)
            named = d.get("page_strokes")
            word_named = named_strokes(d) if named_asked() else None          # ROADMAP 2.383 r2: a word that names its letters owns those, never its rectangle
            if word_named is not None and not named:
                for x in word_named:
                    self._add_page(int(x), own)
            elif d.get("unit") in ("page_ink", "ink") and named:
                for x in named:
                    self._add_page(int(x[0] if isinstance(x, (list, tuple)) else x), own)
            elif d.get("unit") == "ink":
                for x in c.get("value") or ():            # a cell claim on `[cell, ordinal]` of its own staff: reached through the link
                    if isinstance(x, (list, tuple)) and len(x) == 2:
                        p = c["subject"].split("/")
                        if len(p) >= 4 and p[0] == "staff":
                            self._add_cell(("cell/%s/%s/%s/%s" % (p[1], p[2], p[3], int(x[0])), int(x[1])), own)
            else:
                rect = c.get("value") if (d.get("unit") == "area" or not d.get("unit")) else d.get("area")
                if isinstance(rect, (list, tuple)) and len(rect) == 4 and all(isinstance(t, (int, float)) for t in rect):
                    x0, y0, x1, y1 = (float(t) for t in rect)
                    for o_, b in self.page_box.items():
                        if x0 - 1 <= b[0] and b[2] <= x1 + 1 and y0 - 1 <= b[1] and b[3] <= y1 + 1:
                            self._add_page(o_, own)
        # 2. the one owner per stroke; 3. later readers
        for v in ver:
            q, d = v["quantity"], v.get("detail") or {}
            if q == Q.STROKE_OWNER:
                for o_, e in (d.get("strokes") or {}).items():
                    if not e:
                        continue
                    state, fam, owners = e[0], e[1], tuple(e[2] or ())
                    if state == "refused_claims" and len(e) > 3 and e[3] == "beam":
                        self._add_cell((v["subject"], int(o_)), Owner("beam", "stroke_owner", v["id"]))
                    elif state in OWNING_STATES and fam:
                        if fam == "head" and owners and all(k in refused for k in owners if str(k).startswith("glyph/")):
                            continue                          # every head box on it was refused as a head: no head owns it
                        self._add_cell((v["subject"], int(o_)), Owner(str(fam), "stroke_owner", v["id"], fam in TRACE_OWNERS))
            elif q == Q.DURATION and v.get("value") and v["subject"] not in refused:
                for rid in v.get("used") or ():
                    g = box_row.get(str(rid))
                    if g and g != v["subject"] and g in refused:
                        ck = "/".join(["cell"] + g.split("/")[1:5])
                        for o_, _sh in self.box_strokes.get(g, ()):
                            self._add_cell((ck, o_), Owner("dot", "reader", v["id"]))
                for rid in ((d.get("one_beam_count") or {}).get("beam_rows") or ()):
                    if str(rid) in stroke_row:
                        self._add_cell(stroke_row[str(rid)], Owner("beam", "reader", v["id"]))

    # ---- builders
    @classmethod
    def from_record(cls, rec: Dict[str, Any], page: int) -> "InkOwners":
        return cls(*_rows_of_record(rec, page))

    @classmethod
    def for_pages(cls, rec: Dict[str, Any], pages: Iterable[int]) -> Dict[int, "InkOwners"]:
        """`{page: InkOwners}` for several pages of one saved record, the rows bucketed in ONE pass (a whole-movement record is millions of rows)."""
        want = {str(int(p)) for p in pages}
        obs: Dict[str, List[Dict[str, Any]]] = {p: [] for p in want}
        ver: Dict[str, List[Dict[str, Any]]] = {p: [] for p in want}
        for o in rec.get("observations") or ():
            q = str(o.get("subject") or "").split("/")
            if len(q) >= 2 and q[0] != "document" and q[1] in want:
                obs[q[1]].append(o)
        sup = {v["supersedes"] for v in rec.get("verdicts") or () if v.get("supersedes")}
        for v in rec.get("verdicts") or ():
            q = str(v.get("subject") or "").split("/")
            if len(q) >= 2 and q[0] != "document" and q[1] in want and v.get("id") not in sup:
                ver[q[1]].append(v)
        return {int(p): cls(obs[p], ver[p]) for p in want}

    @classmethod
    def from_evidence(cls, ev: Any, page: Any) -> "InkOwners":
        from .record import Scope
        obs = [_as_dict(r) for q in OBS_WANTS for r in ev.rows(q, scope=Scope.SELF_AND_DESCENDANTS, subject=page)]
        ver = [_as_dict(v) for q in VERDICT_WANTS for v in ev.verdicts(q, scope=Scope.SELF_AND_DESCENDANTS, subject=page)]
        return cls(obs, ver)

    # ---- internals
    def _add_page(self, o: int, w: Owner) -> None:
        lst = self._page.setdefault(int(o), [])
        if w not in lst:
            lst.append(w)

    def _add_cell(self, key: Tuple[str, int], w: Owner) -> None:
        lst = self._cell.setdefault(key, [])
        if w not in lst:
            lst.append(w)
        po = self.link.get(key)
        if po is not None:
            self._add_page(po, w)

    # ---- the question
    def page_stroke(self, o: int, *, marks_only: bool = False) -> List[Owner]:
        """Every owner of page stroke `o` (`marks_only`: without spanner traces)."""
        return [w for w in self._page.get(int(o), ()) if not (marks_only and w.trace)]

    def cell_stroke(self, cell_key: str, o: int, *, marks_only: bool = False) -> List[Owner]:
        """Every owner of cell stroke `o` of `cell_key`: its own cell's owners and, through its link, its page stroke's."""
        out = list(self._cell.get((cell_key, int(o)), ()))
        po = self.link.get((cell_key, int(o)))
        if po is not None:
            out += [w for w in self._page.get(po, ()) if w not in out]
        return [w for w in out if not (marks_only and w.trace)]

    def of_box(self, glyph_key: str, *, but: Sequence[str] = (), marks_only: bool = True) -> Dict[int, List[Owner]]:
        """`{cell ordinal: owners}` of the strokes under one box; `but` drops owners whose `ref` or kind is in it (the box's own claim)."""
        ck = "/".join(["cell"] + glyph_key.split("/")[1:5])
        return {o: [w for w in self.cell_stroke(ck, o, marks_only=marks_only) if w.ref not in but and w.kind not in but]
                for o, _sh in self.box_strokes.get(glyph_key, ())}


# ───────────────────── ROADMAP 2.373: a reader asks, BY INK, before it makes a mark ─────────────────────
#
# Sean 2026-11-30: "Every reader right now needs to know what ink has already been claimed before it, and it needs to reach that reader."
#
# CAUSE (2.373 step 0, the slash sheet): the page-wide slash claim names its PAGE strokes; a head box is read in its CELL, whose finders cut the same ink
# into other pieces (the stem attached, or cut at the stem); the claim reached the box only through the cell-to-page link (`page_ledger.LINK_SHARE_MIN`:
# a piece >= 0.8 on one page stroke), and a piece of slash + stem is on neither page stroke 0.8 -- 9 of Sean's 12 slashes lost the claim there.
# LESSON: a claim on ink must reach a later reader as INK; a piece another frame cut is not the ink, and a share cut-off on it decides by the cut.
#
# THE RULE, as a musician says it: a mark is not made from ink another mark already holds. A box whose own ink -- its stem left out -- is mostly ink an
# earlier page-wide reader claimed is that mark's, and is refused BY that mark (the owner named), never given another answer. Asked by ink: GATHER files
# each box's ink by the page stroke it is (`Q.GLYPH_STROKES` detail `page_ink`, `page_ledger.box_page_ink`); the claims name their page strokes. The
# number beside the rule: more than half (`MOSTLY`) -- measured on both sides with Sean's judged marks (ROADMAP 2.373 row).
# NEVER: a spanner's trace (an arc, a hairpin) takes ink -- it marks it (a head under a slur stays); a claim never erases a mark that merely TOUCHES it (a
# black head beside a slash: its own oval is most of its box's ink); a LINE the claimant does not own (the head's stem, a barline) is left out of the
# box's ink on both sides, never counted for the claim.

ENV_ASKED = "OMR_INK_OWNER_ASKED"
#: a box is refused when MORE than this share of its own ink (lines it does not hold left out) is one earlier claim's ink
MOSTLY = 0.5
#: page-claim owners a box of each family never yields to (its own claim: a head's page head claim and its own stem, a rest's rest claim, an
#: accidental's own page ink)
OWN_KINDS = {"head": ("head", "stem"), "rest": ("rest", "whole_rest"),
             # a dot touching its note shares the note's page stroke: it never yields to a head's, a stem's or a rest's claim (ROADMAP 2.373 r2)
             "dot": ("head", "stem", "rest", "whole_rest"),
             # an accidental box in the key's run is the key reader's business (`ink_consult`: the register's key rule), never this gate's
             "accidental": ("accidental_ink", "key_signature", "leading_column"),
             # ROADMAP 2.383 (flag `OMR_INK_GATE_MORE_DECIDERS`): a mark that stands on or beside a note shares ink with it -- a ledger rung under its head, a
             # staccato dot or a tuplet numeral touching a stem, a dynamic letter touching a notehead (Sean 2026-12-01: where marks cross, "Both marks"; the
             # dynamic-letter-on-a-head question is still his): none yields to a head's or a stem's claim; each yields to slash, accidental, clef, key,
             # meter, word, bracket, rest and barline ink, the claimants that are never a note's
             # Sean 2026-12-02 (DECISIONS, words touching notes): where a word's or dynamic's ink runs into a notehead, stem, beam or flag the touching
             # ink is the NOTE's -- the mark is still read, so a beam's or flag's claim never refuses it either (and the gate never files a claim)
             **{f: (f, "head", "stem", "beam", "flag") for f in ("articulation", "ledger", "tuplet", "arpeggiato")},
             # a dynamic letter the detector boxed and the word reader ALSO read as a word is one mark read twice (2.383 first measure, Litolff p2: 162 real
             # p / f / ff / sf removed by "word" claims at 0.8-0.94 of their ink; Brahms 118): the word claim is the dynamic's twin, never its owner. A real
             # word over a dynamic box stays the register's (`ink_consult`) to rule, as before.
             # likewise a rest claim over a dynamic's ink: an f is shaped like a quarter rest, and head-or-rest-against-letter stays with the shape rules
             # (second measure, Brahms p14 / p25: three real f removed at 1.0 of their ink by a rest claim)
             "dynamic": ("dynamic", "word", "rest", "whole_rest", "head", "stem", "beam", "flag")}
#: the mark families whose decider asks `ask` before it makes a mark (the ONE gate, ROADMAP 2.373); `wiring --check` reads the deciders' source
GATED_FAMILIES = tuple(OWN_KINDS)
#: the calls a decider's source must hold to be on the gate (`wiring` CLAIM question): the question itself, or a decider helper that asks it
GATE_CALLS = ("_IO.ask(", "_ink_owner_gate(", "_ink_owner_refusal(", "_ink_owner_gate_more(")
#: mark deciders that are the CLAIMANT, never a later reader (`ink_consult.EXEMPT`): the key marker is the key run's own claim
GATE_EXEMPT = {"adjudicate_keysig_marker_is_not_a_marker": "runs before the stroke owner; its ink is the key run's own claim"}

# A CLAIM MUST BE RIGHT BEFORE IT IS OBEYED (ROADMAP 2.373; Sean's whole-rest-or-note sheet 2026-11-30, tiles 21, 23, 24: right rests under a HEAD
# claim filed by a second, twin head box on the same ink). A page head claim names the boxes it was read from (`members`). It is not obeyed by the
# gate where (a) every one of those boxes was refused as a head (`Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` True -- a refused box owns nothing: tiles 23, 24), or
# (b) one of them is a TWIN of the box asking -- a second reading of this very mark: ALL of this box's own ink is that claim's ink, and most of the
# member box's own ink is this box's (tile 21: a whole rest boxed both as a rest and as a black head). Which kind a twin pair is stays with the rules
# that compare the two shapes (rest against head), never with the claim. Never: a box standing on the ink of a real head and on more besides is a
# twin (tile 22, a stem boxed as a quarter rest over two heads of a chord, 0.62 of its ink one head's claim, is held). The numbers beside the rule:
# "all" is `TWIN_ALL` of the box's own ink (lines left out; 1.00 on tile 21, 0.62 on tile 22), "most" more than `TWIN_MOST` (0.94 on tile 21).
TWIN_ALL = 0.9
TWIN_MOST = 0.5


def _own(page_ink: Sequence[Sequence[int]]) -> Dict[int, int]:
    """`{page stroke: px}` of a box's own ink, lines left out (a stem or a rule is no box's own ink)."""
    out: Dict[int, int] = {}
    for e in page_ink or ():
        if len(e) > 2 and bool(e[2]):
            continue
        out[int(e[0])] = out.get(int(e[0]), 0) + int(e[1])
    return out


def twins(mine: Sequence[Sequence[int]], member: Sequence[Sequence[int]], claim_strokes: Iterable[int]) -> bool:
    """The box (`mine`) and a claim's member box are one mark read twice: at least `TWIN_ALL` of the box's own ink (lines left out) is the claim's,
    and more than `TWIN_MOST` of the member's own ink is this box's. Pure, by ink."""
    om, ob = _own(mine), _own(member)
    na, nb = sum(om.values()), sum(ob.values())
    if na <= 0 or nb <= 0:
        return False
    cs = {int(x) for x in claim_strokes}
    if sum(v for k, v in om.items() if k in cs) < TWIN_ALL * na:
        return False
    return sum(min(v, om.get(k, 0)) for k, v in ob.items()) > TWIN_MOST * nb


def inside_ink_of(mine: Sequence[Sequence[int]], theirs: Sequence[Sequence[int]]) -> bool:
    """ROADMAP 2.373 r2: True where EVERY page stroke of `mine` (a box's own ink, lines it does not hold left out) is a page stroke of `theirs`' ink: the box is
    nothing but part of the other box's ink. Pure, by ink; False for a box with no ink of its own."""
    om = set(_own(mine))
    return bool(om) and om <= {int(e[0]) for e in theirs or ()}


def area_claims_by_ink(page_ink: Sequence[Sequence[Any]], claim_rows: Iterable[Any], *, skip_named: bool = False) -> List[Dict[str, Any]]:
    """ROADMAP 2.373 r2 -- THE REGISTER'S CLAIMS ASKED BY INK. A claim filed as an AREA (clef, key, meter, word, bracket, header column, barline:
    `unit` area, no page strokes named) holds a page stroke under the box when ALL of that stroke's ink lies inside the area (its whole extent, +1 px:
    the stroke owner's own area rule) -- never a stroke the area only crosses, never by the box. Returns claim dicts in `claims_by_page_stroke`'s shape
    (`page_strokes` = the strokes so held), so the gate asks ONE place: page strokes. Needs the extents `box_page_ink` files (entries of 7); a record
    gathered before r2 has none and nothing is held this way. Pure."""
    ext = {int(e[0]): tuple(float(v) for v in e[3:7]) for e in page_ink or () if len(e) >= 7}
    if not ext:
        return []
    out: List[Dict[str, Any]] = []
    for r in claim_rows:
        d = (r.get("detail") if isinstance(r, dict) else getattr(r, "detail", None)) or {}
        if d.get("page_strokes") or d.get("unit") not in (None, "area") or not d.get("owner") or d.get("standing", "READ") != "READ":
            continue
        if skip_named and (d.get("named_ink") or named_strokes(d) is not None):
            continue                                   # ROADMAP 2.383 r2: a row that names its ink is read by that ink, never by its rectangle
        val = r.get("value") if isinstance(r, dict) else getattr(r, "value", None)
        rect = val if isinstance(val, (list, tuple)) and len(val) == 4 else d.get("area")
        if not (isinstance(rect, (list, tuple)) and len(rect) == 4 and all(isinstance(t, (int, float)) for t in rect)):
            continue
        x0, y0, x1, y1 = (float(t) for t in rect)
        held = [o for o, b in ext.items() if x0 - 1 <= b[0] and b[2] <= x1 + 1 and y0 - 1 <= b[1] and b[3] <= y1 + 1]
        if held:
            rid = r.get("id") if isinstance(r, dict) else getattr(r, "id", "")
            out.append({"id": rid, "detail": {"owner": d["owner"], "unit": "area_by_ink", "standing": "READ", "page_strokes": held}})
    return out


def claim_not_obeyed(members: Sequence[str], mine: Sequence[Sequence[int]], member_ink: Dict[str, Any], refused: Set[str],
                     claim_strokes: Iterable[int] = ()) -> Optional[str]:
    """Why a claim filed from `members` (glyph keys) is not obeyed by the box whose page ink is `mine`, or None (obeyed). Pure."""
    ms = [str(m) for m in members or () if str(m).startswith("glyph/")]
    if not ms:
        return None
    if all(m in refused for m in ms):
        return "claimant_refused"
    for m in ms:
        pi = member_ink.get(m)
        if pi is not None and twins(mine, pi, claim_strokes):
            return "twin_reading"
        if pi is not None and inside_ink_of(mine, pi):
            return "twin_reading_by_ink"
    return None


# ROADMAP 2.373 r3 (Sean's gate-removes sheet r2, 2026-12-01: six REAL half notes removed -- "a half note" each). CAUSE, from the ON arm's rows: five
# were removed by a WORD's area (an OCR box running over the music: the "Fag." margin label's box reaching into bar 1 of Litolff p4, "sempre A" reading
# a note as a letter on p8), held "by ink" through `area_claims_by_ink` -- but the register had already ruled on that very claim for that very box
# (2.221: a word over a head a stem stands on NARROWS, written blue, never dropped) and the gate asked it again without the register's rule; the
# sixth (p4 tile 4) by a tremolo "slash" that is a tie leaving a half note on its stem, whose claim holds the head's rim pieces (a hollow head on a
# line is cut into rim pieces, none of which encloses paper alone) -- 0.73 of the head's own ink. LESSON: one claim asked twice by two rules gives
# two answers; and "most of its ink is the other mark's" cannot tell a piece of a mark from a whole head that TOUCHES the mark.
#
# THE RULE, as a musician says it: a notehead the page head reader read as a head (its own oval) is still a head where it touches a slash, a sharp
# or a word: the ink they share belongs to both (Sean 2026-12-01 on crossings: "Both marks"); another mark's claim removes a "note" only where no
# head was read there -- a piece of a sharp, a slash, a stem. And a claim the register's rule table already ruled on for this box is the
# register's answer, never asked again here. NEVER: a head removed because the strokes it is made of are mostly another mark's; never a rest's or a
# whole rest's claim set aside this way (head against rest is the 2.142 shape rule's), never a barline's.
# Measured on Sean's judged marks in the 2026-12-01 measure records (ON arm): 4 of the 6 real half notes carry their own head reading, 0 of the 15
# judged not-notes present there (12 accidental / slash pieces of the 11-30 sheet, a natural on a barline, a stem, a tremolo slash) carry one.
#: claim owners a head box's own head reading never sets aside
NOT_SET_ASIDE_BY_A_HEAD_READ = ("rest", "whole_rest", "barline")


def own_head_read(me: str, page_ink: Sequence[Sequence[int]], claim_rows: Iterable[Any]) -> Optional[str]:
    """ROADMAP 2.373 r3: the id of a READ page head claim (owner `head`, `page_strokes` named) that names the box `me` among its `members` and holds
    some of the box's own ink (lines left out): the page head reader read this box's own oval. None otherwise. Pure."""
    own = set(_own(page_ink))
    if not own:
        return None
    for r in claim_rows:
        d = (r.get("detail") if isinstance(r, dict) else getattr(r, "detail", None)) or {}
        if str(d.get("owner") or "") != "head" or d.get("standing", "READ") != "READ":
            continue
        if str(me) not in {str(m) for m in d.get("members") or ()}:
            continue
        ps = {int(x[0] if isinstance(x, (list, tuple)) else x) for x in d.get("page_strokes") or ()}
        if own & ps:
            return str(r.get("id") if isinstance(r, dict) else getattr(r, "id", ""))
    return None


def head_read_sets_aside(ev: Any, box_row: Any, by: str) -> Optional[str]:
    """ROADMAP 2.373 r3 (flag `OMR_INK_OWNER_ASKED`; OFF: None, nothing read): the head decider asks this before it obeys the page ledger's refusal
    (`claim_final`) by the claim family `by`: the id of the box's own head reading where that refusal is set aside (`own_head_read`), else None."""
    if not asked() or box_row is None or str(by or "") in NOT_SET_ASIDE_BY_A_HEAD_READ:
        return None
    from .record import Q, Scope
    pi = next((((r.detail or {}).get("page_ink")) for r in ev.rows(Q.GLYPH_STROKES, subject=box_row.subject)
               if (r.detail or {}).get("page_ink") is not None), None)
    if pi is None:
        return None
    me = box_row.subject.to_key() if hasattr(box_row.subject, "to_key") else str(box_row.subject)
    return own_head_read(me, pi, ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=box_row.subject))


ENV_MORE = "OMR_INK_GATE_MORE_DECIDERS"


def more_asked() -> bool:
    """`OMR_INK_GATE_MORE_DECIDERS` (ROADMAP 2.383), default ON since 2026-12-07 (Sean: "Land with both on"; 0/false/no/off disables): the dynamic, articulation, ledger, tuplet-marker and arpeggiato deciders ask the one gate
    (`ask`) as heads, rests and accidentals do. Needs `OMR_INK_OWNER_ASKED` (the gate itself) ON."""
    import os
    return asked() and os.environ.get(ENV_MORE, "1").strip().lower() not in ("0", "", "false", "no", "off")


ENV_NAMED = "OMR_INK_GATE_NAMED_INK"


def named_asked() -> bool:
    """`OMR_INK_GATE_NAMED_INK` (ROADMAP 2.383 r2), default ON since 2026-12-07 (Sean: "Land with both on"; 0/false/no/off disables): the gate answers by the ink a WORD names (`detail.own_ink`, filed with `OMR_WORD_OWN_INK`), never by the
    word's rectangle. Needs `OMR_INK_OWNER_ASKED` ON. With `OMR_WORD_OWN_INK` OFF no row names its letters and nothing changes."""
    import os
    return asked() and os.environ.get(ENV_NAMED, "1").strip().lower() not in ("0", "", "false", "no", "off")


def named_strokes(d: Dict[str, Any]) -> Optional[List[int]]:
    """The page strokes a word row NAMES as its letters (`detail.own_ink`, how `letters_by_ink`; empty for a word that names none), or None where the row names no ink
    (every row with `OMR_WORD_OWN_INK` OFF: its rectangle is all there is). Pure."""
    oi = (d or {}).get("own_ink")
    if not (isinstance(oi, dict) and oi.get("how") == "letters_by_ink"):
        return None
    return [int(x[0] if isinstance(x, (list, tuple)) else x) for x in oi.get("page_strokes") or ()]


class _View:
    """A claim row as the gate reads it: the row's own id / value / subject, its detail with `page_strokes` set to the NAMED ink (ROADMAP 2.383 r2)."""

    def __init__(self, row: Any, detail: Dict[str, Any]):
        self.id, self.value, self.subject, self.detail = getattr(row, "id", ""), getattr(row, "value", None), getattr(row, "subject", None), detail


def named_view(row: Any) -> Any:
    """ROADMAP 2.383 r2. THE RULE, as a musician says it: a word claims the letters it names, never the paper or the notes in the box around them. A claim row that names its
    ink is read by that ink (`page_strokes` = the named strokes, `named_ink` true, even when it names none); any other row is returned as it was. NEVER the rectangle of a
    row that names its letters: a stroke inside it that is not named is not the word's. Pure."""
    d = (row.get("detail") if isinstance(row, dict) else getattr(row, "detail", None)) or {}
    n = named_strokes(d)
    if n is None or d.get("page_strokes"):
        return row
    return _View(row, dict(d, page_strokes=n, named_ink=True))


def asked() -> bool:
    """`OMR_INK_OWNER_ASKED` (ROADMAP 2.373), default ON since 2026-12-02 (an explicit 0/false/no/off/empty disables)."""
    import os
    return os.environ.get(ENV_ASKED, "1").strip().lower() not in ("", "0", "false", "no", "off")


def claims_by_page_stroke(claim_rows: Iterable[Any], *, own: Sequence[str] = ()) -> Dict[int, List[Tuple[str, str]]]:
    """`{page stroke ordinal: [(owner, claim row id), ...]}` from `Q.CLAIMED_AREA` rows (dicts or rows) that NAME their page strokes, READ, not a trace,
    not one of `own`. Pure."""
    out: Dict[int, List[Tuple[str, str]]] = {}
    for r in claim_rows:
        d = (r.get("detail") if isinstance(r, dict) else getattr(r, "detail", None)) or {}
        rid = r.get("id") if isinstance(r, dict) else getattr(r, "id", "")
        owner = str(d.get("owner") or "")
        if not owner or owner in TRACE_OWNERS or owner in own or d.get("standing", "READ") != "READ":
            continue
        if d.get("source") in ASKED_BY_THEIR_OWN_RULE:
            continue
        for x in d.get("page_strokes") or ():
            o = int(x[0] if isinstance(x, (list, tuple)) else x)
            lst = out.setdefault(o, [])
            if (owner, rid) not in lst:
                lst.append((owner, str(rid)))
    return out


def box_on_claimed_ink(page_ink: Sequence[Sequence[int]], owners: Dict[int, List[Tuple[str, str]]]) -> Optional[Dict[str, Any]]:
    """The rule above, pure. `page_ink` = the box's `[[page stroke, px, line], ...]`; `owners` = `claims_by_page_stroke`. Returns None (no earlier claim
    holds any of the box's ink) or `{owner, share, held_px, own_px, refuse, margin, claims}`: `own_px` = the box's ink less the LINES no claim holds;
    `share` = the leading owner's px / own_px; `refuse` = share > `MOSTLY`."""
    held: Dict[str, int] = {}
    ids: Dict[str, List[str]] = {}
    own_px = 0
    for e in page_ink or ():
        o, px = int(e[0]), int(e[1])
        line = len(e) > 2 and bool(e[2])
        ws = owners.get(o) or []
        if line and not ws:
            continue                                   # the head's own stem, a barline no claim holds: not the box's ink, not the claim's
        own_px += px
        for k in {w[0] for w in ws}:
            held[k] = held.get(k, 0) + px
            ids.setdefault(k, []).extend(w[1] for w in ws if w[0] == k and w[1] not in ids.get(k, []))
    if not held or own_px <= 0:
        return None
    k = max(sorted(held), key=lambda t: held[t])
    share = held[k] / float(own_px)
    return {"owner": k, "share": round(share, 3), "held_px": held[k], "own_px": own_px, "refuse": share > MOSTLY,
            "margin": round(share - MOSTLY, 3), "claims": ids[k]}


# ROADMAP 2.383 r2 -- THE HEAD ASKS THE DYNAMIC'S INK (flag `OMR_INK_GATE_MORE_DECIDERS`). Sean's 24-tile sheet (2026-12-02, `out/print/not-notes-2384/answers_tiles_24.json`): tiles 6 and 11
# "part of an F", tile 14 "part of an F in SF" were written as notes -- the gate asked a head only about CLAIMED_AREA rows, and a dynamic letter files no such row (its ink is the
# detector's dynamic box, read by the page-wide pass as a page mark of the family `dynamic`). His 12 real notes on the same sheet are the keep-control.
#
# THE RULE, as a musician says it: a piece of a dynamic letter that stands clear of any note is never a notehead; a real note that a letter's tail touches stays a note.
# Asked by ink: more than half of the box's own ink is page strokes a read dynamic box holds (the gate's ordinary share), and the box has no stem of its own. NEVER a box with a
# stem the letter does not hold (a note a letter merely touches), never a dynamic box the page-wide pass did not read as a dynamic (a box on a note head is not a letter). CONVENTION
# ASSUMED: a stemless piece welded to a read letter is the letter's; WHAT WOULD FALSIFY IT: a stemless head (a whole or half note) that a letter touches and Sean calls a note --
# the 12 real notes of the sheet are all stemmed. NOT CONFIRMED beyond two plates.

#: a letter's strokes are cut in the page's frame and its box in the detector's: a pixel or two apart (OURS, as `CLUSTER_SLACK_PX`; NOT CONFIRMED beyond the Litolff and Brahms rows tested)
LETTER_SLACK_PX = 2.0
#: the share of a stroke's own extent that must stand inside a letter's box for the stroke to be the letter's (OURS, set on Sean's judged marks: a note that sits on an f's top has a few rows
#: in the box, a piece of an f welded to a ledger line has half or more; NOT CONFIRMED on another publisher)
LETTER_MOSTLY = 0.5


def stroke_share_in_box(e: Sequence[Any], bb: Sequence[float], slack: float = LETTER_SLACK_PX) -> float:
    """r4. How much of a page stroke's OWN extent (`e` = [id, px, line, x0, y0, x1, y1]) stands inside a box `bb` (+`slack`): the overlap area over the extent's area, 0..1. By the stroke's
    ink extent, never by the box's own centre or its overlap with another box. Pure."""
    x0, y0, x1, y1 = float(e[3]), float(e[4]), float(e[5]), float(e[6])
    w, h = max(x1 - x0, 1.0), max(y1 - y0, 1.0)
    ow = max(0.0, min(x1, bb[2] + slack) - max(x0, bb[0] - slack))
    oh = max(0.0, min(y1, bb[3] + slack) - max(y0, bb[1] - slack))
    return min(1.0, (min(ow, w) * min(oh, h)) / (w * h))


def _mark_claims(ev: Any, box_row: Any, page_ink: Sequence[Sequence[int]], owner: str, prefix: str, skip: Sequence[str] = (), whole_only: bool = False, marks_of: Any = None, inside_box: bool = False, mostly: bool = False, min_share: float = LETTER_MOSTLY, line_min: Optional[float] = None) -> List[Any]:
    """Pseudo claim rows (owner `owner`, `page_strokes` = the ink of each READ box of the head's own cell whose class starts with `prefix`, the page-wide pass's family `owner`),
    or [] where the head has a stem of its own (a page stroke flagged a line that no such box holds), no such box was read, or (`whole_only`) the head's own ink is not wholly
    inside one such box's ink. Reads declared rows only; the caller asks the flag.
    r4 (`inside_box`, ROADMAP 2.383 r4): a line stroke is the mark's own only where MOST of it stands inside the mark's box (`stroke_share_in_box`, by the stroke's own extent); a line stroke
    that runs far past the box (a note's stem welded to a letter's hook is one page stroke that runs far beyond the letter) or has no extent filed is the NOTE's, so the head is never asked.
    `mostly`: the claim holds only the strokes most of which stand inside the box."""
    from .record import Q, Scope
    try:
        cell = box_row.subject.parent()
    except Exception:
        return []
    if cell is None:
        return []
    out: List[Any] = []
    held: Set[int] = set()
    held_in: Set[int] = set()
    mine = {int(e[0]) for e in page_ink or () if not (len(e) > 2 and bool(e[2])) and int(e[0]) >= 0}
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        v = r.value
        if r.subject == box_row.subject or not (isinstance(v, (list, tuple)) and str(v[0]).startswith(prefix)) or str(v[0]) in skip:
            continue
        if not any(str((m.detail or {}).get("family") or "") == owner for m in (marks_of or (lambda sub: ev.rows(Q.PAGE_MARK, subject=sub)))(r.subject)):
            continue                                   # the page-wide pass did not read this box as that mark: no ink of its
        mi = next((((g.detail or {}).get("page_ink")) for g in ev.rows(Q.GLYPH_STROKES, subject=r.subject) if (g.detail or {}).get("page_ink") is not None), None)
        if inside_box:
            bb = (r.detail or {}).get("bbox_page_px")
            held_in.update(int(e[0]) for e in mi or () if bb and len(e) >= 7 and stroke_share_in_box(e, bb) >= (line_min if (line_min is not None and len(e) > 2 and bool(e[2])) else min_share))
            if mostly:
                mi = [e for e in mi or () if bb and len(e) >= 7 and stroke_share_in_box(e, bb) >= min_share]      # r4: a stroke most of which stands outside the letter's box is not the letter's
        strokes = sorted({int(e[0]) for e in mi or () if int(e[0]) >= 0})
        if whole_only and not (mine and mine <= set(strokes)):
            continue
        if strokes:
            held.update(strokes)
            out.append(_View(r, {"owner": owner, "page_strokes": strokes, "standing": "READ", "unit": "page_ink"}))
    if not out:
        return []
    if inside_box:
        # r4: a stem that a READ flag or beam also holds, by ink, is the NOTE's whatever stands beside it (a flag or beam joined to the head's stem is the note's own); the mark's claim never takes it
        pm_of = marks_of or (lambda sub: ev.rows(Q.PAGE_MARK, subject=sub))
        for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
            if r.subject == box_row.subject or not any(str((m.detail or {}).get("family") or "") in ("flag", "beam") for m in pm_of(r.subject)):
                continue
            bb = (r.detail or {}).get("bbox_page_px")
            mi = next((((g.detail or {}).get("page_ink")) for g in ev.rows(Q.GLYPH_STROKES, subject=r.subject) if (g.detail or {}).get("page_ink") is not None), None)
            held_in.difference_update(int(e[0]) for e in mi or () if bb and len(e) >= 7 and stroke_share_in_box(e, bb) >= LETTER_MOSTLY)
    if any(len(e) > 2 and bool(e[2]) and int(e[0]) not in (held_in if inside_box else held) for e in page_ink or ()):
        return []                                      # a stem the mark does not hold (inside_box: most of it): a note the mark touches
    if inside_box and any(s not in held_in for s in stems_standing_on_the_head(ev, cell, page_ink)):
        return []                                      # r7: a stem stands on the head's own ink and the mark does not hold it: a note the mark touches
    return out


# ROADMAP 2.383 r7 -- A STEM STANDING ON THE HEAD IS THE NOTE'S, WHERE THE BOX ENDS (flag `OMR_INK_GATE_MORE_DECIDERS`). Litolff p6 glyph/6/1/9/10/4 (2.154-review tile 8, Sean: "an eighth"), a real black head
# right of a printed f, was refused `claimed_by:page_claim`. CAUSE (STAGED ADJUDICATE, `_mark_claims`): the detector drew a second, wide dynamicF box (/11: score 0.36, 4.25 spaces wide, the f AND the head)
# and the page-wide pass read it as the dynamic; the head's one page stroke lies wholly inside it, so the dynamic "held" the head's whole ink. The guard "the head has a stem of its own" asked only the line
# strokes inside the HEAD'S box -- and this head's stem (page stroke 3337, 57 px up from the head's top) begins where the box ends, so it is in no row of the head's own ink and the guard never fired.
# THE RULE, as a musician says it: a stem standing on a head's ink is the note's, whether or not the head's box reaches it; a letter's own stem is the letter's. NEVER a head asked of a letter that a stem
# stands on and the letter does not hold (most of it inside the letter's box). Joined by ink (the strokes' own extents), never by box. CONVENTION ASSUMED: a vertical stroke that stands end-on against a
# head's blob and runs on beyond it is that head's stem; WHAT WOULD FALSIFY IT: a letter's own tall stroke ending on a head that Sean calls part of the letter (the 24-tile pieces have none).
STEM_ON_HEAD_SLACK_PX = 2.0     # OURS: how near a stem's end stands to the head's blob to be ON it (the strokes are cut in one frame; NOT CONFIRMED beyond Litolff p6 and the r3 / r4 rows tested)


def stems_standing_on_the_head(ev: Any, cell: Any, page_ink: Sequence[Sequence[Any]]) -> Set[int]:
    """r7. The page strokes (any vertical stroke of the head's cell, read from every box's own ink there) that stand end-on against one of the head's own non-line strokes and run on past it, by the
    strokes' extents (`[id, px, line, x0, y0, x1, y1]`, `STEM_ON_HEAD_SLACK_PX`). The head's own line strokes are not asked here (the caller's guard has them). Empty where the head's strokes carry no extent."""
    from .record import Q, Scope
    own = [e for e in page_ink or () if len(e) >= 7 and not e[2] and int(e[0]) >= 0]
    if not own:
        return set()
    mine = {int(e[0]) for e in page_ink or ()}
    sl = STEM_ON_HEAD_SLACK_PX
    out: Set[int] = set()
    for r in ev.rows(Q.GLYPH_STROKES, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        for s in (r.detail or {}).get("page_ink") or ():
            if len(s) < 7 or not s[2] or int(s[0]) < 0 or int(s[0]) in mine or int(s[0]) in out:
                continue
            sx0, sy0, sx1, sy1 = float(s[3]), float(s[4]), float(s[5]), float(s[6])
            for h in own:
                hx0, hy0, hx1, hy1 = float(h[3]), float(h[4]), float(h[5]), float(h[6])
                beside = sx0 <= hx1 + sl and sx1 >= hx0 - sl
                end_on = (sy1 >= hy0 - sl and sy1 <= hy0 + sl + 1.0) or (sy0 <= hy1 + sl and sy0 >= hy1 - sl - 1.0)
                if beside and end_on and (sy1 - sy0) > (hy1 - hy0):
                    out.add(int(s[0]))
                    break
    return out


# ROADMAP 2.401 -- A STEM THAT RUNS PAST THE LETTER'S BOX IS THE NOTE'S (flag `OMR_STEM_PAST_THE_LETTER_IS_THE_NOTES`, default ON; STAGED ADJUDICATE). Litolff p5 `glyph/5/0/8/13/7` (a real black head,
# page head reader's oval `clear`, its own stem up the right side), p7 and Brahms p1 were written in 20261202-night and are refused `claimed_by:page_claim` (owner `dynamic`, share 1.0) since the ink gate
# asked the dynamic's ink (2.383 r2, ON 2026-12-07). CAUSE (`_mark_claims`, r4's "a line stroke is the letter's where MOST of it stands inside the letter's box", 0.5): the detector drew a wide, low-score
# dynamicF box (/15, 0.28) over the big f of the staff above AND the head's stem; 0.75 of the stem's own extent lies inside it, so the stem counts as "the letter's", the guard "the head has a stem the
# letter does not hold" never fires, and the f's box takes the head's ink. The f and the head are separate strokes 24 px apart: the box, not the ink, joined them.
# THE RULE, as a musician says it: a letter's own stem is wholly inside the letter's box; a stem that runs out of the box (a quarter of it, here) is the NOTE's, and a letter does not hold a head whose stem
# it does not hold. NEVER the hook of an f with no head in it: the f's own stem stands wholly inside the f's box (Litolff p7 `glyph/7/0/7/9/2`, p13 `13/0/7/10/7`, Brahms p2 `glyph/2/0/0/2/20`), so those are still
# its ink. The number beside it (`LETTER_STEM_WHOLLY`, OURS, the same 0.8 as `REST_WHOLLY`): NOT CONFIRMED beyond the rows tested; both sides measured on `test_dynamic_never_takes_a_head_2_401`.
ENV_STEM_PAST = "OMR_STEM_PAST_THE_LETTER_IS_THE_NOTES"
LETTER_STEM_WHOLLY = 0.8


def stem_past_the_letter_enabled() -> bool:
    """`OMR_STEM_PAST_THE_LETTER_IS_THE_NOTES` (ROADMAP 2.401), default ON (Sean 2026-12-08; unset = ON, 0/false/no/off/empty disables). Needs `OMR_INK_GATE_MORE_DECIDERS`."""
    import os
    return os.environ.get(ENV_STEM_PAST, "1").strip().lower() not in ("0", "", "false", "no", "off")


def dynamic_ink_claims(ev: Any, box_row: Any, page_ink: Sequence[Sequence[int]], marks_of: Any = None) -> List[Any]:
    """The READ dynamic boxes' ink of the head's cell as claims of owner `dynamic` (module section above)."""
    return _mark_claims(ev, box_row, page_ink, "dynamic", "dynamic", marks_of=marks_of, inside_box=True, mostly=True,
                        line_min=LETTER_STEM_WHOLLY if stem_past_the_letter_enabled() else None)


# ROADMAP 2.383 r3 -- A PIECE OF A REST'S STROKE IS NEVER A NOTEHEAD (flag `OMR_INK_GATE_MORE_DECIDERS`). Sean's tile 2 (24-tile sheet 2026-12-02, Brahms p23 glyph/23/1/2/4/16): "part of an eighth note rest",
# a `noteheadBlackInSpace` box on an eighth rest. THE RULE, as a musician says it: a piece of a rest's stroke that stands clear of any stem is never a notehead; the rest is still written as a rest.
# Asked by ink: every stroke of the box's own ink is a stroke of a READ rest box of its cell, and the box has no stem of its own. NEVER a whole or half rest block (head against block is the
# whole-rest shape rule's, Sean's 2026-11-30 tiles 21, 23, 24: there the REST is right and a twin HEAD claim is the false one -- a claim must be right before it is obeyed); never a rest box the
# page-wide pass did not read as a rest; never a head with a stem the rest does not hold. CONVENTION ASSUMED: a stemless head wholly inside a read quarter / eighth / shorter rest's ink is that
# rest's; WHAT WOULD FALSIFY IT: a real stemless note under a false quarter-rest box (the 12 real notes of the sheet are stemmed).
REST_BLOCKS = ("restWhole", "restHalf", "restDoubleWhole", "restLonga", "restMaxima", "restHBar")      # r4: a multi-bar rest's bar is a block too (Brahms p5, a real eighth note in a "restHBar" box)


# ROADMAP 2.383 r5 -- A HEAD A REST'S BOX ONLY CLIPS IS STILL A NOTE (Sean 2026-12-04, ink-gate sheet tile 6, Litolff p4 glyph/4/1/1/8/1: "Is a quarter note"). CAUSE (STAGED ADJUDICATE, `_mark_claims` on a rest
# box): a detector `restQuarter` box (score 0.37, 12 px wide, 74 px tall) was laid over the chord's STEM and half of its heads; the page-wide pass read it as a rest, and the head's one page stroke (a
# blob of two touching heads, 23 px wide) had 0.503 of its extent inside the box -- a coin flip at the 0.5 bar -- so the rest "held" the whole head and the quarter note was "a piece of the rest".
# THE RULE, as a musician says it: a piece of a rest's stroke is the rest's only where the stroke stands wholly inside the rest's box; a head the box only clips (half in, half out) is a note.
# NEVER a stroke that runs well past the box. CONVENTION ASSUMED: a printed rest's ink lies inside its box (Sean's 2026-11-30 rest tiles; the detector's rest boxes hug the glyph); WHAT WOULD FALSIFY
# IT: a real rest whose ink the detector box covers only by 0.5-0.8 and that a head box is also drawn on. NOT CONFIRMED beyond the Litolff and Brahms rows tested.
REST_WHOLLY = 0.8


#: the cluster's box is cut in the cell's reduced frame, a stroke's extent in the page's: a pixel or two apart (tile 2: 1.3 px). OURS, measured on this one case; NOT CONFIRMED beyond it.
CLUSTER_SLACK_PX = 2.0


def rest_cluster_claims(ev: Any, box_row: Any, page_ink: Sequence[Sequence[Any]]) -> List[Any]:
    """The rest-shaped ink clusters of the head's cell (GATHER's `Q.UNBOXED_REST_SHAPE`: ink no rest box accounts for, read for an eighth or a quarter rest's shape and place by
    `unboxed_rest.eighth_rest_shaped` / `quarter_rest_shaped`) as claims of owner `rest`, where EVERY stroke of the head's own ink lies wholly inside the cluster's ink extent
    (+1 px: the gate's area rule, by ink) and no line stroke of the head runs past it (a note's stem). Sean's tile 2: the detector drew no rest box on the eighth rest, only a notehead box and a double sharp."""
    from .record import Q, Scope
    from .adjudicators import unboxed_rest as UR
    try:
        cell = box_row.subject.parent()
    except Exception:
        return []
    own = [e for e in page_ink or () if int(e[0]) >= 0]          # a rest's long tail is a LINE stroke: it counts, and must lie inside the cluster too (a note's stem runs past it)
    if cell is None or not own or any(len(e) < 7 for e in own):
        return []
    out: List[Any] = []
    for r in ev.rows(Q.UNBOXED_REST_SHAPE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        d = r.detail or {}
        bb = d.get("bbox_page_px")
        if not bb or not (UR.eighth_rest_shaped(d) or UR.quarter_rest_shaped(d)):
            continue
        if all(bb[0] - CLUSTER_SLACK_PX <= e[3] and e[5] <= bb[2] + CLUSTER_SLACK_PX and bb[1] - CLUSTER_SLACK_PX <= e[4] and e[6] <= bb[3] + CLUSTER_SLACK_PX for e in own):
            out.append(_View(r, {"owner": "rest", "page_strokes": sorted(int(e[0]) for e in own), "standing": "READ", "unit": "page_ink"}))
    return out


def rest_ink_claims(ev: Any, box_row: Any, page_ink: Sequence[Sequence[int]], marks_of: Any = None) -> List[Any]:
    """The READ rest boxes' ink (never a whole / half block) of the head's cell as claims of owner `rest`, only where the head's own ink lies wholly inside one of them, and the
    rest-shaped ink clusters no rest box covers (`rest_cluster_claims`) (module section above)."""
    return _mark_claims(ev, box_row, page_ink, "rest", "rest", skip=REST_BLOCKS, whole_only=True, marks_of=marks_of, inside_box=True, mostly=True, min_share=REST_WHOLLY) + rest_cluster_claims(ev, box_row, page_ink)


def ask(ev: Any, box_row: Any, family: str = "head", claims: Optional[Sequence[Any]] = None, *,
        strokes_of: Any = None, refused_as_head: Any = None, register_ruled: Iterable[str] = (), marks_of: Any = None) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.373, ADJUDICATE: the one question for one box, read from its decision's own evidence (it must declare `Q.GLYPH_STROKES` and
    `Q.CLAIMED_AREA`): the box's ink by page stroke, and every page claim filed on its page, staff or cell. None with the flag off, or where the box has
    no `page_ink` fact (a record gathered before 2.373: said in `missing`, never read as "nothing claimed").
    r3: `register_ruled` = the claim row ids the register's rule table already ruled on for this box (its finding's `used`): never asked again here; and
    a head box the page head reader read (`own_head_read`) sets aside every claim but a rest's, a whole rest's or a barline's (module section above)."""
    if not asked() or box_row is None:
        return None
    from .record import Q, Scope, Subject
    # the decider may read its own declared rows and hand them in (`strokes_of(subject)`, `refused_as_head(subject)`), so its `wants` are read in its body
    if strokes_of is None:
        strokes_of = lambda s: ev.rows(Q.GLYPH_STROKES, subject=s)                                       # noqa: E731
    if refused_as_head is None:
        refused_as_head = lambda s: ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=s)                  # noqa: E731
    gs = strokes_of(box_row.subject)
    pi = next((((r.detail or {}).get("page_ink")) for r in gs if (r.detail or {}).get("page_ink") is not None), None)
    if pi is None:
        return {"missing": "page_ink", "refuse": False}
    if claims is None:
        claims = ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=box_row.subject)
    named = named_asked()
    if named:
        claims = [named_view(c) for c in claims]                          # ROADMAP 2.383 r2: a word that names its letters is asked by them, never by its rectangle
    dyn_claims = (dynamic_ink_claims(ev, box_row, pi, marks_of) + rest_ink_claims(ev, box_row, pi, marks_of)) if family == "head" and more_asked() else []      # 2.383 r2 / r3: the head asks a dynamic's and a rest's ink too
    if dyn_claims:
        claims = list(claims) + dyn_claims
    # a claim must be right before it is obeyed (module section above): a claim filed from boxes (a page head claim's `members`) is set aside where
    # every one was refused as a head, or one is a twin of this box on the same ink
    me = box_row.subject.to_key() if hasattr(box_row.subject, "to_key") else str(box_row.subject)
    under = {int(e[0]) for e in pi}
    kept, set_aside = [], []
    head_read = own_head_read(me, pi, claims) if family == "head" else None      # r3: the page head reader read this box's own oval
    for c in claims:
        d = c.detail or {}
        if not under & {int(x[0] if isinstance(x, (list, tuple)) else x) for x in (d.get("page_strokes") or ())}:
            continue                                   # a claim on none of this box's ink: nothing to ask of it
        if head_read is not None and str(d.get("owner") or "") not in OWN_KINDS.get(family, ()) + NOT_SET_ASIDE_BY_A_HEAD_READ + (("dynamic", "rest") if dyn_claims else ()):
            set_aside.append([c.id, str(d.get("owner") or ""), "own_head_read"])
            continue                                   # r3: a head that touches the mark; the shared ink is both marks'
        members = [m for m in (d.get("members") or ()) if str(m) != me]
        if not members or str(d.get("owner") or "") in OWN_KINDS.get(family, ()):
            kept.append(c)
            continue
        refused, ink = set(), {}
        for m in members:
            try:
                ms = Subject.from_key(str(m))
            except Exception:
                continue
            v = refused_as_head(ms) if family != "head" else None
            if v is not None and v.value is True:
                refused.add(str(m))
            mi = next((((r.detail or {}).get("page_ink")) for r in strokes_of(ms)
                       if (r.detail or {}).get("page_ink") is not None), None)
            if mi is not None:
                ink[str(m)] = mi
        why = claim_not_obeyed(members, pi, ink, refused, [x[0] if isinstance(x, (list, tuple)) else x for x in (d.get("page_strokes") or ())])
        if why is None:
            kept.append(c)
        else:
            set_aside.append([c.id, str(d.get("owner") or ""), why])
    # r2: the register's AREA claims, asked by ink (a stroke all of whose ink is inside) -- r3: never one the register already ruled on for this box
    # (its rule table is that claim's answer: a word over a stemmed head narrows, 2.221), never over a head the page head reader read
    ruled = {str(x) for x in register_ruled or ()}
    # ROADMAP 2.626 round 2 (switch OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING, LANDED ON 2026-12-24, default ON; GATHER files `heads_left_out_by_ink` only with it ON): a dynamic claim that measured THIS
    # head by its letters' ink and found it not the letters' is never asked of it by its rectangle (Trumpet bar 98, full-size Litolff p3: the f's rectangle holds the G3's strokes)
    ruled |= {str(getattr(c, "id", "")) for c in claims if me in (((getattr(c, "detail", None) or {}).get("heads_left_out_by_ink")) or {})}
    if head_read is None:
        kept = kept + area_claims_by_ink(pi, [c for c in claims if str(getattr(c, "id", "")) not in ruled], skip_named=named)
    else:
        set_aside.extend([a["id"], a["detail"]["owner"], "own_head_read"] for a in area_claims_by_ink(pi, claims, skip_named=named))
    got = box_on_claimed_ink(pi, claims_by_page_stroke(kept, own=OWN_KINDS.get(family, ())))
    if got is not None:
        got["glyph_strokes"] = [r.id for r in gs]
        if set_aside:
            got["set_aside"] = set_aside
    elif set_aside:
        got = {"refuse": False, "set_aside": set_aside}
    return got


def _wants():
    from .record import Q
    return (Q.PAGE_STROKE, Q.STROKE, Q.GLYPH_STROKES, Q.GLYPH_BOX, Q.CLAIMED_AREA), (Q.STROKE_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.DURATION)


OBS_WANTS, VERDICT_WANTS = _wants()
#: what an ADJUDICATE decision calling `InkOwners.from_evidence` must declare in its `wants`
WANTS = OBS_WANTS + VERDICT_WANTS
