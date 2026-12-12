"""ROADMAP 2.428 (STAGED ADJUDICATE, flag OMR_KEY_READ_BEFORE_FILL): the signs the detector boxed, read by where they stand.

Every fixture is a REAL record's rows, copied verbatim from the 20261210-night records (`Q.KEYSIG_MARKER` value / x / step / detector_class,
the cell's staff space, the key object's slot pitch and system count). Who says each is right: Sean's 2.299 tiles (Litolff staff/6/1/11:
"F clef, 3 flats") or the print (header crops in benchmarks/key-read-before-fill-2026-12/).
"""
from types import SimpleNamespace

from tools.omr.staged import key_kind_slots as K
from tools.omr.staged.adjudicators import header as H


def _m(value, x, step, cls):
    return SimpleNamespace(value=value, id="obs:%d" % x, detail={"x": x, "step": step, "detector_class": cls})


# Litolff staff/6/1/11 (F clef): Sean 2026-11-11 tile 12 "F clef, 3 flats". The stroke reader filed the first flat as a natural.
L_6_1_11 = [_m("keyNatural", 517, 4.36, "keyFlat"), _m("keyFlat", 626, 1.97, "keyFlat")]
# Litolff staff/5/0/0 (G clef, Fl.): the print shows three flats; the detector boxed the first and the third, the third filed natural.
L_5_0_0 = [_m("keyFlat", 529, 2.62, "accidentalFlat"), _m("keyNatural", 760, 4.46, "accidentalFlat")]
# Litolff staff/4/1/1 (G clef, Ob.): three flats printed; all three boxes filed natural by the stroke reader, the third flat unboxed.
L_4_1_1 = [_m("keyNatural", 528, 2.85, "accidentalFlat"), _m("keyNatural", 530, 2.65, "keyFlat"), _m("keyNatural", 643, 1.0, "keyFlat")]
# Must NOT change: Litolff staff/2/0/2 (B-flat clarinet, one flat printed and read); staff/6/0/2 (one box standing at A-flat's height,
# not at the first flat's: a first sign the detector missed is not read here); staff/12/1/3 (one box the detector called a sharp, standing
# where a first flat and a second sharp both could: the kind is not settled by place).
L_2_0_2 = [_m("keyFlat", 494, 3.2, "keyFlat")]
L_6_0_2 = [_m("keyFlat", 512, 4.97, "keyFlat")]
L_12_1_3 = [_m("keySharp", 545, 4.69, "accidentalSharp")]


def test_flag_default_on(monkeypatch):
    monkeypatch.delenv(K.ENV_PLACE, raising=False)
    assert K.place_enabled()
    for v in ("1", "true", "on"):
        monkeypatch.setenv(K.ENV_PLACE, v)
        assert K.place_enabled()
    for v in ("0", "", "off", "false", "no"):
        monkeypatch.setenv(K.ENV_PLACE, v)
        assert not K.place_enabled()


def test_seans_judged_staff_fails_off_and_reads_on():
    # OFF: the boxes' labels are mixed (natural + flat) -> the run abstains and INFER fills the key blue
    assert H._marker_run(tuple(L_6_1_11), 100.0, "bass")[0] is None
    r = K.read_by_place(L_6_1_11, "bass", 100.0, 1.098, 3)
    assert r["fifths"] == -2 and r["places"] == [1, 2] and r["kind"] == "flat"   # the header-ink raise then takes it to the system's 3


def test_the_last_sign_names_the_count():
    # OFF: two slots more than 2 spaces apart -> the run ends at the first -> one flat (and the staff abstains: no peer)
    assert H._marker_run(tuple(L_5_0_0), 100.0, "treble")[0] == -1
    r = K.read_by_place(L_5_0_0, "treble", 100.0, 1.245, 3)
    assert r["fifths"] == -3 and r["places"] == [1, 3]


def test_natural_labels_on_flats_read_by_place():
    assert H._marker_run(tuple(L_4_1_1), 100.0, "treble")[1] == "natural_markers"
    r = K.read_by_place(L_4_1_1, "treble", 100.0, 0.885, 3)
    assert r["fifths"] == -2 and r["places"] == [1, 2]


def test_controls_that_must_not_change():
    assert K.read_by_place(L_2_0_2, "treble", 100.0, 1.035, 3)["fifths"] == -1        # one flat stays one flat
    assert K.read_by_place(L_6_0_2, "treble", 100.0, 1.0, 3)["fifths"] is None         # first sign not at the first flat's step
    assert K.read_by_place(L_12_1_3, "bass", 100.0, 1.123, 3)["fifths"] is None        # sharp box at a first flat's step: no kind


def test_never_past_the_system_count_and_never_without_a_unit():
    assert K.read_by_place(L_5_0_0, "treble", 100.0, 1.245, 2)["fifths"] is None       # the third sign's place is past N = 2
    assert K.read_by_place(L_5_0_0, "treble", 100.0, None, 3)["why"] == "no_slot_pitch"
    assert K.read_by_place(L_5_0_0, None, 100.0, 1.245, 3)["why"] == "no_clef"
    assert K.read_by_place([], "treble", 100.0, 1.245, 3)["why"] == "no_measured_marker"
