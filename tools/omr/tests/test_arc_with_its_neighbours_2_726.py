"""ROADMAP 2.726 -- a curve judged with its neighbours (three rules, three switches, all built OFF). STAGED, ADJUDICATE: the page arc pass.

Every case is REAL: the rows of one or two staves cut from the saved 12-29 reads of Sean's truth pages, asked of the whole pass
(`adjudicate_page_arc_binding`), never of a drawing. `benchmarks/arc-with-its-neighbours-2726/build_fixture.py` cut them and refuses a cut that answers otherwise than the
whole page. Each rule has a test that fails without it, and each never a real case where dropping it changes the answer.
"""
import gzip
import json
import pathlib

import pytest

from tools.omr.staged import arc_with_its_neighbours as N
from tools.omr.staged import bar_truth
from tools.omr.staged import chord_tie_pair as CTP
from tools.omr.tests.arc_cut import bind, load_cut

CASES = json.load(gzip.open(pathlib.Path(__file__).parent / "fixtures" / "arc_with_its_neighbours_2_726.json.gz", "rt"))
SWITCHES = (N.ENV_WHOSE_NOTES, N.ENV_PAIR, N.ENV_CHANGED_SIGN)


def _runs(name, on=True, **more):
    c = CASES[name]
    runs = bind(load_cut(c["rows"]), c["page"], dict({c["env"]: "1"} if on else {}, **more))
    return {e["ordinal"]: e for e in runs if e["ordinal"] in c["runs"]}


@pytest.mark.parametrize("env,asked", zip(SWITCHES, (N.whose_notes_enabled, N.pair_enabled, N.changed_sign_enabled)))
def test_each_switch_is_off_unset_and_an_allow_list(monkeypatch, env, asked):
    for k in SWITCHES:
        monkeypatch.delenv(k, raising=False)
    assert not asked()
    for v in ("", "0", "no", "off", "maybe"):
        monkeypatch.setenv(env, v)
        assert not asked(), v
    for v in ("1", "true", " ON "):
        monkeypatch.setenv(env, v)
        assert [f() for f in (N.whose_notes_enabled, N.pair_enabled, N.changed_sign_enabled)] == [k == env for k in SWITCHES]


def test_unset_files_nothing_of_these_rules():
    for name in CASES:
        for e in _runs(name, on=False).values():
            assert not {N.STAFF_KEY, N.PAIR_KEY, N.SIGN_KEY} & set(e), name


# ───────────────────────────── one: whose notes ─────────────────────────────

def test_whose_two_slurs_go_to_the_violin_whose_notes_stand_at_their_ends():
    off, on = _runs("whose_violin_not_timpani_p14", on=False), _runs("whose_violin_not_timpani_p14")
    for o in (24, 67):
        assert off[o]["status"] == "abstained" and off[o]["home"] == "staff/14/1/6"
        assert (on[o]["status"], on[o]["kind"], on[o]["home"]) == ("written", "slur", "staff/14/1/7")
        assert on[o]["start"].startswith("glyph/14/1/7/") and on[o]["stop"].startswith("glyph/14/1/7/")
        assert on[o]["ink_judged_guessed"]["rule"] == N.RULE_WHOSE_NOTES          # GUESSED: two sizes of ours decide
        assert on[o]["witnesses"] == off[o]["witnesses"]          # the same ink, claimed once: no box of it is left to write it on the first staff


def test_whose_never_by_one_end_alone(monkeypatch):
    o = CASES["whose_one_end_only_p4"]["runs"][0]
    off, on = _runs("whose_one_end_only_p4", on=False)[o], _runs("whose_one_end_only_p4")[o]
    assert on[N.STAFF_KEY]["refused"] == "only_one_end_at_the_other_staffs_notes" and on[N.STAFF_KEY]["candidates"]
    assert (on["home"], on["status"]) == (off["home"], off["status"])
    ask = N.staff_of_both_ends
    monkeypatch.setattr(N, "staff_of_both_ends", lambda own, others, **k: ask(own, others, never_one_end=False))
    assert _runs("whose_one_end_only_p4")[o]["home"] != off["home"]          # without the never the curve is moved


def test_whose_never_where_its_own_staff_has_notes_about_as_near():
    """The ink distances, in spaces, of a tied curve of Litolff p3 (run 54, his page): the neighbour's notes at 1.44 and 0.26, its own at 1.35 and 1.73."""
    own, nb = [{"ink": 1.35, "head": 1}, {"ink": 1.73, "head": 2}], [{"ink": 1.44, "head": 3}, {"ink": 0.26, "head": 4}]
    assert N.staff_of_both_ends(own, {"staff/3/1/4": nb})["refused"] == "its_own_staff_has_notes_about_as_near"
    assert N.staff_of_both_ends(own, {"staff/3/1/4": nb}, never_own_near=False)["to"] == "staff/3/1/4"


# ───────────────────────────── two: the pair ─────────────────────────────

def test_pair_writes_each_players_slur_and_leaves_the_written_one():
    off, on = _runs("pair_flutes_p1", on=False), _runs("pair_flutes_p1")
    for o, partner, places in ((139, 142, [-2, -1]), (160, 163, [-2, 0])):
        assert off[o]["status"] == "abstained" and (on[o]["status"], on[o]["kind"]) == ("written", "slur")
        assert on[o][N.PAIR_KEY]["player"] == "lower" and on[o][N.PAIR_KEY]["places"] == places
        assert on[o]["ink_judged_guessed"]["rule"] == N.RULE_PAIR
        assert {k: v for k, v in on[partner].items()} == off[partner]


def test_pair_reads_the_bassoons_whichever_curve_was_refused():
    off, on = _runs("pair_bassoons_p2", on=False), _runs("pair_bassoons_p2")
    assert [(o, off[o]["status"], on[o]["kind"], (on[o].get(N.PAIR_KEY) or {}).get("player")) for o in (37, 39, 73, 75)] == [
        (37, "abstained", "slur", "lower"), (39, "written", "slur", None), (73, "abstained", "slur", "upper"), (75, "written", "slur", None)]


def test_pair_never_where_an_outer_note_keeps_its_place(monkeypatch):
    """Brahms p1 Flute, the curve over the held chord beside a written tie: a tie's place, never a slur."""
    e = _runs("pair_flutes_p1")[171]
    assert e["status"] == "abstained" and e[N.PAIR_KEY]["refused"] == "an_outer_note_keeps_its_place"
    ask = N.pair_of_players
    monkeypatch.setattr(N, "pair_of_players", lambda *a, **k: ask(*a, never_outer_kept=False, **k))
    assert _runs("pair_flutes_p1")[171]["kind"] == "slur"          # without the never a slur is invented


def test_pair_never_where_a_tip_stands_nearer_another_staffs_note(monkeypatch):
    """The Flute pair again, with the staff's own second chord handed over as the next staff's: refused; without the never it is written."""
    seen = []
    ask = N.pair_of_players
    monkeypatch.setattr(N, "pair_of_players", lambda *a, **k: seen.append(a) or ask(*a, **k))
    _runs("pair_flutes_p1")
    cap, cup, heads, _other, sp = next(a for a in seen if ask(*a).get("lower"))
    near = [dict(h, ink=[[cup["tips"][0][0], cup["tips"][0][1], cup["tips"][0][0] + 1, cup["tips"][0][1] + 1]]) for h in heads[:1]]
    assert ask(cap, cup, heads, near, sp)["refused"] == "a_tip_stands_nearer_another_staffs_note"
    assert ask(cap, cup, heads, near, sp, never_other_staff=False).get("lower")


# ───────────────────────────── three: the changed sign ─────────────────────────────

def test_sign_over_a_system_break_names_both_notes_and_leaves_the_kind_to_the_sounding():
    off, on = _runs("sign_flute_p25", on=False), _runs("sign_flute_p25")
    assert {o: off[o].get("edge") for o in (18, 118)} == {18: "left", 118: "right"}
    for o in (18, 118):          # one curve in two pieces: both name the same two notes, so EXPORT writes it once
        ke = on[o]["kind_evidence"]
        assert (ke["start"], ke["stop"]) == ("glyph/25/0/0/9/14", "glyph/25/1/0/0/12")
        assert (on[o]["status"], on[o]["why"]) == ("abstained", "same_pitch_awaits_sounding") and not on[o].get("edge")
        assert (on[o][N.SIGN_KEY]["from"], on[o][N.SIGN_KEY]["to"]) == ("b", "")


def test_sign_over_a_barline():
    e = _runs("sign_horn_p25")[89]
    assert _runs("sign_horn_p25", on=False)[89]["why"] == "end_unbound" and e["why"] == "same_pitch_awaits_sounding"
    assert (e["kind_evidence"]["start"], e["kind_evidence"]["stop"]) == ("glyph/25/1/5/8/6", "glyph/25/1/5/9/6")


def test_sign_never_where_it_only_repeats_the_note(monkeypatch):
    off, on = _runs("sign_repeats_p1", on=False)[209], _runs("sign_repeats_p1")[209]
    assert on[N.SIGN_KEY] == {"refused": "the_sign_only_repeats_the_note"}
    assert {k: v for k, v in on.items() if k != N.SIGN_KEY} == off          # today's reading stands
    ask = N.slur_by_changed_sign
    monkeypatch.setattr(N, "slur_by_changed_sign", lambda a, b: ask(a, b, never_repeats=False))
    assert _runs("sign_repeats_p1")[209]["why"] == "same_pitch_awaits_sounding"


def test_sign_never_where_the_first_note_is_not_named(monkeypatch):
    """The Horn's curve with its named first note taken away (as Clarinet and Violin curves of Brahms p14 are): nothing is filed."""
    from tools.omr.staged.adjudicators import ownership as OW
    ask = N.name_changed_signs

    def unnamed(ev, page, out, items, reads):
        for e in out:
            if e["ordinal"] == 89:
                e["left"] = {"unbound": "two_columns_at_end"}
        return ask(ev, page, out, items, reads)
    monkeypatch.setattr(N, "name_changed_signs", unnamed)
    assert OW and N.SIGN_KEY not in _runs("sign_horn_p25")[89]


def test_key_alteration_follows_the_fixed_order():
    assert [N.key_alteration(x, -3) for x in "BEADG"] == ["b", "b", "b", "", ""] and [N.key_alteration(x, 2) for x in "FCG"] == ["#", "#", ""]
    assert N.key_alteration("B", 0) == ""


def test_our_blue_words_are_not_words_of_the_page():
    assert {N.WORD_WHOSE_NOTES, N.WORD_PAIR} <= bar_truth.OUR_BLUE_REASON_WORDS
    assert CTP.enabled          # the ink reader both rules read heads through
