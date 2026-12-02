"""ROADMAP 2.378 stage 4 design, step 2 -- how many WRITTEN notes and rests stand on ink a barline, a clef, a key signature or a time signature holds?
STAGED, reading only (no pipeline run, no gather; nothing under tools/ changed).

    python3 benchmarks/claim-order-2026-12/stage4_count.py [OUT.json]

WHAT IS READ (all saved, nothing re-run):
  * the WRITTEN file: the default-order MusicXML the 2.378 bench already wrote for the page (`claim_order bench ... --order default`; every `<note>` carries
    `rg` = the detector box it was written from). A `<note>` with `<rest/>` is a rest, any other a note. Only these count: "written" is read from the
    exported file, never from an upstream verdict.
  * the bench's settle dump of the same run (`<plate>.p<N>.settle.json`): each cell stroke's own settle (state, family, every candidate) and the page's
    one settle per page stroke.
  * the saved GATHER rows of the page (`library/_shared-records/lane-2.369-r3-slices/<plate>/p<N>`): `Q.GLYPH_STROKES` (the cell strokes a box covers:
    at least half of the stroke's ink inside the box, `gather_glyph_strokes`), `Q.STROKE` (each cell stroke's size and its link to the page stroke
    holding its ink, `page_ledger.link_cell_strokes`), `Q.PAGE_STROKE` (which page strokes are a carved barline rule), `Q.CLAIMED_AREA` (the clef's
    `unit: ink` claim naming its cell strokes).

HOW "STANDS ON" IS MEASURED -- by ink, stroke by stroke, never by box overlap:
  the box's ink = the cell strokes the box covers (`Q.GLYPH_STROKES` value, counted whole) plus the strokes only part of whose ink lies inside it
  (`Q.GLYPH_STROKES` detail `partial`, counted by the share inside -- an 8 px sliver box on a barline covers no stroke at all). For each such stroke, the mark that HOLDS it is:
    (1) OWNED: the stroke's final owner -- the page's one settle where the cell stroke is a view of its page stroke (link share >= 0.8 and
        `is_view`), else the cell's own settle -- is the barline / clef / key signature / time signature / header column (decided or merged);
    (2) CONTESTED: no owner, and a claim of one of those marks is among the stroke's candidates (the settle could not choose);
    (3) BARLINE BY INK: the cell stroke's ink lies mostly on a carved barline rule of the page map (its page link is a `barline` page stroke) --
        whatever the settle said;
    (4) CLEF BY INK: the clef reader's own ink claim (`unit: ink`, `clef_pagewide`) names this cell stroke.
  A written note or rest "stands on" mark X when any stroke of its box is held by X in one of these ways; "mostly" when more than half of its box's
  ink (strokes weighted by their own ink: box area x fill) is. A box whose rows name no stroke is counted apart ("no strokes"), never as clean.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")
BENCH = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/loving-hellman-5d6a6a/out/claim-order-bench")
#: the default-order outputs already on disk (the manager's gap sweep and the accidental test): no page is re-run
PAGES = [("brahms", p, BENCH / "gap-sweep" / ("brahms.p%d" % p) / "default") for p in (2, 3, 5, 6, 7, 8, 11, 13)] + \
        [("brahms", 15, BENCH / "accidentals" / "brahms.p15" / "default")] + \
        [("litolff", p, BENCH / "accidentals" / ("litolff.p%d" % p) / "default") for p in (2, 6, 10, 13)]
STROKE_BASE = 375_000
#: Sean's judged marks about clef / barline ink (plate, page, glyph, his words; answers under out/print/, DECISIONS 2026-11-26..2026-12-01)
JUDGED = [("brahms", 3, "glyph/3/0/12/9/21", "part of a tenor clef (chord-value sheet tile 9, 2026-11-30)"),
          ("brahms", 11, "glyph/11/1/3/5/14", "part of a bass clef, just missing the double dots (tall-head sheet tile 20, 2026-11-30)"),
          ("brahms", 19, "glyph/19/0/12/3/9", "most of a bass clef (doubtful-notes sheet tile 17, 2026-11-26)"),
          ("brahms", 8, "glyph/8/1/5/9/3", "not judged: the stage-3 sliver rest on the barline (tile 17's column, 'part of a barline')")]
MARKS = {"barline": "barline", "clef": "clef", "key_signature": "key", "meter": "meter", "leading_column": "column"}
LINK_SHARE_MIN, WHOLE_VIEW_MIN = 0.8, 0.8


def HEADER_CLS(cls: str):
    """The header mark a detector class names (clef / key accidental / time signature), or None."""
    if cls.startswith("clef") and cls not in ("clef8", "clef15"):
        return "clef"
    if cls.startswith("key"):
        return "key"
    if cls.startswith("timeSig"):
        return "meter"
    return None


def is_view(ln):
    return len(ln) < 4 or float(ln[2]) >= WHOLE_VIEW_MIN or float(ln[3]) > 0.0


def written(xml: str):
    """[(glyph key, 'note'|'rest')] of every written <note> carrying its box key."""
    out = []
    for m in re.finditer(r'<note rg="([^"]+)">(.*?)</note>', xml, re.S):
        out.append((m.group(1), "rest" if "<rest" in m.group(2) else "note"))
    return out


def load_rows(plate: str, page: int):
    gs, strokes, barline_pages, clef_ink = {}, {}, set(), set()
    for line in open(SLICES / plate / ("p%d" % page) / "observations.jsonl"):
        o = json.loads(line)
        q = o["quantity"]
        if q == "glyph_strokes":
            # (ordinal, share of the stroke's ink inside the box): covered strokes count whole, a `partial` stroke by the share inside
            gs[o["subject"]] = [(int(v), 1.0) for v in (o["value"] or [])] + \
                [(int(v), float(sh)) for v, sh in ((o.get("detail") or {}).get("partial") or [])]
        elif q == "stroke":
            p = o["subject"].split("/")
            o_ = int(p[-1]) - STROKE_BASE
            d = o.get("detail") or {}
            b = d.get("stroke_box") or [0, 0, 0, 0]
            strokes[("cell/" + "/".join(p[1:5]), o_)] = (float(b[2]) * float(b[3]) * float(d.get("fill") or 0.0), d.get("page_stroke"))
        elif q == "page_stroke" and o["value"] == "barline":
            barline_pages.add(int((o.get("detail") or {})["ordinal"]))
        elif q == "claimed_area":
            d = o.get("detail") or {}
            if d.get("owner") == "clef" and d.get("unit") == "ink" and d.get("standing") == "READ" and isinstance(o["value"], list):
                s = o["subject"].split("/")
                cell = "cell/%s/%s/%s/%s" % (s[1], s[2], s[3], d.get("cell"))
                for v in o["value"]:
                    if isinstance(v, (list, tuple)):          # [[cell, ordinal]]
                        clef_ink.add(("cell/%s/%s/%s/%s" % (s[1], s[2], s[3], v[0]), int(v[1])))
                    else:
                        clef_ink.add((cell, int(v)))
    return gs, strokes, barline_pages, clef_ink


def held_by(cell: str, o: int, settle, strokes, barline_pages, clef_ink):
    """{mark: how} for one cell stroke (module doc)."""
    got = {}
    w, ln = strokes.get((cell, o), (0.0, None))
    own = (settle["cells"].get(cell) or {}).get(str(o))
    if ln and len(ln) >= 2 and float(ln[1]) >= LINK_SHARE_MIN and is_view(ln) and str(int(ln[0])) in settle["page_strokes"]:
        own = settle["page_strokes"][str(int(ln[0]))]
    if own:
        state, fam, cands = own[0], own[1], own[5]
        if state in ("decided", "merged") and fam in MARKS:
            got[MARKS[fam]] = "owned"
        elif state == "contested":
            for c in cands:
                if c.get("family") in MARKS:
                    got.setdefault(MARKS[c["family"]], "contested")
    if ln and int(ln[0]) in barline_pages:
        got.setdefault("barline", "barline_rule_ink")
    if (cell, o) in clef_ink:
        got.setdefault("clef", "clef_ink_claim")
    return got, w


def main(out_path: str) -> None:
    total = Counter()
    per_plate = defaultdict(Counter)
    cases = []
    for plate, page, d in PAGES:
        xml_p = d / ("%s.p%d.musicxml" % (plate, page))
        st_p = d / ("%s.p%d.settle.json" % (plate, page))
        if not (xml_p.exists() and st_p.exists()):
            print("MISSING", plate, page, d)
            continue
        env = json.loads((d / ("%s.p%d.env.json" % (plate, page))).read_text())
        assert env.get("order_is_default"), (plate, page)
        settle = json.loads(st_p.read_text())
        boxes = json.loads((d / ("%s.p%d.boxes.json" % (plate, page))).read_text())
        gs, strokes, barline_pages, clef_ink = load_rows(plate, page)
        wr = written(xml_p.read_text())
        # (5) the detector's own clef / key-accidental / time-signature boxes: which cell strokes each one covers (its ink, by the same box->strokes rule).
        # A note standing on such ink that NO claim of that mark holds is a mark no header reader claimed (Sean's judged "part of a tenor clef").
        hdr_ink = defaultdict(set)
        for gk, b in boxes.items():
            kind_h = HEADER_CLS(b.get("cls") or "")
            if kind_h and gk in gs:
                cell_h = "cell/" + "/".join(gk.split("/")[1:5])
                for o, sh in gs[gk]:
                    if sh >= 1.0:
                        hdr_ink[(cell_h, o)].add(kind_h)
        c = per_plate[plate]
        c["pages"] += 1
        for g, kind in wr:
            c[kind + "s_written"] += 1
            parts = g.split("/")
            cell = "cell/" + "/".join(parts[1:5])
            ords = gs.get(g)
            if not ords:
                c[kind + "s_no_strokes"] += 1
                continue
            tot = 0.0
            held_w = Counter()
            hows = defaultdict(set)
            only_partial = all(sh < 1.0 for _o, sh in ords)
            if only_partial:
                c[kind + "s_partial_strokes_only"] += 1
            unheld_w = Counter()
            for o, sh in ords:
                h, w = held_by(cell, int(o), settle, strokes, barline_pages, clef_ink)
                w *= sh
                tot += w
                for m, how in h.items():
                    held_w[m] += w
                    hows[m].add(how)
                for m in hdr_ink.get((cell, int(o)), ()):
                    if m not in h:
                        unheld_w[m] += w
            for m, wv in unheld_w.items():
                share = wv / tot if tot > 0 else 0.0
                c["%ss_on_unclaimed_%s_box_ink" % (kind, m)] += 1
                if share > 0.5:
                    c["%ss_mostly_on_unclaimed_%s_box_ink" % (kind, m)] += 1
                cases.append(dict(plate=plate, page=page, glyph=g, kind=kind, mark="unclaimed_%s_box" % m, share=round(share, 3), how=["detector_box_ink_no_claim"],
                                  cls=(boxes.get(g) or {}).get("cls"), box=(boxes.get(g) or {}).get("box"), only_partial=only_partial))
            for m in held_w:
                share = held_w[m] / tot if tot > 0 else 0.0
                c["%ss_on_%s" % (kind, m)] += 1
                if share > 0.5:
                    c["%ss_mostly_on_%s" % (kind, m)] += 1
                for how in hows[m]:
                    c["%ss_on_%s_by_%s" % (kind, m, how)] += 1
                cases.append(dict(plate=plate, page=page, glyph=g, kind=kind, mark=m, share=round(share, 3), how=sorted(hows[m]),
                                  cls=(boxes.get(g) or {}).get("cls"), box=(boxes.get(g) or {}).get("box"), only_partial=only_partial))
    # Sean's judged marks on these pages that are about clef / barline ink (DECISIONS 2026-11-26..30): written or not, held or not
    judged = []
    for plate, page, g, words in JUDGED:
        d = next((x[2] for x in PAGES if x[0] == plate and x[1] == page), None)
        if d is None:
            judged.append(dict(glyph=g, sean=words, on_these_pages=False))
            continue
        xml = (d / ("%s.p%d.musicxml" % (plate, page))).read_text()
        hit = [x for x in cases if x["glyph"] == g]
        judged.append(dict(glyph=g, sean=words, on_these_pages=True, written=('rg="%s"' % g) in xml, held=[(x["mark"], x["share"]) for x in hit]))
    print("\nSean's judged marks:")
    for j in judged:
        print("  ", j)
    for plate, c in per_plate.items():
        print("\n== %s (%d pages)" % (plate, c["pages"]))
        for k in sorted(c):
            print("  %-45s %d" % (k, c[k]))
    pathlib.Path(out_path).write_text(json.dumps(dict(per_plate={p: dict(c) for p, c in per_plate.items()}, cases=cases, judged=judged,
                                                      pages=[[p, n, str(d)] for p, n, d in PAGES]), indent=1))
    print("\n%d cases -> %s" % (len(cases), out_path))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "benchmarks/claim-order-2026-12/stage4/count.json"))
