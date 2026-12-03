"""2.384 step 0: re-adjudicate ONE saved page (flags as the env says) and print, for named glyphs, every ADJUDICATE row that names them, the
rest/word/arc readers' rows on the same ink, and the exported fate.
    python3 out/print/not-notes-2384/trace2.py PLATE PAGE GLYPH [GLYPH ...]   (STAGED; OMR_SURYA_KEEP_ALIVE=0)"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE.parent / "note-length-2381"))
import probe as P  # noqa: E402


def overlap(a, b):
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    return ix > 0 and iy > 0


def main(plate, page, glyphs):
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged.review import rerun as RR
    d = P.cut(plate, int(page))
    rec = LR.load_slices(d)
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    r = log.to_json()
    obs = r["observations"]
    pb = {}
    for o in obs:
        if o.get("quantity") == "glyph_box" and (o.get("detail") or {}).get("bbox_page_px"):
            pb[o["subject"]] = ([float(v) for v in o["detail"]["bbox_page_px"]], o["value"][0], o.get("score"))
    for g in glyphs:
        box, cls, sc = pb[g]
        print("=" * 100)
        print(g, cls, "score", round(sc or 0, 3), "page box", [round(v) for v in box], "w/h px", round(box[2] - box[0]), round(box[3] - box[1]))
        mates = [k for k, (b, c, s) in pb.items() if k != g and overlap(b, box)]
        print("detector boxes overlapping:", [(k, pb[k][1], round(pb[k][2] or 0, 2)) for k in mates])
        subs = {g} | set(mates)
        for kind in ("observations", "verdicts", "abstentions"):
            for row in r[kind]:
                s = row.get("subject")
                ss = s if isinstance(s, list) else [s]
                if not any(x in subs for x in ss) or row.get("quantity") == "glyph_box":
                    continue
                q = row.get("quantity")
                if kind == "observations" and q not in ("rest", "unboxed_rest_shape", "page_mark", "glyph_strokes", "glyph_owner", "head_fill", "head_ink",
                                                        "page_mark_owner", "rest_ink_contact", "notehead_class"):
                    continue
                print(" ", kind[:3], ss[0] if ss[0] != g else "", P.brief(row) if kind != "observations" else {"q": q, "val": str(row.get("value"))[:80], "detail": json.dumps(row.get("detail"), default=str)[:400]})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
