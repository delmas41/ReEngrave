"""ROADMAP 2.715 (switch `OMR_MARK_WRITTEN_AT_ITS_NOTE`, default ON), STAGED EXPORT: a dynamic or a word is written at the note it is printed with.

THE CAUSE. The two page writers (`export._part_xml`, `lilypond._render_bar_body`) wrote every dynamic and word before the bar's first note, because the
marks carry a PAGE x and the written events a CELL x. That reason no longer holds: every notehead and rest glyph now has its place on the page
(`Q.HEAD_INK`'s trimmed ink, `Q.PAGE_STROKE`, the glyph's page box), so the mark and the note are compared in ONE frame, the page's.

THE RULE IS SEAN'S (2026-10-09): "If it is on a note, it starts on the note. If it's between notes, it impacts the next one coming up."; "a 2"
(2026-12-28): "It belongs over the second note". A rest is a place too (his answers hold marks on rests). A dynamic stands on the note its own letters stand
over or under (`text.anchor_for_extent`, the one rule 2.68 already used); a word begins where its FIRST letter stands, however far it runs on.

NEVER: a mark is never moved to another bar or staff (that is 2.550's and the owner rules'), its reading and colour never change, and it is never placed
by a guess: where no note or rest of its own bar answers, or the one that does is not written, it stays at the bar's start, counted with the reason.
A red `unread text` word is not a mark's own word: it stays where it is.

INK OR BOX. Mark: a dynamic read off the page -- its own ink (`dynamic_page_read`); a dynamic spelled from letter boxes -- the page's strokes standing in
those boxes, else the boxes; a word -- the ink components of its line (`direction_word`). Note: the head's own trimmed ink (`Q.HEAD_INK`), else the
strokes in its box, else the box. Rest: the strokes in its box, else the box. Each row of `LOG` says which.
"""
from __future__ import annotations

import collections
import json
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .record import Q

ENV = "OMR_MARK_WRITTEN_AT_ITS_NOTE"
#: the kinds of `Cell.directions` this places; `words_unread` (red) is left at the bar's start
PLACED_KINDS = ("dynamics", "dynamics_guess", "words", "words_guess", "marking")
#: what the last export did: one row per mark (the lane's measure and the report read it; nothing else does)
LOG: List[Dict[str, Any]] = []

Extent = Tuple[float, float, str]                    # a note's or rest's x0, x1 in page pixels, and "ink" or "box"
MarkExtent = Tuple[float, float, str, float, float]  # the same for a mark, and the top and bottom of the line it is printed on


def enabled() -> bool:
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def words_in_order(words: Sequence[Any], detail: Dict[str, Any]) -> List[Optional[Dict[str, Any]]]:
    """For each word a verdict decided, ITS OWN entry in the verdict's detail: the first `p` takes the first `p`, the second the second. The writer
    looked an entry up by its text, so of two `p` in one bar both got one place (Litolff p5 Cello 145)."""
    left: Dict[Any, List[Dict[str, Any]]] = collections.defaultdict(list)
    for w in detail.get("words") or ():
        if isinstance(w, dict):
            left[w.get("text")].append(w)
    return [left[t].pop(0) if left.get(t) else None for t in words]


class _Index:
    """The page-frame extents this module needs, read once per record."""

    def __init__(self, rec: Any) -> None:
        self.head: Dict[str, Tuple[float, float]] = {}
        self.box: Dict[str, Tuple[float, float, float, float]] = {}
        self.row: Dict[str, Tuple[float, float, float, float]] = {}      # dynamic letters and page-read dynamics, by row id
        self.words: Dict[Tuple[int, int, str], Tuple[float, float, float, float]] = {}
        self.word_row: Dict[str, Tuple[float, float, float, float]] = {}
        self.taken: Dict[int, List[Tuple[float, float, float, float]]] = collections.defaultdict(list)     # boxes of dynamic letters, heads and rests
        strokes: Dict[int, Dict[int, List[Tuple[float, float, float, float]]]] = collections.defaultdict(lambda: collections.defaultdict(list))
        spaces: Dict[int, List[float]] = collections.defaultdict(list)
        for rows in (rec.observations, rec.abstentions):
            for o in rows:
                q, d = o["quantity"], o.get("detail") or {}
                if q == Q.HEAD_INK and d.get("trimmed"):
                    self.head[o["subject"]] = (float(d["trimmed"][0]), float(d["trimmed"][2]))
                    continue
                b = d.get("bbox_page_px")
                if not b or len(b) != 4:
                    continue
                b = tuple(float(v) for v in b)
                if q == Q.GLYPH_BOX:
                    self.box[o["subject"]] = b
                    if str(o.get("value") or "").startswith(("dynamic", "notehead", "rest")):
                        self.taken[int(o["subject"].split("/")[1])].append(b)
                elif q == Q.PAGE_STROKE:
                    pg = int(o["subject"].split("/")[1])
                    strokes[pg][int(b[0] // 64)].append(b)
                    if d.get("staff_space_local_px"):
                        spaces[pg].append(float(d["staff_space_local_px"]))
                elif q in (Q.DYNAMIC_LETTER, Q.DYNAMIC_PAGE_READ):
                    self.row[o["id"]] = b
                elif q == Q.DIRECTION_WORD:
                    self.words[(int(o["subject"].split("/")[1]), int(round(b[0])), str(o.get("value")))] = b
                    self.word_row[o["id"]] = b
        self.strokes = strokes
        self.space = {pg: sorted(v)[len(v) // 2] for pg, v in spaces.items()}      # a staff space on this page, measured by the stroke tracer

    def _near(self, page: int, x0: float, x1: float):
        cols = self.strokes.get(page) or {}
        for k in range(int(x0 // 64) - 2, int(x1 // 64) + 1):
            yield from cols.get(k, ())

    def ink_in(self, page: int, box: Sequence[float]) -> Optional[Tuple[float, float]]:
        """The x extent of the page's strokes standing in `box` (at least half of each stroke's area inside it), never wider than the box. A letter,
        a head and a rest are drawn tall: where such strokes stand here, a flat one beside them (a beam or a staff line's piece) is not the mark's."""
        x0, y0, x1, y1 = box
        got = []
        for s in self._near(page, x0, x1):
            w, h = min(x1, s[2]) - max(x0, s[0]), min(y1, s[3]) - max(y0, s[1])
            if w > 0 and h > 0 and w * h >= 0.5 * max(1.0, (s[2] - s[0]) * (s[3] - s[1])):
                got.append(s)
        got = [s for s in got if s[3] - s[1] >= 0.4 * (y1 - y0)] or got
        if not got:
            return None
        return max(x0, min(s[0] for s in got)), min(x1, max(s[2] for s in got))

    def first_letter(self, page: int, box: Sequence[float]) -> float:
        """Where a word BEGINS. The text line's box is ink, but a first letter that touches a staff line is left out of it (Litolff p1 Viola 18: the
        c of `cresc.`): ONE letter-sized stroke standing on the word's own line right before the box is its first letter. Never a stroke of a
        dynamic's letter (`p cresc.`) or of a notehead or rest."""
        x0, y0, _x1, y1 = box
        tall = y1 - y0
        for s in self._near(page, x0 - 2 * tall, x0):
            sh = s[3] - s[1]
            if (0 <= x0 - s[2] <= 0.35 * tall and 0.6 * tall <= sh <= 1.3 * tall and 0.3 * tall <= s[2] - s[0] <= 1.2 * tall
                    and min(y1, s[3]) - max(y0, s[1]) >= 0.8 * sh
                    and not any(b[0] < s[2] and b[2] > s[0] and b[1] < s[3] and b[3] > s[1] for b in self.taken.get(page, ()))):
                return s[0]
        return x0


def _index(rec: Any) -> _Index:
    ix = rec.__dict__.get("_mark_place_index")
    if ix is None:
        ix = rec.__dict__["_mark_place_index"] = _Index(rec)
    return ix


def _page_of(sub: str) -> int:
    return int(sub.split("/")[1])


def glyph_extent(ix: _Index, sub: Any, rest: bool = False) -> Optional[Extent]:
    """Where a notehead or a rest stands on the page, from its own ink, else its box."""
    if not isinstance(sub, str):
        return None
    if not rest and sub in ix.head:
        return ix.head[sub] + ("ink",)
    b = ix.box.get(sub)
    if b is None:
        return None
    ink = ix.ink_in(_page_of(sub), b)
    return ink + ("ink",) if ink is not None and ink[1] - ink[0] >= 0.5 * (b[2] - b[0]) else (b[0], b[2], "box")


def _event_extent(ix: _Index, ev: Dict[str, Any]) -> Optional[Extent]:
    if ev.get("kind") == "rest":
        r = ev.get("rest") or {}
        return glyph_extent(ix, r.get("glyph") or ev.get("glyph"), True)
    got = [e for e in (glyph_extent(ix, h.get("glyph")) for h in ev.get("noteheads") or ()) if e is not None]
    if not got:
        return None
    return min(e[0] for e in got), max(e[1] for e in got), "ink" if all(e[2] == "ink" for e in got) else "box"


def _letters_extent(ix: _Index, page: int, w: Dict[str, Any]) -> Optional[MarkExtent]:
    """A dynamic word's own extent: its page-read ink, else the strokes in its letters' boxes, else the boxes."""
    b = ix.row.get(w.get("page_read_row"))
    if b is not None:
        return b[0], b[2], "ink", b[1], b[3]
    bs = [ix.row[i] for i in w.get("letters") or () if i in ix.row]
    if not bs:
        return None
    u = (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
    ink = ix.ink_in(page, u)
    return (ink + ("ink",) if ink is not None and ink[1] - ink[0] >= 0.5 * (u[2] - u[0]) else (u[0], u[2], "box")) + (u[1], u[3])


def _dynamic_words(rec: Any, page: int, system: int) -> List[Dict[str, Any]]:
    """Every dynamic word ADJUDICATE read on this system, each with its x and letters (a gap dynamic INFER gave to another staff keeps its own x)."""
    table = rec.__dict__.get("_mark_place_dynamics")
    if table is None:
        table = collections.defaultdict(list)
        for v in rec.verdicts_of(Q.DYNAMIC):
            for w in ((v.get("detail") or {}).get("words") or ()):
                if isinstance(w, dict) and w.get("x_page") is not None:
                    p = v["subject"].split("/")
                    table[(int(p[1]), int(p[2]))].append(dict(w, staff=int(p[3])))
        for v in rec.verdicts_of(Q.DYNAMIC_ANCHOR):
            if rec.verdict(Q.DYNAMIC_ANCHOR, v["subject"]) is not v or not isinstance(v.get("value"), list):
                continue
            p = v["subject"].split("/")
            for m in v["value"]:         # a dynamic joined across a barline is written at its joined extent (`_relocate_dynamics_to_their_notes`)
                table[(int(p[1]), int(p[2]))].append(dict(x_page=m.get("x0"), letters=m.get("letters"), staff=int(p[3])))
        rec.__dict__["_mark_place_dynamics"] = table
    return table.get((page, system)) or []


def _dynamic_extent(rec: Any, ix: _Index, run: Any, x: float) -> Optional[MarkExtent]:
    near = [w for w in _dynamic_words(rec, run.page, run.system) if abs(float(w["x_page"]) - x) <= 1.0]
    near.sort(key=lambda w: (w["staff"] != run.staff, not w.get("page_read_row")))
    for w in near:
        got = _letters_extent(ix, run.page, w)
        if got is not None:
            return got
    return None


def mark_extent(rec: Any, ix: _Index, run: Any, cell_index: int, x: float, kind: str, text: str) -> Tuple[Optional[MarkExtent], bool]:
    """(where the mark stands, does it BEGIN there and run on). A word runs on; a dynamic is one place; a marking is where its first part begins."""
    if kind in ("dynamics", "dynamics_guess"):
        return _dynamic_extent(rec, ix, run, x), False
    if kind == "marking":
        m = json.loads(text)
        v = rec.verdict(Q.MARKING, f"cell/{run.page}/{run.system}/{run.staff}/{cell_index}") or {}
        row = next((k for k in ((v.get("detail") or {}).get("markings") or ()) if k.get("word") == m.get("word")), None)
        if not m.get("word_first", True):
            got = _dynamic_extent(rec, ix, run, x)
            if got is not None:
                return got, False
        b = ix.word_row.get((row or {}).get("word_row"))
    else:
        shown = json.loads(text)["text"] if kind == "words_guess" else text
        b = ix.words.get((run.page, int(round(x)), str(shown)))
        if b is None and kind == "words_guess":        # a line written as its sibling staff's word: its own line box, from the verdict that wrote it
            v = rec.verdict(Q.DIRECTION, f"cell/{run.page}/{run.system}/{run.staff}/{cell_index}") or {}
            b = next((g["box"] for g in ((v.get("detail") or {}).get("guessed_words") or ()) if g.get("box") and abs(float(g["x_page"]) - x) <= 1.0), None)
        if b is None:
            b = next((v for (p, bx, _t), v in ix.words.items() if p == run.page and abs(bx - x) <= 1.0), None)
    return ((ix.first_letter(run.page, b), b[2], "ink", b[1], b[3]) if b is not None else None), True


def _follows_on(ix: _Index, page: int, dyn: MarkExtent, word: MarkExtent, cols: Sequence[Any]) -> bool:
    """A word printed straight after a dynamic on the same line is ONE marking with it (Sean 2026-10-08: they "only mean something together"), so it
    starts where the dynamic starts: `p cresc.`. The line and the reach are `Q.MARKING`'s own. A little further off it is still that marking where the
    bar has no note left that it could start on (`p dolce` at the bar's last note, Brahms p14 Bassoon 273). Never the other way: the f after a `cresc.`
    has its own note."""
    from .consequences import MARKING_MAX_GAP_SPACES, _same_line
    a, b = (dyn[0], dyn[3], dyn[1], dyn[4]), (word[0], word[3], word[1], word[4])
    if word[0] <= dyn[0] or page not in ix.space or not _same_line(a, b):
        return False
    return word[0] - dyn[1] <= MARKING_MAX_GAP_SPACES * ix.space[page] or not any(c.x1 > word[0] for c in cols)


def _says_how(text: str, kind: str) -> bool:
    """A word that says how to play, never one that says WHO plays (`a 2`, `Vcl.`) or how fast: `PAIR_WORD_AND_DYNAMIC` pairs neither of those."""
    from ..direction_lexicon import lookup
    hit = lookup(json.loads(text)["text"] if kind == "words_guess" else text)
    return hit is not None and hit.category not in ("part", "tempo")


def _anchor(a: float, b: float, cols: Sequence[Any]) -> Any:
    """`text.anchor_for_extent` (2.68's one rule); where a mark stands over two notes and no more over one than the other, it is printed from the first
    of them: a two-letter `sf` is wider than its note and runs on under the next (Litolff p1 Violin I, p9)."""
    from .adjudicators.text import AnchorChoice, anchor_for_extent
    got = anchor_for_extent(a, b, cols)
    if got.why == "equally_plausible":
        over = [c for c in cols if min(b, c.x1) - max(a, c.x0) >= 0.5 * (c.x1 - c.x0)]
        if over:
            return AnchorChoice(min(over, key=lambda c: c.x0), "at_first_of_two_notes", None)
    return got


def place(rec: Any, run: Any, cell: Any, events: Sequence[Dict[str, Any]], streams: Optional[Sequence[Sequence[Dict[str, Any]]]],
          not_written: Sequence[Dict[str, Any]] = ()) -> Tuple[List[Tuple[float, str, str]], Dict[int, List[Tuple[float, str, str]]]]:
    """(the marks that stay at the bar's start, {id(event): the marks written just before it}) for one bar, order kept. `not_written` are events of the
    bar the file leaves out (a partial bar's gap): a mark at one of them is not carried to a neighbour."""
    from .adjudicators.text import OnsetColumn
    head: List[Tuple[float, str, str]] = []
    at: Dict[int, List[Tuple[float, str, str]]] = {}
    ix = _index(rec)
    lanes = list(streams) if streams is not None else [events]
    out_ids = {id(e) for e in not_written}
    spots: List[Tuple[float, float, Optional[Dict[str, Any]], str, int]] = []       # x0, x1, event (None: seen, not written), ink|box, lane
    seen: set = set()
    unplaced_events = 0
    no_place: set = set()                # written notes whose place on the page is not known
    for li, lane in enumerate(lanes):
        for e in lane:
            if id(e) in seen or e.get("kind") not in ("chord", "rest"):
                continue
            seen.add(id(e))
            ext = _event_extent(ix, e)
            if ext is None:
                unplaced_events += 1
                if e.get("kind") == "chord":
                    no_place.add(id(e))
                continue
            spots.append((ext[0], ext[1], None if id(e) in out_ids else e, ext[2], li))
    for d in list(getattr(cell, "dropped_heads", ()) or ()) + list(getattr(cell, "unplaced", ()) or ()):
        ext = glyph_extent(ix, d.get("sub"))
        if ext is not None:
            # a second box on a note that IS written says nothing about an unwritten one: its place is that note's
            if any(s[2] is not None and s[2].get("kind") == "chord" and min(s[1], ext[1]) - max(s[0], ext[0]) >= 0.5 * (ext[1] - ext[0]) for s in spots):
                continue
            spots.append((ext[0], ext[1], None, ext[2], len(lanes)))
    widths = sorted(s[1] - s[0] for s in spots)
    unit = widths[len(widths) // 2] if widths else 0.0
    groups: List[List[Tuple[float, float, Optional[Dict[str, Any]], str, int]]] = []
    for s in sorted(spots, key=lambda s: (s[0] + s[1], s[4])):
        c = (s[0] + s[1]) / 2.0
        if groups:
            g = groups[-1]
            if abs(c - sum((m[0] + m[1]) / 2.0 for m in g) / len(g)) <= 0.5 * unit:
                g.append(s)
                continue
        groups.append([s])
    cols = [OnsetColumn(x0=min(m[0] for m in g), x1=max(m[1] for m in g), keys=(str(k),), cell=0, carrier="") for k, g in enumerate(groups)]
    # A REST IS BETWEEN NOTES for a dynamic: loudness belongs to a sound, and the engraver prints `f` just left of its note, often under the rest before
    # it (Brahms p4 Trumpet 68, p5 Viola 84). A word (`cresc.`) may begin at a rest: his answers hold three there (Brahms p25 bar 472) and one `dim.`.
    sounding = [k for k, g in enumerate(groups) if any(m[2] is None or m[2].get("kind") == "chord" for m in g)]
    firsts = [lane[0] for lane in lanes if lane]
    before: Optional[Tuple[MarkExtent, Any, Any]] = None        # the last dynamic of this bar: where it is printed, its note, its column
    for x, kind, text in cell.directions:
        why, ev, ext, k = None, None, None, None
        if kind not in PLACED_KINDS:
            why = "not_a_mark_of_the_page"
        elif named_head(kind, text) is not None:
            head_key = named_head(kind, text)
            ext, _ = mark_extent(rec, ix, run, cell.index, x, kind, text)
            ev = next((e for lane in lanes for e in lane if id(e) not in out_ids and any(h.get("glyph") == head_key for h in e.get("noteheads") or ())), None)
            why = "its_note_is_not_written" if ev is None else "its_reader_names_the_note"
        elif not cols:
            why = "no_note_with_a_place"
        else:
            ext, runs_on = mark_extent(rec, ix, run, cell.index, x, kind, text)
            if ext is None:
                why = "mark_has_no_place"
            elif kind in ("words", "words_guess") and before is not None and _follows_on(ix, run.page, before[0], ext, cols) and _says_how(text, kind):
                why, ev, k = "with_the_dynamic_before_it", before[1], before[2]
            else:
                a, b = ext[0], (min(ext[1], ext[0] + unit) if runs_on else ext[1])
                choice = _anchor(a, b, [cols[k] for k in sounding] if "dynamics" in kind or kind == "marking" else cols)
                if choice.column is None and any(c.x0 < b and c.x1 > a for c in cols):
                    why = "under_a_rest_no_note_after"
                elif choice.column is None:
                    why = {"no_following_note_in_system": "after_the_bars_last_note"}.get(choice.why, choice.why)
                else:
                    k = int(choice.column.keys[0])
                    g = groups[k]
                    ev = next((m[2] for m in sorted(g, key=lambda m: ((m[2] or {}).get("kind") != "chord", m[4])) if m[2] is not None), None)
                    why = "its_note_is_not_written" if ev is None else choice.relation
                    if choice.relation == "next_onset" and any(id(e) in no_place and lane[n + 1] is ev for lane in lanes for n, e in enumerate(lane[:-1])):
                        ev, why = None, "a_note_before_it_has_no_place"        # the next note may be that one: not chosen for it
        if ev is not None and ext is not None and kind in ("dynamics", "dynamics_guess"):
            before = (ext, ev, k)
        if ev is None or any(ev is f for f in firsts):
            head.append((x, kind, text))
        else:
            at.setdefault(id(ev), []).append((x, kind, text))
        LOG.append({"bar": f"cell/{run.page}/{run.system}/{run.staff}/{cell.index}", "kind": kind, "x": x,
                    "text": text if kind in ("words", "dynamics", "words_unread") else json.loads(text).get("text") or " ".join(
                        [json.loads(text).get("word") or ""] + list(json.loads(text).get("dynamics") or ())),
                    "why": why, "placed": ev is not None, "mark": ext, "events_without_a_place": unplaced_events,
                    "note_ink": None if ev is None else next((m[3] for g in groups for m in g if m[2] is ev), None),
                    "at_the_start": ev is None or any(ev is f for f in firsts), "columns": [(round(c.x0, 1), round(c.x1, 1), [m[2] is not None for m in g]) for c, g in zip(cols, groups)],
                    "column": None if ev is None else k})
    return head, at


def named_head(kind: str, text: str) -> Optional[str]:
    """The note head a mark's own reader found it printed over (ROADMAP 2.710 r3's "a 2": GATHER asked every note, `witness.head`), or None: such a mark
    is not measured a second time -- its reader knows its note."""
    if kind != "words_guess":
        return None
    w = (json.loads(text).get("guess") or {}).get("witness")
    return w.get("head") if isinstance(w, dict) else None


def attach(rec: Any, run: Any, cell: Any, events: Sequence[Dict[str, Any]], streams: Optional[Sequence[Sequence[Dict[str, Any]]]],
           not_written: Sequence[Dict[str, Any]] = ()) -> List[Tuple[float, str, str]]:
    """`place`, and each placed mark hung on its event as `marks_here` = (voice number, marks): the writer puts them just before that event, the way a
    hairpin is written, in that one voice (a rest both voices share is written twice, its marks once). Returns the marks for the bar's start."""
    if cell is None or not cell.directions:
        return []
    head, at = place(rec, run, cell, events, streams, not_written)
    for n, lane in enumerate(streams if streams is not None else [events], 1):
        for e in lane:
            got = at.pop(id(e), None)
            if got:
                e["marks_here"] = (n, got)
    if at:
        raise ValueError("2.715: a mark was placed at an event no voice of its bar holds")
    return head


def report() -> Dict[str, Any]:
    """What the last export did, for its report: counts, and every mark left at the bar's start for a reason."""
    c = collections.Counter(("placed:" if r["placed"] else "at_the_bars_start:") + str(r["why"]) for r in LOG)
    return {"counts": dict(c), "written_inside_the_bar": sum(1 for r in LOG if not r["at_the_start"]),
            "left_at_the_start": [{k: r[k] for k in ("bar", "kind", "text", "why")} for r in LOG if not r["placed"] and r["why"] != "not_a_mark_of_the_page"]}
