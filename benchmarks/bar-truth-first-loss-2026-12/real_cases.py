"""ROADMAP 2.507 -- cut the REAL bars the first-loss controls stand on out of the traced 12-13 night export (library/ is machine-local; the
cut bars are committed in `real_cases/`, so the fast tier needs no library). Same cutter as 2.485's (`bar-truth-check-2026-12/real_cases.py`);
the bars 2.485 already cut (`brahms_bassoon_11`, `brahms_flute_9_blue_word`, `litolff_viola_46_slash_note_unwritten`) are reused from there.

    python3 benchmarks/bar-truth-first-loss-2026-12/real_cases.py [RANK_DIR]
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("rc2485", HERE.parent / "bar-truth-check-2026-12" / "real_cases.py")
RC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(RC)

#: name -> (plate, [(page, system, staff, cell) of each bar kept])
CASES = {
    # CHORD PAIRING: truth Eb5+G5 on one stem, only G5 written (the old scorer paired Eb5 with G5, so G5 had no partner left)
    # AND TIE END: Oboes bar 44's tied Eb5 ends on bar 45's chord, which is wrong
    "litolff_oboes_44_45_chord_and_tie_end": ("litolff", [(2, 1, 1, 10), (2, 1, 1, 11)]),
    # TIE START: bar 45's C6 is not written at its pitch, so the tie that leaves it is not an error of its own
    "litolff_flutes_45_46_tie_start": ("litolff", [(2, 1, 0, 11), (2, 1, 0, 12)]),
    # TIE'S OWN (the never): start and end notes both written right, the tie is still lost
    "litolff_flutes_46_47_tie_own": ("litolff", [(2, 1, 0, 12), (2, 1, 0, 13)]),
    # ACCIDENTAL CARRIES: a flat the page prints once, read as natural, is wrong on every later note of its pitch in the bar
    "litolff_cello_bass_18_accidental_carry": ("litolff", [(2, 0, 10, 1)]),
}

if __name__ == "__main__":
    rank = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RC.RANK
    d = HERE / "real_cases"
    d.mkdir(exist_ok=True)
    for name, (plate, places) in CASES.items():
        (d / (name + ".xml")).write_text(RC.cut(plate, places, rank))
        print(name, [str(p) for p in places])
