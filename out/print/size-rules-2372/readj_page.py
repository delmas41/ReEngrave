"""Micro test (ROADMAP 2.372 r2): re-adjudicate ONE saved Brahms page from the 20261127-night keyed slice, size flags ON or OFF,
and write the exported MusicXML and the page's verdicts. No gather, no OCR.
Run from the repo root: python3 out/print/size-rules-2372/readj_page.py PAGE on|off OUTDIR"""
import json
import os
import pathlib
import sys

sys.path.insert(0, ".")
page, arm, outp = int(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3])
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
for f in ("OMR_REST_VALUE_BY_INK_HEIGHT", "OMR_ONE_HEAD_SIZE"):
    os.environ[f] = "1" if arm == "on" else "0"
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.review import rerun as RR  # noqa: E402
from tools.omr.staged import export as E  # noqa: E402

d = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"
rec = LR.load_slices(d)
for k in rec:
    rec[k] = [r for r in rec[k] if LR.page_of(r.get("subject")) in (None, page)]
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
with LR.traced_export():        # every written <note> carries rg="<glyph key>"
    xml, report = E.to_musicxml(result)
outp.mkdir(parents=True, exist_ok=True)
(outp / ("p%d.%s.musicxml" % (page, arm))).write_text(xml)
json.dump(result["record"]["verdicts"], open(outp / ("p%d.%s.verdicts.json" % (page, arm)), "w"), default=str)
json.dump(result["record"]["abstentions"] if "abstentions" in result["record"] else [], open(outp / ("p%d.%s.abst.json" % (page, arm)), "w"), default=str)
print("done", page, arm, len(xml))
