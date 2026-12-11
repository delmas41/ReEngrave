"""ROADMAP 2.421 (read-only): bucket the lost page arc runs by (stage, function, reason), join Sean's judged arcs by place, count the lost arcs whose end note is not
in the file. usage: analyse.py PLATE TRACE.json BOXES.json SYMBOLS.json OUT.json"""
import collections
import importlib.util
import json
import pathlib
import sys

PLATE, TRACE, BOXES, SYM, OUT = sys.argv[1:6]
T = json.load(open(TRACE))
boxes = json.load(open(BOXES))
sym = json.load(open(SYM))
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sj", HERE.parent / "arc-unwitnessed-2026-11" / "score_judged_arcs.py")
sj = importlib.util.module_from_spec(spec)
sys.modules["sj"] = sj
spec.loader.exec_module(sj)
judged = [t for t in sj.tiles() if t["plate"] == PLATE]

notes = [h for h in sym["hosts"] if h["kind"] == "note"]
written_keys = {h["rg"] for h in notes}
by_page = collections.defaultdict(list)
for h in notes:
    by_page[h["page"]].append(h["box"])


def page_of_key(k):
    return int(k.split("/")[1])


def in_file(key):
    """The end head's note is in the file: its own key is a written note, or its box stands on a written note's box (a twin box of one head: the exporter's alias)."""
    if key in written_keys:
        return True
    b = boxes.get(key)
    if not isinstance(b, list) or len(b) != 4:
        return False
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    for w in by_page[page_of_key(key)]:
        if w[0] - 2 <= cx <= w[2] + 2 and w[1] - 2 <= cy <= w[3] + 2:
            return True
    return False


def overlap(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    ar = lambda r: max(1e-6, (r[2] - r[0]) * (r[3] - r[1]))      # noqa: E731
    return ix * iy / min(ar(a), ar(b))


def judged_of(r):
    if not r["bbox"]:
        return None
    best = None
    for t in judged:
        if t["page"] != r["page"]:
            continue
        o = overlap(r["bbox"], t["box"])
        if o >= 0.5 and (best is None or o > best[0]):
            best = (o, t)
    return None if best is None else {"set": best[1]["set"], "tile": best[1]["tile"], "sean": best[1]["sean"], "words": best[1]["words"]}


def codes_key(r):
    cs = sorted(set(r["codes"].values()))
    return "+".join(cs)


def bucket(r):
    w = r["why"]
    if r["kind_unread"]:
        return ("ADJUDICATE", "adjudicate_page_arc_binding: relation read (both ends bound, the two heads not shown at two positions)", "kind_unread:%s" % w)
    if w == "system_edge":
        return ("EXPORT", "export._across_system_spans (join of the two pieces of an arc across a system break)", "system_edge")
    if w == "end_unbound":
        return ("ADJUDICATE", "adjudicate_page_arc_binding -> arc_claim._bind_end_by_rule / page_arc_bind.closest_binder (an end with no note it may bind)",
                "end_unbound:" + codes_key(r))
    return ("ADJUDICATE", "adjudicate_page_arc_binding: relation / step read (both ends bound, the pair refused)", str(w))


rows = []
for r in T["rows"]:
    if r["status"] != "abstained":
        continue
    r = dict(r)
    r["bucket"] = bucket(r)
    r["judged"] = judged_of(r)
    ends = []
    for side, e in r["ends"].items():
        if e.get("edge"):
            ends.append("edge")
        elif e.get("head"):
            ends.append("in_file" if in_file(e["head"]) else "NOT_IN_FILE")
        elif e.get("candidates"):
            ends.append("unread_ink" if e.get("unread_ink") else ("cand_in_file" if any(in_file(c) for c in e["candidates"]) else "cand_NOT_IN_FILE"))
        else:
            ends.append("unbound_no_candidate")
    r["end_state"] = ends
    # an end whose note is not in the file (a bound head not written, or an unread ink the note reader never read): the arc waits on the note
    r["waits_on_note"] = any(x in ("NOT_IN_FILE", "unread_ink", "cand_NOT_IN_FILE") for x in ends)
    rows.append(r)

counted = [r for r in rows if not r["second_half"]]
print("%s: abstained %d, minus system-break second halves %d = %d (+ written-not-in-file below)" % (PLATE, len(rows), len(rows) - len(counted), len(counted)))

# written runs whose end note is not in the file, by place (page_arc_slurs / ties _not_in_file)
wnif = []
for r in T["rows"]:
    if r["status"] != "written":
        continue
    bad = [side for side, e in r["ends"].items() if e.get("head") and not in_file(e["head"])]
    if bad:
        wnif.append(dict(r, bad_ends=bad, judged=judged_of(r)))
print("written runs with an end note not in the file (by place): %d  %s" % (len(wnif), dict(collections.Counter(r["kind"] for r in wnif))))
# the old fallback: decided slur box, not replaced, bound curve whose heads are not in the file
cv = T["bound_slur_curves_old_fallback"]
cvl = []
for k, c in cv.items():
    miss = [x for x in ("start", "stop") if not in_file(c[x])]
    cvl.append(dict(curve=k, pieces=c["pieces"], page=c["page"], miss=miss))
print("old-fallback bound slur curves (not replaced): %d curves, %d pieces; with an end note not in the file: %d curves, %d pieces" % (
    len(cvl), sum(c["pieces"] for c in cvl), sum(1 for c in cvl if c["miss"]), sum(c["pieces"] for c in cvl if c["miss"])))
# a curve whose two notes are ALSO the two notes of a written page run, or of another curve, is a second reading of one slur (exporter: ..._same_two_notes_as_another_reading)
run_pairs = collections.Counter(frozenset((r["ends"]["left"].get("head"), r["ends"]["right"].get("head"))) for r in T["rows"] if r["status"] == "written")
pair_of = {k: frozenset((c["start"], c["stop"])) for k, c in cv.items()}
pc = collections.Counter(pair_of.values())
dup = [c for c in cvl if (run_pairs.get(pair_of[c["curve"]], 0) > 0 or pc[pair_of[c["curve"]]] > 1)]
print("  of those curves: a second reading of notes a written run or another curve already joins (by key): %d curves, %d pieces" % (len(dup), sum(c["pieces"] for c in dup)))
cv_state = collections.Counter()
for c in cvl:
    cv_state[("missing_note" if c["miss"] else "notes_in_file", "second_reading_by_key" if c in dup else "single")] += c["pieces"]
print("  old-fallback pieces by state:", dict(cv_state))

tab = collections.OrderedDict()
for r in sorted(counted, key=lambda r: r["bucket"]):
    b = tab.setdefault(r["bucket"], dict(n=0, nodet=0, judged=collections.Counter(), waits=0, ends=collections.Counter()))
    b["n"] += 1
    b["nodet"] += 0 if r["witnessed"] else 1
    b["waits"] += 1 if r["waits_on_note"] else 0
    if r["judged"]:
        b["judged"][r["judged"]["sean"]] += 1
    for e in r["end_state"]:
        b["ends"][e] += 1
print("%-6s %-5s %-6s %-6s %-26s %s" % ("n", "nodet", "waits", "judged", "judged kinds", "(stage, reason)  function"))
for k, b in sorted(tab.items(), key=lambda kv: -kv[1]["n"]):
    print("%-6d %-5d %-6d %-6d %-26s %s | %s | %s" % (b["n"], b["nodet"], b["waits"], sum(b["judged"].values()), dict(b["judged"]), k[0], k[2], k[1][:60]))
print("TOTAL counted abstained", sum(b["n"] for b in tab.values()), " waits_on_note", sum(b["waits"] for b in tab.values()), " no detector box", sum(b["nodet"] for b in tab.values()))
json.dump({"plate": PLATE, "rows": rows, "written_not_in_file": wnif, "old_fallback_curves": cvl}, open(OUT, "w"))
