"""2.598 C: match every written note of a re-adjudicated page (symbols.json = the traced export's hosts) to the note in Sean's bar truth by PLACE
(page, system, staff, cell) + onset + pitch; classify each truth-dotted / written-dotted note.
    python3 match.py SYMBOLS.json PLATE PAGE[,PAGE] OUT.json
Classes: dotted_right (truth dots == written dots >0), missed (truth dots>0, written fewer, a host exists), unread (truth dotted, no host), false (truth plain, written dotted),
         plain_right (neither). `written dots` is the file's `<dot/>` count. Bar truth: tools.omr.staged.bar_truth (Sean's answered bars, `kinds_complete` holds 'dots')."""
import json, re, sys, pathlib
from fractions import Fraction
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import bar_truth as B

PIT = re.compile(r"^([A-G])(-?\d)?(\d)$")
def host_pitch(s):
    m = PIT.match(s or "")
    if not m: return None
    return (m.group(1), int(m.group(2) or 0), int(m.group(3)))
def truth_pitch(p):
    return (p["step"], int(p["alter"] or 0), int(p["octave"]))

def run(symbols, plate, pages, out):
    S = json.load(open(symbols))
    hosts = {}
    for h in S["hosts"]:
        if h["kind"] != "note" or not h.get("rg"): continue
        pg, sy, st, ce = (int(x) for x in h["rg"].split("/")[1:5])
        hosts.setdefault((pg, sy, st, ce), []).append(h)
    T = B.load_truth(plate)
    res = []
    for pg in pages:
        for bar in T[(plate, pg)]:
            pl = bar["place"]; key = (pg, pl["system"], pl["staff"], pl["cell"])
            if "dots" not in bar.get("kinds_complete", []): continue
            hs = hosts.get(key, [])
            for vi, v in enumerate(B.parse_bar(bar["events"])):
                ons = B.onsets(v)
                for e, t in zip(v, ons):
                    if e["rest"]: continue
                    tp = [truth_pitch(p) for p in e["pitches"]]
                    cand = [h for h in hs if Fraction(h["onset"]) == Fraction(t).limit_denominator(64)]
                    byp = [h for h in cand if host_pitch(h["pitch"]) in tp]
                    use = byp or cand
                    wd = max([len(h["sub"].get("dot") or []) for h in use], default=None)
                    td = e["dots"]
                    cls = ("unread" if not use else
                           "dotted_right" if td and wd == td else
                           "missed" if td and wd < td else
                           "false" if (not td) and wd else "plain_right")
                    res.append(dict(page=pg, system=pl["system"], staff=pl["staff"], cell=pl["cell"], where="%s bar %s" % (pl["staff_name"], pl["bar"]), onset=t,
                                    truth_dots=td, truth_type=e["type"], written_dots=wd, cls=cls, pitch_matched=bool(byp), hosts=[h["rg"] for h in use],
                                    blue=[h["blue"] for h in use], written_type=[h["type"] for h in use], truth_pitches=[p["step"] + str(p["octave"]) for p in e["pitches"]]))
    pathlib.Path(out).write_text(json.dumps(res))
    from collections import Counter
    print(plate, pages, Counter(r["cls"] for r in res))
if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], sys.argv[4])
