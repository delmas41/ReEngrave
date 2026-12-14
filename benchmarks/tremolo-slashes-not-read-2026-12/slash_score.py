"""scratch (not in repo): bar_truth with the written side's <tremolo> read (the shipped scorer hard-codes trem=False)."""
import sys, json, pathlib
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as BT
_orig = BT.written_events
def written_events(m, legacy_chord_tie=False):
    voices = _orig(m, legacy_chord_tie)
    # mirror _orig's event creation order to attach trem
    per = {}
    last = {}
    for el in m:
        if el.tag != "note" or el.get("print-object") == "no": continue
        v = el.findtext("voice") or "1"
        if el.find("rest") is not None:
            per.setdefault(v, []).append(False); continue
        if el.find("pitch") is None: continue
        has = el.find("notations/ornaments/tremolo") is not None
        if el.find("chord") is not None and per.get(v):
            per[v][-1] = per[v][-1] or has
        else:
            per.setdefault(v, []).append(has)
    for k, vs in zip(sorted(per), voices):
        for ev, t in zip(vs, per[k]):
            ev["trem"] = t
    return voices
BT.written_events = written_events
if __name__ == "__main__":
    sys.argv = ["bar_truth"] + sys.argv[1:]
    BT.main()
