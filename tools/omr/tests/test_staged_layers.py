"""ROADMAP 2.656 round 1 -- `layers`: the account of every layer. Every test is built from REAL rows: four Novello bars (imslp405841 pp 4, 5; the
saved 2026-12-22 gather re-adjudicated and written on 2026-12-25) with the exporter's own fates and written file, and two Brahms bars of page 1
with Sean's scored items for them. `fixtures/layers_2_656.json.gz` holds the rows as the read filed them; nothing in it is drawn by hand."""
import copy
import gzip
import json
import pathlib
import re

import pytest

from tools.omr.staged import layers as L

FIX = pathlib.Path(__file__).parent / "fixtures" / "layers_2_656.json.gz"


@pytest.fixture(scope="module")
def doc():
    with gzip.open(FIX, "rt") as fh:
        return json.load(fh)


@pytest.fixture(scope="module")
def nov(doc):
    n = doc["novello"]
    return L.build(n["rows"], xml=n["xml"], fates=n["fates"])


def _things(a):
    return {t["k"]: t for t in a["things"]}


def test_every_mark_ends_once_and_every_decision_is_one_event(nov):
    c = L.counts([nov])
    assert c["marks"] == len(nov["things"]) > 50
    assert all(ch["ok"] for ch in c["checks"]), c["checks"]
    assert sum(n for _k, _e, n in c["ends"]) == c["marks"]
    assert {t["end"] for t in nov["things"]} <= set(L.EVENTS["EXPORT"])
    # every event word the counts use is one of the closed list
    for layer, _kind, _q, ev, _n in c["events"]:
        assert ev in L.EVENTS[layer], (layer, ev)


def test_the_real_bars_hold_every_kind_of_end(nov):
    """The four bars were chosen because they hold each end at least once: plain, blue, a red-marked bar, another mark's ink, and nothing."""
    ends = {t["end"] for t in nov["things"]}
    E = L.EVENTS["EXPORT"]
    for want in (E[0], E[1], E[2], E[4], E[5], E[8]):
        assert want in ends, want


def test_no_question_and_no_decider_is_left_unnamed(nov):
    c = L.counts([nov])
    assert c["unnamed_questions"] == {}
    assert c["unattributed_deciders"] == {}
    assert L.stage_of("no_such_rule_anywhere") == "UNATTRIBUTED"        # the control: a decider no registry names is said, not guessed
    assert L.stage_of("infer:anything") == "INFER"
    assert L.question_of("a_quantity_nobody_named") == L.OTHER_QUESTION


def test_the_reconcile_passes_are_adjudicates_own():
    """They run inside ADJUDICATE and stamp their function name; no registry lists them (found on the Brahms read: 16 such decisions)."""
    assert L.stage_of("reconcile_dot_owners") == "ADJUDICATE"


def test_a_note_the_file_stops_writing_is_noticed(doc, nov):
    """The control that must be able to fail: take a real written note's stamp out of the file and its end is no longer 'written'."""
    n = doc["novello"]
    E = L.EVENTS["EXPORT"]
    victim = next(t["k"] for t in nov["things"] if t["end"] == E[0] and t["kind"] == "note")
    xml = n["xml"].replace('rg="%s"' % victim, 'rg=""', 1)
    assert xml != n["xml"]
    fates = {k: v for k, v in n["fates"].items() if k != victim}
    b = L.build(n["rows"], xml=xml, fates=fates)
    t = _things(b)[victim]
    assert t["end"] in (E[5], E[7])
    assert "does not say why" in t["why"]
    # nothing else moves, but the marks that HUNG on that note: a second box on its ink, a sign or dot given to it
    others = [_things(nov)[x["k"]] for x in b["things"] if x["k"] != victim and x["end"] != _things(nov)[x["k"]]["end"]]
    assert len(others) <= 3 and all(o["end"] in (E[4], E[6]) for o in others), others


def test_a_reason_only_the_exporter_knows_is_never_guessed(doc, nov):
    """`chord_value_undecided` is decided inside EXPORT and leaves no row. With the exporter's fates the mark carries that reason; without
    them the account says the saved read does not say why -- it does not invent one."""
    n = doc["novello"]
    key = next(k for k, v in n["fates"].items() if v == "chord_value_undecided")
    assert "chord_value_undecided" in _things(nov)[key]["why"]
    bare = L.build(n["rows"], xml=n["xml"])
    assert "the saved read does not say why" in _things(bare)[key]["why"]
    assert bare["kept"]["fates"] is False and nov["kept"]["fates"] is True


def test_derived_ends_agree_with_the_exporters_fates_on_heads_and_rests(doc, nov):
    """Without the fates the end of a head or rest comes from the record's own refusal; it must land in the same end as the exporter's."""
    n = doc["novello"]
    bare = _things(L.build(n["rows"], xml=n["xml"]))
    heads = [t for t in nov["things"] if t["kind"] in ("note", "rest")]
    assert len(heads) >= 20
    differ = [(t["k"], t["end"], bare[t["k"]]["end"]) for t in heads if t["end"] != bare[t["k"]]["end"]]
    assert differ == []


def test_a_read_compared_with_itself_moves_nothing(nov):
    d = L.compare(nov, nov)
    assert d["paired"] == len(nov["things"]) == d["unchanged"]
    assert d["moved"] == [] and d["ends"] == [] and d["only_in_first"] == {} and d["only_in_second"] == {}


def test_compare_names_the_one_decision_that_changed_at_its_layer_and_place(doc, nov):
    n = doc["novello"]
    rows = copy.deepcopy(n["rows"])
    v = next(v for v in rows["verdicts"] if v["quantity"] == "duration" and v["outcome"] == "decided" and v["subject"].startswith("glyph/"))
    v["outcome"], v["value"], v["reason"] = "abstained", None, "a_test_took_the_answer_away"
    b = L.build(rows, xml=n["xml"], fates=n["fates"])
    d = L.compare(nov, b)
    assert len(d["rows"]) == 1
    r = d["rows"][0]
    assert (r["layer"], r["quantity"], r["now_why"]) == ("ADJUDICATE", "duration", "a_test_took_the_answer_away")
    assert r["place"] == L.place_of(v["subject"])
    assert d["unchanged"] == d["paired"] - 1


def test_marks_are_paired_by_place_not_by_box_number(doc, nov):
    """A re-gather renumbers the boxes. Shift every box number of the second read and the boxed marks still pair, by page, kind and ink."""
    n = doc["novello"]
    renum = lambda s: re.sub(r"(glyph/\d+/\d+/\d+/\d+/)(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 5000), s)
    shifted = json.loads(renum(json.dumps(dict(rows=n["rows"], fates=n["fates"]))))
    b = L.build(shifted["rows"], xml=renum(n["xml"]), fates=shifted["fates"])
    assert not {k for k in set(_things(b)) & set(_things(nov)) if k.startswith("glyph/")}      # every box has a new number (a curve has none)
    pairs, only_a, only_b = L.pair_by_place(nov, b)
    boxed = [t for t in nov["things"] if t["box"]]
    assert len(pairs) >= len(boxed) and all(x["kind"] == y["kind"] for x, y in pairs)
    assert [t for t in only_a if t["box"]] == [] and [t for t in only_b if t["box"]] == []
    d = L.compare(nov, b)
    assert [r for r in d["rows"] if r["quantity"] not in L.NOTE_OWNER.values() and r["quantity"] not in ("tie_pair", "head_stem", "end")
            and "glyph/" not in str(r["was"])] == []


def test_the_account_is_small_and_the_same_bytes_twice(doc, nov, tmp_path):
    n = doc["novello"]
    p1, p2 = tmp_path / "a.account.json.gz", tmp_path / "b.account.json.gz"
    s1 = L.save(nov, p1)
    L.save(L.build(n["rows"], xml=n["xml"], fates=n["fates"]), p2)
    assert p1.read_bytes() == p2.read_bytes()
    assert s1 < 40_000
    assert L.counts([L.load(p1)])["marks"] == len(nov["things"])


def test_his_notes_followed_the_printed_sign_rule_repairs_a_pitch(doc):
    """Brahms p1, flute. Sean's scored items for two real bars: the pitch that the key signature first made flat is made right by EVALUATE's
    printed-accidental rule (wrong -> right), and nothing in these bars goes right -> wrong."""
    b = doc["brahms"]
    acct = L.build(b["rows"], boxes=b["boxes"])
    f = L.follow_with_truth(acct, b["items"], b["notes_xml"])
    changes = {(what, layer, rule, before, after): n for what, layer, rule, before, after, n in f["changes"]}
    assert changes.get(("pitch", "EVALUATE", "apply_printed_accidental", "wrong", "right"), 0) >= 1
    assert not [k for k in changes if k[3] == "right" and k[4] == "wrong"]
    answered = sum(1 for i in b["items"] if i["kind"] in ("pitch", "value") and i["verdict"] in ("right", "wrong"))
    assert sum(r[-1] for r in f["table"]) == answered            # every answered item is in exactly one row of the table
    # the control: tell the function his pitch was something else and the same note is no longer 'right from the first answer'
    wrong_items = [dict(i, truth="C9") if i["kind"] == "pitch" else i for i in b["items"]]
    g = L.follow_with_truth(acct, wrong_items, b["notes_xml"])
    assert not [r for r in g["table"] if r[0] == "pitch" and r[2] == "right from the first answer"]


def test_a_tied_note_the_file_writes_otherwise_than_the_record_is_said(doc):
    """Brahms p1 flute bar 10: the record's last decision is B flat (the key), the file writes B natural on the tied note (the exporter carries
    the sign across the tie and files no row). The account says the file differs from the record; it does not credit a layer."""
    b = doc["brahms"]
    f = L.follow_with_truth(L.build(b["rows"], boxes=b["boxes"]), b["items"], b["notes_xml"])
    assert [r for r in f["rows"] if r["path"] == "file differs from record" and r["what"] == "pitch"]


def test_truth_table_adds_up_from_a_ledger_result():
    """`truth_table` only re-shapes a loss-ledger result: his marks = right + first lost at a layer + hanging + cannot tell, per kind."""
    from tools.omr.staged import loss_ledger as LL
    led = dict(right_counts={"brahms note": 10}, lost=[
        dict(plate="brahms", kind="note", who="his", stage=LL.NEVER), dict(plate="brahms", kind="note", who="his", stage=LL.WRONG),
        dict(plate="brahms", kind="note", who="his", stage=LL.HANGS), dict(plate="brahms", kind="note", who="ours", stage=LL.KEPT)])
    row = L.truth_table(led)["brahms"]["note"]
    assert row["his"] == 13 and row["right"] == 10 and row["hangs"] == 1 and row["extra"] == 1
    assert row["lost"] == {"BOXES": 1, "ADJUDICATE": 1}
    assert [n for _layer, n in row["still_standing_after"]] == [12, 12, 11, 11, 11, 11]
