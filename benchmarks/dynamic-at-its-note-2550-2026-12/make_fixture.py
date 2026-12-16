"""2.550: cut the REAL rows of the two barline cases out of the streamed extract of the saved 12-13 night records (extract.py: dynamic_letter + glyph_box rows only).
usage: make_fixture.py LIT_OBS_JSONL BRA_OBS_JSONL OUT.json.gz"""
import gzip, json, sys
CASES = {"bra_pp": (sys.argv[2], (1, 1, 8)), "lit_f": (sys.argv[1], (2, 0, 3))}
out = {}
for name, (path, (p, s, st)) in CASES.items():
    rows = []
    for l in open(path):
        r = json.loads(l)
        if r["quantity"] not in ("dynamic_letter", "glyph_box"):
            continue
        parts = r["subject"].split("/")
        if parts[0] != "glyph" or [int(x) for x in parts[1:3]] != [p, s]:
            continue
        # a letter is cut in ANY staff's crop of the system and is owned by the staff it is printed under; a head only matters on the staff itself
        if r["quantity"] == "glyph_box" and ([int(x) for x in parts[1:4]] != [p, s, st] or (r["detail"] or {}).get("category") not in ("notehead", "rest")):
            continue
        rows.append(r)
    out[name] = {"staff": [p, s, st], "rows": rows}
    print(name, len(rows))
with gzip.open(sys.argv[3], "wt") as fh:
    json.dump(out, fh)
