"""ROADMAP 2.728 -- a slur is one whole curve and ends where its ink ends (four rules, four switches, all built OFF). STAGED, ADJUDICATE: the page arc pass.

Every case is REAL: the rows of one staff cut from the saved 12-29 reads of Sean's truth pages (`benchmarks/arc-with-its-neighbours-2726/build_fixture.py ... 2.728`), asked of
the whole pass. Each rule has a test that fails without it, and each never a case where dropping it changes the answer. Two of the nevers are Sean's own two bars of
2026-12-29: Brahms p1 bar 18, Violin II ("It is") and Viola ("Yes it is").
"""
import gzip
import json
import pathlib

import pytest

from tools.omr.staged import arc_whole_curve as W
from tools.omr.staged import bar_truth
from tools.omr.tests.arc_cut import bind, load_cut

CASES = json.load(gzip.open(pathlib.Path(__file__).parent / "fixtures" / "arc_whole_curve_2_728.json.gz", "rt"))
SWITCHES = (W.ENV_PIECES, W.ENV_TIP, W.ENV_ONE_END, W.ENV_OUTER)
ASKED = (W.pieces_enabled, W.tip_enabled, W.one_end_enabled, W.outer_enabled)


def _runs(name, on=True):
    c = CASES[name]
    return {e["ordinal"]: e for e in bind(load_cut(c["rows"]), c["page"], {c["env"]: "1"} if on else {}) if e["ordinal"] in c["runs"]}


@pytest.mark.parametrize("env,asked", zip(SWITCHES, ASKED))
def test_each_switch_has_its_default_and_zero_turns_it_off(monkeypatch, env, asked):
    """C and D are ON unset since 2026-12-31 (Sean), A (the tip) since 2027-01-01 (standing rule); B (pieces) stays OFF."""
    for k in SWITCHES:
        monkeypatch.delenv(k, raising=False)
    assert [f() for f in ASKED] == [k in (W.ENV_TIP, W.ENV_ONE_END, W.ENV_OUTER) for k in SWITCHES]
    for v in ("0", "false", "no", "off", " OFF "):
        monkeypatch.setenv(env, v)
        assert not asked(), v
    monkeypatch.setenv(env, "1")
    assert asked()


def test_switched_off_files_nothing_of_these_rules():
    for name in CASES:
        for e in _runs(name, on=False).values():
            assert not {W.PIECES_KEY, W.TIP_KEY, W.ONE_END_KEY, W.OUTER_KEY} & set(e), name


# ───────────────────────────── B: one curve in pieces ─────────────────────────────

def test_pieces_are_one_slur_from_the_first_note_to_the_last():
    off, on = _runs("pieces_oboe_p1", on=False), _runs("pieces_oboe_p1")
    assert any(e["status"] == "abstained" for e in off.values())
    assert {(e["status"], e["kind"]) for e in on.values()} == {("written", "slur")}
    assert len({(e["start"], e["stop"]) for e in on.values()}) == 1          # every piece on the same two notes: EXPORT writes one curve and nothing is dropped
    assert all(e["ink_judged_guessed"]["rule"] == W.RULE_PIECES for e in on.values())


def test_pieces_of_a_written_tie_go_with_it_and_never_overturn_it(monkeypatch):
    """Litolff p9 Violin bars 280-281: a flaw in the print breaks his tie in three; one piece is written as the tie. The first build made one slur of them from the note before."""
    off, on = _runs("pieces_violin_p9", on=False), _runs("pieces_violin_p9")
    assert [k for k, e in off.items() if e["status"] == "written" and e["kind"] == "tie"] == [85] and on[85] == off[85]
    assert {(e["kind"], e["start"], e["stop"]) for e in on.values()} == {("tie", off[85]["start"], off[85]["stop"])}


def test_pieces_never_where_they_meet_in_a_corner(monkeypatch):
    off, on = _runs("pieces_corner_p2", on=False)[108], _runs("pieces_corner_p2")[108]
    assert on[W.PIECES_KEY]["refused"] == "they_meet_in_a_corner" and on[W.PIECES_KEY]["turn"] < -W.CORNER_DEGREES and on["status"] == off["status"]
    ask, got = W.goes_on, []
    monkeypatch.setattr(W, "goes_on", lambda a, b, sp: got.append(ask(a, b, sp, never_corner=False)) or got[-1])
    _runs("pieces_corner_p2")
    assert any(v.get("one") and v["turn"] < -W.CORNER_DEGREES for v in got)          # without the never the two slurs would be joined


# ───────────────────────────── A: the end under the tip ─────────────────────────────

def test_tip_names_the_note_it_stands_over():
    off, on = _runs("tip_violin_p3", on=False)[48], _runs("tip_violin_p3")[48]
    assert off["status"] == "abstained" and (on["status"], on["kind"], on["start"], on["stop"]) == ("written", "slur", "glyph/3/1/7/3/5", "glyph/3/1/7/4/3")
    assert on[W.TIP_KEY]["how"] == ["over", "over"] and not on.get("ink_judged_guessed")          # Sean's convention as it stands: plain


def test_tip_before_the_middle_of_a_dotted_note_ends_on_the_note_before_and_is_guessed():
    e = _runs("tip_dot_p1")[45]
    assert _runs("tip_dot_p1", on=False)[45]["stop"] == "glyph/1/1/7/8/5" and e["stop"] == "glyph/1/1/7/8/4" and e[W.TIP_KEY]["how"][1] == "before_a_dotted_note" and e["ink_judged_guessed"]["word"] == W.WORD_TIP


def test_his_short_slur_before_a_staccato_dot_ends_on_the_second_note():
    """JUDGED (Sean 2026-12-29, answers.json n 25, `out/print/questions-1229b/q6_litolff_p3_violin_short_slur_dotted_note.png`): asked whether it ends on the second note or the
    dotted third, "On the second note". Run 31 is the curve in that tile's red box; 2/4 and 2/3 are the bar's first and second notes. The tip stands over the second, so it is written plain."""
    assert _runs("tip_violin_p3", on=False)[31]["status"] == "abstained"
    e = _runs("tip_violin_p3")[31]
    assert (e["kind"], e["start"], e["stop"]) == ("slur", "glyph/3/1/7/2/4", "glyph/3/1/7/2/3")
    assert e[W.TIP_KEY]["how"] == ["over", "over"] and not e.get("ink_judged_guessed")


def test_heads_printed_in_one_piece_on_a_ledger_line_are_told_apart(monkeypatch):
    """The same slur: its three beamed notes hang on one ledger line, one piece of ink six spaces wide. Taken whole, the end falls on the highest of the three, a beat early."""
    monkeypatch.setattr(W, "told_apart", lambda heads, boxes, sp: heads)
    assert _runs("tip_violin_p3")[48]["stop"] == "glyph/3/1/7/4/2"


def test_tip_dot_clause_needs_the_dots_own_ink(monkeypatch):
    monkeypatch.setattr(W._Page, "dotted", lambda self, c: [False] * len(c["columns"]))
    assert "before_a_dotted_note" not in str({k: e.get(W.TIP_KEY) for k, e in _runs("tip_dot_p1").items()})


@pytest.mark.parametrize("run,word,never", [(87, "it_would_join_two_neighbours_of_one_pitch", "never_one_pitch"), (59, "the_curve_shows_no_bend", "never_no_bend")])
def test_tip_nevers(monkeypatch, run, word, never):
    """87 is his tie (Brahms p1 Violin II bar 16-17); 59 is a hairpin's arm."""
    e = _runs("tip_never_p1")[run]
    assert e["status"] == "abstained" and e[W.TIP_KEY]["refused"] == word
    ask = W.moved_ends
    monkeypatch.setattr(W, "moved_ends", lambda *a, **k: ask(*a, **dict(k, **{never: False})))
    assert _runs("tip_never_p1")[run].get("kind") == "slur"          # without the never a slur is invented


def test_tip_unread_is_never_different(monkeypatch):
    """Litolff p1 Flutes bars 46-47: his ties; the first chord's places are unread. The first build wrote a slur over his tie here (the whole pipeline showed it, the dry run did not)."""
    e = _runs("tip_unread_pitch_p1")[9]
    assert e["status"] == "abstained" and e[W.TIP_KEY]["refused"] == W.UNREAD_PITCH
    # ROADMAP 2.759: this curve's left end also stands at unread ink, a second never; held aside here so the control shows the first alone
    monkeypatch.setattr(W, "held_ink", lambda *a, **k: [])
    monkeypatch.setattr(W, "one_pitch", lambda a, b: bool(({h["place"] for h in a} & {h["place"] for h in b}) - {None}))
    assert _runs("tip_unread_pitch_p1")[9]["kind"] == "slur"


def test_tip_never_an_end_that_goes_on_in_another_curve():
    h = lambda x, p: {"x0": x, "x1": x + 1.3, "heads": [{"place": p}]}          # noqa: E731
    cols = [h(0, 1), h(5, 3), h(10, 5)]
    ask = lambda **k: W.moved_ends(cols, [[0.5, 0], [10.5, 0]], [0, None], [False] * 3, -1.0, True, 1.0, **k)          # noqa: E731
    assert ask()["refused"] == "the_end_goes_on_in_another_curve" and ask(never_goes_on=False)["ends"] == (0, 2)


def test_tip_never_where_an_end_stands_nearer_another_staffs_note(monkeypatch):
    """Brahms p14, run 67: rule A alone bound another staff's curve here and one of his right slurs was gone from the file."""
    e = _runs("tip_other_staff_p14")[67]
    assert e["status"] == "abstained" and e[W.TIP_KEY]["refused"] == "an_end_stands_nearer_another_staffs_note"
    monkeypatch.setattr(W, "_nearer_another_staff", lambda e: False)
    assert _runs("tip_other_staff_p14")[67]["status"] == "written"


def test_tip_never_where_a_tie_may_stand_inside(monkeypatch):
    """Brahms p1 Viola bars 17-18: his tie F3-F3 and the slur outside it touch and are traced as one curve. The first build named it the slur and his tie was gone from the file."""
    e = _runs("tip_tie_inside_p1")[112]
    assert e["status"] == "abstained" and e[W.TIP_KEY]["refused"] == "its_end_stood_between_a_tie_and_a_slur"
    monkeypatch.setattr(W, "_a_tie_may_stand_inside", lambda *a: False)
    assert _runs("tip_tie_inside_p1")[112]["kind"] == "slur"


def test_tip_a_tie_with_its_own_curve_leaves_the_other_curve_the_slur():
    """Brahms p1 Flute bar 11: the same place between two notes, but his tie is run 133: 139 is his slur."""
    on = _runs("tip_tie_has_its_own_p1")
    assert on[133]["kind"] == "tie" and (on[139]["status"], on[139]["kind"]) == ("written", "slur") and on[139]["stop"] != on[133]["stop"]


# ───────────────────────────── C: never only one end ─────────────────────────────

def test_one_end_the_shorter_curve_between_two_neighbours_of_one_pitch_is_his_tie():
    off, on = _runs("one_end_violin2_p1", on=False), _runs("one_end_violin2_p1")
    assert off[87]["status"] == "abstained" and (on[87]["status"], on[87]["kind"]) == ("written", "tie") and on[87]["start"] == on[91]["start"]
    assert on[87]["ink_judged_guessed"]["rule"] == W.RULE_ONE_END and on[91] == off[91]


@pytest.mark.parametrize("name,run", [("one_end_violin2_p1", 125), ("one_end_viola_p1", 2)])
def test_one_end_never_an_inner_curve_printed_whole_seans_two_bars(monkeypatch, name, run):
    """Sean 2026-12-29, Brahms p1 bar 18, is the short curve inside the longer one a slur of its own: Violin II "It is", Viola "Yes it is"."""
    off, on = _runs(name, on=False)[run], _runs(name)[run]
    assert on[W.ONE_END_KEY]["refused"] == "the_inner_curve_is_printed_whole_over_two_different_notes"
    assert {k: v for k, v in on.items() if k != W.ONE_END_KEY} == off and on["kind"] == "slur"
    ask = W.inner_of_one_end
    monkeypatch.setattr(W, "inner_of_one_end", lambda s, o: ask(s, o, never_whole=False, never_off_line=False))
    assert (_runs(name)[run]["start"], _runs(name)[run]["stop"]) != (off["start"], off["stop"])          # without the never his slur is lost in the longer one


def test_one_end_never_the_tie_another_curve_already_is(monkeypatch):
    """Brahms p1 Flute bar 12: one tie for each player. Run 172 is the lower player's; naming 171 the same tie took the upper player's B5-B5 out of the file."""
    off, on = _runs("one_end_second_tie_p1", on=False), _runs("one_end_second_tie_p1")
    assert on[171][W.ONE_END_KEY]["refused"] == "another_curve_is_already_this_tie" and on[171]["status"] == off[171]["status"] and on[172] == off[172]
    monkeypatch.setattr(W, "_already_a_tie", lambda *a: False)
    assert _runs("one_end_second_tie_p1")[171]["kind"] == "tie"


def test_one_end_never_ink_off_the_longer_curves_line(monkeypatch):
    """Run 59 is the arm of the hairpin over the staff, 8 spaces off the slur: no piece of it. It stays as it was read, and is drawn."""
    off, on = _runs("one_end_violin2_p1", on=False)[59], _runs("one_end_violin2_p1")[59]
    assert on[W.ONE_END_KEY]["refused"] == "it_does_not_lie_on_the_longer_curves_line" and on["status"] == off["status"]


def test_one_end_never_where_the_two_bend_opposite_ways(monkeypatch):
    on = _runs("one_end_opposite_p1")[159]
    assert on[W.ONE_END_KEY]["refused"] == "they_bend_opposite_ways_one_for_each_player"
    ask = W.inner_of_one_end
    monkeypatch.setattr(W, "inner_of_one_end", lambda s, o: ask(s, o, never_opposite=False))
    assert (_runs("one_end_opposite_p1")[159].get(W.ONE_END_KEY) or {}).get("refused") != "they_bend_opposite_ways_one_for_each_player"


def test_one_end_unread_pitch_is_no_piece_and_no_tie():
    assert W.inner_of_one_end({"cols": (2, 3), "bow": 0.1, "same_note": None, "apart": 0.1}, {"cols": (0, 3), "bow": 1.0})["refused"] == W.UNREAD_PITCH


def test_one_end_pure_a_piece_on_the_longer_line_goes_with_it():
    long = {"cols": (0, 3), "bow": 1.0}
    ask = lambda **k: W.inner_of_one_end(dict({"cols": (2, 3), "bow": 0.1, "same_note": False, "apart": 0.1}, **k), long)          # noqa: E731
    assert ask() == {"is": "piece"} and ask(apart=4.0)["refused"] == "it_does_not_lie_on_the_longer_curves_line"
    assert ask(cols=(0, 3))["refused"] is None and ask(cols=(1, 2))["refused"] is None


# ───────────────────────────── D: the same outer note ─────────────────────────────

def test_outer_note_the_same_at_both_ends_is_a_tie():
    off, on = _runs("outer_horn_p3", on=False)[76], _runs("outer_horn_p3")[76]
    assert off["kind"] == "slur" and (on["kind"], on["status"]) == ("tie", "written") and on["ink_judged_guessed"]["rule"] == W.RULE_OUTER


@pytest.mark.parametrize("sign,kind", [("changes", "slur"), ("repeats", "tie"), (None, "slur")])
def test_outer_only_a_sign_that_changes_the_note_stops_the_tie(monkeypatch, sign, kind):
    """The same two chords with a sign on the second note (no page of ours prints one there). Sean 2026-12-29: "I just mean an accidental that would make it different than what the
    first note was." A sign whose meaning is not read is no answer: the slur stands."""
    new = W._Page.__init__

    def signed(self, *a):
        new(self, *a)
        heads = [h for c in self.curves() if c["entry"]["ordinal"] == 76 for v in c["columns"] for h in v["heads"]]
        self.ink.signed = {k for h in heads for k in h["keys"]}
    monkeypatch.setattr(W._Page, "__init__", signed)
    monkeypatch.setattr(W._Signs, "stands", lambda self, *a: "natural")
    monkeypatch.setattr(W._Signs, "own", lambda self, h: {"changes": "sharp", "repeats": "natural", None: None}[sign])
    e = _runs("outer_horn_p3")[76]
    assert e["kind"] == kind and ("refused" in e[W.OUTER_KEY]) == (kind == "slur")


def test_our_blue_words_are_not_words_of_the_page():
    assert {W.WORD_PIECES, W.WORD_TIP, W.WORD_ONE_END, W.WORD_OUTER} <= bar_truth.OUR_BLUE_REASON_WORDS
