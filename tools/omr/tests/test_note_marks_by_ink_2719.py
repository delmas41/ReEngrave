"""ROADMAP 2.719 -- a staccato, a wedge, an accent or a trill is read from its own ink (`Q.NOTE_MARK`) and given to one note (`Q.NOTE_MARK_BINDING`) (STAGED; switch
`OMR_NOTE_MARKS_BY_INK`, built OFF).

Every picture here is the REAL ink of a place in a bar Sean has judged (Brahms / Breitkopf and the full-size Litolff, 600 dpi, one bit a
pixel), with the staff lines, the noteheads and the ink the earlier readers claimed there. `his` holds what his truth has in that bar
(name, bar, its marks, its notes). Nothing is drawn. A `read` case is a mark he has there; every other case is a look-alike in a bar where he
has no mark of that kind, named after the never that refuses it -- and with that never removed the reader takes it for a mark, so each control
can fail. One place is NOT judged by Sean and says so in `his` (Brahms p26, a half note's lengthening dot over the next note's head: our look; the
only place in 42 pages where that never acts alone). The wording of the nevers is ours, not confirmed by Sean.
"""
import json
import os
import types

import numpy as np
import pytest

from tools.omr.staged import note_mark_binding as NB
from tools.omr.staged import note_mark_ink as NM

_Z = np.load(os.path.join(os.path.dirname(__file__), "data_note_marks_2719.npz"), allow_pickle=False)
META = json.loads(str(_Z["meta"]))
READ = sorted(n for n, m in META.items() if m["why"] is None)
#: "the letters do not fit" is a measure, not a never: it has its own test
NEVER = sorted(n for n, m in META.items() if m["why"] and m["why"] != NM.R_TR_WEAK)
WEAK = sorted(n for n, m in META.items() if m["why"] == NM.R_TR_WEAK)


def read(name, off=()):
    m = META[name]
    ink = np.unpackbits(_Z[name], axis=1)[:, :m["shape"][1]].astype(bool)
    saved = set(NM._DISABLED)
    NM._DISABLED.clear()
    NM._DISABLED.update(off)
    try:
        r = NM.read_page(np.where(ink, 0, 255).astype(np.uint8), {(int(s[0]), int(s[1])): s[2:] for s in m["staves"]},
                         [dict(box=b, members=["glyph/%d" % i], how="ink") for i, b in enumerate(m["heads"])], m["areas"], m["arcs"], dot=m["dot"])
    finally:
        NM._DISABLED.clear()
        NM._DISABLED.update(saved)

    def here(rows):
        return [q for q in rows if abs(q["cx"] - m["at"][0]) < .5 * r["sp"] and abs(q["cy"] - m["at"][1]) < .5 * r["sp"]]
    return here(r["marks"]), here(r["refused"])


@pytest.mark.parametrize("name", READ)
def test_his_mark_is_read_from_its_ink_and_has_a_note(name):
    marks, _ = read(name)
    assert [q["kind"] for q in marks] == [META[name]["kind"]], META[name]["his"]
    assert marks[0]["near"], "a mark read here always has a note it could belong to"
    assert marks[0]["doubt"] == (META[name]["sure"] == "doubtful")


@pytest.mark.parametrize("name", NEVER)
def test_a_look_alike_is_never_a_mark_and_without_its_never_it_would_be(name):
    m = META[name]
    marks, refused = read(name)
    assert marks == [] and m["why"] in [q["why"] for q in refused], m["his"]
    assert read(name, off=m["off"])[0], "the control cannot fail: the reader refuses this place without the never too"


@pytest.mark.parametrize("name", WEAK)
def test_ink_the_letters_tr_do_not_fit_is_no_trill(name, monkeypatch):
    marks, refused = read(name)
    assert marks == [] and [q["why"] for q in refused if q["kind"] == NM.TRILL] == [NM.R_TR_WEAK]
    monkeypatch.setattr(NM, "TR_SURE", .60)
    assert [q["kind"] for q in read(name)[0] if q["kind"] == NM.TRILL] == [NM.TRILL], "a looser fit takes it: the bar is what refuses it"


def test_the_doubtful_trill_keeps_the_nearest_false_ones_fit():
    """The doubtful trill's own fit lies between the best false fit with a wavy line after it and the bar for a plain one."""
    for name in [n for n in READ if META[n]["kind"] == "trill" and META[n]["sure"] == "doubtful"]:
        q = read(name)[0][0]
        assert NM.TR_NEAREST_FALSE["with_a_wavy_line"] < NM.TR_WITH_WAVE <= q["s"] < NM.TR_SURE and q["turns"] >= 1
    assert NM.TR_NEAREST_FALSE["plain"] < NM.TR_SURE


# ── the note it belongs to ─────────────────────────────────────────────────────────────────────────────────────────────

def _bind(name, refused=()):
    m = META[name]
    from tools.omr.staged.adjudicators import note_mark_binding as AB
    ink = np.unpackbits(_Z[name], axis=1)[:, :m["shape"][1]].astype(bool)
    r = NM.read_page(np.where(ink, 0, 255).astype(np.uint8), {(int(s[0]), int(s[1])): s[2:] for s in m["staves"]},
                     [dict(box=b, members=["glyph/%d" % i], how="ink") for i, b in enumerate(m["heads"])], m["areas"], m["arcs"], dot=m["dot"])
    cols = {str(i): dict(heads=c["heads"], up=c["up"], dn=c["dn"]) for i, c in enumerate(r["page"].ev)}
    q = min(r["marks"], key=lambda q: abs(q["cx"] - m["at"][0]) + abs(q["cy"] - m["at"][1]))
    row = dict(mark=0, row="obs:1", kind=q["kind"], detail=dict(mark=0, bbox_page_px=list(q["b"]), standing="READ", candidates=[q["kind"]], point=q.get("point")))
    return AB.bind_page([row], cols, r["sp"], lambda k: k in refused), row, cols, r["sp"], AB


@pytest.mark.parametrize("name", [n for n in READ if "staccato" in n])
def test_a_staccato_goes_to_one_note_and_never_to_a_refused_head(name):
    (e,), row, cols, sp, AB = _bind(name)
    assert e["status"] == AB.BOUND and e["heads"]
    (again,), *_ = _bind(name, refused=set(e["heads"]))
    assert again["status"] == AB.REFUSED and not again["heads"]          # the refused heads are no note, and the mark does not move to another


def _p4(name):
    """The real places (ink outlines, heads, stems) the reader filed on Brahms p4 around one judged spot, bound; `{(x, y) of the mark: its entry}`."""
    from tools.omr.staged.adjudicators import note_mark_binding as AB
    with open(os.path.join(os.path.dirname(__file__), "data", "note_mark_binding_2719_brahms_p4.json")) as fh:
        d = json.load(fh)[name]
    return {tuple(e["box"][:2]): e for e in AB.bind_page(d["rows"], d["columns"], d["space"], lambda k: False)}


def test_two_dots_near_one_note_each_get_a_note(monkeypatch):
    """Brahms p4, bar 68, his staccatos on the horn's two staves: one dot stands between the upper staff's head and the lower note's stem end (.51 against
    .50), the other under the lower note's head. Without the sharing the second is left with no note, as the first replay left it."""
    got = _p4("horn_68")
    assert {e["status"] for e in got.values()} == {"bound"} and len({e["note"] for e in got.values()}) == 2
    monkeypatch.setattr(NB, "SHARE_COST", -1)
    assert sorted(e["status"] for e in _p4("horn_68").values()) == ["bound", "second_mark_on_its_note"]


def test_a_doubtful_accent_stands_as_its_columns_other_accents_do(monkeypatch):
    """Brahms p4, bar 60: his accent is the cello's, a hair nearer the viola over it (1.08 against 1.22). In the same printed column the basses, stemmed
    down as the cello is, have their accent over the note. Without the column the nearer note takes it, wrongly."""
    got = _p4("accent_60")
    e = got[(1452, 3281)]
    assert "glyph/4/0/12/1/7" in e["heads"] and e["over"] and e["guessed"] and e["either_or"] is not None
    assert all(got[k]["over"] for k in ((1141, 3285), (1819, 3282), (2181, 3282)))
    monkeypatch.setattr(NB, "COLUMN_WIDTH", -1)
    assert "glyph/4/0/12/1/7" not in _p4("accent_60")[(1452, 3281)]["heads"]


def test_the_same_rule_gives_the_accent_of_bar_89_to_the_second_violins(monkeypatch):
    """Brahms p5, bar 89, Sean 2026-12-29 "No wait. It is violin 2": one accent .11 of a space under the second violins' low note and .26 over the violas'
    top one. The first violins, cellos and basses, stemmed up as the second violins are, have theirs under the note; each is plain."""
    got = _p4("p5_accent_89")
    e = got.pop((2084, 6514))
    assert e["status"] == "bound" and "glyph/5/1/10/2/7" in e["heads"] and not e["over"] and e["guessed"] and e["either_or"] is not None
    assert len(got) == 3 and not any(m["guessed"] for m in got.values())
    monkeypatch.setattr(NB, "ACCENT_TIE", -1)
    assert not _p4("p5_accent_89")[(2084, 6514)]["guessed"]


def test_the_accent_over_the_timpani_trill_is_the_trumpets():
    """Brahms p5, bars 84 and 85, Sean 2026-12-29 "Trumpets"."""
    got = _p4("p5_trumpets_84_85")
    for k, bar in (((4056, 2219), "5"), ((4609, 2214), "6")):
        assert got[k]["status"] == "bound" and not got[k]["over"] and any(h.startswith("glyph/5/0/7/%s/" % bar) for h in got[k]["heads"])


def test_a_mark_never_goes_to_another_staff_because_its_own_note_was_refused():
    """Brahms p5, bar 89: the violas' wedge stands over their top note, which was refused as a notehead. Their chord has two more heads, so it keeps the wedge
    and the second violins keep their own. With the whole chord refused it is unread there, and still not the violins'."""
    from tools.omr.staged.adjudicators import note_mark_binding as AB
    with open(os.path.join(os.path.dirname(__file__), "data", "note_mark_binding_2719_brahms_p4.json")) as fh:
        d = json.load(fh)["p5_wedges_89"]
    top, rest = "glyph/5/1/11/2/3", ("glyph/5/1/11/2/6", "glyph/5/1/11/2/18")

    def run(refused):
        return {tuple(e["box"][:2]): e for e in AB.bind_page(d["rows"], d["columns"], d["space"], lambda k: k in refused)}
    got = run({top})
    assert got[(1854, 6510)]["status"] == "bound" and set(got[(1854, 6510)]["heads"]) == set(rest)
    assert got[(1850, 6281)]["status"] == "bound" and "glyph/5/1/10/2/9" in got[(1850, 6281)]["heads"]
    none = run({top, *rest})[(1854, 6510)]
    assert none["status"] == "its_note_was_refused" and none["heads"] == [] and top in none["stands_at"]
    # the control: the refused heads taken away BEFORE the place is measured, as the first build did, sends it to the violins
    cols = {i: dict(c, heads=[h for h in c["heads"] if top not in h["members"]]) for i, c in d["columns"].items()}
    old = {tuple(e["box"][:2]): e for e in AB.bind_page(d["rows"], cols, d["space"], lambda k: False)}
    assert "glyph/5/1/10/2/3" in old[(1854, 6510)]["heads"] and old[(1850, 6281)]["status"] == "second_mark_on_its_note"


def test_two_staccatos_never_stand_on_one_note():
    name = next(n for n in READ if "staccato" in n)
    (e,), row, cols, sp, AB = _bind(name)
    twin = dict(row, mark=1, row="obs:2", detail=dict(row["detail"], mark=1))
    a, b = AB.bind_page([row, twin], cols, sp, lambda k: False)
    assert a["status"] == AB.BOUND and b["status"] in (AB.SECOND, AB.NO_NOTE)


def test_the_decision_runs_on_the_record_only_with_the_switch_on(monkeypatch):
    """The real decision, through the real stage loop, on the rows of one of his staccatos: one `Q.NOTE_MARK_BINDING` verdict with the switch ON, none unset."""
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged import record as R
    from tools.omr.staged.record import Log, Outcome, Q, READERS
    name = next(n for n in READ if "staccato" in n)
    (want,), row, cols, sp, _ = _bind(name)
    key = {k: R.glyph(0, 0, 0, 0, int(k.split("/")[1])).to_key() for c in cols.values() for h in c["heads"] for k in h["members"]}
    cols = {i: dict(c, heads=[dict(h, members=[key[k] for k in h["members"]]) for h in c["heads"]]) for i, c in cols.items()}

    def verdict():
        log = Log()
        log.observe(R.page(0), Q.NOTE_MARK, row["kind"], reader=READERS.CV_NOTE_MARKS, frame="page", **row["detail"])
        log.observe(R.page(0), Q.NOTE_MARK, "census", reader=READERS.CV_NOTE_MARKS, frame="page", standing="CENSUS", columns=cols, space_page_px=sp)
        adjudicate.run(log)
        return log.verdict(Q.NOTE_MARK_BINDING, R.page(0))
    monkeypatch.delenv("OMR_NOTE_MARKS_BY_INK", raising=False)
    assert verdict() is None
    monkeypatch.setenv("OMR_NOTE_MARKS_BY_INK", "1")
    v = verdict()
    assert v.outcome is Outcome.DECIDED and v.reason == "bound" and v.value == {"marks": 1, "bound": 1}
    assert v.detail["marks"][0]["heads"] == [key[k] for k in want["heads"]]


# ── the switch, and the file ───────────────────────────────────────────────────────────────────────────────────────────

def test_the_switch_is_off_unless_asked_for(monkeypatch):
    for v, want in ((None, False), ("0", False), ("", False), ("no", False), ("1", True), ("true", True), ("yes", True), ("on", True)):
        monkeypatch.delenv("OMR_NOTE_MARKS_BY_INK", raising=False)
        if v is not None:
            monkeypatch.setenv("OMR_NOTE_MARKS_BY_INK", v)
        assert NM.enabled() is want, v
    monkeypatch.delenv("OMR_NOTE_MARKS_BY_INK", raising=False)
    assert NM.gather_note_marks(None, 0, None) is None        # unset: the record is not even looked at


def test_the_two_dot_reasons_are_the_modules_words():
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.record import Q
    assert {NM.DOT_HELD, NM.DOT_NOT_A_STACCATO} <= set(adjudicate.REGISTRY[Q.DOT_ROLE].reasons)


class _Rec:
    def __init__(self, marks):
        self._v = [{"quantity": "note_mark_binding", "subject": "page/2", "outcome": "decided", "detail": {"marks": marks}}]

    def verdicts_of(self, q):
        return [v for v in self._v if v["quantity"] == q]

    def verdict(self, q, sub):
        return next((v for v in self._v if v["quantity"] == q and v["subject"] == sub), None)


def _mark(row, kind, heads, status="bound", guessed=False, candidates=None):
    return dict(row=row, kind=kind, heads=heads, status=status, guessed=guessed, candidates=candidates or [kind])


def _runs(keys):
    cell = types.SimpleNamespace(detections=[{"category": "notehead", "glyph": k} for k in keys])
    return {"r": types.SimpleNamespace(cells={0: cell})}


def test_every_mark_is_written_or_counted_with_its_reason(monkeypatch):
    from tools.omr.staged import export as E
    marks = [_mark("obs:1", "staccato", ["glyph/2/0/0/0/1", "glyph/2/0/0/0/2"]), _mark("obs:2", "accent", ["glyph/2/0/0/0/9"]),
             _mark("obs:3", "trill", [], status="no_note"), _mark("obs:4", "staccatissimo", ["glyph/2/0/0/0/2"], guessed=True, candidates=["staccatissimo", "staccato"])]
    keys = ["glyph/2/0/0/0/1", "glyph/2/0/0/0/2"]
    monkeypatch.delenv("OMR_NOTE_MARKS_BY_INK", raising=False)
    runs = _runs(keys)
    assert E._place_note_marks(_Rec(marks), runs) == {} and all("note_marks" not in d for d in runs["r"].cells[0].detections)
    monkeypatch.setenv("OMR_NOTE_MARKS_BY_INK", "1")
    rec = _Rec(marks)
    placed = E._place_note_marks(rec, runs)
    assert placed == {"marks": 4, "attached": 2, "dropped": {"note_mark_owning_note_not_written": 1, "note_mark_no_note": 1}}
    assert rec.__dict__["_note_mark_fates"]["obs:2"] == "note_mark_owning_note_not_written"      # `seen_not_written` gives it a red word
    a, b = runs["r"].cells[0].detections
    assert [m["kind"] for m in a["note_marks"]] == ["staccato"] and [m["kind"] for m in b["note_marks"]] == ["staccatissimo"]
    import collections
    c = collections.Counter()
    E._count_note_marks(c, a, False)
    E._count_note_marks(c, a, True)                                         # a doubled copy is the same mark written twice
    assert E._note_mark_balance(placed, c, {})["balanced"] is False          # one mark lost on the way: the balance says so
    E._count_note_marks(c, b, False)
    bal = E._note_mark_balance(placed, c, {})
    assert bal["balanced"] and bal["written"] == 2 and bal["written_guessed"] == 1


def test_a_doubtful_mark_is_blue_on_the_mark_and_the_note_keeps_its_colour():
    from tools.omr.staged import export as E
    xml = "<note><pitch/><notations><articulations><staccatissimo/></articulations></notations></note>"
    head = {"note_marks": [{"kind": "staccatissimo", "guessed": True, "candidates": ["staccatissimo", "staccato"]}]}
    got = E._guessed_marks_blue(xml, head)
    assert '<staccatissimo color="#1F6FEB"/>' in got and "<note>" in got and "reengrave:guessed" not in got
    assert '"candidates":["staccatissimo","staccato"]' in got and "reengrave:mark-guessed" in got
    head["note_marks"][0]["guessed"] = False
    assert E._guessed_marks_blue(xml, head) == xml and E._guessed_marks_blue(xml, {}) == xml
