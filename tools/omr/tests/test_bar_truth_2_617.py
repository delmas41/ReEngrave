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
    assert [r[1] for r in _rows(two, "accent@1.5 accent@3", "accent")] == ["right", "right"]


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


# ───────────────────────── round 2: his hyphen is a space; `cre sc` is `cresc.` ─────────────────────────
# Real cases of the full-size Litolff written file (l2614/out4/fs057, plate litolff-fullsize): p7 `sempre piu` / `sempre più` / `sempre piu.`
# (Flute, Oboe, Clarinet, Bassoon bar 217; Violin x2 and Viola bar 218; the Violin/Viola ones sit in one direction with a `p`), p5 Viola bar 166
# `Cre sc.` (his `cresc.`), and a blue guessed `cresc`.

SEMPRE_PIU_P = ('<direction placement="below"><direction-type><words>sempre più</words></direction-type>'
                '<direction-type><dynamics><p /></dynamics></direction-type></direction>')          # Violin bar 218, as written
SEMPRE_PIU_F = SEMPRE_PIU_P.replace("<p />", "<f />")
BLUE_CRESC = ('<direction placement="below"><direction-type><words color="#1F6FEB">cresc</words></direction-type>'
              '<direction-type><other-direction>reengrave:guessed {"candidates":[{"value":"cresc"}]}</other-direction></direction-type></direction>')


def _word_rows(body, marks):
    return _rows(body + PLAIN_NOTE, marks, "word")


def test_his_hyphen_is_our_space_sempre_piu_Flute_217_Violin_218():
    for txt in ("sempre piu", "sempre più", "sempre piu.", "sempre p'iù", "Sempre-piu"):
        assert _word_rows(_word(txt), "sempre-piu") == [("sempre-piu #0", "right", "sempre-piu", "sempre-piu")], txt


def test_sempre_piu_beside_a_p_is_his_word_and_the_p_stays_its_own_dynamic_Violin_218():
    body = SEMPRE_PIU_P + PLAIN_NOTE
    assert _rows(body, "sempre-piu p@0", "word") == [("sempre-piu #0", "right", "sempre-piu", "sempre-piu")]
    assert _rows(body, "sempre-piu p@0", "dynamic") == [("p #0", "right", "p", "p")]


def test_a_word_of_other_letters_is_never_his_sempre_piu():
    for txt, got in (("sempre", "sempre"), ("piu", "piu"), ("sempre poco", "semprepoco"), ("sempre piu piu", "semprepiupiu")):
        rows = _word_rows(_word(txt), "sempre-piu")
        assert rows[0][1] == "wrong" and rows[0][2] == "sempre-piu" and rows[0][3] == got, (txt, rows)


def test_a_hyphen_joins_a_word_only_once_and_only_to_a_word_he_wrote():
    body = _word("sempre piu") + _word("sempre piu") + PLAIN_NOTE
    rows = _rows(body, "sempre-piu", "word")
    assert [r[:2] for r in rows] == [("extra semprepiu #0", "wrong"), ("sempre-piu #0", "right")]
    # nothing of his to join to: the file's word stands as it is written, and his word is unread-by-another-word, never joined
    assert _word_rows(_word("sempre piu"), "pesante") == [("pesante #0", "wrong", "pesante", "semprepiu")]


def test_sempre_piu_with_an_f_is_NOT_his_piu_f():
    # `sempre più` + `f` in one direction (the real Violin 218 pair with an f): the modifier is `piu` alone, so it is a word and a dynamic
    body = SEMPRE_PIU_F + PLAIN_NOTE
    assert _rows(body, "piu-f@0", "dynamic") == [("piu-f #0", "wrong", "piu-f", "f")]
    assert _rows(body, "sempre-piu f@0", "dynamic") == [("f #0", "right", "f", "f")]
    assert _rows(body, "sempre-piu f@0", "word") == [("sempre-piu #0", "right", "sempre-piu", "sempre-piu")]


def test_piu_f_is_still_decided_before_words_and_is_never_a_word_row():
    assert _rows(PIU_F + PLAIN_NOTE, "piu-f@1.5", "dynamic") == [("piu-f #0", "right", "piu-f", "piu-f")]
    assert _rows(PIU_F + PLAIN_NOTE, "piu-f@1.5", "word") == []
    assert BT.mark_kind("piu-f") == "dynamic" and BT.mark_kind("sempre-piu") == "word"


def test_a_blue_sempre_piu_keeps_its_blue_flag_on_his_row():
    body = ('<direction placement="below"><direction-type><words color="#1F6FEB">sempre piu</words></direction-type></direction>' + PLAIN_NOTE)
    its = BT.score_file(_file(body), "brahms", truth=_truth("sempre-piu"))["items"]
    w = [i for i in its if i["kind"] == "mark:word"]
    assert [(i["verdict"], i["flag"]) for i in w] == [("right", "blue")]


def test_cre_sc_is_his_cresc_Viola_bar_166():
    for txt in ("Cre sc.", "cresc", "'cresc.'", "cresc.", "CRESC."):
        assert _word_rows(_word(txt), "cresc.@0") == [("cresc. #0", "right", "cresc.", "cresc.")], txt


def test_a_blue_guessed_cresc_without_its_stop_is_his_cresc_and_stays_blue():
    its = BT.score_file(_file(BLUE_CRESC + PLAIN_NOTE), "brahms", truth=_truth("cresc.@0"))["items"]
    w = [i for i in its if i["kind"] == "mark:word"]
    assert [(i["verdict"], i["flag"]) for i in w] == [("right", "blue")]


def test_dim_with_a_space_is_his_dim_and_cresc_is_never_dim_or_another_word():
    assert _word_rows(_word("di m."), "dim.@0") == [("dim. #0", "right", "dim.", "dim.")]
    assert _word_rows(_word("cresc."), "dim.@0")[0][1] == "wrong"
    assert _word_rows(_word("dim."), "cresc.@0")[0][1] == "wrong"
    assert _word_rows(_word("cre sc."), "dim.@0")[0][1] == "wrong"
    assert _word_rows(_word("cres"), "cresc.@0")[0][1] == "wrong"          # `cres` is not `cresc`
    assert _word_rows(_word("pesante"), "cresc.@0")[0][1] == "wrong"


# ───────────────────── round 2b: an accent is right only on its own note (Sean 2026-12-22) ─────────────────────
# Brahms p4 Violin bar 66 / Viola 66: E5/4 D#5/8 F#5/4. with his `accent@1.5` (the F#5 dotted quarter); written at onsets 0 / 1 / 1.5 today.

QUARTER = NOTE.replace("<duration>6</duration>", "<duration>4</duration>").replace("<dot />", "")
EIGHTH = QUARTER.replace("<duration>4</duration>", "<duration>2</duration>").replace("<type>quarter</type>", "<type>eighth</type>")
ACC = '<notations><articulations><accent /></articulations></notations>'
STAC = '<notations><articulations><staccato /></articulations></notations>'


def _bar66(first="", second="", third=""):
    """The real bar's three notes (quarter at 0, eighth at 1, dotted quarter at 1.5), each with its own articulation."""
    return (QUARTER.replace("</note>", first + "</note>") + EIGHTH.replace("</note>", second + "</note>") +
            NOTE.replace("%s", "").replace("</note>", third + "</note>"))


def _acc(body, marks="accent@1.5"):
    return _rows(body, marks, "accent")


def test_an_accent_on_his_note_at_1_5_is_right_Violin_66_Viola_66():
    assert _acc(_bar66(third=ACC)) == [("accent #0", "right", "accent", "accent")]


def test_an_accent_on_the_wrong_note_of_the_right_bar_is_never_right():
    for body in (_bar66(first=ACC), _bar66(second=ACC)):        # the quarter at 0, the eighth at 1: a bar with his count of one accent
        assert _acc(body) == [("accent #0", "unread", "accent", ""), ("extra accent #0", "wrong", "none", "accent")]


def test_the_right_accent_and_a_stray_one_both_show():
    assert _acc(_bar66(first=ACC, third=ACC)) == [("accent #0", "right", "accent", "accent"), ("extra accent #0", "wrong", "none", "accent")]


def test_a_staccato_on_his_note_is_never_an_accent_and_an_accent_elsewhere_stays_wrong():
    assert _acc(_bar66(third=STAC)) == [("accent #0", "unread", "accent", "")]
    assert _acc(_bar66(first=ACC, third=STAC)) == [("accent #0", "unread", "accent", ""), ("extra accent #0", "wrong", "none", "accent")]


def test_an_accent_on_another_staff_is_never_his_accent():
    other = NOTE.replace("glyph/4/0/9/7/2", "glyph/4/0/8/7/2")           # the staff above: same cell, its own notes
    this_staff = QUARTER + EIGHTH + NOTE.replace("%s", "")
    other_staff = (QUARTER + EIGHTH + other.replace("%s", ACC))
    xml = ('<?xml version="1.0"?><score-partwise><part-list/>'
           '<part id="P1"><measure number="66"><attributes><divisions>4</divisions></attributes>%s</measure></part>'
           '<part id="P2"><measure number="66"><attributes><divisions>4</divisions></attributes>%s</measure></part></score-partwise>'
           % (this_staff.replace("%s", ""), other_staff.replace("%s", "")))
    its = BT.score_file(xml, "brahms", truth=_truth("accent@1.5"))["items"]
    assert [(i["sub"], i["verdict"]) for i in its if i["kind"] == "mark:accent"] == [("accent #0", "unread")]


def test_a_chord_accent_counts_at_the_chords_onset_Horn_74():
    second = NOTE.replace("%s", ACC).replace("<pitch>", "<chord /><pitch>", 1)
    assert _acc(QUARTER + EIGHTH + NOTE.replace("%s", ACC) + second) == [("accent #0", "right", "accent", "accent")]


# ───────────── round 3: a staccato is right only on its own note (Sean 2026-12-22: "attached to a specific note ... doesn't matter what pitch
# they are or how many heads are on the stem") -- the same bar 66 notes, and the real Brahms P1 bar 32 chord (D5 + B5 on one eighth, the B5 dotted) ─────────────

def _stac(body, marks="staccato@1.5"):
    return _rows(body, marks, "staccato")


def test_a_staccato_on_his_note_at_1_5_is_right():
    assert _stac(_bar66(third=STAC)) == [("staccato #0", "right", "staccato", "staccato")]


def test_a_staccato_on_the_wrong_note_of_the_right_bar_is_never_right():
    for body in (_bar66(first=STAC), _bar66(second=STAC)):      # same count (one), another note: his is unread AND ours is extra
        assert _stac(body) == [("extra staccato #0", "wrong", "none", "staccato"), ("staccato #0", "unread", "staccato", "")]


def test_the_right_staccato_and_a_stray_one_both_show():
    assert _stac(_bar66(first=STAC, third=STAC)) == [("extra staccato #0", "wrong", "none", "staccato"),
                                                     ("staccato #0", "right", "staccato", "staccato")]


def test_an_accent_is_never_a_staccato_and_a_staccato_never_an_accent():
    assert _stac(_bar66(third=ACC)) == [("staccato #0", "unread", "staccato", "")]
    assert _acc(_bar66(third=STAC)) == [("accent #0", "unread", "accent", "")]
    assert _rows(_bar66(third=ACC), "staccato@1.5", "accent") == [("extra accent #0", "wrong", "none", "accent")]      # his printed none: the extra shows


def test_a_staccato_on_another_staff_is_never_his_staccato():
    other = NOTE.replace("glyph/4/0/9/7/2", "glyph/4/0/8/7/2")           # the staff above: same cell, its own notes
    this_staff = QUARTER + EIGHTH + NOTE.replace("%s", "")
    other_staff = QUARTER + EIGHTH + other.replace("%s", STAC)
    xml = ('<?xml version="1.0"?><score-partwise><part-list/>'
           '<part id="P1"><measure number="66"><attributes><divisions>4</divisions></attributes>%s</measure></part>'
           '<part id="P2"><measure number="66"><attributes><divisions>4</divisions></attributes>%s</measure></part></score-partwise>'
           % (this_staff.replace("%s", ""), other_staff.replace("%s", "")))
    its = BT.score_file(xml, "brahms", truth=_truth("staccato@1.5"))["items"]
    assert [(i["sub"], i["verdict"]) for i in its if i["kind"] == "mark:staccato"] == [("staccato #0", "unread")]


def test_a_chord_with_a_dot_counts_once_whatever_its_heads_Brahms_P1_bar_32():
    eighth_d5 = EIGHTH.replace("F", "D").replace("<alter>1</alter>", "").replace("<accidental>sharp</accidental>", "")
    b5 = EIGHTH.replace("F", "B").replace("<alter>1</alter>", "").replace("<accidental>sharp</accidental>", "").replace("<pitch>", "<chord /><pitch>", 1)
    body = QUARTER + eighth_d5 + b5.replace("</note>", STAC + "</note>") + QUARTER      # the dot on ONE member of the chord at beat 1.0
    assert _stac(body, "staccato@1") == [("staccato #0", "right", "staccato", "staccato")]
    both = QUARTER + eighth_d5.replace("</note>", STAC + "</note>") + b5.replace("</note>", STAC + "</note>") + QUARTER
    assert _stac(both, "staccato@1") == [("staccato #0", "right", "staccato", "staccato")]        # two dotted heads, one mark, no extra


def test_two_dots_on_two_notes_count_twice_only_at_his_two_beats():
    assert [r[1] for r in _stac(_bar66(first=STAC, third=STAC), "staccato@0 staccato@1.5")] == ["right", "right"]
    assert _stac(_bar66(first=STAC, second=STAC), "staccato@0 staccato@1.5") == [
        ("extra staccato #0", "wrong", "none", "staccato"), ("staccato #0", "right", "staccato", "staccato"), ("staccato #1", "unread", "staccato", "")]


def test_his_staccato_with_no_beat_takes_any_written_one():
    assert _stac(_bar66(second=STAC), "staccato") == [("staccato #0", "right", "staccato", "staccato")]
    assert _stac(_bar66(), "staccato") == [("staccato #0", "unread", "staccato", "")]


def test_an_augmentation_dot_is_never_a_staccato():
    """The real dotted quarter F#5 (`<dot />`, no articulation) is the file's note at 1.5: his dot there is not written."""
    from xml.etree import ElementTree as ET
    m = ET.fromstring(_file(_bar66()).split("<part-list/>")[1].replace("<part id=\"P1\">", "").replace("</part>", "").replace("</score-partwise>", ""))
    assert BT.accent_onsets_of(m, 4, "staccato") == []
    assert _stac(_bar66()) == [("staccato #0", "unread", "staccato", "")]


# ───────────── a wedge is written `<staccatissimo/>` (2.131) and his truth has one kind for dot and wedge (Brahms p19 Flute 357, p25, 2026-12-28)
WEDGE = '<notations><articulations><staccatissimo /></articulations></notations>'


def test_a_written_wedge_on_his_note_is_his_staccato():
    assert _stac(_bar66(third=WEDGE)) == [("staccato #0", "right", "staccato", "staccato")]
    assert _rows(_bar66(third=WEDGE), "staccatissimo@1.5", "staccato")[0][1] == "right"


def test_a_written_wedge_on_the_wrong_note_is_wrong_and_never_an_accent():
    assert _stac(_bar66(first=WEDGE)) == [("extra staccato #0", "wrong", "none", "staccato"), ("staccato #0", "unread", "staccato", "")]
    assert _rows(_bar66(third=WEDGE), "accent@1.5", "accent") == [("accent #0", "unread", "accent", "")]

