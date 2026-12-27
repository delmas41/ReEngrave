"""ROADMAP 2.485 -- the bar-truth check says what Sean can SEE, and a hidden note keeps its time.

Two faults of 2.475's `bar_truth`, found by 2.482's trace:
  SEEN. A case was `plain` by the NOTE's own colour; Sean looks at every bar the file marks red, so a wrong note in such a bar is marked,
        not hidden. Every wrong or unwritten case is now hidden / in a marked bar / blue / red.
  TIME. `print-object="no"` notes and `<forward>` were skipped without their time, so the rest of that voice slid and scored as an extra
        note plus an unread one.
The CONTROLS are REAL bars of the 12-13 night export (`benchmarks/bar-truth-check-2026-12/real_cases/`, cut by `real_cases.py`; each bar's
own measure, copied verbatim), scored against Sean's answered bars. `check_case(BT, name)` is shared with
`benchmarks/bar-truth-check-2026-12/controls_2485.py`, which runs it against 2.475's module (origin/main) to show each control FAILS there.
"""
import pathlib
import xml.etree.ElementTree as ET

import pytest

from tools.omr.staged import bar_truth as BT

CASES = pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "bar-truth-check-2026-12" / "real_cases"

#: name -> (plate, page, the bar's places)
PLACES = {
    "brahms_flute_13": ("brahms", 1, [(0, 0, 5)]),
    "brahms_horn_8_second_staff": ("brahms", 1, [(0, 6, 0)]),
    "brahms_timpani_8": ("brahms", 1, [(0, 8, 0)]),
    "litolff_clarinets_22": ("litolff", 2, [(0, 2, 5)]),
    "litolff_bassoons_22": ("litolff", 2, [(0, 3, 5)]),
    "litolff_horns_18": ("litolff", 2, [(0, 4, 1)]),
    "litolff_horns_22": ("litolff", 2, [(0, 4, 5)]),
    "litolff_violin_ii_50": ("litolff", 3, [(0, 8, 1)]),
    "litolff_violin_i_35": ("litolff", 2, [(1, 7, 1)]),
    "brahms_bassoon_11": ("brahms", 1, [(0, 3, 3)]),
    "litolff_flutes_53_beside_marked_staves": ("litolff", 3, [(0, 0, 4), (0, 2, 4), (0, 3, 4)]),
    "litolff_bassoons_73_beside_a_marked_staff": ("litolff", 3, [(1, 2, 8), (1, 5, 8)]),
    "litolff_violin_ii_45_slash_right": ("litolff", 2, [(1, 8, 11)]),
    "litolff_cello_bass_54_slash_lost": ("litolff", 3, [(0, 10, 5)]),
    "litolff_viola_46_slash_note_unwritten": ("litolff", 2, [(1, 9, 12)]),
    "brahms_violin_8_grace_trill": ("brahms", 1, [(0, 9, 0)]),
    "brahms_flute_21_rehearsal": ("brahms", 1, [(1, 0, 6)]),
    "brahms_flute_9_blue_word": ("brahms", 1, [(0, 0, 1)]),
    "brahms_oboe_9_blue_word": ("brahms", 1, [(0, 1, 1)]),
}


def _items(mod, name, place=None):
    plate, page, places = PLACES[name]
    r = mod.score_file((CASES / (name + ".xml")).read_text(), plate, [page])
    want = [place] if place else places
    return [i for i in r["items"] if (i["system"], i["staff"], i["cell"]) in want]


def _one(items, kind, sub):
    got = [i for i in items if i["kind"] == kind and i["sub"] == sub]
    return got[0] if got else None


def _clean(items, kinds=("pitch", "value", "rest", "extra")):
    return [i for i in items if i["kind"] in kinds and i["verdict"] != "right"]


def check_case(mod, name):
    """The failures of one real control against the module `mod` (empty = the control passes). Reads `seen` where it needs it, so a module
    without the split fails the SEEN controls."""
    items = _items(mod, name)
    f = []
    if name == "brahms_flute_13":                      # a hidden note: the voice after it is not extra + unread
        f += ["%s %s %s" % (i["kind"], i["sub"], i["verdict"]) for i in _clean(items)]
    elif name == "brahms_horn_8_second_staff":         # voice 2 starts after a <forward> that stands for three unprinted rests
        for sub in ("beat 3 C4", "beat 3.5 G4", "beat 4 A4", "beat 3.5 B4"):
            i = _one(items, "pitch", sub)
            if not i or i["verdict"] != "right":
                f.append("pitch %s is not right: %s" % (sub, i and i["verdict"]))
    elif name == "brahms_timpani_8":                   # a forward is a GAP (the unread head): the note after it is not credited to the gap
        i = _one(items, "pitch", "beat 3 C3")
        if not i or i["verdict"] != "unread":
            f.append("beat 3 C3 should be unread (the gap), is %s" % (i and i["verdict"]))
        i = _one(items, "pitch", "beat 3.5 C3")
        if not i or i["verdict"] != "right":
            f.append("beat 3.5 C3 should be right")
    elif name in ("litolff_clarinets_22", "litolff_bassoons_22", "litolff_horns_18", "litolff_horns_22", "litolff_violin_ii_50"):
        f += ["%s %s %s" % (i["kind"], i["sub"], i["verdict"]) for i in _clean(items)]
    elif name == "litolff_violin_i_35":                # a forward first: the head after it is the second beat, not the first
        # Sean 2026-12-26 18:08 (DECISIONS): the three B's are B NATURAL, so the export's B-flats at 0.5 and 1 are wrong
        # pitches now; the control is the TIME -- each head scored at its own beat, the forward's beat unread.
        for kind, sub, want in (("pitch", "beat 0 B4", "unread"), ("pitch", "beat 0.5 B4", "wrong"), ("pitch", "beat 1 B4", "wrong"),
                                ("pitch", "beat 1.5 D5", "right"), ("value", "beat 0.5 B4", "right"), ("value", "beat 1 B4", "right")):
            i = _one(items, kind, sub)
            if not i or i["verdict"] != want:
                f.append("pitch %s should be %s, is %s" % (sub, want, i and i["verdict"]))
    elif name == "brahms_bassoon_11":                  # extras in a bar marked red: marked, never hidden
        ex = [i for i in items if i["kind"] == "extra"]
        if not ex:
            f.append("no extras: the control has nothing to say")
        f += ["extra %s is %s, not marked" % (i["sub"], i.get("seen")) for i in ex if i.get("seen") != "marked"]
        if not any("does not add up" in m for i in ex for m in i.get("bar_marks", [])):
            f.append("the bar's 'does not add up' mark was not read")
    elif name == "litolff_flutes_53_beside_marked_staves":
        mine = [i for i in items if i["staff"] == 0]
        ex = [i for i in mine if i["kind"] == "extra"]
        if len(ex) != 1 or ex[0].get("seen") != "hidden":
            f.append("Flutes bar 53's extra should be HIDDEN: %s" % [(i["sub"], i.get("seen")) for i in ex])
        f += ["Flutes bar 53 %s %s is %s, not hidden" % (i["kind"], i["sub"], i.get("seen")) for i in mine
              if i["verdict"] != "right" and i.get("seen") != "hidden"]
        other = [i for i in items if i["staff"] != 0 and i["verdict"] != "right"]
        if not other or any(i.get("seen") != "marked" for i in other):      # the neighbours' red marks are really read (the control can fail)
            f.append("the marked staves beside it are not read as marked")
    elif name == "litolff_bassoons_73_beside_a_marked_staff":
        mine = [i for i in items if i["staff"] == 2]
        ex = [i for i in mine if i["kind"] == "extra"]
        if len(ex) != 1 or ex[0].get("seen") != "hidden":
            f.append("Bassoons bar 73's extra should be HIDDEN: %s" % [(i["sub"], i.get("seen")) for i in ex])
    elif name == "litolff_violin_ii_45_slash_right":   # `<tremolo type="single">1` on both heads of the chord: Sean's one slash is right
        sl = [i for i in items if i["kind"] == "slash"]
        f += ["slash %s is %s" % (i["sub"], i["verdict"]) for i in sl if i["verdict"] != "right"]
        if len(sl) != 2:
            f.append("expected two slash items, got %d" % len(sl))
    elif name == "litolff_cello_bass_54_slash_lost":   # the note is right, the slash was not written: unread, never right
        i, n = _one(items, "slash", "beat 0 C3"), _one(items, "pitch", "beat 0 C3")
        if not n or n["verdict"] != "right" or not i or i["verdict"] != "unread":
            f.append("pitch %s, slash %s" % (n and n["verdict"], i and i["verdict"]))
    elif name == "litolff_viola_46_slash_note_unwritten":   # one head right with its slash, the other head not written at all
        a, b = _one(items, "slash", "beat 0 C3"), _one(items, "slash", "beat 0 Eb3")
        n = _one(items, "pitch", "beat 0 Eb3")
        if not a or a["verdict"] != "right" or not b or b["verdict"] != "unread" or not n or n["verdict"] != "unread":
            f.append("C3 slash %s, Eb3 slash %s, Eb3 pitch %s" % (a and a["verdict"], b and b["verdict"], n and n["verdict"]))
    elif name == "brahms_violin_8_grace_trill":        # grace notes: no reader, counted as grace notes, not words; the trill: WRITTEN, so right (2.507 round 3)
        kinds = sorted((i["kind"], i["sub"], i["verdict"]) for i in items if i["kind"].startswith("mark:")
                       and i["sub"].split()[0] in ("grace-en5", "grace-f5", "tr"))
        if kinds != [("mark:grace", "grace-en5 #0", "unread"), ("mark:grace", "grace-f5 #0", "unread"), ("mark:trill", "tr #0", "right")]:
            f.append("kinds %s" % kinds)
    elif name == "brahms_flute_21_rehearsal":
        i = _one(items, "mark:rehearsal", "rehearsal-A #0")
        if not i or i["verdict"] != "unread":
            f.append("rehearsal-A is not its own kind: %s" % [x["kind"] for x in items if "rehearsal" in x["sub"]])
    elif name in ("brahms_flute_9_blue_word", "brahms_oboe_9_blue_word"):   # a BLUE guess the program wrote is blue, never plain / hidden (2.617: the word is named without its space, `apizz`)
        ex = [i for i in items if i["kind"] == "mark:word" and i["sub"].startswith("extra apizz")]
        if len(ex) != 1 or ex[0]["flag"] != "blue" or ex[0].get("seen") != "blue":
            f.append("the guessed 'a pizz' is %s" % [(i["flag"], i.get("seen")) for i in ex])
    return f


@pytest.mark.parametrize("name", sorted(PLACES))
def test_real_case(name):
    assert check_case(BT, name) == []


# ───────────────────────────── mechanics (synthetic: what a real bar cannot isolate) ─────────────────────────────

def _n(step, octave, typ="eighth", dur=2, voice="1", extra="", cell=0):
    return ('<note rg="glyph/2/0/0/%d/1"%s><pitch><step>%s</step><octave>%d</octave></pitch><duration>%d</duration><voice>%s</voice>'
            '<type>%s</type></note>' % (cell, extra, step, octave, dur, voice, typ))


def _bar(body, marks=""):
    return ('<?xml version="1.0"?><score-partwise><part-list/><part id="P1"><measure number="1"><attributes><divisions>4</divisions></attributes>'
            + body + marks + "</measure></part></score-partwise>")


def _truth(events):
    return {("litolff", 2): [dict(place=dict(system=0, staff=0, cell=0, bar="1", staff_name="Flutes", cell_box_page_px=[0, 0, 1, 1]),
                                   events=events, marks=None, kinds_complete=["notes", "rests"])]}


RED_WORDS = '<direction><direction-type><words color="#D00000">does not add up: should hold 1, counted 2 (quarters)</words></direction-type></direction>'


def _score(xml, events):
    return BT.score_file(xml, "litolff", truth=_truth(events))["items"]


def test_an_invisible_note_keeps_its_time():
    hidden = _n("A", 4, extra=' print-object="no"')
    xml = _bar(hidden + _n("C", 5) + _n("D", 5))
    its = _score(xml, "s/8 C5/8 D5/8")                  # Sean's spacer `s`: the voice holds the time and prints nothing
    assert all(i["verdict"] == "right" for i in its if i["kind"] in ("pitch", "value"))
    assert not [i for i in its if i["kind"] == "extra"]
    assert not [i for i in its if i["kind"] == "pitch" and "A4" in i["got"]]      # never scored as a written note


def test_a_forward_keeps_its_time_and_is_never_a_note():
    xml = _bar('<forward><duration>2</duration><voice>1</voice></forward>' + _n("C", 5) + _n("D", 5))
    its = _score(xml, "s/8 C5/8 D5/8")
    assert all(i["verdict"] == "right" for i in its if i["kind"] in ("pitch", "value"))
    assert not [i for i in its if i["kind"] == "extra"]


def test_a_forward_is_a_gap_not_credited_to_the_note_after_it():
    xml = _bar('<forward><duration>2</duration><voice>1</voice></forward>' + _n("C", 5) + _n("D", 5))
    its = _score(xml, "B4/8 C5/8 D5/8")                 # the head at beat 0 was not read: the gap is where it stood
    got = {i["sub"]: i["verdict"] for i in its if i["kind"] == "pitch"}
    assert got == {"beat 0 B4": "unread", "beat 0.5 C5": "right", "beat 1 D5": "right"}


def test_an_invisible_chord_head_adds_no_time():
    xml = _bar(_n("A", 4, extra=' print-object="no"') + '<note print-object="no"><chord/><pitch><step>C</step><octave>5</octave></pitch><duration>2</duration>'
               '<voice>1</voice><type>eighth</type></note>' + _n("D", 5))
    its = _score(xml, "s/8 D5/8")
    assert all(i["verdict"] == "right" for i in its if i["kind"] in ("pitch", "value"))


def test_divisions_come_from_the_part_not_only_the_bar():
    # the second measure has no <attributes>: its forward is timed by the part's divisions
    m1 = '<measure number="1"><attributes><divisions>4</divisions></attributes>' + _n("C", 5, typ="whole", dur=16) + "</measure>"
    m2 = '<measure number="2"><forward><duration>2</duration><voice>1</voice></forward>' + _n("C", 5, cell=1) + _n("D", 5, cell=1) + "</measure>"
    w = BT.read_written('<?xml version="1.0"?><score-partwise><part-list/><part id="P1">' + m1 + m2 + "</part></score-partwise>")
    v = w.bars[(2, 0, 0, 1)]["voices"][0]
    assert [round(t, 2) for t in BT.onsets(v)] == [0.0, 0.5, 1.0]


def test_seen_priority_the_notes_own_colour_first_then_the_bars_mark_else_hidden():
    assert BT.seen_of("wrong", "red", ["x"]) == "red"
    assert BT.seen_of("wrong", "blue", ["x"]) == "blue"
    assert BT.seen_of("wrong", "plain", ["x"]) == "marked"
    assert BT.seen_of("wrong", "plain", []) == "hidden"
    assert BT.seen_of("unread", None, []) == "hidden" and BT.seen_of("unread", None, ["x"]) == "marked"
    assert BT.seen_of("right", "plain", ["x"]) is None


def test_a_wrong_plain_note_is_marked_only_by_a_red_mark_in_its_own_bar():
    wrong = _n("D", 5) + _n("D", 5)
    in_red = _score(_bar(wrong, RED_WORDS), "C5/8 D5/8")
    bare = _score(_bar(wrong), "C5/8 D5/8")
    assert [i["seen"] for i in in_red if i["kind"] == "pitch" and i["verdict"] == "wrong"] == ["marked"]
    assert [i["seen"] for i in bare if i["kind"] == "pitch" and i["verdict"] == "wrong"] == ["hidden"]
    assert [i["flag"] for i in in_red if i["kind"] == "pitch" and i["verdict"] == "wrong"] == ["plain"]      # the old field is kept beside it
    # a red mark in ANOTHER part's bar (same page, same place column) does not mark this bar
    other = ('<part id="P2"><measure number="1"><attributes><divisions>4</divisions></attributes>'
             '<note rg="glyph/2/0/1/0/1"><pitch><step>C</step><octave>5</octave></pitch><duration>2</duration><voice>1</voice><type>eighth</type></note>'
             + RED_WORDS + "</measure></part>")
    two = _bar(wrong).replace("</score-partwise>", other + "</score-partwise>")
    its = _score(two, "C5/8 D5/8")
    assert [i["seen"] for i in its if i["kind"] == "pitch" and i["verdict"] == "wrong"] == ["hidden"]


def test_every_way_the_exporter_marks_a_bar_red_is_read():
    for words in ("unread", "unread note", "clef?", "key?", "arc: tie or slur unread", "does not add up: should hold 2, counted 3 (quarters)"):
        m = ET.fromstring('<measure><direction><direction-type><words color="#D00000">%s</words></direction-type></direction></measure>' % words)
        assert BT.red_marks_of(m) == [words]
    br = ET.fromstring('<measure><direction><direction-type><bracket type="start" color="#D00000"/></direction-type></direction></measure>')
    assert BT.red_marks_of(br) == ["bracket"]
    blue = ET.fromstring('<measure><direction><direction-type><words color="#1F6FEB">p?</words></direction-type></direction></measure>')
    assert BT.red_marks_of(blue) == []                  # a blue (guessed) word is not a red bar mark
    plain = ET.fromstring('<measure><direction><direction-type><words>dolce</words></direction-type></direction></measure>')
    assert BT.red_marks_of(plain) == []


def test_the_gate_splits_right_to_wrong_hidden_first_and_still_fails():
    good = _bar(_n("C", 5) + _n("D", 5))
    bad = _bar(_n("C", 5) + _n("E", 5))
    bad_red = _bar(_n("C", 5) + _n("E", 5), RED_WORDS)
    t = _truth("C5/8 D5/8")
    for off, on, key, word in ((good, bad, "HIDDEN", "1 HIDDEN, 0 in a marked bar"), (good, bad_red, "marked", "0 HIDDEN, 1 in a marked bar")):
        res = BT.compare_files(off, on, "litolff", truth=t)
        c = res["counts"]["pitch"]
        assert c["right->wrong"] == 1 and c["right->wrong@" + ("hidden" if key == "HIDDEN" else "marked")] == 1 and c["right->wrong:plain"] == 1
        line = BT.verdict_line(res)
        assert line.startswith("BAR TRUTH CHECK FAILS") and word in line
        assert res["rows"][0]["seen"] == ("hidden" if key == "HIDDEN" else "marked")
    # the swapped arms: wrong->right keeps its split
    res = BT.compare_files(bad_red, good, "litolff", truth=t)
    assert res["counts"]["pitch"]["wrong->right"] == 1 and res["counts"]["pitch"]["wrong->right@marked"] == 1


def test_bad_rows_list_the_hidden_ones_first():
    rows = [dict(move="right->wrong", kind="pitch", page=2, where="A bar 1", sub="beat 0 C5", truth="C5", off="C5", on="D5", flag="plain", seen=s,
                 bar_marks=["x"] if s == "marked" else []) for s in ("marked", "blue", "hidden")]
    out = BT.bad_rows(dict(rows=rows))
    assert "HIDDEN" in out[0] and "in a marked bar" in out[1] and "blue" in out[2]


def test_score_prints_hidden_first_per_kind(tmp_path, capsys):
    p = tmp_path / "f.musicxml"
    p.write_text(_bar(_n("C", 5) + _n("E", 5), RED_WORDS))
    BT.score_file(p.read_text(), "litolff", truth=_truth("C5/8 D5/8"))
    t = BT.tally(BT.score_file(p.read_text(), "litolff", truth=_truth("C5/8 D5/8"))["items"])
    assert t["pitch"]["wrong"] == 1 and t["pitch"]["wrong@marked"] == 1 and "wrong@hidden" not in t["pitch"] and t["pitch"]["wrong_plain"] == 1
    assert BT._split_text(t["pitch"], "wrong") == "in a marked bar 1"


def test_compare_with_symbols_renders_when_some_naturals_are_on_pages_the_arm_does_not_hold():
    """A lane arm that holds only some pages (Brahms p4, p5, p12 here; Sean's naturals also stand on p19) leaves `not_covered` as the tiles'
    INTEGER ids; joining them as strings crashed `render` and the lane-report line. The hosts are the real night's notes at his tiles 4/5/12."""
    import json
    hosts = json.loads((CASES / "naturals_hosts_brahms_pages_4_5_12.json").read_text())
    nat = BT.compare_naturals(hosts["base"], hosts["tag"], "brahms")
    assert nat["not_covered"] and all(isinstance(t, int) for t in nat["not_covered"])
    res = dict(plate="brahms", pages_truth=[1], pages_both=[1], pages_not_both=[], answered_bars={"1": 0}, counts={}, rows=[])
    text = BT.render(res, nat)
    assert "not seen: tile" in text
    assert "not in this run's pages: tile" in "\n".join(BT.lines_for_report(dict(res, naturals=nat, off=dict(), on=dict())))


def test_a_slash_of_two_strokes_against_one_is_wrong_not_right():
    """Sean's `/8*` is one stroke. The real night export has no truth slash written with another count, so this is the one mechanic a real bar
    cannot show: the stroke count is part of the mark."""
    def bar(strokes):
        trem = '<notations><ornaments><tremolo type="single">%d</tremolo></ornaments></notations>' % strokes if strokes else ""
        n = ('<note rg="glyph/2/0/0/0/1"><pitch><step>C</step><octave>5</octave></pitch><duration>8</duration><voice>1</voice>'
             '<type>half</type>%s</note>' % trem)
        return _bar(n)
    for written, want in ((1, "right"), (2, "wrong"), (0, "unread")):
        its = _score(bar(written), "C5/2*")
        sl = [i for i in its if i["kind"] == "slash"]
        assert [i["verdict"] for i in sl] == [want]
    assert [i["got"] for i in _score(bar(2), "C5/2*") if i["kind"] == "slash"] == ["2 strokes"]
    # a two-note tremolo (start/stop) is not a single-note slash
    n = ('<note rg="glyph/2/0/0/0/1"><pitch><step>C</step><octave>5</octave></pitch><duration>8</duration><voice>1</voice><type>half</type>'
         '<notations><ornaments><tremolo type="start">2</tremolo></ornaments></notations></note>')
    assert [i["verdict"] for i in _score(_bar(n), "C5/2*") if i["kind"] == "slash"] == ["unread"]


def test_a_blue_word_is_blue_for_every_mark_kind_that_can_be_blue_and_a_plain_one_is_not():
    def bar(word, color):
        d = '<direction><direction-type><words%s>%s</words></direction-type></direction>' % (' color="%s"' % color if color else "", word)
        return _bar(_n("C", 5) + d)
    truth = {("litolff", 2): [dict(place=dict(system=0, staff=0, cell=0, bar="1", staff_name="Flutes", cell_box_page_px=[0, 0, 1, 1]),
                                   events="C5/8", marks="", kinds_complete=["notes", "marks"])]}
    for color, flag in (("#1F6FEB", "blue"), (None, "plain")):
        its = BT.score_file(bar("pizz.", color), "litolff", truth=truth)["items"]
        assert [(i["flag"], i["seen"]) for i in its if i["kind"] == "mark:word"] == [(flag, "blue" if flag == "blue" else "hidden")]
    # an unnamed blue dynamic is still read as blue
    its = BT.score_file(bar("dyn.", "#1F6FEB"), "litolff", truth=truth)["items"]
    assert [i["flag"] for i in its if i["kind"] == "mark:dynamic"] == ["blue"]


def test_grace_notes_trills_and_rehearsal_letters_are_their_own_kinds_and_the_solo_one_stays_a_word():
    assert [BT.mark_kind(k) for k in ("grace-F5", "grace-en4", "tr", "rehearsal-A", "1.", "pizz", "espr.")] == [
        "grace", "grace", "trill", "rehearsal", "word", "word", "word"]
    assert {"grace", "trill", "rehearsal"} <= set(BT.MARK_KINDS)
