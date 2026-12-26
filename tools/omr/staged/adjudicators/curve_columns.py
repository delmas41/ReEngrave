"""ROADMAP 2.670 -- a curve nothing attached, placed by where its ends stand in the bar (STAGED ADJUDICATE; switch `OMR_UNATTACHED_CURVE_BY_ITS_COLUMNS`,
built OFF: nothing is filed switched off). The rule, its nevers and what is ink or box are `unattached_curve_columns`'s docstring; this module reads the
record's rows and verdicts into its pure helpers and files ONE verdict per page (`Q.UNATTACHED_CURVE_BY_COLUMNS`), its `detail["runs"]` one entry per run
`Q.PAGE_ARC_BINDING` left unattached: the tie it reads (`status: tie`, `start`, `stop`, each end's column, the page's offsets and the margins) or the
refusal with its candidates and signed margin. It never rewrites the binding verdict; EXPORT connects what it decides (`export._unattached_curve_ties`).

WHY HERE: the binding (`Q.PAGE_ARC_BINDING`) is decided before any note has a place in its bar; the columns of a staff's bar (`Q.EVENT`), its voices
(`Q.VOICES`), each note's length (`Q.DURATION`) and the meter in force (`Q.METER`) are decided later -- so this step stands after `Q.ONSET_COLUMN` and
`Q.VOICES` (`adjudicate.ORDER`). ADJUDICATE reads a frozen log: placed earlier, every one of them would read None.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..adjudicate import Checkable, Evidence, Ruling, decision
from .. import record as R
from .. import unattached_curve_columns as UC
from ..record import Kind, Outcome, Q, Scope


def _ink_ends(detail: Dict[str, Any], entry: Dict[str, Any]) -> Optional[Tuple[float, float, float, float, float]]:
    """The run's two ink tips -- `(x_left, x_right, page space, y_left, y_right)`: `tip_ends`, else `core_ends`, cut to the run's piece -- the seen-not-joined drawing's own choice
    (`arc_seen_not_joined.line_ink`)."""
    from .. import arc_seen_not_joined as ASNJ
    ik = ASNJ.line_ink({"lines": {str(entry.get("row")): detail}}, entry)
    if ik is None or not ik.get("sp"):
        return None
    ta, tb = sorted(([float(t[0]), float(t[1])] for t in ik["tips"][:2]), key=lambda t: t[0])
    return ta[0], tb[0], float(ik["sp"]), ta[1], tb[1]


#: `Q.DURATION`'s refusal for a box that is no note at all (`rhythm._not_a_note_mark`)
NOT_A_NOTE = "not_a_note_mark"


class _Page:
    """The page's notes as ADJUDICATE holds them at this point, read once per staff and cell: columns (events) with their heads' ink x, voices,
    lengths and places. Every read goes through `ev` (its `wants`)."""

    def __init__(self, ev: Evidence):
        self.ev = ev
        self._cells: Dict[str, Dict[int, Tuple[float, float]]] = {}
        self._cols: Dict[str, List[Dict[str, Any]]] = {}
        self._voices: Dict[str, Any] = {}
        self.box_x_heads = 0
        self.ink_x_heads = 0

    def cells(self, staff: str) -> Dict[int, Tuple[float, float]]:
        if staff not in self._cells:
            out: Dict[int, Tuple[float, float]] = {}
            for crow in self.ev.rows(Q.CELL_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=R.Subject.from_key(staff)):
                if isinstance(crow.value, (list, tuple)) and len(crow.value) == 4 and crow.subject.cell is not None:
                    out[int(crow.subject.cell)] = (float(crow.value[0]), float(crow.value[2]))
            self._cells[staff] = out
        return self._cells[staff]

    def cell_of(self, staff: str, x: float) -> Optional[int]:
        for c, (x0, x1) in sorted(self.cells(staff).items()):
            if x0 - 1.0 <= x <= x1 + 1.0:
                return c
        return None

    def _box(self, gkey: str) -> Optional[List[float]]:
        rows = self.ev.rows(Q.GLYPH_BOX, subject=R.Subject.from_key(gkey))
        b = (rows[-1].detail or {}).get("bbox_page_px") if rows else None
        return [float(v) for v in b] if b and len(b) == 4 else None

    def head_x(self, gkey: str) -> Optional[float]:
        """A head's column x: its own ink's centre (`Q.HEAD_INK` `trimmed`), else its box's centre (counted)."""
        for r in self.ev.rows(Q.HEAD_INK, subject=R.Subject.from_key(gkey)):
            t = (r.detail or {}).get("trimmed")
            if t and len(t) == 4:
                self.ink_x_heads += 1
                return (float(t[0]) + float(t[2])) / 2.0
        b = self._box(gkey)
        if b is None:
            return None
        self.box_x_heads += 1
        return (b[0] + b[2]) / 2.0

    def columns(self, cell_key: str) -> List[Dict[str, Any]]:
        """The bar's columns on this staff, in x order: `{"key", "x", "glyphs", "heads" (note glyph keys), "rest": bool, "beats"}`."""
        if cell_key in self._cols:
            return self._cols[cell_key]
        out: List[Dict[str, Any]] = []
        v = self.ev.verdict(Q.EVENT, subject=R.Subject.from_key(cell_key))
        if v is not None and v.outcome is Outcome.DECIDED and isinstance(v.value, dict):
            for i, e in enumerate(v.value.get("events") or ()):
                staff_key = R.Subject.from_key(cell_key).at(Kind.STAFF).to_key()
                gl = []
                for g in e.get("glyphs") or ():
                    gk = "%s/%s" % (cell_key.replace("cell/", "glyph/", 1), g)
                    ow = self.ev.verdict(Q.GLYPH_OWNER, subject=R.Subject.from_key(gk))
                    if ow is not None and ow.outcome is Outcome.DECIDED and isinstance(ow.value, str) and ow.value != staff_key:
                        continue          # another staff's note standing in this bar's box: not a column of this staff
                    gl.append(gk)
                heads, rests, lens, xs = [], [], [], []
                for g in gl:
                    dv = self.ev.verdict(Q.DURATION, subject=R.Subject.from_key(g))
                    if dv is not None and dv.outcome is Outcome.ABSTAINED and dv.reason == NOT_A_NOTE:
                        continue      # the duration reader found this box is no note at all (a sign, a meter digit): not part of a column
                    val = dv.value if dv is not None and dv.outcome is Outcome.DECIDED and isinstance(dv.value, dict) else None
                    lens.append(None if val is None else val.get("beats"))
                    is_rest = bool(val and val.get("is_rest")) or e.get("kind") == "rest"
                    if is_rest:
                        rests.append((g, val))
                        b = self._box(g)
                        if b is not None:
                            xs.append((b[0] + b[2]) / 2.0)
                    else:
                        heads.append(g)
                        hx = self.head_x(g)
                        if hx is not None:
                            xs.append(hx)
                if not xs:
                    continue
                same = {round(float(x), 6) for x in lens if x is not None}
                beats = next(iter(same)) if len(same) == 1 and None not in lens else None
                whole_rest = bool(rests) and not heads and any((val or {}).get("written") == 4.0 for _g, val in rests)
                out.append({"key": "%s#%d" % (cell_key, i), "x": sum(xs) / len(xs), "glyphs": gl, "heads": heads, "rest": not heads,
                            "beats": beats, "whole_rest": whole_rest, "index": [int(g.rsplit("/", 1)[1]) for g in gl]})
        out.sort(key=lambda c: c["x"])
        self._cols[cell_key] = out
        return out

    def voices(self, cell_key: str) -> Optional[List[List[str]]]:
        """Each voice of the bar as its column keys in x order, or None where the voices were not decided."""
        if cell_key not in self._voices:
            v = self.ev.verdict(Q.VOICES, subject=R.Subject.from_key(cell_key))
            cols = self.columns(cell_key)
            res = None
            if v is not None and v.outcome is Outcome.DECIDED and isinstance(v.value, dict) and v.value.get("voices"):
                every = set(int(g) for g in v.value.get("rests_in_every_voice") or ())
                res = []
                for vg in v.value["voices"]:
                    s = set(int(g) for g in vg) | every
                    res.append([c["key"] for c in cols if s & set(c["index"])])
            elif v is not None and v.outcome is Outcome.DECIDED:
                res = [[c["key"] for c in cols]]
            self._voices[cell_key] = res
        return self._voices[cell_key]

    def bar_beats(self, cell_key: str) -> Optional[float]:
        sub = R.Subject.from_key(cell_key)
        mv = self.ev.verdict(Q.METER, subject=sub.at(Kind.SYSTEM))
        if mv is None or mv.outcome is not Outcome.DECIDED or not isinstance(mv.value, dict):
            return None
        segs = mv.value.get("segments") or [mv.value]
        seg = None
        for s in segs:
            if int(s.get("from_cell") or 0) <= int(sub.cell or 0):
                seg = s
        try:
            return float(seg["numerator"]) * 4.0 / float(seg["denominator"])
        except (TypeError, KeyError, ValueError, ZeroDivisionError):
            return None

    def adds_up(self, cell_key: str) -> Tuple[Optional[bool], Optional[str]]:
        vs = self.voices(cell_key)
        if vs is None:
            return None, UC.BAR_SUM_UNREAD
        by = {c["key"]: c for c in self.columns(cell_key)}
        return UC.bar_adds_up([[{"beats": by[k]["beats"], "whole_rest": by[k]["whole_rest"]} for k in v] for v in vs], self.bar_beats(cell_key))

    def head_box(self, gkey: str) -> Optional[List[float]]:
        """A head's own ink box (`Q.HEAD_INK` `trimmed`), else its box."""
        for r in self.ev.rows(Q.HEAD_INK, subject=R.Subject.from_key(gkey)):
            t = (r.detail or {}).get("trimmed")
            if t and len(t) == 4:
                return [float(v) for v in t]
        return self._box(gkey)

    def head_y(self, gkey: str) -> Optional[float]:
        """A head's height: its own ink's centre (`Q.HEAD_INK` `trimmed`), else its box's centre."""
        for r in self.ev.rows(Q.HEAD_INK, subject=R.Subject.from_key(gkey)):
            t = (r.detail or {}).get("trimmed")
            if t and len(t) == 4:
                return (float(t[1]) + float(t[3])) / 2.0
        b = self._box(gkey)
        return None if b is None else (b[1] + b[3]) / 2.0

    def head_info(self, gkey: str) -> Dict[str, Any]:
        from .ownership import _head_step, _guessed_steps

        class _Row:
            def __init__(self, s):
                self.subject = s
        row = _Row(R.Subject.from_key(gkey))
        step, src = _head_step(self.ev, row)
        g = _guessed_steps(self.ev, row)
        return {"glyph": gkey, "step": step, "step_source": src, "guessed": bool(g), "guesses": g, "y": self.head_y(gkey)}

    def sign_state(self, gkey: str) -> Tuple[str, Optional[str]]:
        from .ownership import _accidental_state, _printed_alteration
        rows = self.ev.rows(Q.GLYPH_BOX, subject=R.Subject.from_key(gkey))
        b = self._box(gkey)
        if not rows or b is None:
            return "unknown", None
        head = (rows[-1], 0, (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0, b[2] - b[0], b[3] - b[1])
        st = _accidental_state(self.ev, head)
        return st, (_printed_alteration(self.ev, head) if st == "printed" else None)


def _between(page: _Page, cell_a: str, cell_b: str, ca: Dict[str, Any], cb: Dict[str, Any]) -> List[str]:
    """The columns of the curve's staff standing in ink between its two columns (x strictly between): every one where the bar's voices are
    unread, else those sharing a voice with either end's column. Read from the heads and rests on the page, never the bar's sum."""
    lo, hi = ca["x"], cb["x"]
    out = []
    for ck in dict.fromkeys((cell_a, cell_b)):
        vs = page.voices(ck)
        mine = None
        if vs is not None:
            mine = set()
            for v in vs:
                if ca["key"] in v or cb["key"] in v:
                    mine.update(v)
            if not mine:
                mine = None
        for c in page.columns(ck):
            if c["key"] in (ca["key"], cb["key"]) or not (lo < c["x"] < hi):
                continue
            if mine is None or c["key"] in mine:
                out.append(c["key"])
    return out


def _voice_order(page: _Page, cell_a: str, cell_b: str, ka: str, kb: str) -> Tuple[bool, Optional[str]]:
    """Columns `ka` (bar A) and `kb` (bar B) are neighbours in one voice: inside one bar, next to each other in a voice holding both and in no voice
    holding both with anything between; across a barline, `ka` the last of every voice it is in and `kb` the first of every voice it is in."""
    va, vb = page.voices(cell_a), page.voices(cell_b)
    if va is None or vb is None:
        return False, UC.VOICES_UNREAD
    if cell_a == cell_b:
        holding = [v for v in va if ka in v and kb in v]
        if holding and all(UC.neighbours_in_voice(v, ka, kb) for v in holding):
            return True, None
        return False, UC.NOT_NEIGHBOURS
    last = [v for v in va if ka in v]
    first = [v for v in vb if kb in v]
    if last and first and all(v[-1] == ka for v in last) and all(v[0] == kb for v in first):
        return True, None
    return False, UC.NOT_NEIGHBOURS


@decision(
    quantity=Q.UNATTACHED_CURVE_BY_COLUMNS,
    checkable=Checkable.MIXED,
    checked_by=("EXPORT writes a tie only where its two placed pitches sound one pitch and the file joins neither note already (counted otherwise)",
                "Sean's bar truth on the truth pages: the two notes are his tie's (ROADMAP 2.670 dry run)"),
    implicates=(Q.PAGE_ARC_BINDING, Q.EVENT, Q.VOICES, Q.DURATION),
    composed_from=(Q.PAGE_ARC, Q.PAGE_ARC_BINDING, Q.EVENT, Q.HEAD_INK),
    scope=Kind.PAGE,
    wants=(Q.PAGE_ARC, Q.PAGE_ARC_BINDING, Q.TIE_PAIR, Q.GLYPH_OWNER, Q.CELL_BOX, Q.EVENT, Q.VOICES, Q.DURATION, Q.METER, Q.HEAD_INK, Q.GLYPH_BOX,
           Q.NOTEHEAD_POSITION, Q.HALF_NOTE_HEAD_PLACE, Q.NOTEHEAD_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION_INK, Q.ACCIDENTAL_STAFF_POSITION,
           Q.ACCIDENTAL_OWNER),
    subjects_from=Q.PAGE_ARC,
    reasons=("read_by_columns", "none_read", "nothing_unattached", "no_binding", UC.TOO_FEW_ATTACHED_TIES),
)
def adjudicate_unattached_curve_by_columns(ev: Evidence) -> Ruling:
    """A traced curve today's binder left unattached, whose two ends each stand over ONE note-column of its own staff in its bar, on two notes that
    stand on the same line or space at neighbouring columns of one voice, is a TIE between those two notes -- GUESSED (EXPORT writes it blue). Never
    where two columns fit an end, never in a bar that does not add up, never on a curve already attached, never a note invented, never across a
    system's end, never from the whole system's columns. One verdict per page; every run it does not read keeps its refusal and candidates."""
    bv = ev.verdict(Q.PAGE_ARC_BINDING)
    if bv is None or not isinstance(bv.detail, dict) or not bv.detail.get("runs"):
        return Ruling.abstain("no_binding")
    runs = list(bv.detail.get("runs") or ())
    targets = [e for e in runs if UC.is_unattached(e)]
    if not targets:
        return Ruling.abstain("nothing_unattached")
    rows = {r.id: dict(r.detail or {}) for r in ev.rows(Q.PAGE_ARC, scope=Scope.SELF_AND_DESCENDANTS, subject=ev.subject) if r.value == "run"}
    page = _Page(ev)
    # the page's offsets, from its own ties today's binder attached: tips (ink) against the two notes' columns (head ink)
    meas = []
    heights: List[float] = []
    for e in runs:
        if e.get("status") != "written" or e.get("kind") != "tie" or not e.get("start") or not e.get("stop") or str(e["start"])[:6] != "glyph/":
            continue
        d = rows.get(e.get("row"))
        ends = _ink_ends(d, e) if d else None
        ha, hb = page.head_x(str(e["start"])), page.head_x(str(e["stop"]))
        if ends and ha is not None and hb is not None:
            meas.append((ends[0], ends[1], ha, hb, ends[2]))          # (x tips, head columns, space)
            ya, yb = page.head_y(str(e["start"])), page.head_y(str(e["stop"]))
            if ya is not None and yb is not None:
                heights.append(max(abs(ends[3] - ya), abs(ends[4] - yb)) / ends[2])
    page.box_x_heads = page.ink_x_heads = 0          # count only the columns the rule itself reads
    offs = UC.page_offsets(meas, heights)
    if offs is None:
        return Ruling.abstain(UC.TOO_FEW_ATTACHED_TIES, attached_ties=len(meas), needed=UC.MIN_PAGE_TIES, unattached=len(targets))
    joined = set()
    for e in runs:
        if e.get("status") == "written" and e.get("start") and e.get("stop"):
            # a note starts (or ends) only one tie; a slur may start where a tie starts, so a written slur blocks only the same two notes
            if e.get("kind") == UC.KIND_TIE:
                joined.add(("start", str(e["start"])))
                joined.add(("stop", str(e["stop"])))
            joined.add(("pair", str(e["start"]), str(e["stop"])))
    out: List[Dict[str, Any]] = []
    for e in targets:
        out.append(_read_run(ev, page, e, rows.get(e.get("row")), offs, joined))
    n_tie = sum(1 for x in out if x["status"] == UC.TIE)
    value = {"unattached": len(out), "ties": n_tie}
    det = {"runs": out, "offsets": offs, "heights": sorted(round(h, 2) for h in heights), "ink_x_heads": page.ink_x_heads, "box_x_heads": page.box_x_heads}
    used = tuple(dict.fromkeys([bv.id]))
    return Ruling(value=value, reason="read_by_columns" if n_tie else "none_read", used=used, detail=det)


def _read_run(ev: Evidence, page: _Page, e: Dict[str, Any], d: Optional[Dict[str, Any]], offs: Dict[str, Any], joined: set) -> Dict[str, Any]:
    res: Dict[str, Any] = {"row": e.get("row"), "piece": e.get("piece"), "ordinal": e.get("ordinal"), "home": e.get("home"),
                           "witnesses": list(e.get("witnesses") or ()), "binder_why": e.get("why")}

    def refuse(why: str, **kw: Any) -> Dict[str, Any]:
        res.update(status=why, **kw)
        return res

    old = {}
    for w in e.get("witnesses") or ():
        tv = ev.verdict(Q.TIE_PAIR, subject=R.Subject.from_key(str(w)))
        if tv is not None and tv.outcome is Outcome.DECIDED and isinstance(tv.value, dict):
            old[str(w)] = {"start": tv.value.get("start"), "stop": tv.value.get("stop"), "reason": tv.reason}
    if old:
        # what the older box reader pairs from this curve's boxes: recorded, not decided here -- whether the FILE still writes that tie is
        # EXPORT's to say (it retires and replaces box pairs), and EXPORT refuses a tie where the file already ties either note
        res["old_reader_pairs"] = old
    staff = str(e.get("home") or "")
    if not staff.startswith("staff/"):
        return refuse(UC.NO_STAFF)
    ends = _ink_ends(d, e) if d else None
    if ends is None:
        return refuse(UC.NO_INK_ENDS)
    x0, x1, sp, y0, y1 = ends
    res.update(tips_x=[round(x0, 1), round(x1, 1)], tips_y=[round(y0, 1), round(y1, 1)], space_px=round(sp, 2))
    picks = []
    chosen: Dict[str, str] = {}
    for side, tip, off in (("start", x0, offs["start"]), ("stop", x1, offs["stop"])):
        if UC.END_PICK == "head":
            want = tip - off * sp if side == "start" else tip + off * sp
            cells = [c for c in dict.fromkeys((page.cell_of(staff, tip), page.cell_of(staff, want))) if c is not None]
            if not cells:
                return refuse(UC.NO_BAR, side=side)
            cols = [c for cc in cells for c in page.columns("%s/%d" % (staff.replace("staff/", "cell/", 1), cc))]
            hs = []
            for c in cols:
                for g in c["heads"]:
                    b = page.head_box(g)
                    if b is not None:
                        hs.append({"glyph": g, "column": c["key"], "step": page.head_info(g).get("step"), "box": b, "col": c})
            got = UC.head_at_end(tip, y0 if side == "start" else y1, side, hs, sp)
            res[side + "_end"] = {k: got.get(k) for k in ("fit_spaces", "margin_spaces", "candidates")}
            if got["head"] is None:
                return refuse(got["why"], side=side)
            picks.append(got["head"]["col"])
            chosen[side] = got["head"]["glyph"]
            continue
        want = tip - off * sp if side == "start" else tip + off * sp
        cells = [c for c in dict.fromkeys((page.cell_of(staff, tip), page.cell_of(staff, want))) if c is not None]
        if not cells:
            return refuse(UC.NO_BAR, side=side)
        cols = [c for cc in cells for c in page.columns("%s/%d" % (staff.replace("staff/", "cell/", 1), cc))]
        got = UC.column_at_end(tip, off, side, cols, sp)
        res[side + "_end"] = {k: got.get(k) for k in ("want_x", "fit_spaces", "margin_spaces", "candidates")}
        if got["column"] is None:
            return refuse(got["why"], side=side)
        picks.append(cols[got["column"]])
    ca, cb = picks
    if ca["key"] == cb["key"]:
        return refuse(UC.BOTH_ENDS_ONE_COLUMN)
    if ca["rest"] or cb["rest"]:
        return refuse(UC.END_OVER_A_REST, side="start" if ca["rest"] else "stop")
    if not ca["heads"] or not cb["heads"]:
        return refuse(UC.END_OVER_NO_NOTE)
    cell_a, cell_b = ca["key"].split("#")[0], cb["key"].split("#")[0]
    na, nb = int(cell_a.rsplit("/", 1)[1]), int(cell_b.rsplit("/", 1)[1])
    if nb < na or nb > na + 1:
        return refuse(UC.TOO_FAR_APART, cells=[na, nb])
    if UC.BAR_TEST == "sum":
        for ck in dict.fromkeys((cell_a, cell_b)):
            ok, why = page.adds_up(ck)
            if not ok:
                return refuse(why, cell=ck)
    if UC.BAR_TEST in ("sum", "none"):
        ok, why = _voice_order(page, cell_a, cell_b, ca["key"], cb["key"])
        if not ok:
            return refuse(why)
    else:
        between = _between(page, cell_a, cell_b, ca, cb)
        if between:
            return refuse(UC.SOMETHING_BETWEEN, between=between)
    if UC.END_PICK == "head":
        ia, ib = page.head_info(chosen["start"]), page.head_info(chosen["stop"])
        pdet = {"steps": [ia.get("step"), ib.get("step")]}
        if ia.get("step") is None or ib.get("step") is None or ia.get("guessed") or ib.get("guessed"):
            pair, why = None, UC.PLACE_GUESSED_OR_UNREAD
        elif int(ia["step"]) != int(ib["step"]):
            pair, why = None, UC.NOT_ONE_LINE_OR_SPACE
        else:
            pair, why = (chosen["start"], chosen["stop"]), UC.TIE
    else:
        pair, why, pdet = UC.tied_pair([page.head_info(g) for g in ca["heads"]], [page.head_info(g) for g in cb["heads"]], y0, y1, sp,
                                       offs.get("beside"))
    res["places"] = pdet
    if pair is None:
        return refuse(why)
    a, b = pair
    for side, head in (("left", a), ("right", b)):
        bound = (e.get(side) or {}).get("head")
        if bound and str(bound) != head:
            return refuse(UC.BINDER_BOUND_ELSEWHERE, side=side, bound=str(bound), column_note=head)
    if ("start", a) in joined or ("stop", b) in joined or ("pair", a, b) in joined:
        return refuse(UC.NOTES_ALREADY_JOINED, start=a, stop=b)
    sa, alt_a = page.sign_state(a)
    sb, alt_b = page.sign_state(b)
    res["signs"] = {"start": [sa, alt_a], "stop": [sb, alt_b]}
    if not UC.sign_allows_tie(sb, sa, alt_b, alt_a):
        return refuse(UC.SECOND_NOTE_PRINTS_A_SIGN, start=a, stop=b)
    res.update(status=UC.TIE, kind=UC.KIND_TIE, start=a, stop=b, crosses_barline=cell_a != cell_b,
               columns=[ca["key"], cb["key"]], candidates=[UC.KIND_TIE, UC.NOT_JOINED], rule=UC.RULE)
    return res
