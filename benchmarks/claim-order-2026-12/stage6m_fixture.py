"""ROADMAP 2.378 stage 6m: cut the control fixture from the SAVED Brahms p8 page: EVERY hairpin claim row of the page (79 rows, 42 hairpins) and the stroke rows (with their
`page_stroke` link) the rows name -- what `gather.hairpin_page_ink_fields` reads.
    python3 benchmarks/claim-order-2026-12/stage6m_fixture.py <dir holding observations.jsonl> tools/omr/tests/fixtures/hairpin_rows_brahms_p8_2_378_s6m.json"""
import json
import pathlib
import sys

D = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
BASE = 375000
rows = [json.loads(line) for line in open(D / "observations.jsonl")]
hp = [r for r in rows if (r.get("detail") or {}).get("owner") == "hairpin" and r["quantity"] == "claimed_area"]
named = set()
for r in hp:
    _, p, s, t = r["subject"].split("/")
    for cell, o in r["value"]:
        named.add("glyph/%s/%s/%s/%s/%d" % (p, s, t, cell, BASE + o))
strokes = [{"subject": r["subject"], "value": r["value"], "page_stroke": r["detail"].get("page_stroke")} for r in rows if r["quantity"] == "stroke" and r["subject"] in named]
out = {"source": "library/_shared-records/lane-2.378-slices-20261203/brahms/p8 (saved 2026-12-03)",
       "claim_rows": [{"id": r["id"], "subject": r["subject"], "value": r["value"], "owner_row": r["detail"]["owner_row"]} for r in hp], "strokes": strokes}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, separators=(",", ":")))
print("claim rows", len(hp), "| stroke rows", len(strokes))
