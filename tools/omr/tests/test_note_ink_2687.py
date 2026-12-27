"""ROADMAP 2.687 -- a note is put together by its ink before anything is decided (STAGED; `staged/note_ink.py`, PURE; called
by `staged/note_stems.py` alone -- its wiring is tested in `test_note_stems_2687.py`).

Every case is REAL ink: eight crops of Sean's answered pages (full-size Litolff pages 1, 5, 8; Brahms page 1) with the
boxes the detector drew there and the written value his bar truth gives each note.  Nothing here is a drawing.  The
fixture holds the crops themselves, so the tests read no page and no record.

What each test can fail on is said in its docstring (CLAUDE.md rule 7: a control must be able to fail)."""
from __future__ import annotations

import json
import os
import re

import numpy as np
import pytest

from tools.omr.staged import note_ink as NI

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "note_ink_2687.npz")

#: Notes of the fixture the reader does NOT yet read as Sean wrote them, each with what it says and why.  The test
#: below fails when a note joins this list (a right reading lost) AND when one leaves it (the list is then stale).
KNOWN_MISSES = {
    "brahms_p1_violin_12": {
        "glyph/1/0/9/4/7": "bare",      # an inner stem of a beamed group in a crowded bar
        "glyph/1/0/9/4/18": "bare",
        "glyph/1/0/11/4/8": "bare",
    },
}


def _cases():
    z = np.load(FIXTURE)
    meta = json.loads(bytes(z["meta"]).decode())
    out = {}
    for name, m in meta.items():
        h, w = m["shape"]
        ink = np.unpackbits(z[name + "__ink"])[:h * w].reshape(h, w).astype(bool)
        staves = [NI.Staff(lines=tuple(s["lines"]), space=s["space"], x0=0.0, x1=1e9) for s in m["staves"]]
        page = NI.prepare(ink, staves, [tuple(b) for b in m["barlines"]])
        out[name] = (m, page, NI.assemble(page, m["heads"], m["boxes"]))
    return out


@pytest.fixture(scope="module")
def cases():
    return _cases()


def _tips(res):
    by = {}
    for n in res["notes"]:
        for h in n.heads:
            by.setdefault(h["key"], []).append(n)
    return by


def _says(note) -> str:
    t = note.tip
    if t["kind"] == "beam":
        return "beam:%d" % t["levels"]
    if t["kind"] == "flag":
        return "flag:%d" % t["hooks"]
    return t["kind"]


#: what the free end of the stem carries for each written value Sean gave
WANT = {"eighth": ("beam:1", "flag:1"), "16th": ("beam:2", "flag:2"), "quarter": ("bare",), "half": ("bare",)}


def test_every_judged_note_reads_as_sean_wrote_it_or_is_a_named_miss(cases):
    """Fails when the reader gives ANY of the fixture's judged notes a tip other than the one his written value needs
    (a right note changed), and when a named miss has since come right (the list is stale).  Silence -- no stem
    joined, `cannot_tell`, `not_read` -- is not an answer and is counted, never passed off as one."""
    wrong, silent, read, stale = [], 0, 0, []
    for name, (m, page, res) in cases.items():
        tips = _tips(res)
        for key, his in m["his"].items():
            want = WANT.get(his["type"])
            if want is None:
                continue
            said = [_says(n) for n in tips.get(key, [])]
            spoken = [s for s in said if s not in ("cannot_tell", "not_read")]
            known = KNOWN_MISSES.get(name, {}).get(key)
            if not spoken:
                silent += 1
                continue
            if all(s in want for s in spoken):
                read += 1
                if known:
                    stale.append((name, key))
                continue
            if known and known in spoken:
                continue
            wrong.append((name, key, his["who"], his["bar"], his["type"], said))
    assert wrong == []
    assert stale == []
    # round 2: 48 read, 7 silent -- one eighth went silent (Brahms Flute bar 14: its flag is cut by this crop's own right edge, and a hook
    # that runs on to the edge of what can be seen is not counted as a flag; on the whole page it reads one flag)
    assert read >= 48 and silent <= 7, (read, silent)


@pytest.mark.parametrize("name,key,want", [
    ("brahms_p1_violin_12", "glyph/1/0/10/4/11", "flag:1"),      # file: not written (flags_disagree)
    ("brahms_p1_timpani_8", "glyph/1/0/8/0/13", "beam:1"),       # file: not written (beams_ambiguous)
    ("litolff_p8_cello_273", "glyph/8/1/9/11/4", "flag:1"),      # file: not written (flag_ink_unread)
    ("litolff_p5_violin_156", "glyph/5/0/6/11/2", "beam:1"),     # file: not written (beams_ambiguous)
])
def test_four_eighths_lost_in_the_file_are_read_from_their_own_ink(cases, name, key, want):
    """Four notes Sean wrote as eighths that the written file lost at the length reader.  Fails when the stem is not
    joined to the head by ink, or its flag or beam is not found on it."""
    m, page, res = cases[name]
    assert m["his"][key]["type"] == "eighth" and m["his"][key]["file"] != "RIGHT"
    notes = _tips(res).get(key, [])
    assert len(notes) == 1
    assert _says(notes[0]) == want


def test_a_beam_lying_on_a_staff_line_meets_its_first_stem_through_the_line(cases):
    """LITOLFF MERGES.  Violin II bar 17: the beam's own thick ink starts a few pixels off the first stem and meets it
    through the staff line alone.  Fails when that stem reads bare (it did, before the second probe)."""
    m, page, res = cases["litolff_p1_violin2_17"]
    tips = _tips(res)
    for key, his in m["his"].items():
        assert his["type"] == "eighth"
        assert [_says(n) for n in tips[key] if n.tip["kind"] != "not_read"][-1] == "beam:1", key


def test_a_flag_that_leaves_its_stem_at_a_slant_is_one_hook(cases):
    """Brahms Flute bars 13-14.  Fails when a slanted flag, thin where it meets the stem, is missed (it was, when the
    band was counted on the stem's own edge) -- and when either quarter beside it grows a flag."""
    m, page, res = cases["brahms_p1_flute_13"]
    tips = _tips(res)
    got = {his["type"]: set() for his in m["his"].values()}
    for key, his in m["his"].items():
        got[his["type"]].update(_says(n) for n in tips[key])
    # bar 14's flag runs off this crop's right edge: that one may be silent here, never bare and never two
    assert got["quarter"] == {"bare"}
    assert "flag:1" in got["eighth"] and got["eighth"] <= {"flag:1", "cannot_tell"}


def test_a_word_under_a_down_stem_is_not_a_flag(cases):
    """Litolff Bassoons bar 39: `sf` stands right under the stem's end.  A flag or beam hangs BESIDE the stem's own
    rows; ink past its end is the stem's only as a beam that reaches another stem.  Fails when the word is read as a
    hook (it was)."""
    m, page, res = cases["litolff_p1_bassoons_39"]
    tips = _tips(res)
    said = [_says(n) for key, his in m["his"].items() if his["who"] == "Bassoons" for n in tips.get(key, [])]
    assert said and set(said) == {"bare"}


def test_a_hollow_head_is_joined_to_its_stem(cases):
    """Litolff Horn bar 168, two half notes.  Fails when a hollow head, whose rim is thin where the stem meets it, is
    left without a stem -- and "no stem found" is never the answer "a whole note" (rule 8)."""
    m, page, res = cases["litolff_p5_horn_168"]
    tips = _tips(res)
    for key, his in m["his"].items():
        if his["who"] == "Horn" and his["type"] == "half":
            assert tips.get(key), key
            assert all(h["by"] in ("touch", "hair", "rim") for n in tips[key] for h in n.heads)


def test_a_box_of_another_kind_drawn_on_a_notes_own_stem_is_found(cases):
    """Brahms Timpani bar 8: three quarter-rest boxes drawn on the stems of beamed eighths; Litolff Cello bar 273: a
    flat box drawn on the top of a stem.  Fails when the share of such a box's ink that is a JOINED stem's ink is
    low, and -- the other way -- when ANY other rest or sign box of the fixture is called a stem's."""
    named = {("brahms_p1_timpani_8", "glyph/1/0/7/0/10"), ("brahms_p1_timpani_8", "glyph/1/0/7/0/11"),
             ("brahms_p1_timpani_8", "glyph/1/0/7/0/15"), ("litolff_p8_cello_273", "glyph/8/1/8/11/7")}
    seen_other = 0
    for name, (m, page, res) in cases.items():
        cls = {b["key"]: b["cls"] for b in m["boxes"]}
        for key, b in res["boxes"].items():
            c = cls[key]
            if not (c.startswith("rest") or c.startswith("accidental") or c.startswith("key")):
                continue
            share = b.get("stem_share") or 0.0
            if (name, key) in named:
                assert share >= 0.6, (name, key, share)
            else:
                seen_other += 1
                assert share < 0.6, (name, key, c, share)
    assert seen_other >= 10


def test_a_barline_is_held_and_joins_no_head(cases):
    """Fails when an upright that fills a staff on a barline's column is offered to a head as its stem."""
    held = 0
    for name, (m, page, res) in cases.items():
        for s in page.strokes:
            if s.held:
                held += 1
                assert not s.heads, (name, s.id)
    assert held >= 3


def test_sizes_are_the_pages_own(cases):
    """Every cut is in staff spaces or staff-line thicknesses measured on the crop itself (ROADMAP 2.616).  Fails when
    the two publishers are given one line thickness."""
    lt = {m["plate"]: page.line_thick for m, page, res in cases.values()}
    assert 6.5 <= lt["Litolff full-size"] <= 9.0
    assert 4.0 <= lt["Brahms"] <= 6.5


def test_the_module_is_pure_and_has_one_caller():
    """The reader takes ink, staves and boxes and returns the joined notes; it imports nothing from the pipeline, reads no switch, and
    ONE module of the pipeline calls it (`note_stems`, round 2: the GATHER step that files what it reads).  Fails when a second reader
    of a stem's ink starts calling it on its own."""
    src = open(NI.__file__).read()
    assert "from tools" not in src and "import tools" not in src and "os.environ" not in src
    here = os.path.dirname(NI.__file__)
    callers = []
    for root, _, files in os.walk(here):
        for f in files:
            if f.endswith(".py") and f != "note_ink.py":
                text = open(os.path.join(root, f)).read()
                if re.search(r"(import\s+|\.)note_ink\b", text) is not None:
                    callers.append(f)
    assert callers == ["note_stems.py"]
