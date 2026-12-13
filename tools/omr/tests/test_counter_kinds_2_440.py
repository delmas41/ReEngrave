"""ROADMAP 2.440 -- every export counter says what it counts (tools/omr/staged/counter_kinds.py).

Fixtures are the REAL saved night export (benchmarks/acceptance/overnight/20261213-night/current.json, both plates): no library/, no weights, no gather."""
import copy
import json
import pathlib

import pytest

from tools.omr.staged import counter_kinds as CK

_OV = pathlib.Path(__file__).resolve().parents[3] / "benchmarks/acceptance/overnight"
# 20261210: the numbers the 2.437/2.440 tests quote (the old dot counter, the arc split); 20261213: the counters the lanes added since (2.452, 2.458, ...)
REPORTS = {doc: v["export"]["report"] for doc, v in json.loads((_OV / "20261210-night/current.json").read_text())["documents"].items()}
REPORTS_1213 = {doc + "@1213": v["export"]["report"] for doc, v in json.loads((_OV / "20261213-night/current.json").read_text())["documents"].items()}
BRAHMS, LITOLFF = REPORTS["brahms1-breitkopf"], REPORTS["beethoven5-litolff"]


@pytest.mark.parametrize("doc", sorted(list(REPORTS) + list(REPORTS_1213)))
def test_every_counter_of_the_night_export_is_labelled(doc):
    assert CK.unlabelled({**REPORTS, **REPORTS_1213}[doc]) == []


def test_a_counter_the_registry_does_not_know_fails_the_check():
    """CONTROL (rule 7): the check must be able to fail. A new reason in a labelled section, and a whole new section, as a lane would add them."""
    r = copy.deepcopy(BRAHMS)
    r["dot_role_not_placed"]["augmentation_attached_by_ink"] = 31
    r["two_players_placed_by_x"] = {"bars": 4}
    assert CK.unlabelled(r) == ["dot_role_not_placed.augmentation_attached_by_ink", "two_players_placed_by_x.bars"]
    with pytest.raises(CK.UnlabelledCounter):
        CK.kind_of("dot_role_not_placed", "augmentation_attached_by_ink")
    assert CK.tag("dot_role_not_placed", "augmentation_attached_by_ink") == "[UNLABELLED]"      # a reader never prints a default kind


def test_a_wildcard_family_labels_a_new_mark_but_not_a_new_reason():
    assert CK.kind_of("notes_not_written", "not_a_notehead:claimed_by:a_future_mark") == CK.UNSORTED
    assert CK.kind_of("written", "guessed_by_rule:a_future_rule") == CK.COUNT
    with pytest.raises(CK.UnlabelledCounter):
        CK.kind_of("notes_not_written", "not_a_notehead:a_future_reason")


def test_the_registry_holds_no_name_the_night_export_lacks_and_none_twice():
    have = {x for r in list(REPORTS.values()) + list(REPORTS_1213.values()) for x in CK.report_counters(r)}      # every saved night: an old name stays labelled
    assert [k for k in CK._TABLE if k not in have and k not in CK.AWAITING_NIGHT] == []        # a typo would label nothing
    # ROADMAP 2.452: a name waits for the night only while no night report holds it, and only if the registry labels it
    assert all(k in CK._TABLE and k not in have for k in CK.AWAITING_NIGHT), [k for k in CK.AWAITING_NIGHT if k in have or k not in CK._TABLE]


def test_a_loss_or_route_carries_its_source():
    """LOSS only where a FINDINGS file or a print check shows it; ROUTE says by what rule. Never on the name alone."""
    losses = [(s, c) for (s, c), (k, _) in CK._TABLE.items() if k == CK.LOSS]
    assert sorted(losses) == [("bars_written_red", "bars"), ("unread_empty_bars", "bars"), ("written", "bars_written_red")]
    for s, c in losses:
        assert CK.describe(s, c)["evidence"].split(":")[0] in ("print", "findings"), (s, c)
    for (s, c), (k, _) in CK._TABLE.items():
        if k == CK.ROUTE:
            assert CK.describe(s, c)["evidence"], (s, c)


def test_the_counter_that_misled_three_lanes_is_bookkeeping_on_the_real_export():
    """2.437's real number: Brahms 1,260 decided-but-unattached dots are a ledger count (~30 real); Litolff has none."""
    assert BRAHMS["dot_role_not_placed"]["augmentation_decided_but_unattached"] == 1260
    d = CK.describe("dot_role_not_placed", "augmentation_decided_but_unattached")
    assert d["kind"] == CK.ROUTE and "~30 real" in d["real_part"]
    sp = CK.section_split(BRAHMS, "dot_role_not_placed")
    assert sp["ROUTE"] == 1260 and sp["ROUTE"] + sp["UNSORTED"] == BRAHMS["dot_role_not_placed_total"]
    assert CK.kind_of("dot_role_not_placed_total") == CK.UNSORTED         # the total mixes it with abstentions
    assert CK.section_split(LITOLFF, "dot_role_not_placed").get("ROUTE", 0) == 0


def test_loss_counters_read_as_losses_and_the_sums_never_do():
    loss = CK.labelled_values(BRAHMS, CK.LOSS)
    assert loss == {"bars_written_red.bars": BRAHMS["bars_written_red"]["bars"], "unread_empty_bars.bars": BRAHMS["unread_empty_bars"]["bars"],
                    "written.bars_written_red": BRAHMS["bars_written_red"]["bars"]}
    assert "notes_not_written_total" not in loss and "arcs_not_written_total" not in loss
    line = CK.split_line(BRAHMS, "arcs_not_written")
    assert line.startswith("arcs_not_written 17908 = ROUTE 9795 + UNSORTED 8113")


def test_tally_covers_every_counter():
    for r in list(REPORTS.values()) + list(REPORTS_1213.values()):
        t = CK.tally(r)
        assert t["UNLABELLED"] == 0 and sum(t[k] for k in CK.KINDS) == len(CK.report_counters(r))


def test_the_readers_print_the_kind_beside_the_number():
    from tools.omr.staged import regather_report as RR
    ck = RR.export_side(BRAHMS)["counter_kinds"]
    assert ck["unlabelled"] == [] and ck["loss"]["unread_empty_bars.bars"] == BRAHMS["unread_empty_bars"]["bars"]
    assert any(l.startswith("dot_role_not_placed 1945 = ROUTE 1260 + UNSORTED 685") for l in ck["splits"])
    assert RR.export_side(LITOLFF)["counter_kinds"]["tally"]["UNLABELLED"] == 0
