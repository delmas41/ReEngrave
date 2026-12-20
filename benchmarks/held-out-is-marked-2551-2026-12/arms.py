"""Lane 2.551 arms: one record load, several exports (STAGED EXPORT only; record not re-adjudicated; no gather).

usage: python3 arms.py RECORD OUTDIR TAG ARM=ENV1;ENV2 ARM2= ... [--symbols]
Each arm: traced MusicXML (+coverage), LilyPond (+coverage), census json (step0.census); --symbols writes <arm>.symbols.json for
bar_truth / judged. The movement split the CLI makes (movements.spans_from_result) is followed.
"""
import json, os, sys, time
from pathlib import Path

sys.path.insert(0, os.getcwd())
import importlib.util
spec = importlib.util.spec_from_file_location("step0lib", os.path.join(os.path.dirname(__file__), "step0lib.py"))
S0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(S0)
from tools.omr.staged import export as SX
from tools.omr.staged import lilypond as LY
from tools.omr.staged import movements as MV
from tools.omr.staged import lane_report as LR
from tools.omr.staged.record_io import load_record

FLAGS = ("OMR_HELD_OUT_IS_MARKED", "OMR_JOIN_BY_FIRST_LINEUP")
rec_path, outdir, tag = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
arms = [a for a in sys.argv[4:] if "=" in a]
want_sym = "--symbols" in sys.argv
outdir.mkdir(parents=True, exist_ok=True)
t0 = time.time()
result = load_record(rec_path)
print("loaded %.0fs" % (time.time() - t0), flush=True)
boxes = LR.glyph_boxes(result["record"]["observations"]) if want_sym else None
captured = {}
_orig_build = SX.build


def _build(rec):
    out = _orig_build(rec)
    captured.update(rec=rec, parts=out[0], prov=out[1])
    return out


SX.build = _build
spans = MV.spans_from_result(result)
subs = MV.split_result(result, spans) if spans else [(0, result)]
summary = {}
for a in arms:
    arm, envs = a.split("=", 1)
    for f in FLAGS:
        os.environ.pop(f, None)
    for e in [x for x in envs.split(";") if x]:
        k, v = e.split(":")
        os.environ[k] = v
    for number, sub in subs:
        stem = "%s.%s" % (tag, arm) + ("" if not spans else ".mvt%d" % number)
        t1 = time.time()
        with LR.traced_export():
            xml, report = SX.to_musicxml(sub)
        (outdir / (stem + ".musicxml")).write_text(xml)
        (outdir / (stem + ".musicxml.coverage.json")).write_text(json.dumps(report, indent=1, default=str))
        c = S0.census(captured["rec"], captured["parts"], captured["prov"], report, xml)
        ly, lrep = LY.to_lilypond(sub)
        (outdir / (stem + ".ly")).write_text(ly)
        (outdir / (stem + ".ly.coverage.json")).write_text(json.dumps(lrep, indent=1, default=str))
        c["ly_unread_bar_marks"] = lrep.get("unread_bar_marks")
        c["balance"] = report.get("balance")
        if want_sym:
            sym = LR.parse_symbols(xml, boxes)
            (outdir / (stem + ".symbols.json")).write_text(json.dumps(dict(plate=tag, arm=arm, hosts=sym["hosts"], loose=sym["loose"]),
                                                                       default=str))
        summary[stem] = c
        print("%s %.0fs" % (stem, time.time() - t1), flush=True)
    (outdir / (tag + ".census.json")).write_text(json.dumps(summary, indent=1, default=str))
print("done %.0fs" % (time.time() - t0), flush=True)
