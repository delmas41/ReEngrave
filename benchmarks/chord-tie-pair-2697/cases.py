"""lane 2.697: the REAL cases the fixture is cut from -- name: (rule, (read tag, ...), {where, truth}). Each is one ask the page binding made on the
12-25 saved gathers of Sean's truth pages (Litolff full size imslp575951; Brahms imslp317803); `truth` is what his bar truth says there."""
CASES = {
    # rule TWO
    "two_both_refused_become_ties_horn_100": ("two", ("f013.p3.both", "obs:067028", "obs:067030"), dict(where="Litolff p3 Horn bars 100-101 (G4 over G3, low notes on ledger lines)", truth="both tied")),
    "two_one_already_a_tie_flute": ("two", ("f013.p3.both", "obs:067047", "obs:067041"), dict(where="Litolff p3 system 1 staff 0", truth="both tied")),
    "two_double_slur_bassoons_73": ("two", ("f0259.p2.both", "obs:036879", "obs:036876"), dict(where="Litolff p2 Bassoons bar 73: a double slur, both notes move", truth="two SLURS, no tie")),
    "two_true_tie_refused_by_tilt_horns_54": ("two", ("f0259.p2.both", "obs:036865", "obs:036867"), dict(where="Litolff p2 Horns bar 54 C5", truth="tied (the never's cost: read by rule ONE instead)")),
    "two_written_slur_never_overturned": ("two", ("f0259.p2.both", "obs:036822", "obs:036820"), dict(where="Litolff p2 system 1 staff 2 (Bassoons) cell 2", truth="slurs")),
    "two_accidental_unknown_clarinet_94": ("two", ("f013.p3.both", "obs:067094", "obs:067091"), dict(where="Litolff p3 Clarinet bar 94", truth="both tied; the binder could not read the accidental -- cannot tell stays cannot tell")),
    "two_something_between": ("two", ("f078.p8.both", "obs:048356", "obs:048355"), dict(where="Litolff p8 system 0 staff 3 cells 9-10", truth="a slur over several notes")),
    "two_curves_at_different_chords": ("two", ("f0259.p2.both", "obs:036856", "obs:036861"), dict(where="Litolff p2 system 1 staves 2 and 3", truth="one curve of each staff: not a pair")),
    "two_asked_of_the_wrong_staff": ("two", ("f013.p3.both", "obs:067073", "obs:067070", 0), dict(where="Litolff p3 system 0 staff 3: the same two curves asked against the neighbouring staff's heads", truth="not that staff's chord")),
    "two_asked_of_its_own_staff": ("two", ("f013.p3.both", "obs:067073", "obs:067070", 1), dict(where="Litolff p3 system 0 staff 3 cells 7-8", truth="both tied")),
    # rule ONE
    "one_partner_named_horn_102": ("one", ("f013.p3.both", "glyph/3/1/4/4/15", "glyph/3/1/4/5/5"), dict(where="Litolff p3 Horn bar 102: G4 tied, so G3 is", truth="G3 tied")),
    "one_two_stems_horn_83": ("one", ("f013.p3.both", "glyph/3/0/4/0/5", "glyph/3/0/4/1/7"), dict(where="Litolff p3 Horn bar 83: the two notes on two stems", truth="both tied (each by its own curve)")),
    "one_stem_not_read_horn_84": ("one", ("f013.p3.both", "glyph/3/0/4/1/11", "glyph/3/0/4/2/3"), dict(where="Litolff p3 Horn bar 84: no stem read by ink at the first head", truth="both tied")),
    "one_three_heads_on_the_stem_horn_293": ("one", ("f0259.p9.both", "glyph/9/1/4/5/7", "glyph/9/1/4/6/3"), dict(where="Litolff p9 Horn bar 293: the ink reads three heads on the second stem", truth="D5 tied -- a leftover")),
    "one_control_brahms_bassoon_10": ("one", ("br014.p1.both", "glyph/1/0/3/2/12", "glyph/1/0/3/3/0"), dict(where="Brahms p1 Bassoon bar 10 into 11 (12-25 saved gather br014): B3 a half note tied; B2 an eighth on its own stem, other notes follow it", truth="B2 NOT tied")),
}
