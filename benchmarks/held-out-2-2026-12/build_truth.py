"""ROADMAP 2.471: Sean's labelled Simrock (Dvorak 9, imslp405834) cells projected onto page pixels, as a PageTruth
the repo's own scorer (`tools.omr.hand_truth.score`) can read. READ ONLY for product code; writes only under --out.

    python3 benchmarks/held-out-2-2026-12/build_truth.py --pages 7,8,9,10 --out DIR [--truth-store TRUTH-STORE.json]

The old cells carry no page rect (TRUTH-STORE says "align by rect before scoring"); this re-cuts the page under each padding
mode with the EXACT frame check (`recut_cells.choose_mode_and_cut`, the same projection `session.prefill_old_labels` uses) and
refuses a cell whose frame does not reproduce -- counted, never guessed. Cells are inspected for the kinds
the truth store says his recorded passes SWEPT (kinds_complete), nothing else.
"""
import argparse, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from tools.omr.hand_truth import session as S, store
from tools.omr.hand_truth.store import Box, edition_key

PDF = Path("/Users/seanjohnson/Desktop/ReEngrave/library/editions/dvorak/symphony-9-op95/"
           "dvorak--symphony-9-op95--simrock-1894--imslp405834.pdf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth-store", required=True)
    a = ap.parse_args()
    ts = json.load(open(a.truth_store))
    complete = {r["cell"]: r["kinds_complete"] for r in ts["cell"] if r.get("edition") == "imslp405834"}
    from tools.omr.annotate.recut_cells import choose_mode_and_cut, entry_key
    from tools.omr.training.verdicts_to_yolo_labels import DEEPSCORES_208_JSON, load_class_names
    names = load_class_names(None, DEEPSCORES_208_JSON)
    out = Path(a.out)
    summary = {}
    for pg in [int(x) for x in a.pages.split(",")]:
        img = S._render(PDF, pg, 600)
        page, images, _ = S.build_page(img, edition="imslp405834", pdf=PDF.name)
        found = S.old_label_entries("imslp405834", pg)
        _, assessed = choose_mode_and_cut(PDF, pg, [e for _, e, _ in found], dpi=600, log=lambda *x: None)
        cut = {entry_key(e): c for e, c in assessed.matched}
        rep = {"old_cells": len({e["cell_id"] for _, e, _ in found}), "refused": [], "boxes": 0, "dup": 0,
               "cells_inspected": 0, "cells_unjudged_in_store": 0}
        seen_cells = set()
        for version, e, lab in found:
            mc = cut.get(entry_key(e))
            if mc is None:
                if e["cell_id"] not in [r for r in rep["refused"]]:
                    rep["refused"].append(e["cell_id"])
                continue
            cid = f"s{mc.system_index}-st{mc.staff_index}-m{mc.measure_index}"
            x0, y0, x1, y1 = mc.bbox_page_px
            cw, ch = int(mc.width), int(mc.height)
            sx, sy = (x1 - x0) / cw, (y1 - y0) / ch
            if e["cell_id"] not in seen_cells:
                seen_cells.add(e["cell_id"])
                fams = complete.get(e["cell_id"])
                if fams:
                    page.mark_inspected(cid, fams); rep["cells_inspected"] += 1
                else:
                    rep["cells_unjudged_in_store"] += 1
            for line in lab.read_text().splitlines():
                p = line.split()
                if len(p) != 5:
                    continue
                k, cx, cy, bw, bh = int(p[0]), *(float(v) for v in p[1:])
                if k >= len(names):
                    continue
                r = (x0 + (cx - bw / 2) * cw * sx, y0 + (cy - bh / 2) * ch * sy,
                     x0 + (cx + bw / 2) * cw * sx, y0 + (cy + bh / 2) * ch * sy)
                if S.propose_deduped(page, names[k], r, source=f"sean-{version.split('-')[0]}"):
                    rep["boxes"] += 1
                else:
                    rep["dup"] += 1
        # every queued proposal becomes a labelled box (drawn = Sean's own box; v22 was drawn from scratch)
        for q in list(page.queue):
            cell = next((c for c in page.cells if c.kind == "measure"
                         and c.rect[0] <= (q.rect[0] + q.rect[2]) / 2 < c.rect[2]
                         and c.rect[1] <= (q.rect[1] + q.rect[3]) / 2 < c.rect[3]), None)
            page.queue.remove(q)
            b = Box(id=q.id, cls=q.cls, rect=q.rect, origin="drawn", labeler="sean",
                    cell_id=cell.id if cell else None)
            b.validate(); page.boxes.append(b)
        root = out / "pages"
        p = page.save(root=root)
        rep["written"] = str(p)
        summary[pg] = rep
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
