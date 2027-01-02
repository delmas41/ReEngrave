"""ROADMAP 2.765: the report and swap logic of `staged/does_it_work.py`, on small hand-made rows (no saved read needed; the proof on the
real answered pages is `test_does_it_work_proof.py`, slow)."""
import pytest

from tools.omr.staged import does_it_work as D


def _row(move, kind="tie", truth="tied", page=1, on_flag="plain"):
    return dict(move=move, kind=kind, page=page, system=0, staff=0, cell=0, where="Flutes bar 45", sub="beat 0 C6", truth=truth, off="x",
                on="y", on_flag=on_flag)


def test_a_blue_tie_drawn_then_gone_is_broken():
    # the 12-31 Flute tie: the scorer files it `seen->wrong`, which no right->wrong count holds
    got = D.judge_rows([_row("seen->wrong", on_flag="blue")])
    assert len(got["broken"]) == 1 and len(got["drawn_gone"]) == 1


def test_gone_and_unwritten_wrong_are_broken_and_gains_are_not():
    got = D.judge_rows([_row("right->gone", "pitch", "C4"), _row("unwritten->wrong", "mark:word", "dolce"), _row("wrong->right"),
                        _row("unwritten->right"), _row("seen->right"), _row("wrong->gone", "extra", "none"), _row("right->seen")])
    assert len(got["broken"]) == 2 and len(got["gained"]) == 3 and len(got["now_blue"]) == 1
    assert got["drawn_gone"] == []          # a pitch is not a drawn mark; an unwritten word was never drawn


def test_a_new_curve_where_he_prints_none_is_broken_but_not_drawn_then_gone():
    got = D.judge_rows([_row("right->wrong", "slur", "none")])
    assert len(got["broken"]) == 1 and got["drawn_gone"] == []


def _out(broken=0, cannot=(), failed=()):
    p = dict(broken=[_row("right->wrong")] * broken)
    return dict(plates={"brahms": p}, cannot=list(cannot), failed=list(failed))


@pytest.mark.parametrize("out,word,code", [
    (_out(), "CLEAN", 0),
    (_out(broken=2), "NOT CLEAN: 2 broken", 1),
    (_out(cannot=["x"]), "NOT CLEAN: 0 broken in what could be replayed", 2),
    (_out(failed=["x"]), "NOT CLEAN", 2),
])
def test_cannot_tell_is_never_clean(out, word, code):
    assert D.verdict(out).startswith(word) and D.exit_code(out) == code


def test_pages():
    assert D.parse_pages("all")["brahms"] == set(D.ANSWERED["brahms"])
    assert D.parse_pages("brahms:19,litolff:1,5") == {"brahms": {19}, "litolff-fullsize": {1, 5}}
    assert D.parse_pages("litolff") == {"litolff-fullsize": set(D.ANSWERED["litolff-fullsize"])}
    with pytest.raises(SystemExit):
        D.parse_pages("brahms:2")


def test_every_answered_page_is_scored_by_exactly_one_slice():
    for plate, pages in D.ANSWERED.items():
        held = sorted(p for pl, _spec, ps in D.SLICES.values() if pl == plate for p in ps)
        assert held == sorted(pages)


def _rec(rows):
    box = dict(id="obs:1", subject="glyph/1/0/0/0/0", quantity="glyph_box", detail={"bbox_page_px": [0, 0, 5, 5]})
    return dict(observations=[box] + rows, abstentions=[])


def test_overlay_swaps_only_the_switch_rows_and_comes_back():
    flag = "OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE"
    far = lambda v, **d: dict(id="obs:2", subject="glyph/1/0/0/0/0", quantity="far_head_ledger_position", value=v, detail=d)      # noqa: E731
    off, on = _rec([far(9)]), _rec([far(8, half_note_by_white_inside={})])
    ov = D.harvest_overlay(flag, off, on)
    assert ov["subjects"] == ["glyph/1/0/0/0/0"]
    rec = _rec([far(9)])
    D.apply_overlay(rec, ov, "on")
    assert [r["value"] for r in rec["observations"] if r["quantity"] == "far_head_ledger_position"] == [8]
    assert len({r["id"] for r in rec["observations"]}) == 2
    D.apply_overlay(rec, ov, "off")
    assert [r["value"] for r in rec["observations"] if r["quantity"] == "far_head_ledger_position"] == [9]
    other = _rec([far(9)])
    other["observations"][0]["detail"]["bbox_page_px"] = [50, 50, 55, 55]      # another mark under the same number
    assert D.apply_overlay(other, ov, "on")["box_mismatch"] == 1
    assert other["observations"][1]["value"] == 9


def test_plan_arm_swaps_where_it_can_and_says_where_it_cannot():
    f, g = "OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS", "OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE"
    man = dict(slices={"lit03": dict(states={f: "OFF", g: "OFF"}, env={})}, overlays={f + ".lit03.json.gz": dict(flag=f)})
    got = D.plan_arm({f: "1", g: "1"}, {f: "OFF", g: "OFF"}, {f: ["a"], g: ["b"]}, man, "lit03")
    assert got == dict(apply=[[f + ".lit03.json.gz", "on"]], missing=[g])
    assert D.plan_arm({}, {f: "OFF", g: "OFF"}, {f: ["a"], g: ["b"]}, man, "lit03") == dict(apply=[], missing=[])


def test_gather_switches_are_derived_from_the_tree():
    g, code = D.gather_switches()
    assert "tools/omr/annotate/far_head_reader.py" in g["OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE"]
    assert "OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS" in g and "OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE" in g
    assert "OMR_SIGN_FROM_ANOTHER_PART" not in g and "OMR_INFER" not in g      # controls: EVALUATE / INFER switches
    assert "tools/omr/staged/gather.py" in code and "tools/omr/staged/bar_truth.py" not in code


def test_it_does_not_start_on_a_busy_machine(capsys):
    D.check_load(False, load=D.LOAD_LIMIT - 1)
    D.check_load(True, load=160.0)
    with pytest.raises(SystemExit) as e:
        D.check_load(False, load=160.0)
    assert e.value.code == 2 and "not started" in capsys.readouterr().err


def test_an_answer_wrong_both_times_is_not_counted_as_moved():
    same = dict(_row("wrong->wrong"), off="B3", on="B3")
    assert not D.item_moved(same) and D.item_moved(dict(same, on="D4")) and D.item_moved(_row("right->wrong"))


def test_a_slice_is_skipped_only_where_nothing_could_differ():
    man = dict(overlays={"none": dict(subjects=0), "x": dict(subjects=3), "other": dict(subjects=11)})
    plan = lambda *k, missing=(): dict(apply=[[n, "on"] for n in k], missing=list(missing))      # noqa: E731
    read = dict(env_read=["OMR_OTHER"])
    # a switch set differently since the read is swapped in BOTH arms: that is no difference between them
    assert D.skip_proof(["OMR_X"], read, plan("other"), plan("other"), man)
    assert D.skip_proof(["OMR_X"], read, plan("other"), plan("other", "none"), man)
    assert not D.skip_proof(["OMR_X"], dict(env_read=["OMR_X"]), plan(), plan(), man)      # the run asked for the switch
    assert not D.skip_proof(["OMR_X"], read, plan(), plan("x"), man)                       # rows differ between the arms
    assert not D.skip_proof(["OMR_X"], {}, plan(), plan(), man)                            # no record of what it asked: cannot tell
    assert not D.skip_proof(["OMR_X"], read, plan(), plan(missing=["OMR_X"]), man)


def test_code_only_the_page_read_runs_is_told_from_shared_code():
    only, both = D.read_only_changes({("tools/omr/staged/gather.py", "gather"), ("tools/omr/staged/bar_truth.py", "load_truth")})
    assert only == ["tools/omr/staged/gather.py:gather"] and both == []


def test_the_child_notes_every_switch_it_asks_for(tmp_path):
    import subprocess, sys
    probe = D.LAUNCHER.split("sys.path.insert")[0] + "os.environ.get('OMR_A'); 'OMR_B' in os.environ; os.getenv('OMR_C'); os.environ.get('HOME')\nprint(sorted(read))"
    out = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, check=True).stdout
    assert out.strip() == "['OMR_A', 'OMR_B', 'OMR_C']"


def _kept(states_at_read, env=None):
    return dict(slices={"lit03": dict(commit="a" * 40, states=states_at_read, env=env or {})}, overlays={})


def test_a_reader_switched_on_since_the_read_ends_stale_never_clean():
    f = "OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS"
    man = _kept({f: "OFF"})
    man["overlays"] = {f + ".lit03.json.gz": dict(flag=f, slice="lit03", commit="b" * 40)}
    stale = D.newer_gather_switches([{f: "ON"}], {f: ["a"]}, man, ["lit03"])
    assert stale == {f: ["lit03"]}
    lines = D.stale_lines(stale, man)
    assert f in lines[1] and "borrowed from an older paired read" in lines[1] and "refresh the kept read" in lines[-1]
    out = dict(_out(), stale=lines, accept_stale=False)
    assert D.verdict(out).startswith("STALE READ") and D.exit_code(out) == 2
    accepted = dict(out, accept_stale=True)
    assert D.verdict(accepted) == "CLEAN (stale read accepted)" and D.exit_code(accepted) == 0
    assert D.exit_code(dict(_out(broken=1), stale=lines)) == 1          # a broken answer outranks it


def test_a_read_that_had_the_reader_is_not_stale():
    f = "OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS"
    for man in (_kept({f: "ON"}), _kept({f: "OFF"}, env={f: "1"})):
        assert D.newer_gather_switches([{f: "ON"}], {f: ["a"]}, man, ["lit03"]) == {}
    assert D.newer_gather_switches([{f: "OFF"}], {f: ["a"]}, _kept({f: "OFF"}), ["lit03"]) == {}   # still off today
    assert D.newer_gather_switches([{f: "ON"}], {}, _kept({}), ["lit03"]) == {}                    # not a GATHER switch
    assert D.stale_lines({}, _kept({})) == [] and D.verdict(dict(_out(), stale=[])) == "CLEAN"


def test_a_redecided_arm_has_no_provenance_and_is_not_a_page_read(tmp_path):
    p = tmp_path / "x.on.rec.json"
    p.write_text('{"record": {}}')
    assert D._provenance(p, required=False) is None
    with pytest.raises(SystemExit):
        D._provenance(p)
