"""ROADMAP 2.378 stage 3 -- the consult control's comparison: the bench's replay of this tree under each order against the same order replayed on origin/main (where
`ink_consult` still reads `TIERS`). Exported MusicXML, byte for byte. Reading only.

    python3 benchmarks/claim-order-2026-12/stage3_consult_compare.py
"""
import pathlib

R = pathlib.Path(__file__).resolve().parents[2] / "out" / "claim-order-bench"
for plate, page in (("brahms", 8), ("litolff", 2)):
    for order in ("order_barline_above_meter_box", "order_hairpin_above_arc", "order_word_above_arc"):
        mine = (R / "first-runs" / ("%s.p%d" % (plate, page)) / order / ("%s.p%d.musicxml" % (plate, page))).read_bytes()
        main = (R / "consult-control" / order / ("%s.p%d.musicxml" % (plate, page))).read_bytes()
        print("%-8s p%d %-32s this tree vs main (consult on TIERS): %s (%d bytes)" % (plate, page, order, "identical" if mine == main else "DIFFERENT", len(mine)))
