"""ROADMAP 2.378 stage 6k: count, on a SAVED page (observations.jsonl), what the hairpin claim rows name: how many hairpins, rows per hairpin, cell strokes whose
Q.STROKE row carries a `page_stroke` link, rows with none, and page strokes filed by more than one row of one hairpin.
    python3 benchmarks/claim-order-2026-12/stage6k_count.py <dir holding observations.jsonl>"""
import collections
import json
import pathlib
import sys

D = pathlib.Path(sys.argv[1])
BASE = 375000
rows = [json.loads(line) for line in open(D / "observations.jsonl")]
st = {r["subject"]: r for r in rows if r["quantity"] == "stroke"}
hp = [r for r in rows if (r.get("detail") or {}).get("owner") == "hairpin" and r["quantity"] == "claimed_area"]
print("hairpin rows", len(hp), "| distinct hairpins", len({r["detail"]["owner_row"] for r in hp}), "| cell strokes named", sum(len(r["value"]) for r in hp))
print("page_strokes field on any hairpin row:", sum(1 for r in hp if "page_strokes" in r["detail"]))
print("rows per hairpin:", dict(collections.Counter(collections.Counter(r["detail"]["owner_row"] for r in hp).values())))
linked = nolink = unfound = rows_none = 0
covers, shares = [], []
per_row = collections.defaultdict(list)
for r in hp:
    _, p, s, t = r["subject"].split("/")
    got = 0
    for cell, o in r["value"]:
        sr = st.get("glyph/%s/%s/%s/%s/%d" % (p, s, t, cell, BASE + o))
        if sr is None:
            unfound += 1
            continue
        ln = sr["detail"].get("page_stroke")
        if ln is None:
            nolink += 1
            continue
        linked += 1
        got += 1
        shares.append(ln[1])
        covers.append(ln[2])
        per_row[(r["detail"]["owner_row"], ln[0])].append(r["id"])
    rows_none += (got == 0)
print("cell strokes linked", linked, "| no link", nolink, "| stroke row not found", unfound, "| rows with no link at all", rows_none)
print("page strokes filed by >1 row of the SAME hairpin:", sum(1 for v in per_row.values() if len(set(v)) > 1), "of", len(per_row), "(hairpin, page stroke) pairs")


def q(a):
    return [round(a[i], 3) for i in range(0, len(a), max(1, len(a) // 10))] if a else []


print("share of the cell stroke's ink on its page stroke, deciles:", q(sorted(shares)))
print("share of the PAGE stroke's ink the cell stroke holds, deciles:", q(sorted(covers)))
print("distinct page strokes across all hairpins:", len({k[1] for k in per_row}))
