"""ROADMAP 2.653 round 2 -- THE SIGN BEFORE A NOTE, READ FROM THE PAGE'S OWN INK: the first kind of the ink layer wired into the STAGED pipeline
(switch `OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, LANDED ON 2026-12-25 (ROADMAP 2.653 round 2, shared landing run 5): ON unless set to 0, false, no or off;
with it off nothing is filed and the written files are what they were). STAGED: GATHER files what the ink read (`gather_signs_before_notes`, `Q.SIGN_BEFORE_NOTE_INK`, subject the NOTE);
ADJUDICATE ties it (`adjudicators/sign_before_note_ink.adjudicate_sign_before_note`, `Q.SIGN_BEFORE_NOTE`); EVALUATE carries a plain read to its
note and the later notes of the bar (`consequences.apply_sign_read_before_its_note`); EXPORT writes a guessed one blue
(`export.sign_before_note_guess_of`).

Sean, 2026-12-24: *"Can we send a fable agent out to add a layer of reading ink to every symbol. The box would help us find it initially but when
we claim ink I want to trace the ink so that we can verify the shape, and claim only the ink from that symbol. When we read the ink it might also
tell us that the shape is a different symbol."*  Shown the lost-sign reader's dry run and asked whether it is built as the first piece of that
layer: *"Yes build it"*.

THE RULE (ours, Probe CU's; ROADMAP 2.653 line 2): A SHARP, FLAT OR NATURAL DIRECTLY BEFORE A NOTE, AT THAT NOTE'S OWN LINE OR SPACE, IS THAT
NOTE'S SIGN WHEN ITS WHOLE SHAPE AS THIS PAGE PRINTS IT IS THERE, EVEN WITH A BARLINE, STEM OR STAFF LINE THROUGH IT.
NEVERS, each an ink test (`ink_shape_layer.read_signs_before_notes`, and `tie` below):
  - never out of another note's ink (the shape must have ink of its own);
  - never when two signs' shapes both fit and the ink does not say which (cannot tell: the candidates are filed and the note is a guess);
  - never when another note's FITTED head ink stands between the sign and this note (never counted from a box);
  - a sign read for another note of the staff is not this one's;
  - never a kind this page has no shape for; a shape the page prints but has no place learned for is a rival, never named;
  - ADD-ONLY: never where another reader already gave this note a sign, whatever the fit says (the fit named another kind than a written sign
    and was wrong 2 times in 3 on round 1's pages, 8 in 8 on Probe CU's);
  - each page's OWN shapes only (whether a shape may be learned from another page is with Sean, unanswered).
OURS, A LABELLED CHOICE: on a page that prints too few of one of the three signs to learn its shape, what the ink fits is filed as a GUESS with the
missing kind among its candidates, never plain (a natural passes for a flat on a page that has learned no natural: Novello p5).

WHAT IS INK AND WHAT IS BOX. The detector's boxes only say where to look while the page's own shapes are learned and its heads are found; every
value filed here is read from ink: the sign's kind (its whole shape on the raw page), its place (the middle and extent of its own ink), the note
it goes to (the head whose FITTED ink the sign stands before; a head not found by its ink is not asked and is counted by why), the bar (the
note's own). Ink an earlier reader already claimed is marked (`held_by_earlier`), never taken: the layer claims only the rest (`claims_px`).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK"
RULE_WORDS = "a sharp, flat or natural directly before a note, at that note's own line or space, is that note's sign when its whole shape as this page prints it is there"
ALTERATION_OF_KIND = {"flat": "b", "natural": "natural", "sharp": "#"}
#: the earlier readers whose claimed ink EXCUSES ink beside a sign's shape and is never counted as the sign's own (round 1's proof ran with
#: these two; the other claims are marked on the row and excuse nothing)
EXCUSING_OWNERS = ("barline", "bracket")
#: the tiers a row can carry
PLAIN = "plain"
JOINED = "joined to other ink"
LACKING = "this page has no shape for one of the three signs"
#: at least this share of the sign's ink must be the traced ink of ONE boxed sign for the two to be the same printed sign (a measurement of
#: ours on three publishers; it only narrows: it can make a plain read a guess, never the reverse)
SAME_SIGN_SHARE = 0.5

# ---- the adjudicator's reason words: a closed set, each a plain constant the brakes check can read off the source ----
R_READ = "sign_read_before_its_note"
R_JOINED = "sign_joined_to_other_ink"
R_LACKING = "page_lacks_a_sign_shape"
R_TWO_FIT = "two_sign_shapes_fit"
R_NO_PLACE = "sign_shape_has_no_place_learned"
R_OTHER_KIND = "another_reader_names_another_kind"
R_TIED_ELSEWHERE = "the_sign_is_tied_to_another_note"
R_WRITTEN = "a_sign_is_already_written"
R_NOTHING = "no_sign_named"
R_NOT_A_NOTE = "not_a_note"
REASONS = (R_READ, R_JOINED, R_LACKING, R_TWO_FIT, R_NO_PLACE, R_OTHER_KIND, R_TIED_ELSEWHERE, R_WRITTEN, R_NOTHING, R_NOT_A_NOTE)


def enabled() -> bool:
    """`OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK` (ROADMAP 2.653), LANDED ON 2026-12-25 (shared landing run 5): ON unless set to 0, false, no or off; unset and empty are ON."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


# ───────────────────────────── GATHER: the page's inputs, from what GATHER holds ─────────────────────────────

def staff_line_ink(ink: np.ndarray, cells: Sequence[Any]) -> np.ndarray:
    """The staff lines as the pipeline found them LOCALLY: in each cell, the ink its staff-line eraser took out (raw ink that is white on the
    cell's line-removed picture), laid back on the page. The layer never erases it: a line may be hiding a mark's ink and never counts against a
    shape."""
    from .claim_readout import sample_to_rect
    H, W = ink.shape
    out = np.zeros((H, W), bool)
    for c in cells:
        raw, img, rect = getattr(c, "binary", None), getattr(c, "image_no_staff", None), getattr(c, "bbox_page_px", None)
        if raw is None or img is None or not rect:
            continue
        x0, y0, x1, y1 = (int(v) for v in rect)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        out[y0:y1, x0:x1] |= sample_to_rect(((raw == 0) & (img != 0)).astype(np.uint8), x1 - x0, y1 - y0).astype(bool)
    return out


class EarlierClaims:
    """The ink the page-wide pass already holds when the layer reads: the barlines' own carved ink (the page map's structure layer) and every
    page stroke a `Q.CLAIMED_AREA` row names, each under the owner that filed it FIRST. Read from ink and the claim rows; no box. `excuse` is the
    page mask of the `EXCUSING_OWNERS`' ink; `held(mask, org)` counts, for one mark's ink, the pixels each earlier owner holds."""

    def __init__(self, ink: np.ndarray, page_map: Any, rows: Sequence[Dict[str, Any]]):
        from . import half_note_heads_along_stem as HN
        from . import page_strokes as PS
        self.shape = ink.shape
        H, W = ink.shape
        self.sc = float(page_map.scale) if page_map is not None else 1.0
        self.lab = HN.label_map(page_map, ink.shape) if page_map is not None else None
        st = getattr(page_map, "structure", None)
        self.barline = ((st.bits & PS.BARLINE_BIT) != 0) & ink if st is not None and getattr(st, "bits", None) is not None and st.bits.shape == ink.shape \
            else np.zeros((H, W), bool)
        self.owner_of: Dict[int, str] = {}
        self.sign_of: Dict[int, str] = {}          # page stroke -> the sign (glyph key) an earlier sign reader claimed it for
        for o in rows:
            if o.get("quantity") != "claimed_area":
                continue
            d = o.get("detail") or {}
            ps, own = d.get("page_strokes"), d.get("owner")
            if not own or not isinstance(ps, (list, tuple)) or d.get("unit") not in ("page_ink", "ink"):
                continue
            for s in ps:
                if isinstance(s, int) and not isinstance(s, bool):
                    if int(s) not in self.owner_of and own == "accidental_ink" and isinstance(d.get("owner_glyph"), str):
                        self.sign_of[int(s)] = d["owner_glyph"]
                    self.owner_of.setdefault(int(s), str(own))
        self.excuse = self.barline.copy()
        want = np.array(sorted(s for s, o in self.owner_of.items() if o in EXCUSING_OWNERS), np.int64)
        if self.lab is not None and want.size:
            small = np.isin(self.lab, want)
            if small.any():
                ys, xs = np.nonzero(ink)
                hit = small[np.clip((ys * self.sc).astype(np.int64), 0, small.shape[0] - 1), np.clip((xs * self.sc).astype(np.int64), 0, small.shape[1] - 1)]
                self.excuse[ys[hit], xs[hit]] = True

    @classmethod
    def from_masks(cls, barline: np.ndarray, excuse: Optional[np.ndarray] = None) -> "EarlierClaims":
        """The same register from a barline's ink mask already cut out (a saved piece of a page): no page map, so no page strokes."""
        self = cls.__new__(cls)
        self.shape = barline.shape
        self.sc, self.lab, self.owner_of, self.sign_of = 1.0, None, {}, {}
        self.barline = barline.astype(bool)
        self.excuse = self.barline.copy() if excuse is None else excuse.astype(bool)
        return self

    def held(self, mask: np.ndarray, org: Tuple[int, int], signs: Optional[Dict[str, int]] = None) -> Dict[str, int]:
        """{owner: pixels of this ink that owner already holds}; `signs`, when given, is filled {sign glyph key: pixels} for the ink an earlier
        sign reader claimed."""
        ys, xs = np.nonzero(mask)
        if not ys.size:
            return {}
        ys = ys + int(org[1]); xs = xs + int(org[0])
        out: Dict[str, int] = {}
        bar = self.barline[ys, xs]
        if bar.any():
            out["barline"] = int(bar.sum())
        if self.lab is not None and self.owner_of:
            ids = self.lab[np.clip((ys * self.sc).astype(np.int64), 0, self.lab.shape[0] - 1), np.clip((xs * self.sc).astype(np.int64), 0, self.lab.shape[1] - 1)]
            ids = ids[(~bar) & (ids >= 0)]
            for i, n in zip(*np.unique(ids, return_counts=True)):
                own = self.owner_of.get(int(i))
                if own:
                    out[own] = out.get(own, 0) + int(n)
                if signs is not None and int(i) in self.sign_of:
                    signs[self.sign_of[int(i)]] = signs.get(self.sign_of[int(i)], 0) + int(n)
        return out


def rows_from_log(log: Any, page: int) -> List[Dict[str, Any]]:
    """The log's rows of one page this reader reads (detector boxes, the staves' five lines, the ink claims), as plain dicts -- the shape a saved
    record holds, so a saved record replays through the same function."""
    from .record import Observation
    want = {"glyph_box", "staff_lines", "claimed_area"}
    out = []
    for o in log.all_rows():
        if not isinstance(o, Observation) or o.quantity not in want:
            continue
        key = o.subject.to_key()
        parts = key.split("/")
        if len(parts) < 2 or parts[0] == "document" or parts[1] != str(page):
            continue
        out.append(dict(quantity=o.quantity, subject=key, value=o.value, detail=dict(o.detail or {})))
    return out


def boxes_and_space(rows: Sequence[Dict[str, Any]]) -> Tuple[List[Tuple[str, str, List[float]]], Optional[float]]:
    """(subject, detector class, box in page px) of every detector box on the page, in subject order -- each only says where to look -- and the
    page's own staff space (the middle distance between neighbouring lines over its staves)."""
    boxes: Dict[str, Tuple[str, List[float]]] = {}
    spaces: List[float] = []
    for o in rows:
        if o["quantity"] == "glyph_box":
            b = (o.get("detail") or {}).get("bbox_page_px")
            v = o.get("value")
            if isinstance(b, (list, tuple)) and len(b) == 4 and isinstance(v, (list, tuple)) and v:
                boxes[o["subject"]] = (str(v[0]), [float(t) for t in b])
        elif o["quantity"] == "staff_lines":
            v = o.get("value")
            if isinstance(v, (list, tuple)) and len(v) >= 2:
                spaces.append(float(np.median(np.diff([float(t) for t in v]))))
    sp = float(np.median(spaces)) if spaces else None
    return [(s, c, b) for s, (c, b) in sorted(boxes.items())], sp


# ───────────────────────────── GATHER: the read ─────────────────────────────

def _fit_row(f: Dict[str, Any]) -> Dict[str, Any]:
    m = f["fit"]
    return dict(verdict=f["verdict"], cover=round(float(m["cover"]), 3), cover_bar=round(float(m["pic"].cover_bar), 3), excess=round(float(m["excess"]), 3),
                excess_bar=round(float(m["pic"].excess_bar), 3), own=round(float(m["own"]), 3), hole=round(float(m["hole"]), 3),
                hole_bar=round(float(m["pic"].hole_bar), 3), centre=[int(m["cx"]), int(m["cy"])], examples=int(m["pic"].n),
                between=list(f["between"]), rival_only=bool(f["rival_only"]))


def rows_of(ans: Dict[str, Dict[str, Any]], heads: Sequence[Dict[str, Any]], places: Dict[str, Dict[str, Any]], type_case: Dict[str, Any],
            earlier: Optional["EarlierClaims"] = None, reading: Any = None) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, int]]:
    """What is FILED from the layer's answers (`ink_shape_layer.read_signs_before_notes`): one row per note the ink has something to say about --
    a named sign with its tier, candidates, ink centre and extent, ink count, the ink an earlier reader holds and what is left to claim, the
    signs another reader already has on this ink; or a refusal with its words, candidates and each kind's fit. A note with nothing standing
    where the page puts a sign gets no row (it is counted). Returns (rows, {word: notes})."""
    from . import ink_shape_layer as L
    sign_marks = [(i, m) for i, m in enumerate(reading.marks) if L.kind_of(m.cls).family == "sign"] if reading is not None else []
    by = {h["subject"]: h for h in heads}
    rows: Dict[str, Dict[str, Any]] = {}
    words: Dict[str, int] = {}
    for sub, a in ans.items():
        fits = {k: _fit_row(f) for k, f in a["fits"].items()}
        seen = [k for k, f in fits.items() if f["verdict"] != "not here"]
        word = ("named " + ("plain" if a["tier"] == L.PLAIN else "as a guess")) if a["kind"] else ("cannot tell" if a["candidates"] else ("refused" if seen else "nothing"))
        words[word] = words.get(word, 0) + 1
        if not a["kind"] and not a["candidates"] and not seen:
            continue                                   # nothing stands where this page puts a sign: counted on the page, no row
        h = by[sub]
        tier = {L.PLAIN: PLAIN, L.JOINED_TIER: JOINED, L.LACKING_TIER: LACKING}.get(a["tier"])
        row: Dict[str, Any] = dict(kind=a["kind"], tier=tier, words=a["words"], candidates=list(a["candidates"]), fits=fits,
                                   no_place_learned=bool(a.get("no_place_learned")),
                                   head=dict(centre=[round(h["cx"], 1), round(h["cy"], 1)], kind=h["kind"], found_by="ink"),
                                   one_sign_two_notes=a.get("one_sign_two_notes"), values_from="ink")
        if a["kind"]:
            mask, org = a["ink"], a["ink_org"]
            ys, xs = np.nonzero(mask)
            pl = places.get(a["kind"]) or {}
            claimed_signs: Dict[str, int] = {}
            held = earlier.held(mask, org, claimed_signs) if earlier is not None else {}
            # the signs another reader already has on THIS ink (two inks compared; no box is asked): a boxed sign whose ink the layer traced
            # here, and a sign whose own-ink claim holds these page strokes
            same = []
            tot = float(max(1, mask.sum()))
            if sign_marks:
                win = reading.owner[org[1]:org[1] + mask.shape[0], org[0]:org[0] + mask.shape[1]]
                for i, m in sign_marks:
                    n = int((win[mask] == i + 1).sum())
                    if n:
                        same.append(dict(subject=m.subject, kind=m.kind, by="the layer's trace of its box", share=round(n / tot, 3)))
            for g, n in claimed_signs.items():
                same.append(dict(subject=g, kind=None, by="its own-ink claim", share=round(n / tot, 3)))
            row.update(centre=[int(a["centre"][0]), int(a["centre"][1])],
                       extent=[int(xs.min()) + org[0], int(ys.min()) + org[1], int(xs.max()) + org[0] + 1, int(ys.max()) + org[1] + 1] if ys.size else None,
                       ink_px=int(mask.sum()), held_by_earlier=held, claims_px=int(mask.sum()) - int(sum(held.values())),
                       place=dict(up_down=round(float(pl.get("dy", 0.0)), 3), before_lo=round(float(pl.get("dx_lo", 0.0)), 3),
                                  before_hi=round(float(pl.get("dx_hi", 0.0)), 3), pairs=int(pl.get("n", 0))) if pl else None,
                       signs_on_this_ink=sorted(same, key=lambda s: (-s["share"], s["subject"])))
        rows[sub] = row
    return rows, words


def rows_for_second_boxes(rows: Dict[str, Dict[str, Any]], reading: Any) -> int:
    """ONE HEAD BOXED TWICE: the layer traces a head's ink once, under one of its boxes; the pipeline may write the note under the other. The
    sign before that ink is the head's whichever box names it, so the same row is filed under each box on that head's ink (`same_head_as`,
    `boxes_on_this_head`: two inks compared by the layer, never two boxes) and ADJUDICATE asks each subject whether it is the note. Adds the
    rows in place; returns how many."""
    from . import ink_shape_layer as L
    on_head: Dict[str, List[str]] = {}
    for m in reading.marks:
        if L.kind_of(m.cls).family == "head" and m.verdict == L.SAME_INK and m.same_as in rows and m.subject not in rows:
            on_head.setdefault(m.same_as, [m.same_as]).append(m.subject)
    n = 0
    for first, subs in on_head.items():
        rows[first]["boxes_on_this_head"] = sorted(subs)
        for sub in subs[1:]:
            rows[sub] = dict(rows[first], same_head_as=first)
            n += 1
    return n


def read_signs_on_page(ink: np.ndarray, staff: np.ndarray, sp: float, boxes: Sequence[Tuple[str, str, Sequence[float]]],
                       earlier: Optional[EarlierClaims] = None, *, lacking_is_a_guess: bool = True,
                       keep: Optional[Dict[str, Any]] = None) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any]]:
    """One page: learn its own shapes, find its heads by their ink, learn where it puts each sign against its head, then read the sign before
    every head so found. Returns (`rows`: head subject -> what the ink read there, only where there is something to say; `census`: the page's
    counts -- shapes and places learned, heads asked, heads not found by their ink by why, answers by word). Decides nothing."""
    from . import ink_shape_layer as L
    page = L.PageInk(ink, staff, sp, earlier.excuse if earlier is not None else None)
    tc = L.build_type_case(page, boxes)
    reading = L.read_page(page, boxes, tc)
    heads, head_ink = L.fitted_heads(reading)
    signs = [dict(kind=m.kind, cx=float(m.centre[0]), cy=float(m.centre[1])) for m in reading.marks
             if m.kind in L.SIGN_KINDS and m.verdict == L.READ and not m.cls.startswith("key") and m.centre is not None]
    places = L.learn_sign_places(page, signs, heads)
    ans = L.read_signs_before_notes(page, tc, places, heads, head_ink, lacking_is_a_guess=lacking_is_a_guess)
    if keep is not None:
        keep.update(page=page, type_case=tc, reading=reading, heads=heads, head_ink=head_ink, places=places, answers=ans)
    rows, words = rows_of(ans, heads, places, tc, earlier, reading)
    second_boxes = rows_for_second_boxes(rows, reading)
    missing = [k for k in L.SIGN_KINDS if k not in tc]
    not_found: Dict[str, int] = {}
    n_head_boxes = 0
    for m in reading.marks:
        if L.kind_of(m.cls).family != "head":
            continue
        n_head_boxes += 1
        if not (m.verdict in (L.READ, L.JOINED) and m.centre is not None):
            not_found[m.verdict] = not_found.get(m.verdict, 0) + 1
    census = dict(staff_space=round(float(sp), 2), line_thickness=round(float(page.line_th), 1), stem_thickness=round(float(page.stem_th), 1),
                  shapes={k: [int(p.n) for p in tc[k]] for k in L.SIGN_KINDS if k in tc}, shapes_missing=missing,
                  places={k: dict(up_down=round(v["dy"], 3), before_lo=round(v["dx_lo"], 3), before_hi=round(v["dx_hi"], 3), pairs=int(v["n"])) for k, v in places.items()},
                  head_boxes=n_head_boxes, heads_found_by_ink=len(heads), heads_not_found_by_ink=not_found, answers=words, rows=len(rows), rows_for_a_second_box_on_one_head=second_boxes,
                  excusing_owners=list(EXCUSING_OWNERS))      # nothing here may differ from one run to the next: the row is part of the record
    return rows, census


def gather_signs_before_notes(log: Any, pws: Any, cells: Sequence[Any], page_map: Any, *, progress: bool = False) -> int:
    """ROADMAP 2.653 (switch `OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, LANDED ON 2026-12-25: files nothing switched off). STAGED GATHER, AFTER the page-wide pass:
    the heads are read, the barlines, brackets and every page-wide mark have claimed their ink, and the detector's boxes are final. Reads the
    page's RAW raster (staff lines left in), the staff lines as each cell's eraser found them, the detector boxes (where to look) and the claim
    rows; files ONE `Q.SIGN_BEFORE_NOTE_INK` row per note the ink has something to say about (the sign's kind and tier, or the refusal with its
    reason and candidates) and one census row on the page. A READER THAT REFUSES FILES WHAT IT READ AND WHY. Decides nothing; claims only ink no
    earlier reader holds, and says so in the row (`held_by_earlier`, `claims_px`). Returns the rows filed."""
    if not enabled():
        return 0
    from . import record as R
    from .gather import FRAME_PAGE
    from .record import Q, READERS, Subject
    binary = getattr(getattr(pws, "page", None), "binary", None)
    if binary is None or getattr(binary, "ndim", 0) != 2:
        return 0
    p = int(getattr(pws.page, "page_index", 0) or 0)
    rows = rows_from_log(log, p)
    boxes, sp = boxes_and_space(rows)
    if not boxes or not sp:
        return 0
    ink = binary == 0
    earlier = EarlierClaims(ink, page_map, rows)
    from . import sign_at_notes_height as SNH
    keep: Optional[Dict[str, Any]] = {} if SNH.enabled() else None
    staff = staff_line_ink(ink, cells)
    found, census = read_signs_on_page(ink, staff, sp, boxes, earlier, keep=keep)
    n = 0
    for sub, row in sorted(found.items()):
        value = [row["kind"], row["tier"]] if row["kind"] else []
        log.observe(Subject.from_key(sub), Q.SIGN_BEFORE_NOTE_INK, value, reader=READERS.INK_SHAPE_LAYER, frame=FRAME_PAGE, **row)
        n += 1
    log.observe(R.page(p), Q.SIGN_BEFORE_NOTE_INK, "census", reader=READERS.INK_SHAPE_LAYER, frame=FRAME_PAGE, **census)
    if keep is not None:
        # ROADMAP 2.751 (switch OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT, default ON 2027-01-01): the same page, asked again at each chord note's own height; files its own rows only
        n += SNH.gather_signs_at_notes_height(log, pws, cells, ink, staff, keep)
    if progress:
        print(f"  gather signs before notes p{p}: {n} rows; " + ", ".join(f"{k} {v}" for k, v in census["answers"].items()), flush=True)
    return n


# ───────────────────────────── ADJUDICATE, pure: what one row may become ─────────────────────────────

def tie(row: Dict[str, Any], *, is_a_note: bool, written_sign: Optional[str], other_reading: Optional[str],
        sign_tied_elsewhere: Optional[str]) -> Tuple[str, str, List[str]]:
    """What ONE note's row becomes: (`"decide"` | `"narrow"` | `"abstain"`, reason word, the kinds carried).

    `written_sign`: the alteration another reader already wrote on this note (ADD-ONLY: then silent, whatever the fit says).
    `other_reading`: the kind another reader's own-ink reading carries for this note as a guess (2.638), or None.
    `sign_tied_elsewhere`: the note another reader tied this very ink to (a boxed sign whose traced ink this is), or None.
    PLAIN -> a READ sign; JOINED, a lacking page, two shapes that both fit, two readers that disagree, one sign and two notes -> a GUESS with
    its candidates; nothing named, no candidates -> an abstention with why. Never a decision out of a guess."""
    kind, tier, cands = row.get("kind"), row.get("tier"), [k for k in (row.get("candidates") or ()) if k in ALTERATION_OF_KIND]
    if not is_a_note:
        return "abstain", R_NOT_A_NOTE, []
    if written_sign:
        return "abstain", R_WRITTEN, []
    if not kind:
        if row.get("one_sign_two_notes") or not cands:
            return "abstain", R_NOTHING, []
        return "narrow", (R_NO_PLACE if row.get("no_place_learned") else R_TWO_FIT), cands
    if sign_tied_elsewhere:
        return "narrow", R_TIED_ELSEWHERE, [kind]
    if other_reading and other_reading != kind:
        return "narrow", R_OTHER_KIND, [kind, other_reading]
    if tier == PLAIN:
        return "decide", R_READ, [kind]
    if tier == LACKING:
        return "narrow", R_LACKING, [kind] + [k for k in cands if k != kind]
    return "narrow", R_JOINED, [kind] + [k for k in cands if k != kind]
