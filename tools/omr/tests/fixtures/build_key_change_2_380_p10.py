"""Build `key_change_2_380_p10.json` (ROADMAP 2.380) from the lane's one-page gather of Brahms p10 with OMR_KEY_CHANGE_MIDLINE=1.

    python3 tools/omr/tests/fixtures/build_key_change_2_380_p10.py REC.record.json

Copies, never draws: the `Q.KEY_CHANGE_GROUP` rows of system 1 bar 3 (the detector's boxes and the steps measured off the page ink), the
bassoon's (staff 3) bar-3 detector boxes and lines, and the bassoon's printed sharp on its D (Sean's tile 4: "a D sharp") measured by the
same `key_object.measure_tail_box` off the page raster.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))


def main(rec_path: str) -> None:
    from tools.omr.staged.export import Record
    from tools.omr.staged.record import Q
    from tools.omr.staged.record_io import load_record
    from tools.omr.staged import cell_map as CM, lane_report as LR, key_object as KO
    rec = Record(load_record(rec_path))
    groups, n_staves = {}, None
    for o in rec.obs(Q.KEY_CHANGE_GROUP, "system/10/1"):
        d = o["detail"]
        if d["cell"] == 3:
            groups[str(d["staff"])] = {"marks": d["marks"], "spacing": d["space_page_px"]}
    for o in rec.obs(Q.SYSTEM_STAFF_COUNT, "system/10/1"):
        n_staves = int(o["value"])
    skey = "staff/10/1/3"
    lines = rec.obs(Q.STAFF_LINES, skey)[-1]["value"]
    sp = rec.obs(Q.STAFF_SPACING, skey)[-1]["value"]
    boxes = []
    for o in rec.observations:
        if o["quantity"] == Q.GLYPH_BOX and o["subject"].startswith("glyph/10/1/3/3/"):
            bp = (o.get("detail") or {}).get("bbox_page_px")
            if bp:
                boxes.append([o["subject"], str(o["value"][0]), [round(float(v), 1) for v in bp]])
    # the D-sharp the bassoon prints on its own note (tile 4's head glyph/10/1/3/3/7 at x 3108): the sharp box just left of it
    head = next(b for b in boxes if b[0] == "glyph/10/1/3/3/7")
    sharp = [b for b in boxes if b[1] in ("accidentalSharp", "keySharp") and b[2][2] <= head[2][0] + 5 and head[2][0] - b[2][2] < 1.5 * sp]
    pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
    (pws, _c), = CM.load_prepared(pdf, [10], root=CM.ROOT_DEFAULT)
    tb = KO.measure_tail_box(pws.page.binary, lines, sp, sharp[0][2]) if sharp else None
    out = {"source": "lane-2.380 one-page gather of Brahms p10 (OMR_KEY_CHANGE_MIDLINE=1): %s" % pathlib.Path(rec_path).name,
           "n_staves": n_staves, "groups": groups,
           "bassoon_opening": {"boxes": boxes, "lines": lines, "spacing": sp, "note_own_accidentals": [b[0] for b in sharp]},
           "note_sharp_mark": ({"id": sharp[0][0], "cls": sharp[0][1], "box": sharp[0][2], "step": tb["step"], "h": tb["h"],
                                "shape_ink": tb["shape"]} if sharp and tb else None),
           "note_sharp_spacing": sp}
    (HERE / "key_change_2_380_p10.json").write_text(json.dumps(out, indent=1))
    print("groups", sorted(groups), "staves", n_staves, "note sharp", out["note_sharp_mark"])


if __name__ == "__main__":
    main(sys.argv[1])
