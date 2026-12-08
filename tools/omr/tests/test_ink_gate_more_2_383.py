"""ROADMAP 2.383: the five more deciders' own-kinds (pure, no records). Sean 2026-12-02: a dynamic's / word's ink touching a notehead, stem, beam or flag is the
NOTE's -- the mark is still read, so a note-ink claim never refuses it. A real-case control from the saved pages is added by the lane's measure notes
(no beam/flag PAGE claim exists to test against: beams and flags are cell stroke-owner facts, which this gate does not read)."""
from tools.omr.staged import ink_owner as IO

FAMILIES = ("dynamic", "articulation", "ledger", "tuplet", "arpeggiato")


def _rows(owner):
    return [{"id": "c1", "detail": {"owner": owner, "page_strokes": [7], "standing": "READ"}}]


def test_note_ink_claims_never_refuse_the_five():
    for fam in FAMILIES:
        for owner in ("head", "stem", "beam", "flag"):
            own = IO.OWN_KINDS[fam]
            got = IO.box_on_claimed_ink([[7, 100, False]], IO.claims_by_page_stroke(_rows(owner), own=own))
            assert got is None, (fam, owner)


def test_a_slash_or_word_claim_still_refuses():
    for fam in FAMILIES:
        for owner in ("tremolo", "word", "clef", "accidental_ink"):
            if fam == "dynamic" and owner in ("word", "rest"):
                continue            # a word reading over a dynamic letter is its twin (first measure: 162 real p/f/ff removed on Litolff p2)
            own = IO.OWN_KINDS[fam]
            got = IO.box_on_claimed_ink([[7, 100, False]], IO.claims_by_page_stroke(_rows(owner), own=own))
            assert got and got["refuse"], (fam, owner)


def test_flag_is_on_by_default_and_can_be_switched_off(monkeypatch):
    """Default ON since the 2026-12-07 landing (Sean: "Land with both on")."""
    monkeypatch.delenv(IO.ENV_MORE, raising=False)
    assert IO.more_asked()
    monkeypatch.setenv(IO.ENV_MORE, "0")
    assert not IO.more_asked()


def test_a_word_reading_never_removes_a_dynamic_letter():
    own = IO.OWN_KINDS["dynamic"]
    for o in ("word", "rest"):
        assert IO.box_on_claimed_ink([[7, 100, False]], IO.claims_by_page_stroke(_rows(o), own=own)) is None
