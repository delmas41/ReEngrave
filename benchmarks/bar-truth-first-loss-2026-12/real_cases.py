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
    # ROUND 2 (a slur is ONE item): a three-bar slur, written right (the old row counted it three times: start, through, stop)
    "litolff_violin_i_71_73_three_bar_slur": ("litolff", [(3, 1, 4, 6), (3, 1, 4, 7), (3, 1, 4, 8)]),
    # ROUND 2: a slur printed bar 38 beat 0 -> beat 0.5, written 0 -> 1 (the old row matched `slur-stop` by name and called it right)
    "litolff_violin_i_38_slur_wrong_end": ("litolff", [(2, 1, 7, 4)]),
    # ROUND 2: a chord printed with one tie above and one below; the file wrote ONE of them as a slur (start on F6 in bar 48, stop on D6 in 49)
    # because D6 of bar 48 is not written: the slur is that note's loss
    "litolff_flutes_48_49_chord_arc_read_as_slur": ("litolff", [(2, 1, 0, 14), (3, 0, 0, 0)]),
    # ROUND 2: a slur the file marks red at its START bar only (the old row marked its start end and counted its stop end hidden)
    "litolff_violin_ii_63_64_slur_marked_at_its_start": ("litolff", [(3, 0, 8, 14), (3, 0, 8, 15)]),
    # ROUND 2: ONE slur printed from bar 18 beat 2.5 to bar 21 beat 0; the file wrote exactly that; the truth holds two stops and no start
    "brahms_flute_18_21_stray_stops_in_the_truth": ("brahms", [(1, 1, 0, 3), (1, 1, 0, 4), (1, 1, 0, 5), (1, 1, 0, 6)]),
    # ROUND 3 (2.507): a `<trill-mark/>` the file wrote is the truth's `tr` (Brahms p1 bar 8, Violin I and II; the scorer called both unread), and
    # the never: a trill written in a bar whose truth has none (Oboe bar 13) is an extra, not a free pass
    "brahms_violin_i_ii_8_trill_written": ("brahms", [(1, 0, 9, 0), (1, 0, 10, 0)]),
    "brahms_oboe_13_trill_written_none_printed": ("brahms", [(1, 0, 1, 5)]),
}

#: ROUND 3 (2.507): a REAL PAIR of saved arms (2.511 round 1's one-third arm, OFF and ON, `lane_report` work dir) cut to one bar: Litolff Trumpets bar 52,
#: a note OFF does not write and ON writes right (pitch C5, its value, its tie) -- the `unwritten->right` column of the OFF -> ON table.
#: name -> (plate, [place], the arm work dir holding `<plate>.off.musicxml` and `<plate>.on.musicxml`)
PAIRS = {
    "litolff_trumpets_52_unwritten_to_right": ("litolff", [(3, 0, 5, 3)]),
}


def cut_pairs(arm_dir: pathlib.Path):
    import tempfile
    d = HERE / "real_cases"
    d.mkdir(exist_ok=True)
    for name, (plate, places) in PAIRS.items():
        for arm in ("off", "on"):
            with tempfile.TemporaryDirectory() as t:
                (pathlib.Path(t) / ("%s.tag-all.musicxml" % plate)).write_text((arm_dir / ("%s.%s.musicxml" % (plate, arm))).read_text())
                (d / ("%s.%s.xml" % (name, arm))).write_text(RC.cut(plate, places, pathlib.Path(t)))
        print(name, [str(p) for p in places])


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--pairs":     # real_cases.py --pairs ARM_WORK_DIR
        cut_pairs(pathlib.Path(sys.argv[2]))
        sys.exit(0)
    rank = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else RC.RANK
    d = HERE / "real_cases"
    d.mkdir(exist_ok=True)
    for name, (plate, places) in CASES.items():
        (d / (name + ".xml")).write_text(RC.cut(plate, places, rank))
        print(name, [str(p) for p in places])
