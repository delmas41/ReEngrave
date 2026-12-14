"""ROADMAP 2.485 -- cut the REAL bars the controls stand on out of the traced 12-13 night export (library/ is machine-local; the cut
bars are committed in `real_cases/` so the fast tier needs no library).

    python3 benchmarks/bar-truth-check-2026-12/real_cases.py [RANK_DIR]

Each case is one or more of the file's own measures, copied verbatim (rg stamps, colours, red words, `<forward>`, `print-object`), one per
part, with the part's `<divisions>`. Nothing is edited. The key is Sean's place: (page, system, staff, cell).
"""
import pathlib
import sys
import xml.etree.ElementTree as ET

from tools.omr.staged import bar_truth as BT

HERE = pathlib.Path(__file__).resolve().parent
RANK = pathlib.Path(BT.ROOT) / "library/_shared-records/overnight-20261213-night/compare/rank"

#: name -> (plate, [place of each bar kept])
CASES = {
    # TIME: a hidden note or <forward> keeps its time
    "brahms_flute_13": ("brahms", [(1, 0, 0, 5)]),
    "brahms_horn_8_second_staff": ("brahms", [(1, 0, 6, 0)]),
    "brahms_timpani_8": ("brahms", [(1, 0, 8, 0)]),
    "litolff_clarinets_22": ("litolff", [(2, 0, 2, 5)]),
    "litolff_bassoons_22": ("litolff", [(2, 0, 3, 5)]),
    "litolff_horns_18": ("litolff", [(2, 0, 4, 1)]),
    "litolff_horns_22": ("litolff", [(2, 0, 4, 5)]),
    "litolff_violin_ii_50": ("litolff", [(3, 0, 8, 1)]),
    "litolff_violin_i_35": ("litolff", [(2, 1, 7, 1)]),
    # SEEN: a wrong note in a bar the file marks red is marked, not hidden
    "brahms_bassoon_11": ("brahms", [(1, 0, 3, 3)]),
    # SEEN, the never: a red mark in ANOTHER staff's bar of the same column (system 0, cell 4) does not mark this bar
    "litolff_flutes_53_beside_marked_staves": ("litolff", [(3, 0, 0, 4), (3, 0, 2, 4), (3, 0, 3, 4)]),
    "litolff_bassoons_73_beside_a_marked_staff": ("litolff", [(3, 1, 2, 8), (3, 1, 5, 8)]),
    # ROUND 2 (2.485): SLASH read from `<tremolo>` -- a right one, one lost with its note right, one whose second note is not written
    "litolff_violin_ii_45_slash_right": ("litolff", [(2, 1, 8, 11)]),
    "litolff_cello_bass_54_slash_lost": ("litolff", [(3, 0, 10, 5)]),
    "litolff_viola_46_slash_note_unwritten": ("litolff", [(2, 1, 9, 12)]),
    # KIND: grace notes, a trill, a rehearsal letter are not words
    "brahms_violin_8_grace_trill": ("brahms", [(1, 0, 9, 0)]),
    "brahms_flute_21_rehearsal": ("brahms", [(1, 1, 0, 6)]),
    # BLUE AS PLAIN: the guessed `a pizz.` the program wrote
    "brahms_flute_9_blue_word": ("brahms", [(1, 0, 0, 1)]),
    "brahms_oboe_9_blue_word": ("brahms", [(1, 0, 1, 1)]),
}


def cut(plate: str, places, rank: pathlib.Path) -> str:
    xml = (rank / ("%s.tag-all.musicxml" % plate)).read_text()
    w = BT.read_written(xml)
    root = ET.fromstring(xml)
    parts = {p.get("id"): p for p in root.iter("part")}
    out = ['<?xml version="1.0" encoding="UTF-8"?>', "<score-partwise><part-list/>"]
    for i, pl in enumerate(places):
        b = w.bars[pl]
        part = parts[b["part"]]
        div = None
        for m in part.findall("measure"):
            d = m.find("attributes/divisions")
            if d is not None:
                div = d.text
            if m.get("number") == str(b["number"]):
                break
        m = [m for m in part.findall("measure") if m.get("number") == str(b["number"])][0]
        body = "".join(ET.tostring(c, encoding="unicode") for c in m)
        has_div = m.find("attributes/divisions") is not None
        out.append('<part id="P%d"><measure number="%s">%s%s</measure></part>' % (
            i + 1, b["number"], "" if has_div else "<attributes><divisions>%s</divisions></attributes>" % div, body))
    out.append("</score-partwise>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    rank = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RANK
    d = HERE / "real_cases"
    d.mkdir(exist_ok=True)
    for name, (plate, places) in CASES.items():
        (d / (name + ".xml")).write_text(cut(plate, places, rank))
        print(name, [str(p) for p in places])
