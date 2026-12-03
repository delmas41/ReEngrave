"""2.382: cut the REAL cells of the control into a small fixture (the rows of the cell, nothing drawn):
    python3 out/print/flat-stem-2382/make_fixture.py OBS.jsonl OUT.json CELL [CELL ...]      (CELL like 10/0/6/2)
Keeps the cell's `stroke`, `glyph_box` and `glyph_strokes` rows exactly as saved (the 20261127-night gather)."""
import json
import pathlib
import re
import sys

obs, outp, cells = sys.argv[1], sys.argv[2], sys.argv[3:]
rx = re.compile(r"^glyph/(\d+/\d+/\d+/\d+)/\d+$")
rows = {c: [] for c in cells}
with open(obs) as f:
    for line in f:
        if '"quantity": "stroke"' not in line and '"quantity": "glyph_box"' not in line and '"quantity": "glyph_strokes"' not in line:
            continue
        i = line.find('"subject": "')
        m = rx.match(line[i + 12:line.find('"', i + 12)])
        if m and m.group(1) in rows:
            r = json.loads(line)
            if r["quantity"] == "stroke":
                r["detail"] = {k: v for k, v in r["detail"].items() if k in ("stroke_box", "length_spaces", "angle_deg", "thickness_spaces", "fill",
                                                                           "touches", "staff_space_local_px", "cut")}
            rows[m.group(1)].append(r)
pathlib.Path(outp).write_text(json.dumps(rows))
print({k: len(v) for k, v in rows.items()})
