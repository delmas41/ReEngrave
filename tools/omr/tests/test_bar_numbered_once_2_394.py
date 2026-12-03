"""ROADMAP 2.394 -- A BAR IS NUMBERED ONCE AND CARRIES ONE KEY (STAGED EXPORT).

The cause (read from the saved Brahms 1 mvt 1 exports, 2026-12-03): the
"repeated bar numbers" and the "bar with two keys" are the FIRST and SECOND
ENDING, two separate measures sharing a number by Sean's ruling 2026-10-11
("the 2nd ending reuses the 1st ending's bar numbers", `_EndingPlan`). The first
ending's bar holds the old key, the second ending's bar the new one. Grouped by
number they look doubled; grouped by measure nothing is. This control is the
real Brahms p10 part P4 slice (bars 10-12 and the second ending's first bar):
a number is reused ONLY across the two endings, no measure carries two keys,
and no note of either ending is lost.
"""
import collections
import pathlib

from lxml import etree

SLICE = pathlib.Path(__file__).parent / "data" / "p10_endings_2_394.musicxml"


def _measures():
    return list(etree.parse(str(SLICE)).iterfind(".//measure"))


def _ending(m):
    e = m.find("barline/ending")
    return None if e is None else (e.get("number"), e.get("type"))


def test_a_number_repeats_only_across_the_two_endings():
    ms = _measures()
    by_number = collections.defaultdict(list)
    for i, m in enumerate(ms):
        by_number[m.get("number")].append(i)
    repeated = {n: ix for n, ix in by_number.items() if len(ix) > 1}
    assert repeated, "the slice must hold the second ending's reused number"
    for n, ix in repeated.items():
        assert ix == sorted(ix) and ix[1] > ix[0]
        assert ms[ix[1]].find("barline[@location='left']/ending") is not None, \
            f"number {n}: the later bar must open an ending"


def test_no_measure_carries_two_keys():
    for m in _measures():
        assert len(m.findall(".//key")) <= 1, m.get("number")


def test_the_two_endings_keep_their_own_notes_and_keys():
    ms = _measures()
    first = [m for m in ms if m.get("number") == "11"]
    assert len(first) == 2
    fifths = [m.findtext(".//key/fifths") for m in first]
    assert fifths == ["-3", "2"]          # old key, then the new key
    assert [len(m.findall("note")) for m in first] == [6, 5]   # nothing dropped
