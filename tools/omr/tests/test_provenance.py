"""ROADMAP 2.650 round 1: the provenance registry, table and check (`tools/omr/staged/provenance.py`).

Every row below is a REAL record row, copied word for word from the 12-22 full-size Litolff gathers (Probe CR's `place_wrong_cases.json`):
three far heads his bars say are on the wrong line, each placed by a ledger line found at the box's staff-side edge. Each control is run
where it fails first (a word removed, a word nobody filed, a planted entry with no word)."""
import copy

from tools.omr.staged import provenance as P

# f013 glyph/1/1/0/12/8 (Flutes bar 46, written Bb5, his C6); f0259 glyph/9/1/0/0/11 (Flute bar 288, written D6, his C6);
# f078 glyph/7/0/6/18/1 (Violin bar 224, written B3, his A3)
FAR_AT_BOX_EDGE = [
    ("glyph/1/1/0/12/8", -3, -4.66, "in the space beyond ledger 1 (staff_side_edge; 0 between it and the staff, 1.49 sp out)", "detector"),
    ("glyph/9/1/0/0/11", -5, -4.9, "in the space beyond ledger 2 (staff_side_edge; 1 between it and the staff, 2.03 sp out)", "detector"),
    ("glyph/7/0/6/18/1", 11, 12.368, "in the space beyond ledger 1 (staff_side_edge; 0 between it and the staff, 1.10 sp out)", "detector"),
]
# f013 glyph/1/0/2/1/3: a far head whose line was a jut read on the head's own ink (`_jut_from_head_ink`), not a box edge
FAR_THROUGH_THE_MIDDLE = ("glyph/1/0/2/1/3", 10, 10.02, "on ledger 1 (through_the_middle; 0 between it and the staff, 0.98 sp out)", "detector")


def _far_record(cases):
    obs = []
    for s, pos, plain, why, src in cases:
        obs.append({"subject": s, "quantity": "notehead_staff_position", "value": plain, "detail": {"rounded": int(round(plain))}})
        obs.append({"subject": s, "quantity": "far_head_ledger_position", "value": pos,
                    "detail": {"ledger_reason": why, "box_source": src, "geometry_position": int(round(plain))}})
    return {"record": {"observations": obs, "abstentions": [], "verdicts": []}}


def test_far_heads_at_a_box_edge_are_box():
    ix = P.Index(_far_record(FAR_AT_BOX_EDGE))
    for s, *_ in FAR_AT_BOX_EDGE:
        key, cls, word = P.head_place(ix, s)
        assert (key, cls, word) == ("head_place_beyond", P.BOX, "staff_side_edge")


def test_a_jut_on_the_heads_own_ink_is_ink_and_probe_crs_split_calls_it_box():
    ix = P.Index(_far_record([FAR_THROUGH_THE_MIDDLE]))
    assert P.head_place(ix, FAR_THROUGH_THE_MIDDLE[0])[1] == P.INK
    assert P.head_place(ix, FAR_THROUGH_THE_MIDDLE[0], P.FAR_HOW_PROBE_CR)[1] == P.BOX


def test_the_same_row_with_its_word_removed_is_unsaid():
    rec = _far_record(FAR_AT_BOX_EDGE[:1])
    gone = copy.deepcopy(rec)
    for o in gone["record"]["observations"]:
        if o["quantity"] == "far_head_ledger_position":
            o["detail"]["ledger_reason"] = "in the space beyond ledger 1"      # the how cut out of the reason
    assert P.head_place(P.Index(rec), FAR_AT_BOX_EDGE[0][0])[1] == P.BOX       # the control fails first: with its word it is box
    assert P.head_place(P.Index(gone), FAR_AT_BOX_EDGE[0][0])[1] == P.UNSAID


def test_an_unknown_word_is_unsaid_never_ink():
    rec = _far_record(FAR_AT_BOX_EDGE[:1])
    for o in rec["record"]["observations"]:
        if o["quantity"] == "far_head_ledger_position":
            o["detail"]["ledger_reason"] = "in the space beyond ledger 1 (ink_looking_new_word; 0 between it and the staff, 1.49 sp out)"
    key, cls, word = P.head_place(P.Index(rec), FAR_AT_BOX_EDGE[0][0])
    assert word == "ink_looking_new_word" and cls == P.UNSAID
    assert P.classify(P.IN_STAFF, "head_place_from_ink_v2") == P.UNSAID
    assert P.classify(P.IN_STAFF, None) == P.UNSAID


def test_in_staff_words():
    def one(detail):
        rec = {"observations": [{"subject": "glyph/0/0/0/0/1", "quantity": "notehead_staff_position_ink", "value": 2.0, "detail": detail}]}
        return P.head_place(P.Index(rec), "glyph/0/0/0/0/1")[1:]
    assert one({"head_place_from_ink": 2, "detector_position_float": 2.78}) == (P.INK, "head_place_from_ink")
    assert one({"head_place_refused": "no reading of the head's own ink fits"}) == (P.BOX, "refused:box_centre")
    assert one({"head_place_refused": "x", "from_head_cut": "obs:1"}) == (P.INK, "refused:from_head_cut")
    # 2.516's move refused: the place stands as before it, the box centre (Probe CR counted these as ink)
    assert one({"head_place_refused": "x", "stacked_upper_refused": "second_with_lower_not_moved", "stacked_upper_step": 3}) == \
        (P.BOX, "refused:stacked_refused_box_centre")
    assert one({"residual": 0.0}) == (P.UNSAID, None)


def test_the_check_counts_unsaid_entries_and_a_planted_one_raises_it_by_one():
    base = P.check()
    assert base and all(("no row says ink or box" in f) or ("only the reason's name" in f) for f in base)
    unsaid = [e.key for e in P.REGISTRY if e.status == "unsaid"]
    assert sum("no row says ink or box" in f for f in base) == len(unsaid)
    planted = P.REGISTRY + (P.Entry("planted", "a planted value", "nowhere", None, None, {}, "said"),)
    assert len(P.check(planted)) == len(base) + 1


def test_registry_is_closed():
    keys = [e.key for e in P.REGISTRY]
    assert len(keys) == len(set(keys))
    for e in P.REGISTRY:
        assert e.status in P.STATUSES
        assert all(c in (P.INK, P.BOX, P.BOTH, P.UNSAID, None) for c in e.values.values())
        if e.status == "unsaid":
            assert e.word is None and e.round2


def test_table_pairs_wrong_rows_by_place():
    rec = _far_record(FAR_AT_BOX_EDGE[:1])
    hosts = [{"kind": "note", "rg": "glyph/1/1/0/12/8", "page": 1, "pitch": "B-15", "blue": False}]
    truth = [{"rows": [{"kind": "pitch", "move": "wrong->wrong", "page": 1, "system": 1, "staff": 0, "cell": 12, "off": "Bb5", "truth": "C6"},
                       {"kind": "pitch", "move": "wrong->wrong", "page": 1, "system": 1, "staff": 0, "cell": 13, "off": "Bb5", "truth": "C6"}]}]
    res = P.table(rec, {"hosts": hosts}, truth)
    c = res["cells"][("head_place_beyond", P.BOX, "plain")]
    assert c["n"] == 1 and c["wrong"] == 1
    assert res["pairing"]["unpaired"]["pitch"] == 1
