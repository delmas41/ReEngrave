"""ROADMAP 2.386 step 0 (STAGED ADJUDICATE, look only): WHY the one beam count finds no stem for a kept head, on the CELL's strokes
versus the PAGE's strokes. Re-adjudicates ONE cached page slice of the 20261127-night gather on this tree with a tap on
`beam_strokes.beam_count`; for every kept head the count reads `silent` or `stemless`, it files:
  * the cell reading (why, and what upright cell ink touches the head: probe_silent's classes),
  * the cell strokes' links into the page map (`page_stroke` [ordinal, share, cover]),
  * the PAGE reading: `stems_by_ink` and `beam_count` run on the page strokes (`Q.PAGE_STROKE`, page px) at the head's page box, with
    the page strokes' owner families carried over from the cell owner verdicts through the link,
  * the exporter's fate and what the file wrote.
    python3 out/print/stem-2386/probe386.py PLATE PAGE OUT.json
Env flags pass through (OMR_*)."""
from __future__ import annotations

import collections
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "out/print/note-length-2381"))
import probe as P  # noqa: E402
import probe_silent as PS  # noqa: E402


def page_views(BS, obs, page, fam_of_page):
    out = []
    for o in obs:
        if o.get("quantity") != "page_stroke" or o.get("subject") != "page/%d" % page:
            continue
        d = o.get("detail") or {}
        box = d.get("stroke_box")
        if not box:
            continue
        oi = int(d["ordinal"])
        st, fam = fam_of_page.get(oi, (None, ""))
        kind = str(o.get("value"))
        if st in ("owned", "contested"):
            kind = st
        out.append(BS.StrokeView(ordinal=oi, kind=kind, box=tuple(float(v) for v in box[:4]), length=float(d.get("length_spaces") or 0),
                                 thickness=float(d.get("thickness_spaces") or 0), sagitta=d.get("sagitta_spaces"), angle=float(d.get("angle_deg") or 0),
                                 touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())),
                                 space_px=float(d.get("staff_space_local_px") or 0), row_id=o.get("id", ""),
                                 profile=tuple(int(v) for v in (d.get("profile_sixteenths") or ())),
                                 ends=tuple(float(v) for v in (d.get("ends") or ())[:4]),
                                 end_steps=tuple(float(v) for v in (d.get("end_steps_from_top") or ())[:2]),
                                 family=(fam if st in ("owned", "contested") else "")))
    return out


def main(argv):
    plate, page, outp = argv[0], int(argv[1]), argv[2]
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.staged import export as E
    from tools.omr.staged.review import rerun as RR
    d = P.cut(plate, page)
    rec = LR.load_slices(d)
    seen = []
    orig = BS.beam_count

    def tapped(strokes, role, head_box, side, finder_stem=True, other_heads=()):
        out = orig(strokes, role, head_box, side, finder_stem=finder_stem, other_heads=other_heads)
        if out.get("state") == "silent" or out.get("stemless"):
            k, ev = PS.classify(BS, strokes, head_box, side)
            seen.append(dict(head_box=[round(float(v), 1) for v in head_box[:4]], side=side, state=out.get("state"),
                             stemless=bool(out.get("stemless")), why=out.get("why"), finder_stem=finder_stem, cls=k, ink=ev,
                             rows=[s.row_id for s in strokes if s.ordinal in {e["o"] for e in ev}],
                             other_heads=[list(h) for h in other_heads]))
        return out
    BS.beam_count = tapped
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    BS.beam_count = orig
    result = {"record": log.to_json(), "summary": log.summary()}
    del log
    r = result["record"]
    obs = r["observations"]
    obs_by_id = {o["id"]: o for o in obs if o.get("quantity") == "stroke"}
    # cell stroke glyph -> page stroke ordinal
    cell_link = {}
    for o in obs_by_id.values():
        ps = (o.get("detail") or {}).get("page_stroke")
        if ps:
            cell_link[o["subject"]] = int(ps[0])
    # page stroke -> (state, family) from the cell owner verdicts
    fam_of_page = {}
    for v in r["verdicts"]:
        if v.get("quantity") != "stroke_owner" or not str(v.get("subject", "")).startswith("cell/%d/" % page) and not str(v.get("subject", "")).startswith("glyph/%d/" % page):
            continue
        val = v.get("value") if isinstance(v.get("value"), dict) else {}
        det = (v.get("detail") or {}).get("strokes") or {}
        state = {int(o): "owned" for o in val.get("owned") or ()}
        state.update({int(o): "contested" for o in val.get("contested") or ()})
        sub = str(v.get("subject"))
        m = re.match(r"(?:cell|glyph)/(\d+)/(\d+)/(\d+)/(\d+)", sub)
        if not m:
            continue
        base = "glyph/%s/%s/%s/%s/" % m.groups()
        for o, st in state.items():
            g = base + str(375000 + o)
            p = cell_link.get(g)
            if p is None:
                continue
            fam = (det.get(str(o)) or [None, ""])
            fam = fam[1] if isinstance(fam, list) and len(fam) > 1 else ""
            fam_of_page.setdefault(p, (st, fam))
    pviews = page_views(BS, obs, page, fam_of_page)
    by_box = collections.defaultdict(list)
    for o in obs:
        s = o.get("subject") or ""
        if o.get("quantity") == "glyph_box" and s.startswith("glyph/%d/" % page) and isinstance(o.get("value"), list):
            by_box[tuple(round(float(v), 1) for v in o["value"][1:5])].append(s)
    boxes = LR.glyph_boxes(obs)
    kept = {}
    for v in r["verdicts"]:
        if v.get("quantity") == "notehead_is_not_a_notehead" and str(v.get("subject", "")).startswith("glyph/%d/" % page):
            kept[v["subject"]] = (v.get("outcome") == "decided" and v.get("value") is False)
    dur, onecount = {}, {}
    for v in r["verdicts"]:
        if v.get("quantity") == "duration" and str(v.get("subject", "")).startswith("glyph/%d/" % page):
            dur[v["subject"]] = (v.get("outcome"), v.get("reason"), v.get("value"))
            det = v.get("detail") or {}
            ob = det.get("one_beam_count") or {}
            onecount[v["subject"]] = dict(state=ob.get("state"), why=ob.get("why"), stemless=ob.get("stemless"), certain=ob.get("certain"),
                                          possible=ob.get("possible"), causes=[st.get("causes") for st in ob.get("stems") or ()],
                                          page_ink=ob.get("page_ink"), flags=det.get("flags_attached"), stems_attached=det.get("stems_attached"),
                                          dots=det.get("dots_attached"), cands=v.get("candidates"))
    fb = {}
    orig_p = E._place_notes

    def tp(*a, **k):
        o = orig_p(*a, **k)
        fb["fates"] = k.get("fates")
        return o
    E._place_notes = tp
    try:
        with LR.traced_export():
            xml, _rep = E.to_musicxml(result)
    finally:
        E._place_notes = orig_p
    fates = fb.get("fates") or {}
    written = collections.defaultdict(list)
    for m in re.finditer(r'<note rg="([^"]*)"([^>]*)>(.*?)</note>', xml, re.S):
        body = m.group(3)
        written[m.group(1)].append(dict(type=(re.search(r"<type>(\w+)</type>", body) or [None, None])[1], dots=body.count("<dot"),
                                         blue="color=" in m.group(2), rest="<rest" in body))
    # page grid for speed
    rows = []
    for c in seen:
        gl = [g for g in by_box.get(tuple(c["head_box"]), []) if kept.get(g)]
        if not gl:
            continue
        g = gl[0]
        pb = (boxes.get(g) or {}).get("box")
        page_read = None
        if pb:
            x0, y0, x1, y1 = pb
            sp = LR.PLATES[plate]["unit"]
            near = [v for v in pviews if v.box[0] < x1 + 12 * sp and v.box[0] + v.box[2] > x0 - 12 * sp and v.box[1] < y1 + 12 * sp and v.box[1] + v.box[3] > y0 - 12 * sp]
            hb = (x0, y0, x1 - x0, y1 - y0)
            fs = BS.stems_by_ink(near, hb, c["side"] if c["side"] in ("up", "down") else None)
            role = BS.roles(near, face_join=True, trough=True, one_count=True)
            bc = orig(near, role, hb, c["side"] if c["side"] in ("up", "down") else None, finder_stem=c["finder_stem"])
            pk, pev = PS.classify(BS, near, hb, c["side"])
            page_read = dict(why=fs["why"], stems=[dict(o=s.ordinal, side=sd, len=round(s.length, 2), box=[round(v) for v in s.box], kind=s.kind, fam=s.family)
                                                   for s, sd in fs["stems"]],
                             count=dict(state=bc["state"], certain=bc["certain"], possible=bc["possible"], why=bc["why"], stemless=bc.get("stemless", False),
                                        causes=[st.get("causes") for st in bc["stems"]]),
                             cls=pk, ink=pev)
        links = [dict(cell_row=rid, page=(obs_by_id.get(rid) or {}).get("detail", {}).get("page_stroke")) for rid in c["rows"]]
        rows.append(dict(glyph=g, others=gl[1:], page_box=pb, cell=c, page=page_read, links=links, fate=fates.get(g), dur=dur.get(g),
                         written=written.get(g)))
    pathlib.Path(outp).parent.mkdir(parents=True, exist_ok=True)
    allk = {g: dict(dur=dur.get(g), one=onecount.get(g), fate=fates.get(g), written=written.get(g), box=(boxes.get(g) or {}).get("box"))
            for g, k in kept.items() if k}
    pathlib.Path(outp).write_text(json.dumps(rows, indent=0, default=str))
    pathlib.Path(outp).with_suffix(".all.json").write_text(json.dumps(allk, default=str))
    cnt = collections.Counter((x["cell"]["cls"], (x["page"] or {}).get("why") == "") for x in rows)
    print(plate, page, len(rows), dict(cnt), "page strokes", len(pviews), "families", len(fam_of_page), "owner subj", next((v["subject"] for v in r["verdicts"] if v.get("quantity") == "stroke_owner"), None))


if __name__ == "__main__":
    main(sys.argv[1:])
