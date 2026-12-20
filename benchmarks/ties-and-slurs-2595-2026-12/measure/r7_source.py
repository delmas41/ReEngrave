"""2.595 r7 item 1: which EXPORT path made each slur / tie span, all five switches ON (EXPORT only, the saved re-adjudicated record).

    python3 r7_source.py READJ.record.json OUT.json

Wraps the span makers `_pair_arcs` assembles a part from -- `_legacy._paired_spans` (the box-count pairing), `_anchored_slur_spans`,
`_page_bound_slur_spans` (the page-ink runs), `_record_tie_spans` (the record's ties), `_across_system_spans` (slurs / ties across a
system break) -- and records each span's two notes' glyph keys with its source. Nothing is changed; the file is not written."""
import sys, os, json
sys.path.insert(0, os.getcwd())
for k in ("OMR_ARC_END_WHERE_ITS_INK_ENDS", "OMR_ARC_TWO_AT_ONE_NOTE", "OMR_ARC_UNREAD_KIND_DRAWN", "OMR_ARC_TWO_RUNS_ONE_PAIR_MARKED",
          "OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE"):
    os.environ.setdefault(k, "1")
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record

out = []
def g(n):
    return str(n.get("glyph")) if isinstance(n, dict) else None
def rec_spans(name, spans):
    for s in spans or ():
        try:
            out.append(dict(src=name, a=g(s[2]), b=g(s[3])))
        except Exception:
            pass
def wrap(mod, name, split=False):
    f = getattr(mod, name)
    def w(*a, **k):
        r = f(*a, **k)
        if split:
            rec_spans(name + ":slur", r[0])
            rec_spans(name + ":tie", r[1])
        else:
            rec_spans(name, r)
        return r
    setattr(mod, name, w)
wrap(E._legacy, "_paired_spans")
for n in ("_anchored_slur_spans", "_page_bound_slur_spans", "_record_tie_spans"):
    wrap(E, n)
wrap(E, "_across_system_spans", split=True)
reading = {}
_ar = E._arc_reading
def ar(rec):
    x = _ar(rec)
    reading["slurs"] = {k: v for k, v in (x.get("slurs") or {}).items()}
    return x
E._arc_reading = ar
res = load_record(sys.argv[1])
if "record" not in res:
    res = {"record": res, "summary": {}}
E.to_musicxml(res)
json.dump(dict(spans=out, slurs=reading.get("slurs")), open(sys.argv[2], "w"), indent=0, default=str)
print(len(out))
