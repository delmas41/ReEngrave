"""ROADMAP 2.589: a head box the barline's ink owns never blocks a hairpin's tip (flag OMR_HAIRPIN_TIP_NOT_BLOCKED_BY_BARLINE_INK, default ON).

Real case: Brahms p1 (imslp317803) system 0 Bassoon bar 11, the crescendo at beat 2.5 read by the CV reader at page x 3471-3571
(y 1508-1536); its start is bound AT head glyph/1/0/3/3/14 (x 3464-3503); its stop is blocked by glyph/1/0/3/3/39, a 9 px box on the
barline (x 3572-3581) that ADJUDICATE refuses `claimed_by:barline`. Boxes and the bar are the saved 12-15 gather's rows.
"""
from tools.omr.staged import hairpin_bind as HB

BAR = [(3, 3024.0, 3582.0)]
HEAD_14 = {"key": "glyph/1/0/3/3/14", "cx": 3483.5, "cy": 1386.5, "w": 39.0, "h": 37.0, "cell": 3, "staff": 3, "gcell": 3}
SLIVER_39 = {"key": "glyph/1/0/3/3/39", "cx": 3576.5, "cy": 1478.5, "w": 9.0, "h": 23.0, "cell": 3}
BOX = [3471.0, 1508.0, 3571.0, 1536.0]
SP = 27.5


def test_flag_default_on_and_env_0_turns_it_off(monkeypatch):
    monkeypatch.delenv(HB.ENV_TIP_BARLINE, raising=False)
    assert HB.tip_ignores_barline_ink()
    monkeypatch.setenv(HB.ENV_TIP_BARLINE, "0")
    assert not HB.tip_ignores_barline_ink()


def test_barline_box_blocks_the_stop_when_counted():
    # what the reader does today (OFF): the sliver is passed as an unusable head and the stop abstains -- the control can fail
    b = HB.bind_hairpin(BOX, [HEAD_14], BAR, SP, unusable=[SLIVER_39])
    assert b["stop"].get("unbound") == "head_at_tip_not_usable"


def test_without_the_barline_box_the_stop_is_under_the_last_note():
    # ON: ownership leaves the barline-owned box out of `unusable`; the stop is a place under the note sounding there
    b = HB.bind_hairpin(BOX, [HEAD_14], BAR, SP, unusable=[])
    assert b["start"]["head"] == "glyph/1/0/3/3/14"
    assert b["stop"]["head"] == "glyph/1/0/3/3/14" and b["stop"]["how"] == "under"
