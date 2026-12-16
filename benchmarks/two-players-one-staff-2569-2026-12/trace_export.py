"""ROADMAP 2.569 -- export ONE saved page slice (read-only on the record, nothing under tools/ changes) with the export's voice-layout
decisions LOGGED per bar: what `_tag_wind_voice_cells` (2.519), `_decide_wind_voice_bars` / `_untag`, `_settle_divisi_pairs` (2.90) and the
writer's `_voice_split` did to each cell, and the glyph lists of the streams it wrote. Also dumps, for the listed pages, the per-glyph verdicts
the trace walks (event, voices, head_stem, stem_direction, unison_voices, glyph_owner, the refusal kinds, duration) in full, and the glyph boxes.

    python3 trace_export.py SLICE.record.json OUT_STEM 2,3 [CONTROL.musicxml]

Wrapping is done on the imported module objects in this process only (monkeypatch); the written file must be byte-identical to CONTROL."""
import json
import pathlib
import resource
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.omr.staged import export as E  # noqa: E402
from tools.omr.staged import lane_report as L  # noqa: E402
from tools.omr.staged.record_io import load_record  # noqa: E402

LOG = {}
CUR = [None]
QS = ("event", "voices", "head_stem", "stem_direction", "unison_voices", "glyph_owner", "notehead_is_not_a_notehead", "rest_is_not_a_rest",
      "duration", "notehead_is_a_whole_rest", "head_ink_is_a_rest", "unboxed_ink_is_a_rest", "stem_head_contact", "stem_value", "pitch")


def ckey_of_dets(dets):
    for d in dets or ():
        g = str(d.get("glyph") or "")
        p = g.split("/")
        if len(p) >= 6 and p[0] == "glyph":
            return "/".join(p[1:5])
    return None


def entry(k):
    return LOG.setdefault(k or "?", dict(stats=[], untag=[], split=[]))


class LogDict(dict):
    def __init__(self, base):
        super().__init__(base)
        self.base = base

    def __setitem__(self, k, v):
        old = self.get(k, 0)
        super().__setitem__(k, v)
        self.base[k] = v
        if isinstance(v, int) and isinstance(old, int) and v > old:
            entry(CUR[0])["stats"].append(k)


def wrap():
    gc = E._group_chords

    def _group_chords(dets):
        k = ckey_of_dets(dets)
        if k:
            CUR[0] = k
        return gc(dets)
    E._group_chords = _group_chords

    ev = E._events

    def _events(cell):
        k = ckey_of_dets(cell.detections) if cell is not None else None
        if k:
            CUR[0] = k
        return ev(cell)
    E._events = _events

    ut = E._untag

    def _untag(cell, stats, word):
        k = ckey_of_dets(cell.detections)
        CUR[0] = k
        r = ut(cell, stats, word)
        entry(k)["untag"].append([word, r])
        return r
    E._untag = _untag

    for name in ("_settle_divisi_pairs", "_decide_wind_voice_bars"):
        f = getattr(E, name)

        def mk(f, name):
            def g(*a, **kw):
                a = list(a)
                if name == "_settle_divisi_pairs":
                    if len(a) >= 2 and a[1] is not None:
                        a[1] = LogDict(a[1])
                    elif "divisi" in kw and kw["divisi"] is not None:
                        kw["divisi"] = LogDict(kw["divisi"])
                else:
                    a[2] = LogDict(a[2])
                return f(*a, **kw)
            return g
        setattr(E, name, mk(f, name))

    vs = E._voice_split

    def _voice_split(rec, run, cell_index, events, why=None):
        w = [] if why is None else why
        r = vs(rec, run, cell_index, events, w)
        k = "%d/%d/%d/%d" % (run.page, run.system, run.staff, cell_index)
        streams = None
        if r is not None:
            streams = [[[str(h.get("glyph")) for h in (e.get("noteheads") or [])] or [str(e.get("glyph") or e.get("kind"))] for e in st] for st in r]
        entry(k)["split"].append(dict(why=list(w), streams=streams))
        return r
    E._voice_split = _voice_split


def main(src, stem, pages, control=None):
    t = time.time()
    result = load_record(src)
    if "record" not in result:
        result = {"record": result, "summary": {}}
    obs = result["record"]["observations"]
    boxes = L.glyph_boxes(obs)
    cp = set(pages)
    keep = {}
    for v in list(result["record"]["verdicts"]) + list(result["record"].get("abstentions") or []):
        q = v.get("quantity")
        if q not in QS:
            continue
        s = v.get("subject") or ""
        p = s.split("/")
        if len(p) < 2 or not p[1].lstrip("-").isdigit() or int(p[1]) not in cp:
            continue
        val = v.get("value")
        if q == "duration" and isinstance(val, dict):
            val = {k: val.get(k) for k in ("beats", "written", "dots")}
        keep.setdefault(s, {})[q] = dict(outcome=v.get("outcome"), value=val, reason=v.get("reason"), decider=v.get("decider") or v.get("reader"),
                                         detail=(json.dumps(v.get("detail"), default=str)[:600] if v.get("detail") else None))
    gb = {k: v for k, v in boxes.items() if v.get("page") in cp}
    wrap()
    with L.traced_export():
        xml, report = E.to_musicxml(result)
    pathlib.Path(stem + ".musicxml").write_text(xml)
    same = None
    if control:
        same = pathlib.Path(control).read_text() == xml
    out = dict(src=src, pages=sorted(cp), log={k: v for k, v in LOG.items() if k != "?" and int(k.split("/")[0]) in cp},
               verdicts=keep, boxes=gb, divisi=report.get("part_join", {}).get("divisi_at_export"), same_as_control=same)
    pathlib.Path(stem + ".trace.json").write_text(json.dumps(out, default=str))
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    print("done %.0fs cells_logged=%d glyph_subjects=%d same_as_control=%s peak_rss_gb=%.2f" % (
        time.time() - t, len(out["log"]), len(keep), same, rss), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], sys.argv[4] if len(sys.argv) > 4 else None)
