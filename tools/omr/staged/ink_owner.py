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
            if d.get("unit") in ("page_ink", "ink") and named:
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

    def owned_page_strokes(self, *, marks_only: bool = True) -> Dict[int, List[Owner]]:
        return {o: ws for o in self._page if (ws := self.page_stroke(o, marks_only=marks_only))}


def _wants():
    from .record import Q
    return (Q.PAGE_STROKE, Q.STROKE, Q.GLYPH_STROKES, Q.GLYPH_BOX, Q.CLAIMED_AREA), (Q.STROKE_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.DURATION)


OBS_WANTS, VERDICT_WANTS = _wants()
#: what an ADJUDICATE decision calling `InkOwners.from_evidence` must declare in its `wants`
WANTS = OBS_WANTS + VERDICT_WANTS
