"""2.427 check: re-adjudicate a one-page record OFF vs ON for an ADJUDICATE flag; per head, the duration verdict both arms.
python3 whatif.py REC.json FLAG OUT.json"""
import json, sys, os, copy
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
recf, flag, outp = sys.argv[1:4]
base = load_record(recf); base = base.get("record", base)
res = {}
for arm, val in (("off", "0"), ("on", "1")):
    os.environ[flag] = val
    rec = dict(base); rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    j = log.to_json()
    for v in j["verdicts"]:
        if v["quantity"] == "duration":
            ob = (v.get("detail") or {}).get("one_beam_count") or {}
            res.setdefault(v["subject"], {})[arm] = dict(outcome=v["outcome"], reason=v.get("reason"), value=v.get("value"),
                cands=[c["value"].get("written") for c in v.get("candidates") or []], state=ob.get("state"), why=ob.get("why"))
    del log, j
ch = {k: d for k, d in res.items() if d.get("off") != d.get("on")}
json.dump(ch, open(outp, "w"), indent=1, default=str)
import collections
print(len(res), "heads;", len(ch), "changed")
print(collections.Counter((d.get("off", {}).get("outcome"), d.get("off", {}).get("reason"), d.get("on", {}).get("outcome"), d.get("on", {}).get("reason")) for d in ch.values()).most_common(12))
