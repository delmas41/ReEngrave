"""2.595 r3 step 4: how often each one-arc-per-place entry of the round-2 map fires on a saved re-adjudicated record (switches as in the env).
    python3 r3_map_counts.py RECORD PAGES"""
import sys, os, collections, json
sys.path.insert(0, os.getcwd())
from tools.omr.staged.record_io import load_record
from tools.omr.staged import export as E
from tools.omr.staged import page_arc_bind as PB
REC, PAGES = sys.argv[1], {int(p) for p in sys.argv[2].split(",")}
res = load_record(REC)
rec = E.Record(res) if hasattr(E, "Record") else None
runs = []
for v in rec.verdicts_of(E.Q.PAGE_ARC_BINDING):
    if rec.verdict(E.Q.PAGE_ARC_BINDING, v["subject"]) is v and int(str(v["subject"]).split("/")[1]) in PAGES:
        runs.extend((v.get("detail") or {}).get("runs") or ())
c = collections.Counter()
for r in runs:
    for s in ("left", "right"):
        u = (r.get(s) or {}).get("unbound")
        if u == "continues_in_another_curve":
            c["4 arc_claim end refused: continues_in_another_curve (ends)"] += 1
box = collections.defaultdict(list)
for r in runs:
    for w in r.get("witnesses") or ():
        box[w].append(r)
for w, rs in box.items():
    if any(r.get("status") == PB.WRITTEN or r.get("kind_unread") for r in rs) and any(r.get("status") == PB.ABSTAINED and not r.get("kind_unread") for r in rs):
        c["3 plan_of: a box replaced while another run it witnesses is unwritten (boxes)"] += 1
pairs = collections.Counter((str(r["start"]), str(r["stop"])) for r in runs if r.get("status") == PB.WRITTEN and r.get("kind") == "tie")
c["1 _arc_reading: two written tie runs on one note pair (pairs)"] = sum(1 for k, n in pairs.items() if n > 1)
spairs = collections.Counter((str(r["start"]), str(r["stop"])) for r in runs if r.get("status") == PB.WRITTEN and r.get("kind") == "slur")
c["5 _page_bound_slur_spans: two slur runs on one note pair (pairs)"] = sum(1 for k, n in spairs.items() if n > 1)
_xml, rep = E.to_musicxml(res)
flat = {}
def walk(d, p=""):
    if isinstance(d, dict):
        for k, v in d.items():
            walk(v, p + "/" + str(k))
    elif isinstance(d, (int, float)):
        flat[p] = d
walk(rep)
for k, v in sorted(flat.items()):
    if any(s in k for s in ("same_two_notes", "unison_same_pitch", "already_spanned", "tie_ends_in_two_voices", "slur_bound_ends_in_two_voices",
                            "arc_across_systems", "half_written", "tie_arcs_naming_an_already_named_pair", "kind_unread_drawn", "second_run_marked",
                            "two_runs_one_note_pair", "kind_unread_runs_to_draw")) and v:
        c["export " + k] = v
for k, v in sorted(c.items()):
    print("%5s  %s" % (v, k))
