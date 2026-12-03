"""ROADMAP 2.378 stage 4c -- the manager's two questions on one saved page, read from the slice and a rebuilt page map (reads only; ~30 s a page).

    python3 benchmarks/claim-order-2026-12/stage4c_look.py PLATE PAGE [SUBJECT ...]

(1) every detector `timeSig*` box in a staff's HEADER (cell 0): how much of its own ink (page strokes with at least half their ink inside the box) is ink the staff's KEY claim
    names (`header_ink.own_strokes` on the key rectangle), and whether the staff's meter object filed a claim. A box whose strokes are all the key's has nothing left for a time signature.
(2) for each SUBJECT (e.g. staff/11/0/2): the key rectangles, the strokes each names, and the detector's accidental / key boxes in them (class, with `keyboardPedal` NOT a key).
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.omr.staged import cell_map as CM  # noqa: E402
from tools.omr.staged import claim_order_replay as RP  # noqa: E402
from tools.omr.staged import gather as G  # noqa: E402
from tools.omr.staged import header_ink as HI  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged import page_strokes as PS  # noqa: E402

SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")


def main(plate: str, page: int, subjects) -> None:
    rec = LR.load_slices(SLICES / plate / ("p%d" % page))
    [(pws, cells)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page])
    local = G._system_local(pws.staves)
    dets = RP.detections_from_rows(rec, cells, local)
    pm = PS.map_page(pws, cells, local, dets, None)
    keys, meters = {}, {}
    for o in rec["observations"]:
        d = o.get("detail") or {}
        v = o["value"]
        if o["quantity"] == "claimed_area" and d.get("unit") == "area" and d.get("standing") == "READ" and d.get("cell") == 0 and isinstance(v, list) and len(v) == 4:
            if d.get("owner") == "key_signature":
                keys.setdefault(o["subject"], []).append((o["reader"], v))
            elif d.get("owner") == "meter":
                meters.setdefault(o["subject"], []).append(v)
    n_box = n_all_key = n_part = n_none = 0
    for o in rec["observations"]:
        if o["quantity"] != "glyph_box" or not str(o["value"][0]).startswith("timeSig"):
            continue
        bb = (o.get("detail") or {}).get("bbox_page_px")
        sub = o["subject"].split("/")
        if bb is None or len(sub) < 6 or sub[4] != "0":      # glyph/p/sys/staff/cell/g: header cell only
            continue
        staff = "staff/%s/%s/%s" % (sub[1], sub[2], sub[3])
        own = [i for i, sh in HI.ink_shares(pm, bb).items() if sh >= HI.INSIDE_SHARE_MIN]
        named = set()
        for _r, rect in keys.get(staff, []):
            named |= set(HI.own_strokes(pm, rect, "key_signature")["named"])
        n_box += 1
        k = sum(1 for i in own if i in named)
        status = "ALL its ink is the key's" if own and k == len(own) else ("some of its ink is the key's (%d of %d)" % (k, len(own)) if k else "none of its ink is the key's")
        n_all_key += bool(own and k == len(own)); n_part += bool(k and k < len(own)); n_none += not k
        print("  %s %s %s box %s: %d strokes; %s; meter claim on this staff: %s" % (o["subject"], o["value"][0], "", [round(t) for t in bb], len(own), status, bool(meters.get(staff))))
    print("%s p%d: %d header timeSig boxes: ALL ink the key's %d, partly %d, none %d" % (plate, page, n_box, n_all_key, n_part, n_none))
    for s in subjects:
        print("SUBJECT", s)
        for reader, rect in keys.get(s, []):
            got = HI.own_strokes(pm, rect, "key_signature")
            print("  key rect (%s)" % reader, [round(t, 1) for t in rect], "names", [(i, pm.strokes[i].kind) for i in got["named"]], "near", got["refused_near"])
        for o in rec["observations"]:
            if o["quantity"] == "glyph_box" and o["subject"].startswith("glyph/" + s.split("/", 1)[1] + "/0/") and str(o["value"][0]).startswith(("key", "accidental", "keyboardPedal", "clef")):
                print("  detector box", o["subject"], o["value"][0], [round(t) for t in (o.get("detail") or {}).get("bbox_page_px") or []])


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
