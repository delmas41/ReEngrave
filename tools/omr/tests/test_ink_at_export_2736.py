"""ROADMAP 2.736 / 2.738 -- the last stage may not drop ink without saying so (`ink_at_export`, four switches, built OFF). STAGED EXPORT.

Fixtures are the REAL rows of saved decided records round one mark each (`data/ink_at_export_2736/*.json.gz`): every page stroke, box, staff line and clef
claim in the window, the written notes there and the parts' runs. Nothing is drawn. The print (Sean's page truth) holds Trumpet 278, Viola 288
(Litolff full-size p9), Clarinet 352 (Brahms p19, a red bar), Horn 78 and Violin 96 (Brahms p4, p5) as notes; the nevers' cases are marks
that are no missing note: a beam corner (Brahms p4), a whole rest touched by a flat (Brahms p8), a piece of a C clef and a letter `p`
(Brahms p6), an eighth rest (Litolff p12), a written D (Litolff p14)."""
import gzip
import json
import pathlib

import pytest

from tools.omr.staged import export as E
from tools.omr.staged import ink_at_export as IX
from tools.omr.staged import loss_ledger as LL
from tools.omr.staged import mark_ends as ME

D = pathlib.Path(__file__).parent / "data" / "ink_at_export_2736"


def load(name):
    return json.loads(gzip.decompress((D / (name + ".json.gz")).read_bytes()))


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    for v in (IX.SOLID_ENV, IX.OWN_PART_ENV, IX.HELD_ENV, IX.EXITS_ENV):
        monkeypatch.setenv(v, "0")          # ON unset since 2026-12-31: each test turns on the one it reads
    IX._DISABLED.clear()
    yield
    IX._DISABLED.clear()


def _run(p, s, st):
    return E.StaffRun("staff/%d/%d/%d" % (p, s, st), p, s, st)


def _parts(fix, drop=()):
    parts = []
    for r in fix["runs"]:
        run = _run(r["page"], r["system"], r["staff"])
        run.name, run.spacing = r["name"], r["spacing"]
        run.cell_boxes = {int(c): b for c, b in r["cell_boxes"].items()}
        for c in run.cell_boxes:
            run.cells[c] = E.Cell(r["page"], r["system"], r["staff"], c)
        for c, g, b, x in r.get("written", ()):
            if g not in drop:
                run.cells[c].detections.append({"glyph": g, "category": "notehead", "bbox_page": b, "x_position": x})
        parts.append([run])
    return parts


def _solid(name, drop=()):
    fix = load(name)
    rec = E.Record({"record": {"observations": fix["observations"], "verdicts": [], "abstentions": []}})
    rec.__dict__["_export_fates"] = fix["fates"]
    parts = _parts(fix, drop)
    rep = E._file_solid_heads(rec, parts)
    row = next((r for r in rep["rows"] if [round(t) for t in r["box"]] == fix["box"]), None) if rep else None
    return rep, row, parts


def test_every_switch_is_on_unset_and_zero_turns_it_off(monkeypatch):
    for env, on in ((IX.SOLID_ENV, IX.solid_heads_enabled), (IX.OWN_PART_ENV, IX.own_part_enabled), (IX.HELD_ENV, IX.held_staff_shown_enabled),
                    (IX.EXITS_ENV, IX.silent_exits_enabled)):
        monkeypatch.delenv(env, raising=False)
        assert on() is True
        for v, want in (("", True), ("0", False), ("off", False), ("false", False), ("no", False), ("1", True), ("on", True)):
            monkeypatch.setenv(env, v)
            assert on() is want


# ── 2.736 ──
@pytest.mark.parametrize("name,part,bar", [("trumpet_278", "Trumpet", 4), ("viola_288", None, 0), ("clarinet_352_red_bar", "Clarinet", 1)])
def test_a_real_head_no_part_answers_for_gets_the_red_word_in_its_own_part(name, part, bar, monkeypatch):
    rep, _row, parts = _solid(name)
    assert rep is None and not any(IX.solid_marks_of(c) for p in parts for r in p for c in r.cells.values())       # the switch off: nothing says so
    monkeypatch.setenv(IX.SOLID_ENV, "1")
    rep, row, parts = _solid(name)
    assert row["end"] == IX.MARKED and row["cell"] == bar
    marked = [(p[0].name, c.index) for p in parts for c in p[0].cells.values() for m in IX.solid_marks_of(c) if m["sub"] == row["sub"]]
    assert len(marked) == 1 and marked[0][1] == bar and (part is None or marked[0][0] == part)
    m = next(m for p in parts for c in p[0].cells.values() for m in IX.solid_marks_of(c) if m["sub"] == row["sub"])
    assert m["word"] == E.DROPPED_HEAD_SPOT_WORD and set(m) == {"sub", "word", "x", "w", "spot", "how"}      # no pitch, no length


@pytest.mark.parametrize("name,never", [("beam_corner_p4", IX.BEAM), ("whole_rest_and_flat_p8", IX.FLAT), ("c_clef_p6", IX.CLEF),
                                        ("letters_pp_p6", IX.STUB), ("eighth_rest_p12", IX.STUB)])
def test_each_never_stops_its_real_case_and_only_it_does(name, never, monkeypatch):
    monkeypatch.setenv(IX.SOLID_ENV, "1")
    _rep, row, _parts_ = _solid(name)
    assert row["end"] == never
    IX._DISABLED.add(never)
    _rep, row, _parts_ = _solid(name)
    assert row["end"] != never


def test_a_written_note_answers_for_its_ink_and_the_same_ink_unwritten_does_not(monkeypatch):
    monkeypatch.setenv(IX.SOLID_ENV, "1")
    fix = load("written_d6_p14")
    rep, row, _p = _solid("written_d6_p14")
    assert row is None and rep["ends"][IX.WRITTEN] >= 1
    on_it = [g for r in fix["runs"] for _c, g, b, _x in r["written"] if IX.share_covered(fix["box"], [b[0], b[1], b[0] + b[2], b[1] + b[3]]) >= IX.BOX_ON_MARK]
    _rep, row, _p = _solid("written_d6_p14", drop=on_it)
    assert on_it and row["end"] == IX.MARKED


def test_the_balance_says_so_when_a_mark_is_neither_written_nor_in_a_marked_bar():
    row = {"end": IX.MARKED, "spot": [9, 0, 5, 4]}
    assert IX.solid_balance({"rows": [dict(row)]}, 1, [])["ok"]
    assert IX.solid_balance({"rows": [dict(row)]}, 0, [(9, 0, 5, 4)])["ok"]
    bad = IX.solid_balance({"rows": [dict(row)]}, 0, [])
    assert not bad["ok"] and bad["neither"] == 1


# ── 2.738 (b) ──
def _own(name, held=()):
    fix = load(name)
    rec = E.Record({"record": {"observations": fix["observations"], "verdicts": fix["verdicts"], "abstentions": []}})
    runs = {p[0].key: p[0] for p in _parts(fix)}
    for k in held:
        runs[k].cells = {}          # as `_place_notes` leaves a staff the join held out
    E._file_dropped_heads(rec, runs, fix["fates"], held)
    return fix, [(r.key, c.index) for r in runs.values() for c in r.cells.values() for d in c.dropped_heads if d["sub"] == fix["sub"]]


@pytest.mark.parametrize("name", ["horn_78", "violin_96"])
def test_the_red_word_stands_in_the_part_the_note_was_given_to(name, monkeypatch):
    fix, at = _own(name)
    strip = "staff/" + "/".join(fix["sub"].split("/")[1:4])
    assert [k for k, _c in at] == [strip] and strip != fix["to"]           # the switch off: the neighbour's part
    monkeypatch.setenv(IX.OWN_PART_ENV, "1")
    fix, at = _own(name)
    assert at == [(fix["to"], fix["cell"])]


def test_a_note_of_a_staff_held_out_leaves_no_word_in_the_neighbours_part(monkeypatch):
    """Litolff full-size p9, the Viola's strip, system 1 bar 8: three notes of the staff below, which no part could be named for (its bars are written red)."""
    fix, at = _own("viola_p9_owner_held", {"staff/9/1/10"})
    assert [k for k, _c in at] == ["staff/9/1/9"] and fix["to"] == "staff/9/1/10"        # the switch off: the Viola's part says it lost a note
    monkeypatch.setenv(IX.OWN_PART_ENV, "1")
    _fix, at = _own("viola_p9_owner_held", {"staff/9/1/10"})
    assert at == []


# ── 2.738 (c) ──
def _held(parts_kept):
    """Litolff full-size p9 (record 9/0): staff 10 held out unnamed; `parts_kept` of the parts that lack a staff there are in the score."""
    runs = {}
    for st in range(11):
        r = _run(9, 0, st)
        r.name = "staff %d" % st
        runs[r.key] = r
    parts = [[runs["staff/9/0/%d" % st]] for st in range(10)] + [[_run(8, 0, 20 + k)] for k in range(parts_kept)]
    rec = E.Record({"record": {"observations": [], "verdicts": [], "abstentions": []}})
    return E._held_out_marked(rec, runs, parts, set(), {}), runs


def test_a_held_staff_with_no_part_to_carry_it_is_said_on_the_staff_beside_it(monkeypatch):
    rep, runs = _held(0)
    assert rep["systems_no_part_marked"] and not any(r.held_neighbours for r in runs.values())     # the switch off: only the report knows
    monkeypatch.setenv(IX.HELD_ENV, "1")
    rep, runs = _held(0)
    assert {k: r.held_neighbours for k, r in runs.items() if r.held_neighbours} == {"staff/9/0/9": ["unread staff below"]}
    assert rep["shown_beside_it"][0]["on"] == "staff/9/0/9"


def test_a_held_staff_a_part_already_carries_is_not_said_twice(monkeypatch):
    monkeypatch.setenv(IX.HELD_ENV, "1")
    rep, runs = _held(1)
    assert rep["shown_beside_it"] == [] and not any(r.held_neighbours for r in runs.values())


def test_the_lilypond_file_says_it_once_with_the_unread_meter():
    """LilyPond prints one mark at a moment: two held staves and an unread meter share it."""
    import collections
    from tools.omr.staged import lilypond as LY
    bar = LY._Bar("empty", {"beats": 4, "beat_type": 4})
    plain = LY._render_bar(bar, {}, collections.Counter())
    bar.held_neighbours, bar.meter_unread = ("unread staff above", "unread staff below"), True
    out = LY._render_bar(bar, {}, collections.Counter())
    assert "unread staff" not in plain and out.count("\\mark ") == 1
    assert "unread staff above; unread staff below; " in out and out.endswith(plain)


# ── 2.738 (d) ──
class _Ctx:
    def __init__(self, sym):
        self.sym = sym


def _symbols(tmp_path, body):
    p = tmp_path / "x.symbols.json"
    p.write_text(json.dumps(dict({"hosts": [], "loose": [], "unprinted": []}, **body)))
    return _Ctx(LL.Symbols(p, [4]))


def test_the_ledger_says_exports_own_word_and_never_no_reason_for_a_held_note(tmp_path):
    sub = load("horn_78")["sub"]
    why = load("horn_78")["fates"][sub]
    f = ME.Filing()
    f.mark(sub, ME.REFUSED, why, "_place_notes")
    f.mark(sub, ME.SPOT, "a note not written", "_file_dropped_heads", to="cell/4/1/5/5")
    f.mark("glyph/4/0/0/0/0", ME.PLACED, "written", "_place_notes")
    fates = IX.export_fates(f, [sub, "glyph/4/0/0/0/0", "glyph/4/0/0/0/1"])
    assert fates == {sub: {"why": why, "shown": "cell/4/1/5/5"}}
    ctx = _symbols(tmp_path, {"export_fates": fates})
    assert LL.export_reason(ctx, sub, None) == "EXPORT held it: " + why and LL.export_shown(ctx, sub) == {"shown": "cell/4/1/5/5"}
    assert LL.export_reason(ctx, "glyph/4/0/0/0/1", None) == LL.NO_REASON
    old = _symbols(tmp_path, {})        # a read saved before this: it says its words were not saved, never that no reason was filed
    assert LL.export_reason(old, sub, None) == LL.NO_EXPORT_WORDS
    assert LL.export_reason(old, sub, "bar_sum") == "the bar's red reason: bar_sum"


# ── 2.738 (e) ──
def test_every_unwritten_box_is_counted_by_how_it_ends():
    fates = {"glyph/4/0/0/0/1": "written", "glyph/4/0/0/0/2": "not_a_notehead:clipped_fragment", "glyph/4/0/0/0/3": "duration_narrowed",
             "glyph/4/0/0/0/4": "owned_by_another_staff", "glyph/4/0/0/1/5": "not_a_notehead:too_narrow"}
    marks = {"glyph/4/0/0/0/3": [[ME.SPOT, "", "", None]], "glyph/4/0/0/0/4": [[ME.SAME, "", "", None]]}
    r = IX.silent_exits(fates, marks, list(fates), [], [(4, 0, 0, 1)], [{"detail": {"why": "ink:stem_inside_the_ink"}}])
    held = IX.silent_exits({"glyph/9/1/10/8/1": "no_pitch"}, {}, ["glyph/9/1/10/8/1"], [], [], [], held_staves=["9/1/10"])       # the staff Litolff p9 holds out
    assert held["heads"] == {IX.HELD_OUT: {"no_pitch": 1}} and held["heads_silent"] == 0
    assert r["heads"] == {"in_a_marked_bar": {"not_a_notehead:too_narrow": 1}, "red_word": {"duration_narrowed": 1},
                          "silent": {"not_a_notehead:clipped_fragment": 1}, "written_ink": {"owned_by_another_staff": 1}}
    assert r["heads_silent"] == 1 and r["second_looks_refused"] == {"ink:stem_inside_the_ink": 1}
