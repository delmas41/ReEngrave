"""2.528 check 2: re-decide the whole Mozart record with the flag ON (and, with a second argument 'nowind', also with the voices rule OFF) and save the red bars.
usage: red_bars_whole.py REC OUT.json [nowind]"""
import sys, os, json
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import export as E
from tools.omr.staged import lane_report as LR
doc = load_record(sys.argv[1]); rec = doc["record"]
os.environ["OMR_METER_CUT_SIGN"] = "1"
if len(sys.argv) > 3: os.environ["OMR_WIND_NOTES_TOGETHER_ARE_VOICES"] = "0"
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec); RR.run_stages(log)
res = RR._to_result(log, doc, None)
with LR.traced_export():
    xml, report = E.to_musicxml(res)
red = report.get("bars_written_red") or {}
voices = {v["subject"]: [v["outcome"], v["reason"]] for v in res["record"]["verdicts"] if v["quantity"] == "voices"}
json.dump({"red": red, "voices": voices}, open(sys.argv[2], "w"), default=str)
open(sys.argv[2].replace(".json", ".musicxml"), "w").write(xml)
print("bars", len(red.get("bars_list", [])), "does not add up words", xml.count("does not add up"))
