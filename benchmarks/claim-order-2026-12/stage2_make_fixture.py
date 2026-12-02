"""ROADMAP 2.378 stage 2 -- the REAL-ROWS fixture the identity and tile-17 controls run on (tools/omr/tests/test_claim_order_settle_2_378.py). STAGED ADJUDICATE.

    python3 benchmarks/claim-order-2026-12/stage2_make_fixture.py inputs                       # this tree: cut the inputs from the saved page slices
    STAGE2_TREE=/path/to/origin-main-tree python3 benchmarks/claim-order-2026-12/stage2_make_fixture.py golden   # origin/main: what ITS settle says of them

WHERE THE ROWS CAME FROM. The saved GATHER rows of the 20261127-night record, one page each (`library/_shared-records/lane-2.369-r3-slices/<plate>/p<N>`: Brahms p8
-- the page of Sean's tile 17 (lane 2.371 r2, "part of a barline") -- and Litolff p2), rebuilt exactly as `r3_page_run.py` does (`rerun.rebuild_gather`, no
verdicts). For each plate, the cells whose strokes more than one claimant of CLAIM_ORDER stands on (the strokes the order can decide), plus every cell that links to
Brahms page stroke 4151 (tile 17's column: the barline claims, a neighbouring staff's time-signature box, a word, two dynamic boxes). What is kept per cell is the
INPUT of the settle: the strokes (`Ink`), the claims (`Claim`: key, family, class, covers, reader ...), the box vetoes `shape_vetoes` read, the cell's links to the
page strokes, and the flags the adjudicator passes (`acc_bar_clear_of_note`, `beam_ink_free`, `false_heads`, the cell's tiers).

`inputs` writes `tools/omr/tests/data/claim_order_settle_2378_inputs.json` from THIS tree (it only builds the inputs; no settle result is read from it).
`golden` runs, on whatever tree `STAGE2_TREE` names (origin/main's `git archive`), that tree's OWN `own_strokes` over every cell and its OWN `page_ledger.pool` over
the pooled cells, and writes `claim_order_settle_2378_golden.json`: per cell stroke and per page stroke the state, family, owners, by, row ids and EVERY candidate
in the order it was tried. A tree that has `claim_order.ranking` is run with it (the default order); a tree that has not is run as it always was.
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve()
ROOT = pathlib.Path(os.environ.get("STAGE2_TREE") or HERE.parents[2])
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
DATA = HERE.parents[2] / "tools" / "omr" / "tests" / "data"
INPUTS = DATA / "claim_order_settle_2378_inputs.json.gz"
GOLDEN = DATA / "claim_order_settle_2378_golden.json.gz"
SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")
PAGES = (("brahms", 8), ("litolff", 2))
TILE_17 = ("brahms", 8, 4151)          # (plate, page, the page stroke of Sean's tile 17)
CAP = 12                               # contended cells kept per plate


def _ink(i) -> dict:
    return dict(ordinal=i.ordinal, kind=i.kind, box=list(i.box), length=i.length, thickness=i.thickness, area=i.area, space_px=i.space_px,
                touches=[list(t) for t in i.touches], row_id=i.row_id, angle=i.angle, cut=i.cut)


def _claim(c) -> dict:
    return dict(key=c.key, family=c.family, cls=c.cls, covers=list(c.covers), partial=[list(p) for p in c.partial], row_id=c.row_id, area=c.area,
                members=list(c.members), reader=getattr(c, "reader", ""))


def cut_inputs() -> None:
    from tools.omr.staged import adjudicators  # noqa: F401
    from tools.omr.staged import claim_order as CO
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import page_ledger as PL
    from tools.omr.staged import stroke_owner as SO
    from tools.omr.staged.adjudicate import REGISTRY, Evidence
    from tools.omr.staged.adjudicators import rhythm
    from tools.omr.staged.adjudicators import stroke_owner as A
    from tools.omr.staged.record import Kind, Q
    from tools.omr.staged.review import rerun as RR
    out = {"source": "library/_shared-records/lane-2.369-r3-slices (20261127-night), re-built by rerun.rebuild_gather", "tile_17": list(TILE_17), "pages": []}
    spec = REGISTRY[Q.STROKE_OWNER]
    for plate, page in PAGES:
        rec = LR.load_slices(SLICES / plate / ("p%d" % page))
        rec["verdicts"] = []
        log, _ = RR.rebuild_gather(rec)
        del rec
        cells = sorted({s.at(Kind.CELL) for s in log.subjects(Kind.GLYPH) if s.page == page and s.at(Kind.CELL) is not None}, key=lambda s: s.to_key())
        kept = []
        for c in cells:
            ev = Evidence(log, c, spec)
            lk = A._links(ev, c)
            if not lk:
                continue
            v = A._cell_view(ev, c)
            if v is None:
                continue
            vet = A.shape_vetoes(ev, c, v["inks"], v["claims"]) if SO.owner_shape_enabled() else None
            who: dict = {}
            for cl in v["claims"]:
                if cl.family not in {f for t in v["tiers"] for f in t}:
                    continue
                name = CO.claimant_of(cl.family, cl.key, cl.reader)
                for o in cl.covers:
                    who.setdefault(o, set()).add(name)
            contended = sum(1 for names in who.values() if len(names) >= 2)
            on_17 = (plate, page) == TILE_17[:2] and any(int(t[0]) == TILE_17[2] for t in lk.values())
            kept.append(dict(cell=c.to_key(), contended=contended, on_17=on_17, inks=[_ink(i) for i in v["inks"]], claims=[_claim(x) for x in v["claims"]],
                             vetoes={k: dict(rule=x.rule, rival_key=x.rival_key, rival_family=x.rival_family, rival_cls=x.rival_cls, row_id=x.row_id,
                                             rival_must_be_clear=x.rival_must_be_clear) for k, x in (vet or {}).items()} if vet is not None else None,
                             links={str(o): list(t) for o, t in lk.items()}, tiers=[list(t) for t in v["tiers"]], false_heads=sorted(v.get("false_heads") or ())))
        keep = [k for k in kept if k["on_17"]] + sorted((k for k in kept if not k["on_17"] and k["contended"]), key=lambda k: (-k["contended"], k["cell"]))[:CAP]
        out["pages"].append(dict(plate=plate, page=page, acc_bar_clear_of_note=bool(rhythm.beams_from_strokes_enabled()), beam_ink_free=bool(SO.beam_ink_enabled()),
                                 barline_first=bool(A.page_claim_takes_its_strokes()), cells=sorted(keep, key=lambda k: k["cell"])))
        print("%s p%d: %d cells linked, %d kept (%d on tile 17), %d strokes" % (plate, page, len(kept), len(keep), sum(1 for k in keep if k["on_17"]),
                                                                              sum(len(k["inks"]) for k in keep)))
    DATA.mkdir(parents=True, exist_ok=True)
    with gzip.open(INPUTS, "wt") as fh:
        fh.write(json.dumps(out, sort_keys=True, separators=(",", ":")))
    print("wrote", INPUTS, INPUTS.stat().st_size, "bytes")


# ── running the settle on the fixture (this file is also imported by the test, so both trees run the SAME code) ──────────────────────────

def _own(w) -> list:
    return [w.state, w.family, list(w.owners), w.by, list(w.row_ids), [{k: v for k, v in c.items() if k != "claimant"} for c in w.candidates]]


def settle(inputs: dict, *, order=None, tiers_override=None) -> dict:
    """`{plate:page: {"cells": {cell: {ordinal: own}}, "page": {page stroke: own}}}`. `order` = a list of claimant names / `Claimant`s (stage 2's bench), None = the default
    order of the tree (or, on a tree without `claim_order.ranking`, the order it always had)."""
    from tools.omr.staged import page_ledger as PL
    from tools.omr.staged import stroke_owner as SO
    try:
        from tools.omr.staged import claim_order as CO
        has = hasattr(CO, "ranking")
    except Exception:
        has = False
    rank = None
    if has:
        rank = CO.ranking(None if order is None else (CO.order_from_names(order) if order and isinstance(order[0], str) else order))
    res = {}
    for pg in inputs["pages"]:
        views, links, false_heads, tiers_all = {}, {}, set(), [tuple(t) for t in SO.TIERS]
        cells = {}
        for k in pg["cells"]:
            inks = [SO.Ink(i["ordinal"], i["kind"], tuple(i["box"]), i["length"], i["thickness"], i["area"], i["space_px"], tuple(tuple(t) for t in i["touches"]),
                           i["row_id"], i["angle"], i["cut"]) for i in k["inks"]]
            cl = []
            for c in k["claims"]:
                kw = dict(reader=c["reader"]) if has else {}
                cl.append(SO.Claim(c["key"], c["family"], c["cls"], tuple(c["covers"]), tuple(tuple(p) for p in c["partial"]), c["row_id"], c["area"], tuple(c["members"]), **kw))
            vet = None if k["vetoes"] is None else {kk: SO.Veto(**v) for kk, v in k["vetoes"].items()}
            tiers = tuple(tuple(t) for t in k["tiers"])
            kw2 = dict(rank=rank) if has else {}
            owned = SO.own_strokes(inks, cl, tiers=tiers, acc_bar_clear_of_note=pg["acc_bar_clear_of_note"], vetoes=vet, beam_ink_free=pg["beam_ink_free"],
                                   false_heads=frozenset(k["false_heads"]), **kw2)
            views[k["cell"]] = owned
            links[k["cell"]] = {int(o): tuple(t) for o, t in k["links"].items()}
            false_heads |= set(k["false_heads"])
            tiers_all[0] = tuple(dict.fromkeys(tiers_all[0] + tiers[0]))
            cells[k["cell"]] = {str(o): _own(w) for o, w in sorted(owned.items())}
        kw3 = dict(rank=rank) if has else {}
        page, census = PL.pool(views, links, tiers_all, false_heads=frozenset(false_heads), barline_first=pg["barline_first"], **kw3)
        res["%s:%d" % (pg["plate"], pg["page"])] = {"cells": cells, "page": {str(o): _own(w) for o, w in sorted(page.items())}, "census": census}
    return res


def cut_golden() -> None:
    with gzip.open(INPUTS, "rt") as fh:
        inputs = json.loads(fh.read())
    got = settle(inputs)
    with gzip.open(GOLDEN, "wt") as fh:
        fh.write(json.dumps({"tree": str(ROOT), "settle": got}, sort_keys=True, separators=(",", ":")))
    print("wrote", GOLDEN, GOLDEN.stat().st_size, "bytes")


if __name__ == "__main__":
    {"inputs": cut_inputs, "golden": cut_golden}[sys.argv[1]]()
