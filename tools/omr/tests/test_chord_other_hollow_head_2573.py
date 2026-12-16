"""ROADMAP 2.573 -- the chord's other hollow head, counted by its white inside (STAGED GATHER, `OMR_CHORDS_OTHER_HOLLOW_HEAD`, default
OFF; rule `dyad_head_rescue.other_hollow_heads`).

Controls are REAL pixels (rule 7): the page binary GATHER reads (Litolff Beethoven 5/i pp 2-3, Brahms 1/i p1), cropped round each case
with the record's own boxes and staff lines (`fixtures/chord_other_hollow_head_2573.npz`, cut by
`benchmarks/chords-other-hollow-head-2573-2026-12/mkfix.py`). His bar truth names every mark:

* `found_*` -- Litolff p2 Clarinets bars 44 and 45, A4 a third under C5 (two hollow rings joined on one stem), heads the rescue wrote
  RIGHT; with the boxes over A4 taken away the reader finds A4 at its step, and nothing else. Each fails when its fact is removed:
  the white filled (blank ink), the ring moved three steps off, a box put back over it (held), the mate's white filled (a black head).
* `held_*` -- the same with every box kept: a head already read is never copied.
* `cand_*` -- all 107 hollow candidates the chord rescue refused on those pages (on a lost head 5, a read head 29, no note 73): the
  reader proposes none (the micro test). One of them, Litolff p2 Horns bar 24 D5 (one half note ON a line, its white cut in two by the
  line), is the one-ring control: with the two halves not joined into one white it is split into a second head.
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import dyad_head_rescue as DHR

FIX = pathlib.Path(__file__).parent / "fixtures" / "chord_other_hollow_head_2573.npz"


def _cases():
    z = np.load(FIX)
    return [(m, z[m["name"]]) for m in json.loads(str(z["meta"]))]


CASES = _cases()
FOUND = [c for c in CASES if c[0]["kind"] == "found"]
HELD = [c for c in CASES if c[0]["kind"] == "held"]
CANDS = [c for c in CASES if c[0]["kind"] == "cand"]


def _run(m, b, **over):
    a = dict(heads=m["heads"], seen=m["seen"], foreign=m["foreign"])
    a.update(over)
    return DHR.other_hollow_heads(b, m["cand"], a["heads"], a["seen"], a["foreign"], m["space"], m["line_ys"], bar_span=m["span"])


def _at_target(m, reads):
    tx, ty = m["target"]
    pad = 0.2 * m["space"]
    return [r for r in reads if r["box"][0] - pad <= tx <= r["box"][2] + pad and r["box"][1] - pad <= ty <= r["box"][3] + pad]


def test_fixture_counts():
    assert len(FOUND) == 2 and len(HELD) == 2 and len(CANDS) == 107
    assert sum(1 for m, _ in CANDS if m["on"] == "lost") == 5 and sum(1 for m, _ in CANDS if m["on"] == "read") == 29


def test_flag_default_off(monkeypatch):
    monkeypatch.delenv(DHR.OTHER_ENV, raising=False)
    assert DHR.other_enabled() is False
    monkeypatch.setenv(DHR.OTHER_ENV, "1")
    assert DHR.other_enabled() is True


@pytest.mark.parametrize("m,b", FOUND, ids=[c[0]["name"] for c in FOUND])
def test_found_the_unboxed_third(m, b):
    reads, _ref = _run(m, b)
    assert len(reads) == 1 and _at_target(m, reads), reads
    r = reads[0]
    assert r["how"] == "same_column" and 0.9 <= r["dy_sp"] <= 1.1          # a third: two steps
    # the ring's own box: about a head, never the two rings together
    w, h = (r["box"][2] - r["box"][0]) / m["space"], (r["box"][3] - r["box"][1]) / m["space"]
    assert 0.8 <= w <= 1.7 and 0.8 <= h <= 1.5


@pytest.mark.parametrize("m,b", FOUND, ids=[c[0]["name"] for c in FOUND])
def test_found_fails_when_its_white_is_filled(m, b):
    """Blank ink, no white inside: nothing read (never a head without its inside)."""
    reads, _ = _run(m, b)
    x0, y0, x1, y1 = (int(round(v)) for v in reads[0]["place"])
    b2 = b.copy()
    b2[y0:y1, x0:x1] = 0
    assert _run(m, b2)[0] == []


@pytest.mark.parametrize("m,b", FOUND, ids=[c[0]["name"] for c in FOUND])
def test_found_fails_three_steps_off(m, b):
    """The ring moved three steps (a space and a half) from its mate: no longer one or two steps -- refused."""
    reads, _ = _run(m, b)
    r = reads[0]
    sp = m["space"]
    x0, y0, x1, y1 = (int(round(v)) for v in r["box"])
    ring = b[y0:y1, x0:x1].copy()
    b2 = b.copy()
    b2[y0:y1, x0:x1] = 255
    d = int(round(0.5 * sp)) * (1 if r["step"] > r["partner_step"] else -1)   # one more step away from the mate (third -> fourth+)
    d = int(round(1.5 * sp)) * (1 if d > 0 else -1)
    b2[y0 + d:y1 + d, x0:x1] = ring
    cand = list(m["cand"])
    cand[1] += d
    cand[3] += d
    got, _ = DHR.other_hollow_heads(b2, cand, m["heads"], m["seen"], m["foreign"], sp, m["line_ys"], bar_span=m["span"])
    assert got == []


@pytest.mark.parametrize("m,b", HELD, ids=[c[0]["name"] for c in HELD])
def test_held_is_never_copied(m, b):
    reads, ref = _run(m, b)
    assert reads == [] and any(r["why"] == "a_read_head_holds_it" for r in ref)


@pytest.mark.parametrize("m,b", FOUND, ids=[c[0]["name"] for c in FOUND])
def test_found_fails_when_a_box_holds_it(m, b):
    """Cover the found ring with a head box (another reader's): refused, never a second copy."""
    reads, _ = _run(m, b)
    box = list(reads[0]["box"])
    again, ref = _run(m, b, seen=list(m["seen"]) + [box])
    assert again == [] and any(r["why"] == "a_read_head_holds_it" for r in ref)


@pytest.mark.parametrize("m,b", FOUND, ids=[c[0]["name"] for c in FOUND])
def test_found_fails_on_a_black_heads_stem(m, b):
    """Fill the read mate's white (a black head): never on a black head's stem by this rule."""
    reads, _ = _run(m, b)
    r = reads[0]
    mate = m["heads"][r["partner"]]
    b2 = b.copy()
    x0, y0, x1, y1 = (int(round(v)) for v in mate)
    # paint every white enclosed in the mate's box black, but not the found ring's own white
    fx0, fy0, fx1, fy1 = (int(round(v)) for v in r["place"])
    sub = b2[y0:y1, x0:x1]
    keep = b[fy0:fy1, fx0:fx1].copy()
    sub[sub != 0] = 0
    b2[fy0:fy1, fx0:fx1] = keep
    got, _ = DHR.other_hollow_heads(b2, m["cand"], m["heads"], m["seen"], m["foreign"], m["space"], m["line_ys"], bar_span=m["span"])
    assert got == []


@pytest.mark.parametrize("m,b", FOUND, ids=[c[0]["name"] for c in FOUND])
def test_blank_paper_refused(m, b):
    """The candidate box moved onto blank paper beside the chord: no white, nothing read."""
    sp = m["space"]
    b2 = np.full_like(b, 255)
    got, ref = _run(m, b2)
    assert got == [] and ref and ref[0]["why"] == "no_white_inside"


@pytest.mark.parametrize("m,b", CANDS, ids=[c[0]["name"] for c in CANDS])
def test_refused_candidates_propose_nothing(m, b):
    """The micro test: on every refused candidate of Litolff pp 2-3 and Brahms p1 the reader proposes no head (0 copies of a read head,
    0 on no note; and -- the lane's finding -- 0 of the 5 on lost heads, which are boxed and lost later, worn open rings or a sixth)."""
    reads, _ref = _run(m, b)
    assert reads == []


def test_one_ring_control_fails_without_the_halves_joined(monkeypatch):
    """Litolff p2 Horns bar 24 D5: one half note on a line; its white is cut in two by the line. Joined, the one white is the read head's
    own; with the halves never joined (`OTHER_HALF_FROM_LINE_SP` 0) the lower half reads as a second head -- the control can fail."""
    m, b = next(c for c in CANDS if c[0]["where"] == "Horns bar 24")
    assert _run(m, b)[0] == []
    monkeypatch.setattr(DHR, "OTHER_HALF_FROM_LINE_SP", 0.0)
    assert any(_run(mm, bb)[0] for mm, bb in CANDS if mm["where"] == "Horns bar 24")


@pytest.mark.parametrize("m,b", FOUND, ids=[c[0]["name"] for c in FOUND])
def test_gather_wiring_files_one_rescue_box(m, b):
    """`gather.gather_chord_other_hollow_heads` on the real crop (one cell, the crop its page): the read is APPENDED to the cell's
    detections as a hollow head under the rescue reader, `source` `dyad_head_rescue`, `read_as` `chord_other_hollow_head`, the box the
    ring's own at its step; the boxes already there are unchanged; a second call adds nothing (the new head is seen)."""
    import types
    from tools.omr.staged import gather as G
    from tools.omr.staged.record import Log, Q
    from tools.omr.template_matcher import SymbolDetection
    H, W = b.shape
    cell = types.SimpleNamespace(page_index=0, staff_index=0, measure_index=0, bbox_page_px=(0.0, 0.0, float(W), float(H)),
                                 upscale_factor=1.0, staff_line_ys_canonical=list(m["line_ys"]), image=None)

    def det(name, q, conf):
        return SymbolDetection(cell=cell, smufl_name=name, category="notehead", x_canonical=int(round(q[0])), y_canonical=int(round(q[1])),
                               width_canonical=int(round(q[2] - q[0])), height_canonical=int(round(q[3] - q[1])), confidence=conf)
    existing = [det("noteheadHalfOnLine", q, 0.5) for q in m["heads"]]

    class Stub:
        def detect(self, c, conf_threshold=0.25, imgsz=None):
            return [det("noteheadHalfInSpace", m["cand"], 0.14)]
    key = "cell/0/0/0/0"
    detections = {key: list(existing)}
    pws = types.SimpleNamespace(page=types.SimpleNamespace(binary=b), staves=[])
    log = Log()
    G.gather_chord_other_hollow_heads(log, [cell], {0: (0, 0)}, detections, detector=Stub(), pws=pws)
    added = detections[key][len(existing):]
    assert len(added) == 1 and added[0].smufl_name.startswith("noteheadHalf")
    rows = [o for o in log._obs.values() if o.quantity == Q.GLYPH_BOX and (o.detail or {}).get("read_as") == DHR.OTHER_SOURCE_READ]
    assert len(rows) == 1 and rows[0].detail["source"] == "dyad_head_rescue" and DHR.is_other_hollow(rows[0].detail)
    assert detections[key][:len(existing)] == existing
    G.gather_chord_other_hollow_heads(log, [cell], {0: (0, 0)}, detections, detector=Stub(), pws=pws)
    assert len(detections[key]) == len(existing) + 1
