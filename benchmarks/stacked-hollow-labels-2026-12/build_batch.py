"""2.503 item 5 -- write the labelling batch from selection.json.

Every cell is cut by `tools.omr.staged.pipeline.prepare_pages` (the staged pipeline's own page preparation, dpi 600, its default padding, no
orchestral-padding patch) and saved as `cell.image` -- the array `YoloDetector.detect` is handed -- so the labels transfer.  The PNG is written with
cv2.imwrite(BGR(cell.image)); read back with cv2.imread and swap channels it is the same array.  No `_nostaff` copy is written (the detector never sees it).

Draw-from-scratch: `detections/<id>.json` are EMPTY.  Nothing of ours is drawn on a cell.  The manifest's `finder_*` fields are the SELECTION aid's counts,
labelled as such; they are never boxes.

    PYTHONPATH=. python3 benchmarks/stacked-hollow-labels-2026-12/build_batch.py selection.json OUT_DIR
"""
import sys, os, json, glob, collections
import cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tools.omr.staged.pipeline import prepare_pages

BATCH_CONFIG = {
    "pass_name": "hollow noteheads: half and whole, one box per head (stacked pairs especially)",
    "note": ("Box EVERY open (hollow) notehead in the cell, half notes = key 1, whole notes = key 2. Press a, then DRAG a box around each head: the box takes in the "
             "WHOLE head, its upper rim and its lower rim, never the stem and never the next head's rim. Two heads on one stem (a third or a fourth apart) get TWO "
             "boxes, one per head, touching or nearly touching where their rims meet. Include heads with a tie, slur, ledger line, staff line or stem through them, "
             "chord notes, and heads at the cell edge that are mostly visible. Do NOT box black heads, rests, or the holes of 8s / ff / cresc. / beams. Nothing is "
             "pre-drawn. A cell with no hollow head: just press Tab -- that stamps it as looked-at, and an empty looked-at cell is a real label."),
    "classes": [
        {"label": "half notehead", "on_line": "noteheadHalfOnLine", "in_space": "noteheadHalfInSpace", "click_box": False},
        {"label": "whole notehead", "on_line": "noteheadWholeOnLine", "in_space": "noteheadWholeInSpace", "click_box": False},
    ],
}

def main():
    sel = json.load(open(sys.argv[1])); out = os.path.abspath(sys.argv[2])
    for d in ('cells', 'detections', 'verdicts'):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    byp = collections.defaultdict(list)
    for e in sel['cells']:
        byp[(e['tag'], e['imslp'], e['page'])].append(e)
    manifest = []
    for (tag, imslp, page), L in sorted(byp.items()):
        pdf = L[0]['pdf']
        pws, cells = prepare_pages(pdf, [page], dpi=600)[0]
        nst = 1 + max(c.staff_index for c in cells)
        idx = {(c.system_index, c.staff_index, c.measure_index): c for c in cells}
        for e in L:
            c = idx[(e['s'], e['st'], e['m'])]
            cid = f"{tag}-p{page + 1}-sys{c.system_index}-s{c.staff_index}-m{c.measure_index}"
            png = os.path.join(out, 'cells', cid + '.png')
            assert cv2.imwrite(png, cv2.cvtColor(c.image, cv2.COLOR_RGB2BGR))
            json.dump({"cell_id": cid, "detections": []}, open(os.path.join(out, 'detections', cid + '.json'), 'w'), indent=2)
            manifest.append({
                "cell_id": cid, "pdf": pdf, "page": page, "system_index": c.system_index, "staff_index": c.staff_index, "measure_index": c.measure_index,
                "cell_png_path": png, "nostaff_png_path": None,
                "staff_line_ys_canonical": list(c.staff_line_ys_canonical), "clef": "treble",     # the clef is not used by the converter; the labeller does not set it
                "source_tag": f"{tag}-p{page + 1}", "cell_canonical_w": c.width, "cell_canonical_h": c.height, "n_staves_on_page": nst,
                "work": e.get('work'), "publisher": e.get('publisher'), "stratum": e['stratum'],
                "finder_stack_pairs": e.get('stack'), "finder_seconds": e.get('second'), "finder_heads": e.get('heads'),
                "finder_note": "the selection aid's count (ink counters), OURS, not a box and not a label",
                "dpi": 600, "cut": "tools.omr.staged.pipeline.prepare_pages",
            })
        del pws, cells, idx
        print(tag, page, len(L), flush=True)
    json.dump(manifest, open(os.path.join(out, 'cells.json'), 'w'), indent=2)
    json.dump(BATCH_CONFIG, open(os.path.join(out, 'batch_config.json'), 'w'), indent=2)
    print('cells', len(manifest))

if __name__ == '__main__':
    main()
