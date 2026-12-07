"""ROADMAP 2.378 stage 6k: on a SAVED page, for every page stroke a hairpin row's arms link to, which OTHER cell strokes (not named by that hairpin) link to the same page
stroke, and what are they (kind, box, the page's own claims on them)? A page stroke shared with a stem, barline or slur piece is the crossing case.
    python3 benchmarks/claim-order-2026-12/stage6k_shared.py <dir holding observations.jsonl>"""
import collections
import json
import pathlib
import sys

D = pathlib.Path(sys.argv[1])
BASE = 375000
rows = [json.loads(line) for line in open(D / "observations.jsonl")]
strokes = [r for r in rows if r["quantity"] == "stroke"]
by_ps = collections.defaultdict(list)
for r in strokes:
    ln = r["detail"].get("page_stroke")
    if ln:
        by_ps[ln[0]].append(r)
hp = [r for r in rows if (r.get("detail") or {}).get("owner") == "hairpin" and r["quantity"] == "claimed_area"]
named = collections.defaultdict(set)
for r in hp:
    _, p, s, t = r["subject"].split("/")
    for cell, o in r["value"]:
        named[(r["detail"]["owner_row"],)].add("glyph/%s/%s/%s/%s/%d" % (p, s, t, cell, BASE + o))
all_named = set().union(*named.values())
n_pairs = n_shared = 0
seen = set()
for r in hp:
    _, p, s, t = r["subject"].split("/")
    for cell, o in r["value"]:
        g = "glyph/%s/%s/%s/%s/%d" % (p, s, t, cell, BASE + o)
        sr = next((x for x in strokes if x["subject"] == g), None)
        ps = (sr["detail"].get("page_stroke") or [None])[0]
        if ps is None or (r["detail"]["owner_row"], ps) in seen:
            continue
        seen.add((r["detail"]["owner_row"], ps))
        n_pairs += 1
        others = [x for x in by_ps[ps] if x["subject"] not in all_named]
        if others:
            n_shared += 1
            print("hairpin", r["detail"]["owner_row"], r["detail"]["bbox_page_px"], "page stroke", ps, "also holds:",
                  [(x["subject"], x["value"], x["detail"].get("bbox_page_px"), x["detail"]["page_stroke"][1:]) for x in others][:4])
print("(hairpin, page stroke) pairs", n_pairs, "| pairs whose page stroke also holds a cell stroke NO hairpin names:", n_shared)
