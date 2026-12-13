"""ROADMAP 2.452 -- census of `dot_role_not_placed.augmentation_decided_but_unattached` on the CURRENT tree.

Replays a saved night slice (GATHER rows only) through ADJUDICATE..EXPORT on this tree and writes, for every Q.AUG_DOT row the
export counts under that name, what the record and the written file say about it: the head the role verdict named, whether that
head is another staff's, whether it reached the file and with how many dots, the written notes immediately left of the dot, and
the other dot rows on the same ink. Usage:
    python3 benchmarks/dot-binds-its-head-2026-12/census.py SLICE_DIR OUT.json
"""
import json
import sys
import time

from tools.omr.staged import export as E
from tools.omr.staged import lane_report as LR
from tools.omr.staged.record import Q
from tools.omr.staged.review import rerun as RR

UNIT = 32.0     # Brahms staff space at 600 dpi (lane_report PLATES)


def main(slice_dir, out):
    global UNIT
    if "litolff" in str(slice_dir):
        UNIT = 15.75       # Litolff staff space at 600 dpi (lane_report PLATES)
    t0 = time.time()
    rec = LR.load_slices(LR.pathlib.Path(slice_dir))
    boxes = LR.glyph_boxes(rec["observations"])
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    del rec
    RR.run_stages(log)
    # 2.456: every glyph whose duration was dotted at some stage (a verdict value or any candidate with dots > 0) and whose standing
    # duration is not -- the record's own chain, for the cause split (A: share_stem_value; the rest: elsewhere).
    chains = {}
    for v in log.all_verdicts():
        if v.quantity != Q.DURATION:
            continue
        def dots_of(x):
            return int((x or {}).get("dots") or 0) if isinstance(x, dict) else 0
        d = max([dots_of(v.value)] + [dots_of(c.value) for c in (v.candidates or ())])
        chains.setdefault(str(v.subject), []).append(dict(id=v.id, outcome=v.outcome.value, decider=v.decider, reason=v.reason, dots=d,
                                                          written=(v.value or {}).get("written") if isinstance(v.value, dict) else None,
                                                          sup=v.supersedes, detail={k: (v.detail or {}).get(k) for k in ("was", "stem", "stem_value_reason")}))
    lost = {}
    for sub, ch in chains.items():
        if any(c["dots"] > 0 for c in ch) and ch[-1]["dots"] == 0:
            lost[sub] = ch
    json.dump(lost, open(out.replace(".json", ".lostdot.json"), "w"), indent=1, default=str)
    result = {"record": log.to_json(), "summary": log.summary()}
    del log
    t1 = time.time()
    seen = {}
    orig = E._place_dot_role_marks

    def wrapped(r, runs):
        heads = {}
        for run in runs.values():
            for cell in run.cells.values():
                for det in cell.detections:
                    if det.get("category") == "notehead" and det.get("glyph"):
                        heads[str(det["glyph"])] = det
        used = set()
        dur_by = {}
        for v in r.verdicts_of(Q.DURATION):
            used.update(v.get("used") or ())
            dur_by[v["subject"]] = v
        aug_ids = {o["id"]: o for o in r.obs_of(Q.AUG_DOT)}
        rows = []
        all_dots = []
        for o in r.obs_of(Q.AUG_DOT):
            v = r.verdict(Q.DOT_ROLE, o["subject"])
            pm = r.obs(Q.PAGE_MARK, o["subject"])
            all_dots.append((o["subject"], o["id"], v["value"] if v and v["outcome"] == "decided" else None, o["id"] in used,
                             (v or {}).get("reason"), pm[-1]["value"] if pm else None))
            if not v or v["outcome"] != "decided" or v["value"] != "augmentation" or o["id"] in used:
                continue
            det = v.get("detail") or {}
            named = det.get("head")
            nd = dur_by.get(named) if named else None
            own = r.verdict(Q.GLYPH_OWNER, named) if named else None
            nused_dots = [u for u in (nd.get("used") or ()) if u in aug_ids] if nd else []
            rows.append(dict(id=o["id"], subject=o["subject"], reason=v.get("reason"),
                             detail={k: det.get(k) for k in ("head", "position_admitted", "detector_class", "candidates",
                                                             "head_owned_elsewhere", "shape_read_as")},
                             named=named, named_owner=(own or {}).get("value"), named_owner_outcome=(own or {}).get("outcome"),
                             named_written=(named in heads), named_duration=(dict(value=nd.get("value"), outcome=nd.get("outcome"),
                                                                                  reason=nd.get("reason"), dots_used=[aug_ids[u]["subject"] for u in nused_dots])
                                                                             if nd else None)))
        seen["rows"] = rows
        seen["all_dots"] = all_dots
        return orig(r, runs)

    E._place_dot_role_marks = wrapped
    with LR.traced_export():
        xml, report = E.to_musicxml(result)
    E._place_dot_role_marks = orig
    sym = LR.parse_symbols(xml, boxes)
    hosts = sym["hosts"]
    by_rg = {h["rg"]: h for h in hosts if h.get("rg")}
    dot_used = {t[0]: t[3] for t in seen["all_dots"]}
    dot_role = {t[0]: t[2] for t in seen["all_dots"]}
    dot_info = {t[0]: dict(role=t[2], attached=t[3], reason=t[4], mark=t[5]) for t in seen["all_dots"]}
    # FROM THE FILE: every written plain note with a dot row (any role) standing in its dot place, the note being the nearest
    # written head left of that dot. One physical dot (one page mark) counts once.
    plain = []
    seen_marks = set()
    notes = [h for h in hosts if h["kind"] == "note" and h["box"]]
    for s, di in dot_info.items():
        b = boxes.get(s)
        if not b:
            continue
        pg = b["page"]
        mk = (pg, di["mark"]) if di["mark"] is not None else (pg, s)
        bx = b["box"]
        dcx, dcy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        best, bsc = None, 1e9
        for h in notes:
            if h["page"] != pg:
                continue
            hb = h["box"]
            gap = bx[0] - hb[2]
            dy = abs((hb[1] + hb[3]) / 2 - dcy)
            if -0.3 * UNIT <= gap <= 1.5 * UNIT and dy <= 0.8 * UNIT:
                sc = gap + 2 * dy
                if sc < bsc:
                    bsc, best = sc, (h, gap, dy)
        if best is None:
            continue
        h, gap, dy = best
        if mk in seen_marks:
            continue
        seen_marks.add(mk)
        # the same mark's other members
        if len(h["sub"].get("dot", [])) == 0:
            plain.append(dict(dot=s, page=pg, dot_box=bx, **di, host=h["rg"], host_type=h["type"], host_pitch=h["pitch"], part=h["part"],
                              measure=h["measure"], blue=h["blue"], gap_sp=round(gap / UNIT, 2), dy_sp=round(dy / UNIT, 2),
                              host_box=h["box"]))
    for row in seen["rows"]:
        b = boxes.get(row["subject"])
        row["box"] = b["box"] if b else None
        row["page"] = b["page"] if b else LR.page_of(row["subject"])
        nw = by_rg.get(row["named"]) if row["named"] else None
        row["named_host"] = dict(type=nw["type"], dots=len(nw["sub"].get("dot", [])), pitch=nw["pitch"], part=nw["part"],
                                 measure=nw["measure"], blue=nw["blue"]) if nw else None
        if not b:
            continue
        bx = b["box"]
        dcx, dcy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        near = []
        for h in hosts:
            if h["page"] != row["page"] or h["kind"] != "note" or not h["box"]:
                continue
            hb = h["box"]
            gap = bx[0] - hb[2]
            dy = abs((hb[1] + hb[3]) / 2 - dcy)
            if -0.5 * UNIT <= gap <= 3.0 * UNIT and dy <= 1.0 * UNIT:
                near.append(dict(rg=h["rg"], gap_sp=round(gap / UNIT, 2), dy_sp=round(dy / UNIT, 2), type=h["type"],
                                 dots=len(h["sub"].get("dot", [])), pitch=h["pitch"], part=h["part"], measure=h["measure"], blue=h["blue"]))
        row["written_left"] = sorted(near, key=lambda d: (d["gap_sp"] + 2 * d["dy_sp"]))[:4]
        twins = []
        for s, b2 in boxes.items():
            if s == row["subject"] or s not in dot_used or b2["page"] != row["page"]:
                continue
            c2 = ((b2["box"][0] + b2["box"][2]) / 2, (b2["box"][1] + b2["box"][3]) / 2)
            if abs(c2[0] - dcx) <= 0.5 * UNIT and abs(c2[1] - dcy) <= 0.5 * UNIT:
                twins.append(dict(subject=s, role=dot_role.get(s), attached=dot_used[s]))
        row["same_ink_dots"] = twins
    json.dump(dict(slice=slice_dir, tree=LR.git_out(["rev-parse", "HEAD"]), n=len(seen["rows"]),
                   counter=(report.get("dot_role_not_placed") or {}).get("augmentation_decided_but_unattached"),
                   dot_role_not_placed=report.get("dot_role_not_placed"), dot_role_balance=report.get("dot_role_balance"),
                   plain_beside_a_dot=plain, n_dots=len(dot_info),
                   red_bars=LR._count((report.get("bars_written_red") or {}).get("bars")),
                   seconds=dict(adjudicate=round(t1 - t0), export=round(time.time() - t1)), rows=seen["rows"]),
              open(out, "w"), indent=1, default=str)
    open(out.replace(".json", ".musicxml"), "w").write(xml)
    json.dump([dict(rg=h["rg"], page=h["page"], box=h["box"], type=h["type"], dots=len(h["sub"].get("dot", [])), pitch=h["pitch"],
                    part=h["part"], measure=h["measure"], blue=h["blue"], chord=h["chord"]) for h in hosts if h["kind"] == "note"],
              open(out.replace(".json", ".hosts.json"), "w"))
    json.dump([dict(subject=t[0], role=t[2], attached=t[3], reason=t[4], mark=t[5], box=(boxes.get(t[0]) or {}).get("box"),
                    page=(boxes.get(t[0]) or {}).get("page")) for t in seen["all_dots"]], open(out.replace(".json", ".dots.json"), "w"))
    print(out, len(seen["rows"]), report.get("dot_role_not_placed"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
