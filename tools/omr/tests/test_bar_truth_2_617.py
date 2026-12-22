"""ROADMAP 2.617 (tooling, scorer only): the bar-truth check counts words, accents and `piu f` as Sean writes them.

Every control is cut from a REAL case -- the Brahms (imslp317803) page-4 bars and the written file of 2026-12-22 (`l2614/out4/br014`) -- never a drawing:
  * `piu f` (bar 63): one `<direction>` holding `<words>piu</words>` + `<dynamics><f/></dynamics>` (Violin, Viola, Contrabass, Bassoon: how
    `export._place_markings` writes the pair); a lone `f` (Cello), a blue `piu` beside a blue `dyn.` in another direction (Flute, Oboe, Contrabass),
    one string `piuf` (Clarinet);
  * accents: Violin bars 66-67 and Horn bar 74 (a written `<accent/>` at beat 1.5, a chord's members sharing one), Cello 59 (his accent, none written);
  * words: `a 2.` for his `a2` (Horn 63), `pesan te` (Violin 59), `pesante` with an accent (Contrabass 64), `'cresc.'`.
His truth rows are the verbatim marks of `data/hand-truth/bars/imslp317803/4.json`.
"""
from tools.omr.staged import bar_truth as BT

NOTE = ('<note rg="glyph/4/0/9/7/2"><pitch><step>F</step><alter>1</alter><octave>5</octave></pitch><duration>6</duration><voice>1</voice>'
        '<type>quarter</type><dot /><accidental>sharp</accidental>%s</note>')
ACCENT_NOTE = NOTE % '<notations><articulations><accent /></articulations></notations>'      # the real Violin note (P10 bar 30)
STACC_NOTE = NOTE % '<notations><articulations><staccato /></articulations></notations>'
STRONG_NOTE = NOTE % '<notations><articulations><strong-accent /></articulations></notations>'
PLAIN_NOTE = NOTE % ""
#: the pair as the real file writes it (P4/P10/P11 bar 63): ONE direction, a word and a dynamic
PIU_F = ('<direction placement="below"><direction-type><words>piu</words></direction-type><direction-type><dynamics><f /></dynamics>'
         '</direction-type></direction>')
LONE_PIU = '<direction placement="below"><direction-type><words>piu</words></direction-type></direction>'
LONE_F = '<direction placement="below"><direction-type><dynamics><f /></dynamics></direction-type></direction>'
BLUE_PIU = ('<direction placement="below"><direction-type><words color="#1F6FEB">piu</words></direction-type></direction>'
            '<direction placement="below"><direction-type><words color="#1F6FEB">dyn.</words></direction-type></direction>')   # Flute/Oboe bar 63
PIUF_ONE_WORD = '<direction placement="below"><direction-type><words>piuf</words></direction-type></direction>'                # Clarinet bar 63


def _word(txt):
    return '<direction placement="above"><direction-type><words>%s</words></direction-type></direction>' % txt


def _file(body):
    return ('<?xml version="1.0"?><score-partwise><part-list/><part id="P1"><measure number="30"><attributes><divisions>4</divisions></attributes>'
            + body + "</measure></part></score-partwise>")


def _truth(marks, bar="63"):
    return {("brahms", 4): [dict(place=dict(system=0, staff=9, cell=7, bar=bar, staff_name="Violin", cell_box_page_px=[0, 0, 1, 1]),
                                 events="F#5/4.", marks=marks, kinds_complete=["notes", "marks"])]}


def _rows(body, marks, kind):
    its = BT.score_file(_file(body), "brahms", truth=_truth(marks))["items"]
    return sorted((i["sub"], i["verdict"], i["truth"], i["got"]) for i in its if i["kind"] == "mark:" + kind)


# ───────────────────────────── `piu f` is ONE dynamic ─────────────────────────────

def test_piu_f_written_as_one_marking_is_one_right_dynamic_and_no_word_row():
    body = PIU_F + PLAIN_NOTE
    assert _rows(body, "piu-f@1.5", "dynamic") == [("piu-f #0", "right", "piu-f", "piu-f")]
    assert _rows(body, "piu-f@1.5", "word") == []          # neither the word nor the `f` is counted again


def test_piu_f_marking_with_a_blue_guessed_word_is_right_and_seen_blue():
    body = PIU_F.replace("<words>", '<words color="#1F6FEB">') + PLAIN_NOTE
    its = BT.score_file(_file(body), "brahms", truth=_truth("piu-f@1.5"))["items"]
    d = [i for i in its if i["kind"] == "mark:dynamic"]
    assert [(i["verdict"], i["flag"]) for i in d] == [("right", "blue")]


def test_a_lone_piu_is_never_his_piu_f():
    rows = _rows(LONE_PIU + PLAIN_NOTE, "piu-f@1.5", "dynamic")
    assert rows == [("piu-f #0", "unread", "piu-f", "")]
    assert _rows(LONE_PIU + PLAIN_NOTE, "piu-f@1.5", "word") == [("extra piu #0", "wrong", "none", "piu")]


def test_a_lone_f_is_never_his_piu_f_Cello_bar_63():
    assert _rows(LONE_F + PLAIN_NOTE, "piu-f@1.5", "dynamic") == [("piu-f #0", "wrong", "piu-f", "f")]


def test_piu_and_f_in_two_directions_are_not_one_marking():
    rows = _rows(LONE_PIU + LONE_F + PLAIN_NOTE, "piu-f@1.5", "dynamic")
    assert rows == [("piu-f #0", "wrong", "piu-f", "f")]


def test_a_blue_piu_beside_an_unnamed_blue_dyn_is_not_his_piu_f_Flute_bar_63():
    rows = _rows(BLUE_PIU + PLAIN_NOTE, "piu-f@1.5", "dynamic")
    assert rows == [("piu-f #0", "unread", "piu-f", "")]


def test_piuf_read_as_one_string_is_not_his_piu_f_Clarinet_bar_63():
    assert _rows(PIUF_ONE_WORD + PLAIN_NOTE, "piu-f@1.5", "dynamic") == [("piu-f #0", "unread", "piu-f", "")]


def test_a_real_separate_f_elsewhere_in_the_bar_is_still_counted():
    # Horn bar 63 / 74 style: his bar holds the piu f AND a separate f; the file writes the pair and a separate f
    both = _rows(PIU_F + LONE_F + PLAIN_NOTE, "piu-f@1.5 f@2", "dynamic")
    assert both == [("f #0", "right", "f", "f"), ("piu-f #0", "right", "piu-f", "piu-f")]
    # ... and an f he did not print is still an extra dynamic
    extra = _rows(PIU_F + LONE_F + PLAIN_NOTE, "piu-f@1.5", "dynamic")
    assert extra == [("extra f #0", "wrong", "none", "f"), ("piu-f #0", "right", "piu-f", "piu-f")]


def test_a_dynamic_after_a_word_that_is_not_a_modifier_is_still_a_word_and_a_dynamic():
    # `a 2.` + f in two directions is the real Horn bar 63: a word and a dynamic, not a marking
    body = _word("a 2.") + LONE_F + PLAIN_NOTE
    assert _rows(body, "a2@1.5 f@1.5", "dynamic") == [("f #0", "right", "f", "f")]
    assert _rows(body, "a2@1.5 f@1.5", "word") == [("a2 #0", "right", "a2", "a2")]


def test_piu_in_one_direction_with_two_dynamics_is_not_paired():
    two = ('<direction><direction-type><words>piu</words></direction-type><direction-type><dynamics><f /></dynamics></direction-type>'
           '<direction-type><dynamics><p /></dynamics></direction-type></direction>')
    assert BT.modifier_dynamic(BT.ET.fromstring(two)) is None


# ───────────────────────────── words as he writes them ─────────────────────────────

def test_a2_read_as_a_space_2_is_his_a2_Horn_bar_63():
    assert _rows(_word("a 2.") + PLAIN_NOTE, "a2@1.5", "word") == [("a2 #0", "right", "a2", "a2")]


def test_pesante_split_or_accented_is_his_pesante_Violin_59_Contrabass_64():
    for txt in ("pesan te", "pesanté", "Pesante.", "'pesante'"):
        assert _rows(_word(txt) + PLAIN_NOTE, "pesante@1.5", "word") == [("pesante #0", "right", "pesante", "pesante")], txt


def test_a_quoted_cresc_is_his_cresc():
    assert _rows(_word("'cresc.'") + PLAIN_NOTE, "cresc.@0", "word") == [("cresc. #0", "right", "cresc.", "cresc.")]


def test_a_word_of_other_letters_is_never_counted_right():
    assert _rows(_word("pesant") + PLAIN_NOTE, "pesante@1.5", "word")[0][1] == "wrong"
    assert _rows(_word("a 3") + PLAIN_NOTE, "a2@1.5", "word")[0][1] == "wrong"
    assert _rows(_word("dim.") + PLAIN_NOTE, "cresc.@0", "word")[0][1] == "wrong"


def test_the_word_comparison_ignores_only_case_accents_spaces_quotes_and_a_final_stop():
    assert BT.norm_word("  A 2. ") == "a2"
    assert BT.norm_word("Pesanté") == "pesante"
    assert BT.norm_word("pizz") == BT.norm_word("pizz.")
    assert BT.norm_word("sempre piu") == "semprepiu" != BT.norm_word("sempre")
    assert BT.norm_word("piu-f") == "piu-f"           # a hyphen is kept: `piu-f` is not `piuf`


# ───────────────────────────── accents ─────────────────────────────

def test_a_written_accent_at_his_accent_is_right_Violin_bar_66():
    assert _rows(PLAIN_NOTE + ACCENT_NOTE, "accent@1.5", "accent") == [("accent #0", "right", "accent", "accent")]
    assert _rows(PLAIN_NOTE + ACCENT_NOTE, "accent@1.5", "word") == []        # no longer filed under words


def test_a_chords_members_share_one_accent_Horn_bar_74():
    second = ACCENT_NOTE.replace("<note ", "<note ").replace("<pitch>", "<chord /><pitch>", 1)
    assert _rows(PLAIN_NOTE + ACCENT_NOTE + second, "accent@1.5", "accent") == [("accent #0", "right", "accent", "accent")]


def test_his_accent_with_none_written_is_unread_Cello_bar_59():
    assert _rows(PLAIN_NOTE + PLAIN_NOTE, "accent@1.5", "accent") == [("accent #0", "unread", "accent", "")]


def test_a_staccato_is_never_an_accent():
    body = PLAIN_NOTE + STACC_NOTE
    assert _rows(body, "accent@1.5", "accent") == [("accent #0", "unread", "accent", "")]
    assert _rows(body, "staccato@1.5", "staccato") == [("staccato #0", "right", "staccato", "staccato")]


def test_an_accent_is_never_a_staccato_and_a_strong_accent_is_not_an_accent():
    assert _rows(PLAIN_NOTE + ACCENT_NOTE, "staccato@1.5", "staccato")[0][1:] == ("unread", "staccato", "")
    assert _rows(PLAIN_NOTE + STRONG_NOTE, "accent@1.5", "accent") == [("accent #0", "unread", "accent", "")]


def test_a_written_accent_he_did_not_print_is_an_extra_accent():
    assert _rows(PLAIN_NOTE + ACCENT_NOTE, "", "accent") == [("extra accent #0", "wrong", "none", "accent")]


def test_two_accents_in_a_bar_are_counted_twice():
    two = PLAIN_NOTE + ACCENT_NOTE + ACCENT_NOTE
    assert [r[1] for r in _rows(two, "accent@1.5 accent@2.5", "accent")] == ["right", "right"]


# ───────────────────────────── only word / dynamic / accent rows move ─────────────────────────────

def test_the_other_kinds_score_the_same_with_and_without_the_pair():
    """Notes, rests, slurs, staccato of a bar do not change because a `piu f` is (or is not) written beside them."""
    marks = "piu-f@1.5 staccato@1.5"
    a = BT.score_file(_file(PIU_F + STACC_NOTE), "brahms", truth=_truth(marks))["items"]
    b = BT.score_file(_file(LONE_F + STACC_NOTE), "brahms", truth=_truth(marks))["items"]
    other = lambda its: sorted((i["kind"], i["sub"], i["verdict"]) for i in its if i["kind"] not in ("mark:dynamic", "mark:word"))
    assert other(a) == other(b)


def test_piu_f_is_a_dynamic_by_kind_and_sempre_piu_stays_a_word():
    assert BT.mark_kind("piu-f") == "dynamic" and BT.mark_kind("piu-p") == "dynamic" and BT.mark_kind("piu-ff") == "dynamic"
    assert BT.mark_kind("sempre-piu") == "word" and BT.mark_kind("piu-x") == "word" and BT.mark_kind("accent") == "accent"
