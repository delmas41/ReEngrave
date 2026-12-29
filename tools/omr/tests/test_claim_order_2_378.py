"""ROADMAP 2.378 stage 1 -- the claim order as data, and the derived check that holds the code to it. Fast tier: files no row, runs no gather.

Every control here is shown to FAIL where it is planted and to PASS on the real tree. The real tree's disagreements are `ACCEPTED_GAPS`; a control that
removes one gap line must see its own finding go red, and a gap nothing finds any more must go red as STALE.
"""
import dataclasses
import pathlib
import subprocess
import sys

from tools.omr.staged import claim_order as CO
from tools.omr.staged import stroke_owner as SO

ROOT = pathlib.Path(__file__).resolve().parents[3]
BY = {c.name: c for c in CO.CLAIM_ORDER}


def _without(*gap_ids):
    return {k: v for k, v in CO.ACCEPTED_GAPS.items() if k not in gap_ids}


def _swapped(a, b):
    names = [c.name for c in CO.CLAIM_ORDER]
    i, j = names.index(a), names.index(b)
    out = list(CO.CLAIM_ORDER)
    out[i], out[j] = out[j], out[i]
    return out


def _readers():
    return [c.reader for c in CO.CLAIM_ORDER if c.reader != CO.SETTLE]


# ── the real tree ────────────────────────────────────────────────────────────────────────────────────────────────

def test_the_real_tree_with_its_real_gaps_is_green():
    assert CO.check() == []


def test_every_accepted_gap_is_found_and_every_finding_is_accepted():
    found = CO.findings()
    covered = [i for g in CO.ACCEPTED_GAPS.values() for i in g.finds]
    assert sorted(found) == sorted(covered), (sorted(set(found) - set(covered)), sorted(set(covered) - set(found)))
    assert len(covered) == len(set(covered)), "one finding is accepted by two gaps"


def test_every_gap_has_a_plain_reason_and_a_home():
    for gid, g in CO.ACCEPTED_GAPS.items():
        assert len(g.reason) > 40 and g.belongs_to and g.finds, gid


def test_the_list_is_imported_without_the_capture_readout():
    """`stroke_owner` will read the list in stage 2, so importing it must not pull `claim_readout` (the library tooling). numpy is loaded by the staged
    package's own __init__, so it costs nothing extra; the readout half stays lazy."""
    code = "import sys; import tools.omr.staged.claim_order as C; assert C.CLAIM_ORDER; assert 'tools.omr.staged.claim_readout' not in sys.modules"
    r = subprocess.run([sys.executable, "-c", code], cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-400:]


def test_the_plain_words_list_prints_every_claimant_and_every_gap(capsys):
    assert CO.main(["list"]) == 0
    out = capsys.readouterr().out
    for c in CO.CLAIM_ORDER:
        assert c.word in out
    for gid in CO.ACCEPTED_GAPS:
        assert gid in out


def test_names_are_unique_and_every_default_matches_its_flag():
    assert len(set(CO.NAMES)) == len(CO.NAMES)
    off = {c.name for c in CO.CLAIM_ORDER if not c.default_on}
    assert off == {"claim_names", "page_stems", "page_beams"}      # 2.687: note_stems ON since 2026-12-29; 2.402: beam_ink landed ON 2026-12-10; 2.707: the two text claims ON since landing run 16; 2.687 note_stems built OFF
    for c in CO.CLAIM_ORDER:
        if c.flag:
            assert CO.default_of(c.flag) == c.default_on, c.name


# ── (a) the gather call order is read from gather.gather()'s own AST ─────────────────────────────────────────────

def test_a_the_derived_sequence_holds_the_readers_at_their_real_relative_positions():
    names = set(_readers()) | {c.reads for c in CO.CLAIM_ORDER if c.reads}
    seq = CO.gather_call_sequence(names)
    got = [n for n, _ in seq]
    lines = [ln for _, ln in seq]
    assert lines == sorted(lines)
    # the readers' real order in gather.gather(): barline, the arc trace, the arc claim, the hairpin read, the hairpin claim, ... the header, words, the page claims
    want = ["gather_barline_claim", "gather_system_arcs", "gather_arc_claim", "gather_wedge_boxes", "gather_hairpin_claim", "gather_meter_object",
            "gather_text_meter_claims", "gather_clef_pagewide", "gather_claimed_register", "gather_key_signature_claim", "gather_key_object", "gather_key_change", "gather_clef_slot_claim",
            "gather_page_claims", "gather_text_word_echo_claims", "gather_page_claim_names", "gather_page_claim_boxes", "gather_page_tremolo", "gather_page_accidental_ink",
            "gather_not_a_note_first", "file_one_claims", "gather_page_stems", "gather_page_beams", "gather_beam_ink", "gather_page_arcs",
            "gather_note_marks",                                  # ROADMAP 2.719: the last step of the pass, after every mark one of them could be mistaken for
            "gather_note_stems"]                                  # 2.687: the stems read once from their ink, after the page-wide pass
    assert got == want


def test_a_a_swap_of_two_entries_of_the_list_is_red_and_names_the_pair():
    bad = CO.check(_swapped("meter_object", "clef"), derive_flags=False)
    msgs = [p for p in bad if "CLAIM_ORDER a:" in p]
    assert msgs, bad
    assert any("gather_meter_object" in m and "gather_clef_pagewide" in m for m in msgs), msgs
    # a second, far-apart swap: the barline and the slur claim
    bad2 = CO.check(_swapped("barline", "arc"), derive_flags=False)
    assert any("CLAIM_ORDER a:" in p and "gather_barline_claim" in p and "gather_arc_claim" in p for p in bad2), bad2
    assert CO.check(derive_flags=False) == []                         # and the unplanted list passes


def test_a_a_swapped_gather_call_sequence_is_red_and_names_the_pair():
    names = set(_readers()) | {c.reads for c in CO.CLAIM_ORDER if c.reads}
    seq = [n for n, _ in CO.gather_call_sequence(names)]
    i, j = seq.index("gather_page_tremolo"), seq.index("gather_page_accidental_ink")
    seq[i], seq[j] = seq[j], seq[i]
    bad = CO.check(calls=seq, derive_flags=False)
    assert any(p.startswith("CLAIM_ORDER a:gather_page_accidental_ink<gather_page_tremolo") for p in bad), bad


def test_a_the_sequence_is_read_from_the_file_given_not_from_a_list(tmp_path):
    """Swap two calls in a file the derivation is GIVEN: the derived sequence follows that file, so (a) turns red from the code alone. The file is written here from the real
    derived sequence (a `gather()` of plain calls, two of them exchanged), so the test reads no source of the tree and cannot go stale with `gather.py`'s own layout."""
    names = set(_readers()) | {c.reads for c in CO.CLAIM_ORDER if c.reads}
    real = [n for n, _ in CO.gather_call_sequence(names)]
    i, j = real.index("gather_meter_object"), real.index("gather_clef_pagewide")
    assert i < j
    given = list(real)
    given[i], given[j] = given[j], given[i]
    p = tmp_path / "gather_given.py"
    p.write_text("def gather():\n" + "".join("    %s()\n" % n for n in given))
    seq = [n for n, _ in CO.gather_call_sequence(names, path=p)]
    assert seq == given and seq.index("gather_clef_pagewide") < seq.index("gather_meter_object")
    bad = CO.check(calls=seq, derive_flags=False)
    assert any("CLAIM_ORDER a:gather_clef_pagewide<gather_meter_object" in p_ for p_ in bad), bad
    p.write_text("def gather():\n" + "".join("    %s()\n" % n for n in real))              # the control: the unswapped file is the real order, and passes
    assert [n for n, _ in CO.gather_call_sequence(names, path=p)] == real


def test_a_a_reader_called_twice_cannot_be_placed():
    seq = [n for n, _ in CO.gather_call_sequence(set(_readers()) | {c.reads for c in CO.CLAIM_ORDER if c.reads})] + ["gather_barline_claim"]
    assert any("x:calls:gather_barline_claim" in p for p in CO.check(calls=seq, derive_flags=False))


# ── (b) TIERS / CONSUMERS / LAYERS against the list ──────────────────────────────────────────────────────────────

def test_b_a_family_moved_to_another_tier_is_red():
    tiers = [tuple(t) for t in SO.TIERS]
    tiers[0] = tuple(f for f in tiers[0] if f != "barline")
    tiers[1] = tiers[1] + ("barline",)
    bad = CO.check(tiers=tiers, derive_flags=False)
    assert any("b:tiers:barline:barline" in p and "tier 0" in p and "tier 1" in p for p in bad), bad


def test_b_a_family_the_list_does_not_claim_as_is_red():
    tiers = [tuple(t) for t in SO.TIERS] + [("brand_new_family",)]
    bad = CO.check(tiers=tiers, derive_flags=False)
    assert any("b:tiers:uncovered:brand_new_family" in p for p in bad), bad


def test_b_a_tier_order_the_list_does_not_follow_is_red():
    bad = CO.check(_swapped("whole_rest", "rest_box"), derive_flags=False)
    assert any("b:tiers:order:" in p for p in bad), bad


def test_b_a_layer_order_swap_is_a_new_finding():
    layers = list(CO.LAYERS)
    i, j = CO.LAYER_NAMES.index("head"), CO.LAYER_NAMES.index("rest")
    layers[i], layers[j] = layers[j], layers[i]
    bad = CO.check(layers=layers, derive_flags=False)
    assert any("CLAIM_ORDER b:layers:" in p for p in bad), bad               # a pair the accepted gaps do not cover
    assert any("STALE gap" in p for p in bad), bad                           # and gaps that the swap closed


def test_b_the_two_key_kinds_sort_the_way_the_list_assumes():
    k = CO.key_kinds_sort_order()
    assert k["glyph"] < k["obs"], k


# ── (c) a reader asks for a claim filed after it runs: the clef ──────────────────────────────────────────────────

def test_c_the_clef_case_Sean_nine_Brahms_p10_bass_clef_tiles_ROADMAP_2_376():
    """`gather_clef_pagewide` collects the key, header-column and bracket claims into its held list at gather.py's `owned = (...)`, but the call runs BEFORE
    they are filed (ROADMAP 2.376; Sean's nine Brahms p10 bass-clef tiles). With its accepted-gap line removed (c) is red and names all three."""
    assert CO.asks_from_source("gather_clef_pagewide", "owned") == ("key_signature", "meter", "leading_column", "bracket")
    bad = CO.check(gaps=_without("clef_asks_what_is_not_filed_yet"), derive_flags=False)
    got = {p.split(" -- ")[0].split("CLAIM_ORDER ")[1] for p in bad if "CLAIM_ORDER c:" in p}
    assert got == {"c:clef>key_signature", "c:clef>leading_column", "c:clef>bracket"}, bad
    assert all("gather_clef_pagewide" in p for p in bad if "CLAIM_ORDER c:" in p)
    assert not any("c:clef>meter" in p for p in bad)                 # the meter IS filed before it: not a finding


def test_c_a_declared_ask_that_disagrees_with_the_readers_own_source_is_red():
    wrong = dataclasses.replace(BY["clef"], asks=("key_signature", "meter", "leading_column"))
    order = [wrong if c.name == "clef" else c for c in CO.CLAIM_ORDER]
    assert any("x:asks:clef" in p for p in CO.check(order, derive_flags=False))


def test_c_a_reader_that_reads_claim_rows_cannot_be_declared_to_ask_nothing():
    mute = dataclasses.replace(BY["column"], asks=())
    order = [mute if c.name == "column" else c for c in CO.CLAIM_ORDER]
    assert any("x:asks:column" in p for p in CO.check(order, derive_flags=False))


def test_c_the_ask_is_a_real_ask_not_vacuous():
    """An ask of a claim filed BEFORE the reader is fine; the same ask moved to a later filer is the finding."""
    early = dataclasses.replace(BY["barline"], asks=("meter",))       # the meter is filed after the barline: planted
    order = [early if c.name == "barline" else c for c in CO.CLAIM_ORDER]
    bad = CO.check(order, derive_flags=False)
    assert any("c:barline>meter" in p for p in bad), bad


# ── (d) a reader placed after a claim on its own ink must ask it ─────────────────────────────────────────────────

def test_d_the_slur_trace_before_the_header_marks_and_words():
    bad = CO.check(gaps=_without("slur_trace_before_header_marks_and_words", "hairpin_read_after_slur_trace", "clef_reads_barline_ink"), derive_flags=False)
    ids = {p.split(" -- ")[0].split("CLAIM_ORDER ")[1] for p in bad if "CLAIM_ORDER d:" in p}
    assert ids == {"d:clef>arc", "d:key_claim>arc", "d:key_object>arc", "d:meter_object>arc", "d:word>arc", "d:hairpin>arc", "d:clef>barline"}, ids


def test_d_adding_the_ask_closes_the_finding_and_the_gap_line_must_leave():
    asks_arc = dataclasses.replace(BY["hairpin"], asks=("arc",))
    order = [asks_arc if c.name == "hairpin" else c for c in CO.CLAIM_ORDER]
    bad = CO.check(order, derive_flags=False)
    assert not any("CLAIM_ORDER d:hairpin>arc" in p for p in bad)
    assert any("STALE gap hairpin_read_after_slur_trace" in p for p in bad)       # the fix deletes its gap line


def test_d_a_fresh_fault_is_a_new_red_line():
    contentions = list(CO.CONTENTIONS) + [("hairpin", "tremolo", "planted")]
    bad = CO.check(contentions=contentions, derive_flags=False)
    assert any("CLAIM_ORDER d:tremolo>hairpin" in p for p in bad), bad


# ── (e) Brahms tile 17: two tier-0 claimants ordered only by a key string ────────────────────────────────────────

def test_e_Brahms_tile_17_the_detector_meter_box_beats_the_barline_by_alphabet_ROADMAP_2_371_r2():
    """Sean, 'part of a barline': a detector time-signature box (`glyph/...`) sorts before the barline's filed row (`obs:...`), so it wins the column. The only
    rule that ranks the barline first, `OMR_PAGE_CLAIM_TAKES_ITS_STROKES`, is OFF by default."""
    assert CO.default_of("tools.omr.staged.adjudicators.stroke_owner:page_claim_takes_its_strokes") is False
    bad = CO.check(gaps=_without("meter_box_beats_barline_by_key_string"), derive_flags=False)
    e = [p for p in bad if "CLAIM_ORDER e:" in p]
    assert len(e) == 1 and "meter_box" in e[0] and "barline" in e[0] and "key strings" in e[0], bad


def test_e_a_rule_that_is_on_closes_it_and_a_rule_that_is_off_does_not():
    # a rule that is ON by default (a stand-in predicate) closes the finding; the real rule, OFF by default, leaves it
    on = dataclasses.replace(BY["barline"], ranked_over=(("meter_box", "tools.omr.staged.stroke_owner:whole_rest_claims"),))
    order = [on if c.name == "barline" else c for c in CO.CLAIM_ORDER]
    assert not any("CLAIM_ORDER e:" in p for p in CO.check(order, gaps=_without("meter_box_beats_barline_by_key_string"), derive_flags=False))
    assert any("CLAIM_ORDER e:" in p for p in CO.check(gaps=_without("meter_box_beats_barline_by_key_string"), derive_flags=False))


# ── stale gaps ───────────────────────────────────────────────────────────────────────────────────────────────────

def test_a_gap_that_matches_nothing_is_red_as_stale():
    gaps = dict(CO.ACCEPTED_GAPS)
    gaps["a_gap_nothing_finds"] = CO.Gap("a closed gap that was never deleted from the list", "none", ("d:nothing>nowhere",))
    bad = CO.check(gaps=gaps, derive_flags=False)
    assert any("STALE gap a_gap_nothing_finds" in p and "d:nothing>nowhere" in p for p in bad), bad


def test_a_gap_goes_stale_when_the_code_stops_disagreeing():
    """Remove the contention the slur gaps rest on: the real gap lines are then stale, not silently green."""
    bad = CO.check(contentions=[c for c in CO.CONTENTIONS if c[0] != "arc"], derive_flags=False)
    assert any("STALE gap slur_trace_before_header_marks_and_words" in p for p in bad), bad


# ── the wiring question ─────────────────────────────────────────────────────────────────────────────────────────

def test_wiring_asks_the_question_and_it_reached_its_subject():
    from tools.omr.staged import wiring
    q = wiring.claim_order()
    assert q["problems"] == [] and q["entries"] == len(CO.CLAIM_ORDER) and q["gather_calls_derived"] >= 15 and q["accepted"] == q["findings"] > 0
    assert CO.DERIVED_CHECK is True
