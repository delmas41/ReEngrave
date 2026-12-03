"""ROADMAP 2.381 step 0 probe (STAGED, look only). Re-adjudicate ONE saved page of the 20261127-night gather on this tree, export,
and say for each named glyph what the file wrote and which readers decided its value; plus every value_undecided lost note on the page.

    python3 out/print/note-length-2381/probe.py PLATE PAGE OUT.json [glyph ...]

Env flags pass through (OMR_*). One page + the plate's opening page (meter/key), cut from an existing keyed slice; cached in the scratchpad.
"""
from __future__ import annotations

import collections
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night")
CACHE = pathlib.Path(os.environ.get("PROBE_CACHE", "/private/tmp/claude-501/note-length-2381-slices"))
CONTEXT = {"brahms": 0, "litolff": 1}
QS = ("duration", "head_stem", "notehead_class", "stem_value", "dot_role", "aug_dot", "stem_direction", "flag", "beam_count",
      "notehead_is_not_a_notehead", "glyph_owner", "head_fill", "stem_head_contact", "voice", "beam_levels", "flag_count")


def page_of(s):
    m = re.match(r"[a-z_]+/(\d+)", str(s or ""))
    return int(m.group(1)) if m else None


def cut(plate: str, page: int) -> pathlib.Path:
    out = CACHE / ("%s-p%d" % (plate, page))
    if (out / "done").exists():
        return out
    keep = {page, CONTEXT[plate]}
    src = None
    for d in sorted((SLICES / ("%s-keyed" % plate)).iterdir()):
        try:
            pages = set(json.loads((d / "stamp.json").read_text())["pages"])
        except (OSError, ValueError, KeyError):
            continue
        if keep <= pages:
            src = d
            break
    if src is None:
        raise SystemExit("no keyed slice holds %s pages %s" % (plate, sorted(keep)))
    out.mkdir(parents=True, exist_ok=True)
    for kind in ("observations", "abstentions", "verdicts"):
        with open(src / ("%s.jsonl" % kind)) as fi, open(out / ("%s.jsonl" % kind), "w") as fo:
            for line in fi:
                i = line.find('"subject": ')
                sub = line[i + 11:i + 60] if i >= 0 else ""
                m = re.match(r'"?[a-z_]+/(\d+)', sub)
                pg = int(m.group(1)) if m else None
                if pg is None or pg in keep:
                    fo.write(line)
    (out / "done").write_text(str(src))
    return out


def subjects(row):
    s = row.get("subject")
    return s if isinstance(s, list) else [s]


def brief(row):
    d = dict(q=row.get("quantity"), out=row.get("outcome") or row.get("kind"), val=row.get("value"), why=row.get("reason"),
             by=row.get("decider") or row.get("producer"))
    if row.get("candidates"):
        d["cands"] = row["candidates"][:4]
    if row.get("margin") is not None:
        d["margin"] = row["margin"]
    det = row.get("detail")
    if det:
        d["detail"] = json.dumps(det, default=str)[:3000]
    return d


def main(argv):
    plate, page, outp = argv[0], int(argv[1]), argv[2]
    targets = argv[3:]
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import counted_marks as CM
    from tools.omr.staged import export as E
    from tools.omr.staged.record import Q
    from tools.omr.staged.review import rerun as RR
    d = cut(plate, page)
    rec = LR.load_slices(d)
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    result = {"record": log.to_json(), "summary": log.summary()}
    del log
    r = result["record"]
    obs = r["observations"]
    boxes = LR.glyph_boxes(obs)
    head_keys = [o["subject"] for o in obs if o.get("quantity") == Q.NOTEHEAD_CLASS]
    fb = {}
    orig = E._place_notes

    def tapped(*a, **k):
        o = orig(*a, **k)
        fb["fates"] = k.get("fates")
        return o
    E._place_notes = tapped
    try:
        with LR.traced_export():
            xml, report = E.to_musicxml(result)
    finally:
        E._place_notes = orig
    fates = fb.get("fates") or {}
    written = collections.defaultdict(list)
    for m in re.finditer(r'<note rg="([^"]*)"([^>]*)>(.*?)</note>', xml, re.S):
        body = m.group(3)
        written[m.group(1)].append(dict(
            type=(re.search(r"<type>(\w+)</type>", body) or [None, None])[1], dots=body.count("<dot"),
            blue="color=" in m.group(2), rest="<rest" in body, chord="<chord" in body,
            beams=re.findall(r"<beam[^>]*>(\w+)</beam>", body)))
    heads = {}
    for k in head_keys:
        b = boxes.get(k)
        heads[k] = {"page": b["page"] if b else (LR.page_of(k) or 0), "box": b["box"] if b else None, "fate": fates.get(k)}
    wkeys = [k for k, v in written.items() for w in v if not w["rest"]]
    rkeys = [k for k, v in written.items() for w in v if w["rest"]]
    cen = CM.note_census(heads, wkeys, rkeys, only_pages=[page], keep_lists=True)
    by_sub = collections.defaultdict(list)
    for kind in ("verdicts", "abstentions"):
        for row in r.get(kind, []):
            for s in subjects(row):
                if isinstance(s, str) and s.startswith("glyph/%d/" % page):
                    by_sub[s].append(row)
    obs_by = collections.defaultdict(list)
    for o in obs:
        s = o.get("subject")
        if isinstance(s, str) and s.startswith("glyph/%d/" % page) and o.get("quantity") in ("notehead_class", "glyph_box", "head_ink", "notehead_ink", "flag", "aug_dot"):
            obs_by[s].append(o)

    def describe(g):
        return dict(glyph=g, fate=fates.get(g), written=written.get(g), box=(boxes.get(g) or {}).get("box"),
                    cls=(boxes.get(g) or {}).get("cls") or (boxes.get(g) or {}).get("class"),
                    rows=[brief(x) for x in by_sub.get(g, []) if x.get("quantity") in QS or "stem" in str(x.get("quantity"))],
                    obs=[dict(q=o.get("quantity"), v=json.dumps(o.get("value"), default=str)[:300]) for o in obs_by.get(g, [])])
    lost_vu = cen.get("lost_lists", {}).get("value_undecided", [])
    out = dict(plate=plate, page=page, flags={k: v for k, v in os.environ.items() if k.startswith("OMR_")},
               census=cen["notes"], targets=[describe(g) for g in targets],
               value_undecided=[dict(members=c, fates=[fates.get(m) for m in c],
                                     dur=[(x.get("outcome"), x.get("reason"), (x.get("value") or {}).get("beats") if isinstance(x.get("value"), dict) else x.get("value"),
                                           [ (c2 or {}).get("value") if isinstance(c2, dict) else c2 for c2 in (x.get("candidates") or [])][:3])
                                          for m in c for x in by_sub.get(m, []) if x.get("quantity") == "duration"],
                                     stem=[(x.get("outcome"), x.get("reason")) for m in c for x in by_sub.get(m, []) if x.get("quantity") == "head_stem"],
                                     cls=[(boxes.get(m) or {}).get("cls") for m in c])
                                for c in lost_vu])
    def last(g, q):
        xs = [x for x in by_sub.get(g, []) if x.get("quantity") == q]
        return [xs[-1].get("outcome") or xs[-1].get("kind"), xs[-1].get("reason"), xs[-1].get("value")] if xs else None
    def durwhy(g):
        xs = [x for x in by_sub.get(g, []) if x.get("quantity") == "duration"]
        if not xs or (xs[-1].get("outcome") == "decided" and fates.get(g) in ("written", "written_relocated")):
            return None
        det = xs[-1].get("detail") or {}
        keep = {k: det.get(k) for k in ("one_beam_count", "flags_attached", "flag_levels", "stems_attached", "beam_evidence", "levels_certain",
                                        "levels_possible", "head_fill_first", "head_ink", "hooks_over_class", "stem_tip", "beam_voices") if k in det}
        keep["cands"] = xs[-1].get("candidates")
        keep["margin"] = xs[-1].get("margin")
        return json.loads(json.dumps(keep, default=str))
    stemless = {}
    for g in head_keys:
        if not g.startswith("glyph/%d/" % page):
            continue
        xs = [x for x in by_sub.get(g, []) if x.get("quantity") == "duration"]
        if not xs:
            continue
        det = xs[-1].get("detail") or {}
        ob = det.get("one_beam_count") or {}
        if ob.get("stemless"):
            stemless[g] = dict(fate=fates.get(g), dur=[xs[-1].get("outcome"), xs[-1].get("reason"), xs[-1].get("value")],
                               written=written.get(g), box=(boxes.get(g) or {}).get("box"), cls=(boxes.get(g) or {}).get("cls"),
                               flags=det.get("flags_attached"), stem=last(g, "head_stem"), nn=last(g, "notehead_is_not_a_notehead"))
    out["stemless"] = stemless
    out["page_heads"] = {g: dict(fate=fates.get(g), box=(boxes.get(g) or {}).get("box"), cls=(boxes.get(g) or {}).get("cls"),
                                 dur=last(g, "duration"), stem=last(g, "head_stem"), nn=last(g, "notehead_is_not_a_notehead"),
                                 why=durwhy(g), w=[(x["type"], x["dots"], x["blue"], x["rest"]) for x in written.get(g, [])])
                         for g in head_keys if g.startswith("glyph/%d/" % page)}
    from tools.omr.staged.judged import _QUANTITIES as JQ     # Sean's judged answers are scored on this (lane_report's mini-record)
    pathlib.Path(outp).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(outp).with_suffix(".mini.json").write_text(json.dumps(
        {"observations": [o for o in obs if o.get("quantity") == "glyph_box"], "abstentions": [],
         "verdicts": [v for v in r["verdicts"] if v["quantity"] in JQ]}, default=str))
    pathlib.Path(outp).write_text(json.dumps(out, indent=1, default=str))
    xp = pathlib.Path(outp).with_suffix(".musicxml")
    xp.write_text(xml)
    print("%s p%d: census %s; value_undecided lost %d" % (plate, page, cen["notes"]["candidate_lost_by_cause"], len(lost_vu)))
    for t in out["targets"]:
        print(" ", t["glyph"], t["fate"], t["written"])


if __name__ == "__main__":
    main(sys.argv[1:])
