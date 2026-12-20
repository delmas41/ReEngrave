"""2.556 r2 RULE B at READER level: the template reader on the header crops of named staves, OFF vs ON.
   python3 tpl_reader.py PDF PAGE "sys/idx:clef,sys/idx:clef" -> one line per staff (fifths OFF, fifths ON)."""
import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.omr.staff_detector import detect_staves
from tools.omr.staff_header import header_cells_for_page
from tools.omr import key_signature_template as KT
from tools.omr.preprocessing import render_page
from tools.omr.measure_extractor import extract_measures
from tools.omr.staff_line_removal import remove_staff_lines


def reads(crop, clef):
    out = []
    for flag in ("0", "1"):
        os.environ[KT.AT_CLEF_ENV] = flag
        r = KT.read_key_signature(crop, clef)
        out.append(None if r is None else r.fifths)
    return out


if __name__ == "__main__":
    pdf, page = sys.argv[1], int(sys.argv[2])
    want = [w.split(":") for w in sys.argv[3].split(",")]
    pws = detect_staves(render_page(pdf, page, dpi=600))
    pws.staged_page_wide = True
    mc = extract_measures(pws)
    remove_staff_lines(mc)
    cells = header_cells_for_page(pws)
    order = {}
    seen = {}
    for i, st in enumerate(pws.staves):
        sysi = st.system_index
        k = seen.get(sysi, 0); seen[sysi] = k + 1
        order[(sysi, k)] = i
    for w, clef in want:
        s, i = (int(x) for x in w.split("/"))
        idx = order.get((s, i))
        crop = cells.get(idx)
        print(page, w, clef, "staff_index", idx, "OFF,ON =", reads(crop, clef) if crop is not None else "no crop")
