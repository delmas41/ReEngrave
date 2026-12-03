"""2.381: what the one beam count saw for named heads (STAGED ADJUDICATE, look only). Re-adjudicates the cached one-page slice with a tap on
`beam_strokes.beam_count`, and dumps, for each call whose head box is one of the named glyphs' boxes, the strokes within 12 spaces and the answer.
    python3 out/print/note-length-2381/probe_stems.py PLATE PAGE OUT.json glyph ..."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import probe as P  # noqa: E402


def main(argv):
    plate, page, outp = argv[0], int(argv[1]), argv[2]
    targets = argv[3:]
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.staged.review import rerun as RR
    d = P.cut(plate, page)
    rec = LR.load_slices(d)
    boxes = LR.glyph_boxes(rec["observations"])
    want = {g: boxes[g]["box"] for g in targets if g in boxes}
    seen = []
    orig = BS.beam_count

    def near(hb, x0, y0, x1, y1, tol=4.0):
        return abs((hb[0] + hb[2] / 2) - (x0 + x1) / 2) < tol and abs((hb[1] + hb[3] / 2) - (y0 + y1) / 2) < tol

    def tapped(strokes, role, head_box, side, finder_stem=True):
        out = orig(strokes, role, head_box, side, finder_stem=finder_stem)
        # head_box is in the cell's canonical px; match by size and keep all calls for a cell whose strokes we can name later
        seen.append(dict(head_box=[round(float(v), 1) for v in head_box[:4]], side=side, finder_stem=finder_stem,
                         out=json.loads(json.dumps({k: v for k, v in out.items() if k != "stems"}, default=str)),
                         stems=json.loads(json.dumps(out.get("stems"), default=str)),
                         found=json.loads(json.dumps({"why": BS.stems_by_ink(strokes, head_box, side).get("why")}, default=str)),
                         strokes=[dict(o=s.ordinal, kind=s.kind, box=[round(v, 1) for v in s.box], len=round(s.length, 2),
                                       th=round(s.thickness, 2), touches=[j for j, _c in s.touches], fam=s.family)
                                  for s in strokes
                                  if abs((s.box[0] + s.box[2] / 2) - (head_box[0] + head_box[2] / 2)) < 6 * (s.space_px or 30)
                                  and abs((s.box[1] + s.box[3] / 2) - (head_box[1] + head_box[3] / 2)) < 12 * (s.space_px or 30)]))
        return out
    BS.beam_count = tapped
    import tools.omr.staged.adjudicators.rhythm as R
    R._BS.beam_count = tapped
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    # which cell-canonical head box belongs to which glyph: the GLYPH_BOX row value (x, y, w, h in cell px) of each target
    canon = {}
    for o in rec["observations"]:
        if o.get("quantity") == "glyph_box" and o.get("subject") in want:
            v = o.get("value")
            canon[o["subject"]] = v[1:5] if isinstance(v, list) else v
    RR.run_stages(log)
    res = {}
    for g, v in canon.items():
        res[g] = dict(page_box=want[g], cell_box=v, calls=[c for c in seen if v and abs(c["head_box"][0] - v[0]) < 3 and abs(c["head_box"][1] - v[1]) < 3])
    pathlib.Path(outp).write_text(json.dumps(res, indent=1, default=str))
    for g, r in res.items():
        print(g, r["cell_box"], len(r["calls"]), [c["out"] for c in r["calls"]][:2], [c["found"] for c in r["calls"]][:2])


if __name__ == "__main__":
    main(sys.argv[1:])
