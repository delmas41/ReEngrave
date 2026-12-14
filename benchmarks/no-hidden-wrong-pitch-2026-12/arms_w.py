"""Re-adjudicate a slice once; export OFF and ON (traced and plain)."""
import json, sys, pathlib, time, os, re
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged import cross_staff_letters as CSL; CSL.WITNESS_MUST_BE_READ = True
from tools.omr.staged.review import rerun as RR
D = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
t0 = time.time()
rec = LR.load_slices(D); rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec); RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}; del log
for arm, on in (("off", ""), ("on", "1")):
    os.environ["OMR_CROSS_STAFF_LETTER_DOUBT"] = on
    with LR.traced_export():
        xml, rep = E.to_musicxml(result)
    (OUT / (arm + ".traced.musicxml")).write_text(xml)
    xml2, rep2 = E.to_musicxml(result)
    (OUT / (arm + ".musicxml")).write_text(xml2)
    json.dump({"guessed": rep2.get("guessed"), "nnw": rep2.get("notes_not_written_total"),
               "already": rep2["written"].get("cross_staff_letter_already_blue")}, open(OUT / (arm + ".report.json"), "w"), default=str)
    print(arm, "blue", xml2.count('color="%s"' % E.GUESS_COLOR), "rgx left", xml2.count(' rgx="'), xml.count(' rgx="'),
          "rule", (rep2.get("guessed") or {}).get("by_rule", {}).get("cross_staff_letter_clash"))
print("done %.0fs" % (time.time() - t0))
