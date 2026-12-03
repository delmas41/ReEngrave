"""ROADMAP 2.378 -- WORDS TOUCHING NOTES (Sean 2026-12-02: "I don't know how much overlap there is between a word and other notes").

PATH: STAGED, a LOOK-AND-COUNT over the saved one-page slices (`library/_shared-records/lane-2.369-r3-slices/<plate>/p<N>`). It changes no pipeline
code, runs no replay and no gather: it loads the saved rows, the master cell map's page and builds the page stroke map once per page
(`page_strokes.map_page`, the same call `claim_order_replay.reread` makes).

    python3 benchmarks/claim-order-2026-12/word_touch.py count OUTDIR          # every page of both plates -> OUTDIR/cases-<plate>-p<N>.json + crops
    python3 benchmarks/claim-order-2026-12/word_touch.py summary OUTDIR        # the counts, from those files

THE QUESTION. For every word and dynamic the readers found (the `claimed_area` rows of owner `word`: source `direction_word`, `dynamic_letters`,
`margin_label`), does the INK of any of its letters lie touching the ink of a notehead, stem, beam or flag?

  * the word's letters = `word_ink.name_letters` (page strokes), PLUS the strokes that function REFUSES for "touches_a_stem" and that are not a note part
    themselves (a letter standing on a stem is exactly what that refusal holds back, so leaving it out would count none of the cases asked about);
  * a note part = a page stroke that is a stem (vertical, thin, long: `word_ink._is_head_stem`, or most of its ink in a detector stem box), a head (most of
    its ink in a detector notehead box), a flag (most in a flag box, not a long vertical) or a beam (most in a beam box, level or curved, at least a space long);
  * TOUCHING BY INK = the page map lists the contact (`Stroke.touches`, the contact in spaces) between a letter stroke and a note-part stroke. The map is
    cut at staff lines (band cells are the eraser's output), a staff-line remnant is never a note part, and a contact through a third stroke does not count;
  * RECTANGLE ONLY = a word with no ink contact whose OCR rectangle holds at least half the ink of a note part (`share_in`), or any of it (`covers_any`).
"""
from __future__ import annotations

import json
import pathlib
import random
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np

SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")
SOURCES = ("direction_word", "dynamic_letters", "margin_label")
DYN_TEXT = {"p", "pp", "ppp", "pppp", "f", "ff", "fff", "ffff", "mf", "mp", "sf", "sfz", "fz", "fp", "rfz", "rf", "sff", "sfp", "fpp", "pf"}
HALF = 0.5
#: the shortest contact (staff spaces, the page map's own measure) that counts as ink touching: the map reads 16 px a space, so under ~1 px is no contact
MIN_CONTACT_SPACES = 0.15


def page_boxes(cells: Any, local: Dict[int, Tuple[int, int]], det: Dict[str, List[Any]], R: Any) -> List[Tuple[str, List[float], int]]:
    """(class, page box, system) of every detector box on the page, in page px (the cell's own box and scale, as `page_strokes.split_inputs`)."""
    by_key = {}
    for c in cells:
        k = local.get(c.staff_index)
        if k is not None:
            by_key[R.cell(c.page_index, k[0], k[1], c.measure_index).to_key()] = (c, k[0])
    out = []
    for ck, dets in det.items():
        c, sysi = by_key[ck]
        rect, up = c.bbox_page_px, c.upscale_factor
        for d in dets:
            x, y = float(d.x_canonical), float(d.y_canonical)
            out.append((str(d.smufl_name), [rect[0] + x / up, rect[1] + y / up, rect[0] + (x + d.width_canonical) / up, rect[1] + (y + d.height_canonical) / up], sysi))
    return out


def classify_parts(pm: Any, boxes: List[Tuple[str, List[float], int]], WI: Any, sp: float) -> Dict[int, str]:
    """`{stroke: 'head'|'stem'|'flag'|'beam'}` of the note parts on the page (module doc)."""
    b = WI._boxes(pm)
    part: Dict[int, str] = {}
    fam = {"head": [x for x in boxes if x[0].startswith("notehead")], "flag": [x for x in boxes if x[0].startswith("flag")],
           "beam": [x for x in boxes if x[0] == "beam"], "stem": [x for x in boxes if x[0] == "stem"]}
    for kind in ("stem", "head", "flag", "beam"):
        for _c, bx, _s in fam[kind]:
            hit = np.nonzero((b[:, 2] >= bx[0]) & (b[:, 0] <= bx[2]) & (b[:, 3] >= bx[1]) & (b[:, 1] <= bx[3]))[0]
            for i in (int(v) for v in hit):
                if i in part:
                    continue
                st = pm.strokes[i]
                if getattr(st, "kind", "") == "barline" or WI._is_line_remnant(st):
                    continue
                if WI.share_in(pm, i, bx) < HALF:
                    continue
                w_sp, h_sp = (b[i, 2] - b[i, 0]) / sp, (b[i, 3] - b[i, 1]) / sp
                if kind == "beam" and not (max(w_sp, h_sp) >= 1.0 and getattr(st, "kind", "") != "vertical"):
                    continue
                if kind == "flag" and getattr(st, "kind", "") == "vertical" and h_sp >= 2.4:
                    continue
                part[i] = kind
    # a stem by shape (vertical, thin, long) counts only where a head, flag or beam stroke stands on it: the `l` of `Allegro` is as vertical and as long
    # as a short stem, and a letter that touches an `l` touches a letter (found on Brahms p3: 43 "letters" of one word)
    for i, st in enumerate(pm.strokes):
        if i in part or getattr(st, "kind", "") == "barline" or WI._is_line_remnant(st) or not WI._is_head_stem(st, sp):
            continue
        if any(part.get(int(j)) in ("head", "flag", "beam") for j in WI._touching(pm, i)):
            part[i] = "stem"
    return part


def count_page(plate: str, page: int, out: pathlib.Path) -> Dict[str, Any]:
    from tools.omr.staged import cell_map as CM, gather as G, lane_report as LR, page_strokes as PST, barline_columns as BCOL, record as R, word_ink as WI
    from tools.omr.staged.claim_order_replay import detections_from_rows
    obs = [json.loads(l) for l in open(SLICES / plate / ("p%d" % page) / "observations.jsonl")]
    [(pws, cells)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page])
    local = G._system_local(pws.staves)
    det = detections_from_rows({"observations": obs}, cells, local)
    pm = PST.map_page(pws, cells, local, det, BCOL.fit_columns(pws) or None)
    sp = float(pm.sp)
    boxes = page_boxes(cells, local, det, R)
    part = classify_parts(pm, boxes, WI, sp)
    notes_all = [(n, bx) for n, bx, _s in boxes if n.startswith(WI.SPARES)]
    held = [[float(v) for v in o["value"]] for o in obs if o.get("quantity") == "claimed_area" and (o.get("detail") or {}).get("owner") in WI.HELD_OWNERS
            and (o.get("detail") or {}).get("unit") == "area" and (o.get("detail") or {}).get("standing", "READ") == "READ"
            and isinstance(o.get("value"), (list, tuple)) and len(o["value"]) == 4]
    page_img = pws.page.rgb if getattr(pws.page, "rgb", None) is not None else pws.page.binary
    H, W = page_img.shape[:2]
    cases: List[Dict[str, Any]] = []
    sources_seen: Dict[str, int] = {}
    n_words = {"dynamic": 0, "word": 0, "name": 0}
    no_letters = 0
    for o in obs:
        d = o.get("detail") or {}
        if o.get("quantity") != "claimed_area" or d.get("owner") != "word" or d.get("unit") != "area":
            continue
        src = d.get("source")
        sources_seen[src] = sources_seen.get(src, 0) + 1
        if src not in SOURCES or d.get("standing", "READ") != "READ":
            continue
        rect = [float(v) for v in o["value"]]
        text = str(d.get("text") or "")
        group = "name" if src == "margin_label" else ("dynamic" if (src == "dynamic_letters" or text.strip().lower().strip(".") in DYN_TEXT) else "word")
        sysi = int(o["subject"].split("/")[2])
        clip = None
        if src == "margin_label":
            starts = [float(st.x_start) - 0.3 * sp for st in pws.staves if local.get(st.staff_index, (None,))[0] == sysi and hasattr(st, "x_start")]
            clip = min(starts) if starts else None
        n_words[group] += 1
        got = WI.name_letters(pm, rect, sp, notes=notes_all, held_rects=held, held_strokes={}, clip_right=clip)
        pad = WI.LINE_PAD_SPACES * sp
        inside = (rect[0], rect[1] - pad, rect[2] if clip is None else min(rect[2], clip), rect[3] + pad)
        letters = [int(i) for i in got["named"] if int(i) not in part]
        for i in got["refused"].get("touches_a_stem", []):
            if int(i) not in part and WI.share_in(pm, int(i), inside) >= HALF and int(i) not in letters:
                letters.append(int(i))
        if not letters:
            no_letters += 1
        # contacts by ink
        contacts = []
        for L in letters:
            for j in WI._touching(pm, L):
                if j not in part:
                    continue
                spaces = max(dict((int(a), float(s)) for a, s in (pm.strokes[L].touches or [])).get(j, 0.0),
                             dict((int(a), float(s)) for a, s in (pm.strokes[j].touches or [])).get(L, 0.0))
                if spaces >= MIN_CONTACT_SPACES:       # a contact under this is the edge of one reduced pixel (Brahms p16 `a 2`: 0.06 sp, no touch to the eye)
                    contacts.append((L, j, part[j], spaces))
        # the rectangle's cover of note parts
        b = WI._boxes(pm)
        near = np.nonzero((b[:, 2] >= rect[0]) & (b[:, 0] <= rect[2]) & (b[:, 3] >= rect[1]) & (b[:, 1] <= rect[3]))[0]
        covers = []
        for i in (int(v) for v in near):
            if i in part:
                sh = WI.share_in(pm, i, rect)
                if sh > 0:
                    covers.append((i, part[i], round(sh, 3)))
        base = dict(plate=plate, page=page, source=src, group=group, text=text, rect=rect, letters=letters, n_letters=len(letters), system=sysi)
        if contacts:
            L, j, kind, spaces = max(contacts, key=lambda c: c[3])
            base.update(kind="touch", parts=sorted({c[2] for c in contacts}), contacts=[[c[0], c[1], c[2], round(c[3], 3)] for c in contacts],
                        note_stroke=j, note_box=[float(v) for v in b[j]], letter=L, letter_box=[float(v) for v in b[L]])
            cases.append(base)
        elif any(c[2] >= HALF for c in covers) or covers:
            c = max(covers, key=lambda c: c[2])
            base.update(kind="rect_only", parts=sorted({k for _i, k, s in covers if s >= HALF}), any_parts=sorted({k for _i, k, _s in covers}),
                        covers=[list(c) for c in covers], half=bool(any(s >= HALF for _i, _k, s in covers)),
                        note_stroke=c[0], note_box=[float(v) for v in b[c[0]]])
            cases.append(base)
    # crops: one staff, wide enough for the word and the note it touches
    for k, cs in enumerate(cases):
        idx = pm.staff_of[cs["note_stroke"]][0]
        st = next((s for s in pws.staves if int(s.staff_index) == int(idx)), pws.staves[0])
        r, nb = cs["rect"], cs["note_box"]
        x0 = min(r[0], nb[0]) - 3 * sp
        x1 = max(r[2], nb[2]) + 3 * sp
        if x1 - x0 < 22 * sp:
            cx = (x0 + x1) / 2.0
            x0, x1 = cx - 11 * sp, cx + 11 * sp
        y0 = min(float(st.top_y), r[1], nb[1]) - 1.5 * sp
        y1 = max(float(st.bottom_y), r[3], nb[3]) + 1.5 * sp
        x0, x1, y0, y1 = max(0, int(x0)), min(W, int(x1)), max(0, int(y0)), min(H, int(y1))
        cs["crop"] = [x0, y0, x1, y1]
        cs["sp"] = sp
        cs["staff"] = int(idx)
        name = "%s-p%d-%03d-%s.png" % (plate, page, k, cs["kind"])
        cs["png"] = name
        import cv2
        crop = page_img[y0:y1, x0:x1]
        if crop.ndim == 2:
            crop = np.stack([crop] * 3, axis=-1)
        cv2.imwrite(str(out / "crops" / name), crop[:, :, ::-1] if crop.ndim == 3 else crop)
    res = dict(plate=plate, page=page, sp=sp, n_words=n_words, no_letters=no_letters, sources_seen=sources_seen, cases=cases,
               n_parts={k: sum(1 for v in part.values() if v == k) for k in ("head", "stem", "flag", "beam")})
    (out / ("cases-%s-p%d.json" % (plate, page))).write_text(json.dumps(res))
    return res


def run_count(out: pathlib.Path) -> None:
    (out / "crops").mkdir(parents=True, exist_ok=True)
    for plate in ("brahms", "litolff"):
        pages = sorted(int(p.name[1:]) for p in (SLICES / plate).iterdir() if p.name.startswith("p"))
        for pg in pages:
            if (out / ("cases-%s-p%d.json" % (plate, pg))).exists():
                continue
            t = time.time()
            try:
                r = count_page(plate, pg, out)
                print(plate, pg, r["n_words"], "no_letters", r["no_letters"], "cases", len(r["cases"]), "%.0fs" % (time.time() - t), flush=True)
            except Exception as e:                       # said, never skipped quietly
                print(plate, pg, "FAILED", repr(e)[:200], flush=True)


def load_all(out: pathlib.Path) -> List[Dict[str, Any]]:
    return [json.loads(p.read_text()) for p in sorted(out.glob("cases-*-p*.json"))]


def summary(out: pathlib.Path) -> None:
    pages = load_all(out)
    for plate in ("brahms", "litolff", "both"):
        ps = [p for p in pages if plate == "both" or p["plate"] == plate]
        tot = {"dynamic": 0, "word": 0, "name": 0}
        for p in ps:
            for k, v in p["n_words"].items():
                tot[k] += v
        touch = [c for p in ps for c in p["cases"] if c["kind"] == "touch"]
        ro = [c for p in ps for c in p["cases"] if c["kind"] == "rect_only"]
        print("== %s: %d pages; marks: %s (total %d); no letters found for %d" % (plate, len(ps), tot, sum(tot.values()), sum(p["no_letters"] for p in ps)))
        for g in ("dynamic", "word", "name"):
            t = [c for c in touch if c["group"] == g]
            by = {k: sum(1 for c in t if k in c["parts"]) for k in ("head", "stem", "beam", "flag")}
            r = [c for c in ro if c["group"] == g]
            print("   %-8s touch by ink: %3d  (by part, a mark may touch two: %s)   rect-only: %3d (>=half: %d)" % (g, len(t), by, len(r), sum(1 for c in r if c["half"])))
    print("sources seen:", {p["plate"] + str(p["page"]): p["sources_seen"] for p in pages[:2]})


if __name__ == "__main__":
    cmd, outd = sys.argv[1], pathlib.Path(sys.argv[2])
    if cmd == "count":
        run_count(outd)
    elif cmd == "summary":
        summary(outd)
