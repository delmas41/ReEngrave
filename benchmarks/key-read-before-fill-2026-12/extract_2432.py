"""Stream a night record; keep key/label/name rows. usage: extract.py RECORD OUT.json"""
import sys, json
sys.path.insert(0, ".")
from tools.omr.staged.judged import iter_array
rp, out = sys.argv[1:3]
QV = {"key_signature", "part_key", "system_key", "slot_index", "instrument", "part_name", "direction", "clef"}
QO = {"margin_label", "direction_word", "text_layer"}
res = {"verdicts": [], "abstentions": [], "observations": []}
for kind in ("verdicts", "abstentions", "observations"):
    for it in iter_array(rp, kind):
        q = it.get("quantity")
        if kind == "observations":
            if q in QO:
                res[kind].append(it)
        elif q in QV:
            res[kind].append(it)
    print(kind, len(res[kind]), flush=True)
json.dump(res, open(out, "w"))
