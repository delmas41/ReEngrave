"""ROADMAP 2.656 round 2 -- the account of every layer, WIRED INTO THE READ. Every test is built from REAL rows: the four Novello bars of
round 1 (imslp405841 pp 4, 5; the saved 2026-12-22 gather read through all five layers), with what the exporter FILED of them while it wrote
(`mark_ends.Filing`) and each bar's own lines, with the stamps on and as the file holds them. `fixtures/layers_2_656_r2.json.gz`; nothing in
it is drawn by hand. The byte-identical proof of the written file is the lane's page reads, not this file."""
import copy
import gzip
import importlib
import json
import pathlib

import pytest

from tools.omr.staged import adjudicate as A
from tools.omr.staged import layers as L
from tools.omr.staged import mark_ends as ME
from tools.omr.staged import trace as T

FIX = pathlib.Path(__file__).parent / "fixtures" / "layers_2_656_r2.json.gz"
OLD = pathlib.Path(__file__).parent / "fixtures" / "layers_2_656.json.gz"
E = L.EVENTS["EXPORT"]


@pytest.fixture(scope="module")
def doc():
    with gzip.open(FIX, "rt") as fh:
        return json.load(fh)


@pytest.fixture(scope="module")
def acct(doc):
    return L.build(doc["rows"], filing=doc["filing"])


def _things(a):
    return {t["k"]: t for t in a["things"]}


# ───────────── the exporter's stamps: on while a bar is written, off before the bar is closed ─────────────

def test_each_real_bar_closes_to_the_files_own_lines_and_files_its_notes(doc):
    for key, b in doc["bars"].items():
        lines = list(b["lines"])
        assert any(' rf="' in ln for ln in lines), key
        F = ME.Filing()
        F.close_bar(key, lines, 0, b["placed"], b["part"], b["doubled"])
        assert lines == b["file"], key                                  # the stamps are gone and nothing else moved
        assert not any(' rf="' in ln for ln in lines)
        assert F.notes == {k: v for k, v in doc["filing"]["notes"].items() if v["bar"] == key}
        assert F.bars[key] == doc["filing"]["bars"][key]
        assert set(F.held) == set(b["placed"]) and set(F.held.values()) == {key}
        assert F.check_against("\n".join(['    <measure number="1">'] + lines)) == {}
        assert F.problems == {}


def test_the_stamps_are_put_on_exactly_as_the_read_put_them(doc):
    b = doc["bars"]["4/0/4/6"]
    glyphs = [(ME._STAMP.search(ln) or [None, None])[1] for ln in b["lines"] if ME._NOTE_OPEN.match(ln)]
    out = list(b["file"])
    assert ME.stamp_notes(out, glyphs) is True and out == b["lines"]
    assert ME.strip("\n".join(out)) == "\n".join(b["file"])
    # the control: marks and notes that do not line up are refused -- nothing is stamped, nothing is guessed
    out = list(b["file"])
    assert ME.stamp_notes(out, glyphs[:-1]) is False and out == b["file"]


def test_the_control_fails_when_the_file_holds_what_no_bar_filed(doc):
    """THE CONTROL THAT MUST BE ABLE TO FAIL: the filing is the file's own account only while every note, bar and red mark of the file was
    filed by the bar that wrote it."""
    key, b = "4/0/4/0", doc["bars"]["4/0/4/0"]
    lines = list(b["lines"])
    F = ME.Filing()
    F.close_bar(key, lines, 0, b["placed"], b["part"], b["doubled"])
    whole = "\n".join(['    <measure number="1">'] + lines)
    assert F.check_against(whole) == {}
    note = next(ln for ln in lines if ME._NOTE_OPEN.match(ln))
    assert F.check_against(whole + "\n" + note) == {"notes_in_the_file_not_all_filed": 1}
    assert F.check_against(whole + '\n    <measure number="2">') == {"bars_in_the_file_not_all_filed": 1}
    red = '<direction><direction-type><words color="%s">unread note</words></direction-type></direction>' % ME.RED
    assert F.check_against(whole + "\n" + red) == {"red_marks_in_the_file_not_all_filed": 1}
    # a bar outside any staff (a part not printed on a system) is filed by the function that wrote it, and then the control holds again
    F.bar_outside("_pad_tacet_span", 4, 0, "a whole-bar rest: the part is not printed on this system", [note], 0)
    assert F.check_against(whole + '\n    <measure number="2">\n' + note) == {}


def test_a_stamp_on_a_line_that_is_not_a_note_is_taken_off_and_said(doc):
    b = doc["bars"]["5/0/4/0"]
    lines = list(b["lines"]) + ['      <direction rf="glyph/9/9/9/9/9"/>']
    F = ME.Filing()
    F.close_bar("5/0/4/0", lines, 0, b["placed"], b["part"], False)
    assert lines == b["file"] + ["      <direction/>"]
    assert F.problems == {"stamp_on_a_line_that_is_not_a_note": 1}


def test_a_render_that_is_thrown_away_files_nothing(doc):
    b = doc["bars"]["5/0/3/2"]
    F = ME.Filing()
    F.paused += 1
    assert F.stamping() is False
    lines = list(b["lines"])
    F.close_bar("5/0/3/2", lines, 0, b["placed"], b["part"], False)
    F.mark("glyph/5/0/3/2/1", ME.REFUSED, "x", "y")
    F.decision("rule", "cell/5/0/3/2", "v")
    assert F.bars == {} and F.notes == {} and F.marks == {} and F.decisions == [] and F.held == {}
    assert lines == b["file"]               # and still never leaves a stamp in the lines


# ───────────── the wired account: every mark's end is the filed one ─────────────

def test_every_mark_ends_once_by_a_named_layer_and_nothing_is_left_unsaid(acct):
    c = L.counts([acct])
    assert c["marks"] == len(acct["things"]) > 50
    assert all(ch["ok"] for ch in c["checks"]), c["checks"]
    ends = {t["end"] for t in acct["things"]}
    assert ends <= set(E)
    assert E[7] not in ends and E[9] not in ends            # 'nothing says so' and 'end not known' are not ends of a wired read of these bars
    for want in (E[0], E[1], E[2], E[4], E[5], E[6], E[8], E[10]):
        assert want in ends, want
    for t in acct["things"]:
        assert t["eb"], t["k"]                              # every end names who filed it
        assert isinstance(t["said"], bool)
    assert acct["kept"]["filing"] is True and acct["format"] == L.FORMAT == 2


def test_a_reason_is_the_one_the_code_had_and_names_the_layer_that_knew(acct):
    th = _things(acct)
    t = th["glyph/4/0/4/0/17"]          # a head ADJUDICATE refused as too narrow; EXPORT dropped it on that refusal; its bar is red
    assert t["end"] == E[5] and "not_a_notehead:too_narrow" in t["why"]
    assert t["eb"] == "EXPORT: _place_notes, on ADJUDICATE: adjudicate_notehead_is_not_a_notehead" and t["said"] is True
    t = th["glyph/4/0/4/0/11"]          # a reason only the exporter has (no record row carries it): filed by the exporter alone
    assert "chord_value_undecided" in t["why"] and t["eb"] == "EXPORT: _place_notes"
    t = th["glyph/5/0/3/2/3"]           # a sign whose note ADJUDICATE left open: not written, the file silent at its bar -- said as that
    assert t["end"] == E[10] and t["why"] == "accidental_owner_ambiguous_height" and t["said"] is False
    assert t["eb"].endswith("on ADJUDICATE: adjudicate_accidental_owner")
    t = th["glyph/5/0/4/0/10"]          # a dot that lengthens its note: part of that note, which is written blue
    assert t["end"] == E[6] and t["why"].startswith("augmentation") and t["why"].endswith("a blue note")
    curves = [t for t in acct["things"] if "arc" in t]
    assert {t["end"] for t in curves} >= {E[6], E[10]}
    open_ = next(t for t in curves if t["end"] == E[10])
    assert open_["why"].startswith("page_arc_abstained:") and "adjudicate_page_arc_binding" in open_["eb"]


def test_a_mark_nobody_speaks_of_is_no_reason_on_record_and_counted(doc, acct):
    """THE CONTROL: take the exporter's rows of one real refused sign away, and its end is not guessed from anything else -- it is 'no reason
    on record', it is counted, and no other mark moves."""
    victim = "glyph/5/0/3/2/3"
    f = copy.deepcopy(doc["filing"])
    del f["marks"][victim]
    rows = copy.deepcopy(doc["rows"])
    rows["verdicts"] = [v for v in rows["verdicts"] if not (v["subject"] == victim and v["quantity"] == "accidental_owner")]
    rows["consulted"].pop(victim, None)
    b = L.build(rows, filing=f)
    t = _things(b)[victim]
    assert t["end"] == E[11] and t["eb"] == "none" and "no layer says what became of it" in t["why"]
    moved = [x["k"] for x in b["things"] if x["k"] != victim and x["end"] != _things(acct)[x["k"]]["end"]]
    assert moved == []
    left = L.left_table([b])
    assert [r[4] for r in left if r[0] == E[11]] == [1]
    assert "NO REASON ON RECORD 1" in L.render_left([b])


def test_a_note_the_file_does_not_hold_is_never_called_written(doc, acct):
    """THE CONTROL: a real written note whose `<note>` no bar filed is not 'written' -- it is said to be placed and missing."""
    victim = next(t["k"] for t in acct["things"] if t["end"] == E[0] and t["kind"] == "note")
    f = copy.deepcopy(doc["filing"])
    del f["notes"][victim]
    t = _things(L.build(doc["rows"], filing=f))[victim]
    assert t["end"] in (E[5], E[11]) and "no note of the file carries it" in t["why"] or "not in the file" in t["why"]


def test_with_no_filing_and_no_file_every_end_is_not_known(doc):
    """A fallback never turns 'cannot tell' into an answer: an account built with neither the exporter's filing nor a written file."""
    a = L.build(doc["rows"])
    assert {t["end"] for t in a["things"]} == {E[9]}
    assert "end not known %d" % len(a["things"]) in L.render_left([a])


def test_every_field_of_a_row_says_ink_box_or_record(acct):
    said = {w.strip() for key in L.SAYS for w in key.split("/")} | {"s", "g", "gd", "cons", "ink", "end", "why", "eb"}
    for t in acct["things"]:
        assert set(t) <= said | {"k", "arc", "witness_of"}, sorted(set(t) - said)
    for key in ("k", "arc / witness_of"):
        assert key in L.SAYS
    for words in L.SAYS.values():
        assert words.split(" ")[0] in ("box", "ink", "record", "file"), words
    # a decision says ink or box only where its own reason word does; elsewhere it is left unsaid, never called ink
    srcs = {(st["q"], st["why"]): st.get("src") for t in acct["things"] for st in t["s"]}
    assert set(v for v in srcs.values() if v) <= {"ink", "box", "both-box-decides"}
    assert L.src_of("glyph_owner", "ladder") == "ink" and L.src_of("glyph_owner", "distance") == "box"
    assert L.src_of("glyph_owner", "a_reason_nobody_classed") is None and L.src_of("no_such_quantity", "x") is None


def test_the_exporters_own_decisions_are_rows_of_the_account(acct, doc):
    dec = acct["export"]["decisions"]
    assert dec == doc["filing"]["decisions"] and len(dec) >= 5
    rules = {d[0] for d in dec}
    assert "_part_xml" in rules                                 # a clef and a key written at a bar
    assert {"marks", "rows", "notes_in_the_file", "decisions", "problems", "notes_filed"} <= set(doc["summary_whole_read"])
    # the whole read's control: every note, bar and red mark of the file is among the rows; the ONE thing it found is in the file itself --
    # four bars with no note where the old empty-bar writer put a marking's internal payload in as the text of a dynamic (reported, not fixed here)
    assert doc["summary_whole_read"]["problems"] == {"the_file_holds_an_internal_payload_as_the_text_of_a_dynamic": 4}
    whole = doc["summary_whole_read"]["decisions"]              # the whole read: each of EXPORT's own decisions has rows, by the function that made it
    for rule in ("_lone_whole_rest_is_the_bar", "_place_found_whole_rests", "_bar_holds_out", "_partial_bar_plan", "_measure_xml",
                 "_rests_to_the_silent_voice", "_unison_copy_lines", "_place_slash_tremolos"):
        assert whole.get(rule, 0) > 0, rule


# ───────────── the reconcile passes are ADJUDICATE's own, registered ─────────────

def test_the_reconcile_passes_are_registered_and_exist():
    names = set(A.reconcile_deciders())
    assert {"reconcile_group_owners", "reconcile_dot_owners", "reconcile_unjoined_dots"} <= names
    for quantity, (module, fn) in A.RECONCILE_AFTER.items():
        mod = importlib.import_module("tools.omr.staged.adjudicators." + module)
        assert callable(getattr(mod, fn)), (quantity, module, fn)
        assert quantity in A.ORDER, quantity                     # each runs after a quantity ADJUDICATE really decides
        assert L.stage_of(fn) == "ADJUDICATE"
    assert names <= T.deciders_by_stage()["ADJUDICATE"]


def test_every_decider_of_the_real_rows_belongs_to_a_layer(acct):
    assert L.counts([acct])["unattributed_deciders"] == {}


# ───────────── what moved, what is left ─────────────

def test_what_moved_is_one_line_and_names_the_layer_and_the_kind(doc, acct):
    n = len(acct["things"])
    assert L.moved_line(L.compare(acct, acct), "nov").startswith("nov: boxes and ink marks: %d paired, %d the same" % (n, n))
    rows = copy.deepcopy(doc["rows"])
    v = next(v for v in rows["verdicts"] if v["quantity"] == "duration" and v["outcome"] == "decided" and v["subject"].startswith("glyph/"))
    v["outcome"], v["value"], v["reason"] = "abstained", None, "a_test_took_the_answer_away"
    f = copy.deepcopy(doc["filing"])
    victim = "glyph/5/0/3/2/3"
    f["marks"][victim] = [[ME.GIVEN, "sign printed on its note (natural)", "_place_notes", next(iter(f["notes"]))]]
    line = L.moved_line(L.compare(acct, L.build(rows, filing=f)), "nov")
    assert "\n" not in line
    assert "ADJUDICATE 1 answers (%s 1)" % L.kind_of_class(next(t["cls"] for t in acct["things"] if t["k"] == v["subject"])) in line
    # the sign now given to a note, and the second box that stands on the same place as it (a box test, said as one) -- nothing else
    assert "EXPORT 2 ends (sign (sharp, flat, natural): reason filed>elsewhere 1, reason filed>on a note 1)" in line
    assert "EVALUATE 0" in line and "INFER 0" in line


def test_what_is_left_groups_by_end_reason_and_who_filed_it(acct):
    rows = L.left_list([acct])
    assert rows and all(r["end"] in L.LEFT_ENDS for r in rows)
    assert len(rows) == sum(1 for t in acct["things"] if t["end"] in L.LEFT_ENDS)
    table = L.left_table([acct])
    assert sum(r[4] for r in table) == len(rows)
    assert any(r[1] == "accidental_owner_ambiguous_height" and r[4] == 2 and r[5] == 0 for r in table)
    assert L.reason_group("placed in bar 4/0/4/0 and not in the file | unread note") == "placed in bar N/N/N/N and not in the file"
    text = L.render_left([acct], title="Novello")
    assert text.startswith("WHAT IS LEFT -- Novello: %d marks" % len(rows)) and "NO REASON ON RECORD 0" in text


# ───────────── an old saved read still loads, in today's words ─────────────

def test_an_account_of_round_one_still_builds_and_loads_in_todays_words(tmp_path):
    with gzip.open(OLD, "rt") as fh:
        n = json.load(fh)["novello"]
    a = L.build(n["rows"], xml=n["xml"], fates=n["fates"])
    assert a["kept"]["filing"] is False and "export" not in a
    old = dict(a, format=1, things=[dict(t, end={E[6]: "not a note or rest of its own: given to a note that is written (DERIVED)"}.get(t["end"], t["end"]))
                                    for t in a["things"]])
    p = tmp_path / "old.account.json.gz"
    with gzip.open(p, "wt") as fh:
        json.dump(old, fh)
    b = L.load(p)
    assert [t["end"] for t in b["things"]] == [t["end"] for t in a["things"]]
    assert any(t["end"] == E[6] for t in b["things"])
    with gzip.open(p, "wt") as fh:
        json.dump(dict(a, format=99), fh)
    with pytest.raises(ValueError):
        L.load(p)


def test_the_account_goes_beside_the_file_and_a_failure_is_said_not_hidden(doc, tmp_path):
    said = []
    out = L.write_at_end_of_read(dict(record=doc["rows"]), dict(filed={"never": "another read's"}), tmp_path / "x.musicxml", say=said.append)
    assert out["path"] == str(tmp_path / "x.musicxml") + ".account.json.gz" and out["filed"] is False
    assert "NO FILING" in said[0]                      # no filing for THIS read: every end 'end not known', never another read's filing
    assert {t["end"] for t in L.load(out["path"])["things"]} == {E[9]}
    (tmp_path / "a-file").write_text("not a folder")
    bad = L.write_at_end_of_read(dict(record=doc["rows"]), None, tmp_path / "a-file" / "x.musicxml", say=said.append)
    assert bad["path"] is None and "error" in bad and "WAS NOT WRITTEN" in said[1]


# ───────────── the filing goes to the holder of the report it belongs to, and to nobody else ─────────────

def _export_the_four_bars(doc):
    """The real exporter on the four bars' own rows. Their staves' names are not among the rows, so it writes no note and files why."""
    from tools.omr.staged import export as X
    rows = doc["rows"]
    result = {"record": {k: rows[k] for k in ("observations", "abstentions", "verdicts")}, "summary": {}}
    xml, report = X.to_musicxml(result)
    return X, result, xml, report


def test_the_exporter_hands_its_filing_only_to_the_holder_of_that_report(doc, tmp_path):
    X, result, _xml, report = _export_the_four_bars(doc)
    filing = X.filing_of(report)
    assert filing is not None and filing.summary() == report["filed"] and filing.marks
    assert X.filing_of(dict(report)) is filing                           # the caller's own copy of that report
    assert X.filing_of(json.loads(json.dumps(report, default=str))) is None      # the same words read back from disk: not that call
    assert X.filing_of(None) is None and X.filing_of({}) is None
    out = L.write_at_end_of_read(result, report, tmp_path / "now.musicxml")
    assert out["filed"] is True
    _x2, later = X.to_musicxml(result)                                   # another export ran since
    assert X.filing_of(report) is None and X.filing_of(later) is not None
    stale = L.write_at_end_of_read(result, report, tmp_path / "stale.musicxml")
    assert stale["filed"] is False
    assert {t["end"] for t in L.load(stale["path"])["things"]} == {E[9]}        # 'end not known', never the later read's ends


def test_the_trace_answers_for_one_mark_from_the_exporters_own_row(doc):
    X, result, _xml, report = _export_the_four_bars(doc)
    filing = X.filing_of(report)
    key = sorted(filing.marks)[0]
    rec = None                                                           # the answer is the exporter's row; the record is not consulted for it
    got = T._export_outcome(rec, key, report)
    assert got["state"] == "filed_by_the_exporter" and got["filed"] == filing.marks[key]
    assert T._export_outcome(rec, "glyph/0/0/0/0/999", report)["state"] == "the_exporter_filed_nothing_of_this_subject"
    assert T._export_outcome(rec, key, None)["state"] == "declined"                                  # nobody asked the exporter
    back = json.loads(json.dumps(report, default=str))                                               # a report with no filing behind it
    assert T._export_outcome(rec, key, back)["state"] == "report_is_by_reason_not_by_subject"
    assert "EXPORT-BY-REASON" not in T.KNOWN_GAPS and not [p for p in T.problems() if p.startswith("EXPORT-BY-REASON")]


# ───────────── the ink a mark is given: the record names a boxed mark's ink by the mark's own key ─────────────

def test_a_boxed_marks_ink_strokes_are_counted_from_the_owner_rows(doc, acct):
    """ADJUDICATE's stroke owner names the owner of a page-wide reader's ink by the id of the row that claimed it and the owner of a boxed
    mark's ink by the mark's own key. Round 1 followed only the ids, so no note ever showed the ink it was given (0 of 3,700 on these pages)."""
    strokes = doc["rows"]["strokes"]
    heads = [x for x in strokes if x[3] == "head"]
    assert heads and sum(1 for x in heads if x[4]) >= 30                 # a head stroke names the head that holds it
    assert all(o.startswith("glyph/") for x in heads for o in x[4])
    assert any(x[3] == "barline" and x[4] and x[4][0].startswith("staff/") for x in strokes)      # a page-wide reader's ink: named through its row
    things = _things(acct)
    inked = {k: t["ink"] for k, t in things.items() if t.get("ink")}
    assert things["glyph/4/0/4/0/5"]["ink"] == 1 and things["glyph/4/0/4/0/9"]["ink"] == 2
    assert "ink" not in things["glyph/4/0/4/0/3"]                        # a second box of the same head: the ink went to the box that is written
    assert sum(inked.values()) == sum(1 for x in strokes for o in x[4] if o in things)       # every owner row of a mark is counted once
    # the mapping itself, from a record's own owner row (the same shape the read files)
    rec = dict(observations=[dict(id="obs:1", subject="staff/4/0/0", quantity="barline")], abstentions=[],
               verdicts=[dict(id="ver:1", subject="cell/4/0/4/0", quantity="stroke_owner", outcome="decided",
                              detail=dict(strokes={"2": ["decided", "barline", ["obs:1"], "area"], "12": ["decided", "head", ["glyph/4/0/4/0/5"], "single"],
                                                   "13": ["decided", "head", ["obs:404"], "single"]}))])
    got = {x[1]: x[4] for x in L.rows_of_record(rec)["strokes"]}
    assert got == {"2": ["staff/4/0/0"], "12": ["glyph/4/0/4/0/5"], "13": []}    # an id that names no row gives no owner: never guessed


# ───────────── a dynamic's letters end with their word, and the word is looked for in the bar's own written lines ─────────────

def test_a_dynamics_letter_ends_with_the_word_the_file_holds_in_its_bar(doc, acct):
    things = _things(acct)
    t = things["glyph/4/0/4/0/2"]                              # the printed p of the Bassoon bar: filed as a letter of the bar's dynamic `p`
    rows = [r for r in doc["filing"]["marks"]["glyph/4/0/4/0/2"] if r[0] == ME.IN_BAR]
    assert rows and rows[-1][3] == "cell/4/0/4/0" and "'p'" in rows[-1][1]
    assert "dynamic p" in doc["filing"]["bars"]["4/0/4/0"]["says"]      # read off the bar's own written lines
    assert t["end"] == E[2] and t["eb"] == "EXPORT: _place_directions" and t["said"] is True      # written; its bar carries a red mark
    f = copy.deepcopy(doc["filing"])
    f["bars"]["4/0/4/0"]["says"] = [x for x in f["bars"]["4/0/4/0"]["says"] if x != "dynamic p"]
    gone = _things(L.build(doc["rows"], filing=f))["glyph/4/0/4/0/2"]
    assert gone["end"] == E[11] and "not among the words the file holds" in gone["why"]      # filed to a word the file does not hold: said, counted
    del f["bars"]["4/0/4/0"]
    assert _things(L.build(doc["rows"], filing=f))["glyph/4/0/4/0/2"]["end"] in (E[10], E[5])      # its bar is not in the file
    old = copy.deepcopy(doc["filing"])
    old.pop("letters_filed")
    old["marks"]["glyph/4/0/4/0/2"] = [r for r in old["marks"]["glyph/4/0/4/0/2"] if r[0] != ME.IN_BAR]
    assert _things(L.build(doc["rows"], filing=old))["glyph/4/0/4/0/2"]["end"] == E[8]      # a filing made before letters were filed: as it was


def test_a_letter_follows_its_word_once_when_the_exporter_moves_it():
    F = ME.Filing()
    F.mark("glyph/1/0/3/1/4", ME.IN_BAR, "a letter of the dynamic 'f'", "_place_directions", to="cell/1/0/3/1")
    F.mark("glyph/1/0/3/2/0", ME.IN_BAR, "a letter of the dynamic 'f'", "_place_directions", to="cell/1/0/3/2")
    F.mark("glyph/1/0/3/2/9", ME.IN_BAR, "a letter of the dynamic 'p'", "_place_directions", to="cell/1/0/3/2")
    assert F.retarget("cell/1/0/3/1", "f", "cell/1/0/3/2", "ff", "_relocate") == 1
    assert F.retarget("cell/1/0/3/2", "f", "cell/1/0/3/2", "ff", "_relocate") == 1      # the piece already in that bar joins it; the moved one is not moved twice
    a, b, c = (F.marks[k][0] for k in ("glyph/1/0/3/1/4", "glyph/1/0/3/2/0", "glyph/1/0/3/2/9"))
    assert a[3] == b[3] == "cell/1/0/3/2" and "'ff'" in a[1] and "'ff'" in b[1] and a[1].count("moved by") == 1
    assert c == [ME.IN_BAR, "a letter of the dynamic 'p'", "_place_directions", "cell/1/0/3/2"]      # another word of the bar is left alone
    assert F.retarget("cell/1/0/3/2", "p", "cell/1/0/3/2", "p", "_relocate") == 0


def test_a_payload_written_as_a_dynamic_is_named_and_never_counted_as_the_word():
    # the first direction is the file's own (Novello p 4, the bar the old empty-bar writer wrote); a writer hands over one direction as one piece
    lines = ['    <measure number="17">',
             '      <direction placement="below">\n        <direction-type>\n'
             '          <dynamics><other-dynamics>{&quot;dynamics&quot;: [&quot;pp&quot;], &quot;word&quot;: &quot;legato&quot;, &quot;word_first&quot;: false}'
             '</other-dynamics></dynamics>\n        </direction-type>\n      </direction>',
             '      <direction placement="below">\n        <direction-type>\n          <dynamics><other-dynamics>sf</other-dynamics></dynamics>\n'
             '          <dynamics><p/></dynamics>\n        </direction-type>\n      </direction>']
    F = ME.Filing()
    before = list(lines)
    F.close_bar("4/0/8/0", lines, 0, [], part="P9")
    assert lines == before                                              # the bar's lines are not touched
    assert F.bars["4/0/8/0"]["says"] == ["dynamic (an internal payload, not a dynamic)", "dynamic sf", "dynamic p"]
    assert F.problems == {"the_file_holds_an_internal_payload_as_the_text_of_a_dynamic": 1}
    assert not L._word_in_bar("pp", F.bars["4/0/8/0"]["says"]) and L._word_in_bar("sf", F.bars["4/0/8/0"]["says"])
    assert L._word_in_bar("p", ["words p cresc."]) and L._word_in_bar("dyn.", ["words dyn."]) and not L._word_in_bar("f", ["words fine"])


def test_the_key_a_half_written_curve_is_filed_under_never_stops_a_read():
    """Every shape `_pair_arcs` hands over (export.py: a slur box, a row of the page pass, a tie pair, a curve read between two heads whose
    key carries two object addresses). The last one stopped the full-size Litolff read of pp 5, 7 before this fix: a filing line raised."""
    from tools.omr.staged import export as X
    assert X._arc_filing_key(("slur", "glyph/5/0/3/2/7")) == "glyph/5/0/3/2/7"
    assert X._arc_filing_key(("run", 41)) == X._arc_filing_key(("run", "41")) == "page_arc/41"
    assert X._arc_filing_key(("tie", ("glyph/5/0/3/2/7", "glyph/5/0/3/3/1"))) == "tie_pair/glyph/5/0/3/2/7|glyph/5/0/3/3/1"
    a = X._arc_filing_key(("run", ("step_head_arc", "tie", 4410001, 4410002)))
    assert a == X._arc_filing_key(("run", ("step_head_arc", "tie", 9, 8))) == "arc_with_no_row/step_head_arc/tie"      # no object address is ever filed
    for odd in (None, "x", ("tie",), ("tie", None), ("run", None), ("what", 1, 2), 7):
        assert isinstance(X._arc_filing_key(odd), str)
