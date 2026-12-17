"""2.594 driver (from the 2.572/2.581 arm.py; no repo change): re-adjudicate a saved gathered page record (GATHER rows only, `rerun.rebuild_gather` +
`run_stages`, the pipeline's own decide) and export it traced, as `lane_report.run_arm` does, with the lane's flag set by ARM.

    python3 arm.py ROOT GATHERED PLATE ARM(off|on) PAGES(2,3) WORK [readj|export]

readj: re-adjudicate then export, saving WORK/PLATE.ARM.readj.record.json; export: export that saved record only (EXPORT-only iteration)."""
import json, os, pathlib, sys, time
ROOT = pathlib.Path(sys.argv[1]); GATH = pathlib.Path(sys.argv[2]); PLATE = sys.argv[3]; ARM = sys.argv[4]
PAGES = [int(p) for p in sys.argv[5].split(",")]; WORK = pathlib.Path(sys.argv[6]).resolve(); MODE = sys.argv[7] if len(sys.argv) > 7 else "readj"
FLAG = "OMR_NOT_DROPPED_*"
# 2.594: main's defaults for every other flag; ARM "off" = every OMR_NOT_DROPPED_* unset, any other ARM = the names in env NOT_DROPPED_ON set "1"
for _n in os.environ.get("NOT_DROPPED_ON", "").split(","):
    if _n:
        os.environ[_n] = "1" if ARM != "off" else "0"
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from tools.omr.staged import lane_report as L
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
WORK.mkdir(parents=True, exist_ok=True)
stem = "%s.%s" % (PLATE, ARM)
t0 = time.time()
if MODE == "readj":
    res = load_record(str(GATH))
    rec = res["record"] if "record" in res else res
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    del rec, res
    RR.run_stages(log)
    result = {"record": log.to_json(), "summary": {}}
    del log
    (WORK / (stem + ".readj.record.json")).write_text(json.dumps(result, default=str))
else:
    result = load_record(str(WORK / (stem + ".readj.record.json")))
    if "record" not in result:
        result = {"record": result, "summary": {}}
t1 = time.time()
obs = result["record"]["observations"]
boxes = L.glyph_boxes(obs)
glyph_obs = [o for o in obs if o.get("quantity") == "glyph_box"]
vs = result["record"]["verdicts"]
with L.traced_export():
    xml, report = E.to_musicxml(result)
sym = L.parse_symbols(xml, boxes)
cp = set(PAGES)
sym["hosts"] = [h for h in sym["hosts"] if h["page"] is None or h["page"] in cp]
sym["loose"] = [d for d in sym["loose"] if d.get("page") is None or d["page"] in cp]
red = report.get("bars_written_red") or {}
from tools.omr.staged.judged import _QUANTITIES as JQ
mini = {"observations": glyph_obs, "abstentions": [], "verdicts": [v for v in vs if v["quantity"] in JQ]}
(WORK / (stem + ".musicxml")).write_text(xml)
(WORK / (stem + ".mini-record.json")).write_text(json.dumps(mini, default=str))
out = dict(plate=PLATE, arm=ARM, mode=MODE, flags=[[FLAG, "0", "1"]], hosts=sym["hosts"], loose=sym["loose"],
           red_bars=L._count(red.get("bars") if isinstance(red, dict) else red), bars_held_out=L._count(report.get("bars_held_out_sum")),
           notes_not_written=report.get("notes_not_written_total"), control=None,
           red_bar_reasons=L._RBR.restrict(report["red_bar_reasons"], cp), unprinted=sym["unprinted"], part_names=sym.get("part_names"),
           unprinted_copies=sum(1 for u in sym["unprinted"] if u["page"] is None or u["page"] in cp), forwards=sym["forwards"],
           blue_marks=xml.count('color="%s"' % E.GUESS_COLOR), seconds=round(time.time() - t0, 1), seconds_export=round(time.time() - t1, 1))
(WORK / (stem + ".symbols.json")).write_text(json.dumps(out, default=str))
wv = {k: v for k, v in (report.get("written") or {}).items() if "wind" in k or "fused" in k or "two_voices" in k or "players" in k}
(WORK / (stem + ".counters.json")).write_text(json.dumps(wv, indent=1, sort_keys=True, default=str))
print("done %s %s %s red=%s blue=%s %.0fs" % (PLATE, ARM, MODE, out["red_bars"], out["blue_marks"], time.time() - t0))
