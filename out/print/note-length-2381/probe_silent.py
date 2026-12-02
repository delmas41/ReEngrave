"""2.381: WHY the one beam count finds no stem (STAGED ADJUDICATE, look only). Re-adjudicates the cached one-page slice with a tap on
`beam_strokes.beam_count`; for every call that comes back `silent` or `stemless`, says what upright ink touches the head's own ink:
  cut_far_end   an upright stroke touching the head's ink whose far end the CELL CROP cut ("t" for up, "b" for down)
  tall_stroke   an upright stroke longer than one note's stem (> ONE_STEM_MAX_SPACES) touching the head's ink
  short_upright an upright stroke touching the head's ink, not cut, not reaching past the head far enough
  none          no upright ink touches the head's ink
    python3 out/print/note-length-2381/probe_silent.py PLATE PAGE OUT.json"""
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import probe as P  # noqa: E402


def classify(BS, strokes, head_box, side):
    reach = BS._head_reach(strokes, head_box)
    own_ink = BS._head_ink_ordinals(strokes, head_box)
    hx, hy, hw, hh = (float(v) for v in head_box[:4])
    out = []
    for s in strokes:
        if s.ordinal in own_ink and s.kind != "vertical" and not (s.kind == "owned" and s.family not in ("head", "")):
            continue                                    # the head's own ink (an upright another mark owns is kept: e.g. a stem read as an accidental)
        if s.box[3] < 2.5 * s.box[2]:
            continue                                    # not upright
        if not (BS._covers_head(s, head_box) or s.ordinal in reach or any(j in reach for j, _c in s.touches)):
            continue
        sp = s.space_px if s.space_px > 0 else 1.0
        cut = s.cut or ""
        up_past = (hy - s.box[1]) / sp
        down_past = (s.box[1] + s.box[3] - (hy + hh)) / sp
        if s.length > BS.ONE_STEM_MAX_SPACES:
            k = "tall_stroke"
        elif ("t" in cut and up_past > 0.3) or ("b" in cut and down_past > 0.3):
            k = "cut_far_end"
        else:
            k = "short_upright"
        out.append(dict(k=k, o=s.ordinal, kind=s.kind, cut=cut, len=round(s.length, 2), up_past=round(up_past, 2), down_past=round(down_past, 2),
                        box=[round(v) for v in s.box], fam=s.family))
    order = ["tall_stroke", "cut_far_end", "short_upright"]
    best = min((o["k"] for o in out), key=order.index, default="none")
    return best, out


def main(argv):
    plate, page, outp = argv[0], int(argv[1]), argv[2]
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.staged.review import rerun as RR
    import tools.omr.staged.adjudicators.rhythm as R
    d = P.cut(plate, page)
    rec = LR.load_slices(d)
    by_box = collections.defaultdict(list)
    for o in rec["observations"]:
        s = o.get("subject") or ""
        if o.get("quantity") == "glyph_box" and s.startswith("glyph/%d/" % page) and isinstance(o.get("value"), list):
            by_box[tuple(round(float(v), 1) for v in o["value"][1:5])].append(s)
    seen = []
    orig = BS.beam_count

    def tapped(strokes, role, head_box, side, finder_stem=True):
        out = orig(strokes, role, head_box, side, finder_stem=finder_stem)
        if out.get("state") == "silent" or out.get("stemless"):
            k, ev = classify(BS, strokes, head_box, side)
            seen.append(dict(head_box=[round(float(v), 1) for v in head_box[:4]], side=side, state=out.get("state"),
                             stemless=bool(out.get("stemless")), why=out.get("why"), finder_stem=finder_stem, cls=k, ink=ev))
        return out
    BS.beam_count = tapped
    R._BS.beam_count = tapped
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    for c in seen:
        c["glyphs"] = by_box.get(tuple(c["head_box"]), [])
    pathlib.Path(outp).write_text(json.dumps(seen, indent=0, default=str))
    print(plate, page, len(seen), dict(collections.Counter((c["state"], c["cls"]) for c in seen)))


if __name__ == "__main__":
    main(sys.argv[1:])
