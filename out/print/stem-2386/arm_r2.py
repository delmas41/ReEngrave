"""2.386 r2 measuring arm: ONE saved page (plus the plate's opening page) re-adjudicated on this tree under the env as given, exported, and written as
  OUTDIR/PLATE-pPAGE-ARM.record.json  (a record `judged score` reads)
  OUTDIR/PLATE-pPAGE-ARM.notes.json   ({glyph: [type, dots, blue]} for every written note, by place of the glyph key)
    python3 out/print/stem-2386/arm_r2.py PLATE PAGE ARM OUTDIR       (ARM: off | grp | ovh | both -- OMR_STEM_GROUP_BY_INK / OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG)
Called only by run_r2.sh, which holds the replay lock."""
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "out/print/note-length-2381"))

plate, page, arm, outd = sys.argv[1], int(sys.argv[2]), sys.argv[3], pathlib.Path(sys.argv[4])
os.environ["OMR_STEM_GROUP_BY_INK"] = "1" if arm in ("grp", "both") else "0"
os.environ["OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG"] = "1" if arm in ("ovh", "both") else "0"
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
import probe as P  # noqa: E402
from tools.omr.staged import export as E  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged import record_io as RIO  # noqa: E402
from tools.omr.staged.review import rerun as RR  # noqa: E402

rec = LR.load_slices(P.cut(plate, page))
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
del log
outd.mkdir(parents=True, exist_ok=True)
stem = "%s-p%d-%s" % (plate, page, arm)
with LR.traced_export():
    xml, _rep = E.to_musicxml(result)
notes = {}
for m in re.finditer(r'<note rg="([^"]*)"([^>]*)>(.*?)</note>', xml, re.S):
    body = m.group(3)
    if "<rest" in body or not m.group(1).startswith("glyph/%d/" % page):
        continue
    notes.setdefault(m.group(1), []).append([(re.search(r"<type>(\w+)</type>", body) or [None, None])[1], body.count("<dot"), "color=" in m.group(2)])
(outd / (stem + ".notes.json")).write_text(json.dumps(notes))
(outd / (stem + ".record.json")).write_text(RIO.dumps_for_file(result))
print(stem, "notes", len(notes))
