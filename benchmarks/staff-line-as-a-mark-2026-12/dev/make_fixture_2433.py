"""ROADMAP 2.433: real-pixel controls for the staff line's claim (S1) and the beams read from the raw page (S2), from 2.430's boundary crops bc1-5
(`out/print/2430/key.json`). For each crop: the page render, the page canvas (assembled + barline columns carved, as `beam_ink` reads it today) and the
S1 lines measured on the WHOLE page (seeded from the cells' own fits), clipped to the crop. Writes `tools/omr/tests/fixtures/staff_line_claim_2_433/`.
    PYTHONPATH=. python3 benchmarks/staff-line-as-a-mark-2026-12/dev/make_fixture_2433.py"""
import json, pathlib
import numpy as np
from tools.omr.staged import cell_map as CM, page_strokes as PS, barline_columns as BC, staff_line_claim as SLC

L = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": L + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": L + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
KEY = json.loads(pathlib.Path("out/print/2430/key.json").read_text())
OUT = pathlib.Path("tools/omr/tests/fixtures/staff_line_claim_2_433")
OUT.mkdir(parents=True, exist_ok=True)
arrays, doc = {}, {"source": "2.430 key.json, pages read with the cells' own line fits", "crops": {}}
pages = {}
for name, k in sorted(KEY.items()):
    pk = (k["plate"], k["pdf_page"])
    if pk not in pages:
        [(pws, cells)] = CM.load_prepared(PDF[k["plate"]], [k["pdf_page"]])
        asm = PS.assemble(pws, cells)
        PS.carve_columns(asm.canvas, BC.fit_columns(pws), PS.page_spacing(pws), [])
        raw = pws.page.binary == 0
        lines = []
        for s in pws.staves:
            ext = SLC.staff_extent(cells, s, raw.shape[1])
            if ext is None:
                continue
            seeds = SLC.cell_seeds(cells, s.staff_index, ext[0], ext[1], len(s.line_ys))
            for j, y in enumerate(s.line_ys):
                m = SLC.model_line(raw, seeds[j] if seeds is not None else np.full(ext[1] - ext[0], float(y)), ext[0], s.line_spacing_px)
                if m is not None:
                    lines.append(SLC.encode(m, ext[0]))
        pages[pk] = (raw, asm.canvas == 0, lines, PS.page_spacing(pws))
    raw, ink, lines, sp = pages[pk]
    x0, y0, x1, y1 = k["crop_page_px"]
    rows, claim = SLC.masks(lines, raw)
    for nm, a in (("raw", raw), ("ink", ink), ("rows", rows), ("claim", claim)):
        c = a[y0:y1, x0:x1]
        arrays[name + "_" + nm] = np.packbits(c, axis=1)
    doc["crops"][name] = dict(plate=k["plate"], pdf_page=k["pdf_page"], crop_page_px=k["crop_page_px"], mark_page_px=k["page_px"],
                              shape=[y1 - y0, x1 - x0], sp=float(sp), line_px=SLC.thickness_px(lines), what=k["what"])
np.savez_compressed(OUT / "crops.npz", **arrays)
(OUT / "controls.json").write_text(json.dumps(doc, indent=1))
print("wrote", sorted(doc["crops"]))
