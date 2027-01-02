"""ROADMAP 2.756 round 2 -- the reader knows a score's words before it reads any page of it (switch `OMR_WORDS_LEARNED_FROM_THE_WHOLE_SCORE`, default ON 2027-01-01;
`tools/omr/staged/word_store.py`).

The controls are REAL page pixels of the 12-31 failures (`data_word_store_2756.npz`, cut by `benchmarks/words-reader-2755-2026-12/scripts/make_store_fixture.py`):
Brahms p1 bar 16 `cresc.` and p19 bar 364 `più`, each with the copies its own two-page read had and the copies the whole score's store adds."""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import gather as G
from tools.omr.staged import page_words as PW
from tools.omr.staged import record as R
from tools.omr.staged import word_store as WS
from tools.omr.staged.record import Log, Q

DATA = pathlib.Path(__file__).with_name("data_word_store_2756.npz")
CASES = ("cresc", "piu")


@pytest.fixture(autouse=True)
def unset(monkeypatch):
    for e in (WS.ENV, PW.ENV, PW.ENV_EARLIER):
        monkeypatch.delenv(e, raising=False)


@pytest.fixture(scope="module")
def fx():
    z = np.load(DATA)
    return z, json.loads(bytes(z["meta"]).decode())


def _copies(z, rows):
    return [(k, z[name], printed) for name, k, printed in rows]


def _look(z, m, own):
    """The word reader's picture of the bar of the failure: its real pixels and staff lines; `sure` empty (none of its words was spelled exactly there)."""
    return PW.PageLook(page=m["page"], png=z[m["png"]].tobytes(), scale=m["scale"], staves=[PW.Staff(*s) for s in m["staves"]],
                       boxes=[dict(b) for b in m["boxes"]], sure=[], own_copies=_copies(z, own))


def _stored(z, rows):
    return PW.PageLook(page=999, png=b"", scale=1.0, staves=[], boxes=[], sure=[], own_copies=_copies(z, rows))


@pytest.mark.parametrize("case", CASES)
def test_a_word_the_read_never_saw_three_times_is_known_from_the_store(fx, case):
    z, meta = fx
    m = meta[case]
    # the control that must fail: with only the copies that two-page read had, the word is not known
    without = [w for w in PW.words_there(_look(z, m, m["own"])) if m["word"] in w.words]
    assert not without
    found = [w for w in PW.words_there(_look(z, m, m["own"]), [_stored(z, m["store"])]) if m["word"] in w.words]
    assert any(PW.overlap(w.box, m["printed_at"]) > 0.3 for w in found), [w.box for w in found]


def test_a_word_printed_only_twice_is_not_known(fx):
    z, meta = fx
    two = meta["two_copies"]
    assert len(two) == 2 and len({k for _n, k, _p in two}) == 1
    assert PW.patterns(_copies(z, two)) == []
    assert PW.patterns(_copies(z, two + meta["third_copy"]))


def test_switch_is_on_unset_and_needs_the_words_switch(monkeypatch):
    assert WS.enabled() and WS.active()
    for v in ("0", "false", "no", "off"):
        monkeypatch.setenv(WS.ENV, v)
        assert not WS.enabled() and not WS.active()
    for v in ("", "1", "true", "yes", "on"):
        monkeypatch.setenv(WS.ENV, v)
        assert WS.enabled()
    monkeypatch.setenv(PW.ENV, "0")
    assert WS.enabled() and not WS.active()


def _store_of(tmp_path, pdf, copies, free=True):
    d = WS.store_dir(WS.score_id(pdf), tmp_path / "stores")
    WS._save_page(d, 0, copies, {"free": [free] * len(copies)})
    (d / "manifest.json").write_text(json.dumps({"pdf_sha256": WS.score_id(pdf), "reader_version": d.name, "pages": 1, "copies": len(copies)}))
    return d


def test_a_store_serves_only_its_own_score_and_reader(tmp_path, monkeypatch):
    mine, other = tmp_path / "mine.pdf", tmp_path / "other.pdf"
    mine.write_bytes(b"one edition")
    other.write_bytes(b"another edition")
    cs = [("cresc", np.full((8, 20), 200, np.uint8), "cresc.")]
    d = _store_of(tmp_path, mine, cs)
    st, note = WS.load(mine, tmp_path / "stores")
    assert st is not None and note["copies"] == 1
    assert [c[0] for c in st.looks[0].own_copies] == ["cresc"]
    assert st.before(0) == []                                                # the page being read brings its own: never counted twice
    assert WS.load(other, tmp_path / "stores") == (None, {"score": WS.score_id(other)[:16], "reader_version": d.name, "why": "none_built"})
    man = json.loads((d / "manifest.json").read_text())
    (d / "manifest.json").write_text(json.dumps(dict(man, pdf_sha256=WS.score_id(other))))
    assert WS.load(mine, tmp_path / "stores")[1]["why"] == "another_score"
    (d / "manifest.json").write_text(json.dumps(dict(man, pages=2)))
    assert WS.load(mine, tmp_path / "stores")[1]["why"] == "half_built"
    (d / "manifest.json").write_text(json.dumps(man))
    monkeypatch.setattr(WS, "PASS", WS.PASS + 1)                              # a changed reader: the old store is not used
    assert WS.load(mine, tmp_path / "stores")[1]["why"] == "built_by_another_reader"


def test_a_copy_from_unclear_ink_is_never_taken_from_the_store(tmp_path):
    pdf = tmp_path / "s.pdf"
    pdf.write_bytes(b"s")
    _store_of(tmp_path, pdf, [("cresc", np.full((8, 20), 200, np.uint8), "cresc.")], free=False)
    st, note = WS.load(pdf, tmp_path / "stores")
    assert st.looks[0].own_copies == [] and note["copies"] == 0


def test_a_path_with_no_file_behind_it_has_no_store(tmp_path):
    assert WS.load(tmp_path / "gone.pdf", tmp_path / "stores") == (None, {"why": "no_pdf"})


def test_never_the_pocket_litolff(tmp_path):
    pdf = tmp_path / "beethoven--imslp984073.pdf"
    pdf.write_bytes(b"s")
    with pytest.raises(SystemExit):
        WS.build(pdf, root=tmp_path)


def test_a_read_with_no_store_says_so_on_the_record(tmp_path, monkeypatch):
    pdf = tmp_path / "s.pdf"
    pdf.write_bytes(b"never built")
    monkeypatch.setattr(WS, "ROOT", tmp_path / "stores")
    log = Log()
    assert G.gather_word_store(log, pdf) is None
    said = [r for r in log.refusals(Q.LETTER_MOLD_FILL, R.DOCUMENT)]
    assert len(said) == 1 and said[0].detail["why"] == "none_built"
