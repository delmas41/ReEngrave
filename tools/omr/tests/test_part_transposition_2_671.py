"""ROADMAP 2.671 -- each part's transposition read from its printed name (STAGED; switch `OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, built OFF).
ADJUDICATE `adjudicators/part_transposition.adjudicate_transposition_named`, EVALUATE `consequences.carry_part_transposition`, EXPORT
`export._insert_part_transpose` / `part_transposition_of` and `lilypond._part_transposition_lines`; the pure rule `part_transposition`.

Controls are REAL rows (CLAUDE rule 7): the margin labels exactly as the readers read them on the 2026-12-25 fresh reads and the standing
verdicts the rule reads (`fixtures/part_transposition_2_671.json`: Litolff full size f013/f0259/f078, Brahms br014, Novello nov). What the
page prints is Probe DD's look at the first-system margin crops (ledger FINDINGS "PROBE DD"): Litolff Clarinetti in B, Corni in Es, Trombe
in C; Brahms Klarinetten in B, horns (C) and (Es), Trompeten in C; Novello Clarinetti in A, Corni in F, Trombe in F.
"""
import collections
import json
import os

import pytest

from tools.omr.staged import part_transposition as PT

HERE = os.path.dirname(__file__)
FX = os.path.join(HERE, "fixtures", "part_transposition_2_671.json")

#: Probe DD's look at the print: (doc, decided slot) -> the pitch the part's name prints
PRINTED = {
    "lit": {2: "Bb", 4: "Eb", 5: "C"},
    "bra": {2: "Bb", 5: "C", 6: "Eb", 7: "C"},
    "nov": {3: "A", 5: "F", 6: "F", 7: "F"},
}
PUB = {"f013": "lit", "f0259": "lit", "f078": "lit", "br014": "bra", "nov": "nov"}


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(PT.ENV, "1")


def _fx():
    with open(FX) as f:
        return json.load(f)["docs"]


# ── the switch ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_switch_is_off_unset_and_allow_list(monkeypatch):
    monkeypatch.delenv(PT.ENV, raising=False)
    assert PT.enabled() is False
    for v in ("", "0", "off", "no", "false", "2"):
        monkeypatch.setenv(PT.ENV, v)
        assert PT.enabled() is False
    for v in ("1", "true", "YES", "on"):
        monkeypatch.setenv(PT.ENV, v)
        assert PT.enabled() is True


# ── what a name prints: the real labels ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("label,instrument,pitch", [
    ("Clarinetti in B.", "Clarinet", "Bb"), ("Corni in Es.", "Horn", "Eb"), ("Trombe in C.", "Trumpet", "C"),
    ("2 Klarinetten in B", "Clarinet", "Bb"), ("Klar. (B)", "Clarinet", "Bb"), ("Hr. (C)", "Horn", "C"), ("(C) Hr.", "Horn", "C"),
    ("Hr. (Es)", "Horn", "Eb"), ("2 Trompeten in C", "Trumpet", "C"), ("Trpt. (C)", "Trumpet", "C"),
    ("Clarinetti in A.", "Clarinet", "A"), ("Corni I & II in F.", "Horn", "F"), ("Trombe in F.", "Trumpet", "F"),
])
def test_the_pitch_a_real_name_prints(label, instrument, pitch):
    got = PT.read_named(label)
    assert (got["instrument"], got["pitch"]) == (instrument, pitch)


@pytest.mark.parametrize("label,pitch", [("(Es)", "Eb"), ("(C)", "C"), ("in C 1 2", "C")])
def test_a_crook_printed_alone_states_a_pitch_and_no_instrument(label, pitch):
    """Brahms p0 horns 'in C 1 2' and p4 '(C)', '(Es)': the margin prints the crook without the instrument word."""
    got = PT.read_named(label)
    assert got["pitch"] == pitch and got["instrument"] is None


@pytest.mark.parametrize("label", ["Cl.", "Cor.", "Tr.", "Trpt.", "Horner 4 | : |", "Flauti.", "Kontrafagott", "Basso."])
def test_never_from_the_instrument_name_alone(label):
    """'Cl.' names a clarinet and no pitch: nothing is defaulted (the lexicon's default B-flat is NOT a reading)."""
    got = PT.read_named(label)
    assert got["pitch"] is None and got["why"] == "prints_no_pitch"


@pytest.mark.parametrize("label", ["Timpani in C.G.", "Pauken in C u. G", "Timpani G.D."])
def test_never_a_timpani_tuning(label):
    got = PT.read_named(label)
    assert got["pitch"] is None and got["why"] == "a_timpani_tuning_is_not_a_transposition"


def test_no_label_read():
    assert PT.read_named(None)["why"] == "no_label_read"
    assert PT.read_named("  ")["why"] == "no_label_read"


@pytest.mark.parametrize("label,why", [
    ("Horns in E-flat", "name_read_two_ways"),     # the lexicon reads E natural: abstain, never E
    ("Horns in E♭", "name_read_two_ways"),
    ("Cors in Mi b", "pitch_word_not_read"),      # the lexicon reads B-flat from the bare 'b': abstain, never B-flat
])
def test_lexicon_faults_abstain_never_a_wrong_pitch(label, why):
    """Probe DD's lexicon faults that would store a WRONG pitch: each abstains here. `key_consensus.resolve_label` is NOT changed (LEGACY
    shares it): its existing answer stays, and this reader is added beside it."""
    from tools.omr.key_consensus import resolve_label
    got = PT.read_named(label)
    assert got["pitch"] is None and got["why"] == why
    assert resolve_label("Horns in E-flat")[1] == -4      # the shared lexicon's own (wrong) answer is left exactly as it was


def test_basso_word_is_kept_not_dropped():
    got = PT.read_named("Corni in B basso")
    assert got["pitch"] == "Bb" and got["register"] == "basso"
    assert PT.interval_for("Horn", "Bb", "basso", "treble")["chromatic"] is None


def test_english_flat_sign_reads_right():
    assert PT.read_named("Clarinet in B♭")["pitch"] == "Bb"


# ── the interval table ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_clarinets_are_assumed_and_written():
    assert PT.interval_for("Clarinet", "Bb", None, "treble") == {"diatonic": -1, "chromatic": -2, "octave_change": 0,
                                                                 "status": PT.ASSUMED, "why": None}
    assert PT.interval_for("Clarinet", "A", None, "treble")["chromatic"] == -3


@pytest.mark.parametrize("inst,pitch", [("Horn", "F"), ("Horn", "Eb"), ("Horn", "E"), ("Horn", "D"), ("Horn", "C"),
                                        ("Trumpet", "C"), ("Trumpet", "F"), ("Trumpet", "Bb")])
def test_every_horn_and_trumpet_row_awaits_research(inst, pitch):
    got = PT.interval_for(inst, pitch, None, "treble")
    assert got["chromatic"] is None and got["why"] == PT.AWAITING_RESEARCH


def test_a_horn_in_bass_clef_has_no_row_whatever_the_research_says():
    assert PT.interval_for("Horn", "F", None, "bass")["why"] == "no_row_for_this_clef"
    assert PT.interval_for("Clarinet", "Bb", None, "bass")["why"] == "no_row_for_this_clef"
    assert PT.interval_for("Clarinet", "D", None, "treble")["why"] == "no_row"


# ── the sounding pitch (for ROADMAP 2.669) ────────────────────────────────────────────────────────────────────────────────────────
BB = {"diatonic": -1, "chromatic": -2, "octave_change": 0}
A = {"diatonic": -2, "chromatic": -3, "octave_change": 0}


def test_a_written_sharp_on_a_b_flat_clarinet_sounds_natural():
    assert PT.sounding_pitch(("F", 1, 4), BB) == ("E", 0, 4)
    assert PT.sounding_pitch(("C", 0, 5), BB) == ("B", -1, 4)
    assert PT.sounding_pitch(("D", 0, 4), BB) == ("C", 0, 4)
    assert PT.sounding_pitch(("C", 0, 4), A) == ("A", 0, 3)
    assert PT.sounding_pitch(("E", 0, 5), A) == ("C", 1, 5)
    assert PT.sounding_pitch(("C", 0, 4), {"diatonic": 0, "chromatic": 0, "octave_change": -1}) == ("C", 0, 3)


def test_no_sounding_pitch_without_a_known_transposition():
    assert PT.sounding_pitch(("C", 0, 4), None) is None
    assert PT.sounding_pitch(("C", 0, 4), {"diatonic": None, "chromatic": None}) is None


def test_lilypond_transposition_names():
    assert PT.lily_transposition(BB) == "bes"
    assert PT.lily_transposition(A) == "a"
    assert PT.lily_transposition({"diatonic": 0, "chromatic": 0, "octave_change": -1}) == "c"
    assert PT.lily_transposition({"diatonic": -5, "chromatic": -9, "octave_change": 0}) == "es"


def test_written_block_none_when_as_written_or_unknown():
    assert PT.written_block(BB) == (-1, -2, 0)
    assert PT.written_block({"diatonic": 0, "chromatic": 0, "octave_change": 0}) is None
    assert PT.written_block(None) is None


# ── the carry and the key check (pure, `decide_staff`) ─────────────────────────────────────────────────────────────────────────────
def _replay(doc_rows):
    """The EVALUATE body over one document's real rows, as `consequences.carry_part_transposition` feeds it."""
    from tools.omr import instruments as I
    from tools.omr.key_consensus import MAY_DIFFER_NOT_A_WITNESS, NO_SIGNATURE_CONVENTION
    key = {r["staff"]: tuple(int(x) for x in r["staff"].split("/")[1:]) for r in doc_rows}
    named = {r["staff"]: PT.read_named(r["labels"][-1] if r["labels"] else None) for r in doc_rows}
    inst = {r["staff"]: r["instrument"] or r["part_name"] for r in doc_rows}
    conc = {}
    for sy in {k[:2] for k in key.values()}:
        c = collections.Counter()
        for r in doc_rows:
            i = I.instrument_named(inst[r["staff"]]) if inst[r["staff"]] else None
            if key[r["staff"]][:2] != sy or r["key"] is None or i is None or i.unpitched or i.chromatic is None or i.chromatic % 12 \
                    or i.name in NO_SIGNATURE_CONVENTION or i.name in MAY_DIFFER_NOT_A_WITNESS:
                continue
            c[r["key"]] += 1
        top = c.most_common(2)
        conc[sy] = top[0][0] if top and (len(top) == 1 or top[0][1] > top[1][1]) else None
    out = {}
    for r in doc_rows:
        s = r["staff"]
        mates = [(key[m["staff"]][:2], m["staff"], named[m["staff"]]) for m in doc_rows
                 if m["staff"] != s and r["slot"] is not None and m["slot"] == r["slot"]]
        out[s] = (r,) + PT.decide_staff(named=named[s], instrument=inst[s], clef=r["clef"], here=key[s][:2], mates=mates,
                                        key_written=r["key"], system_concert=conc[key[s][:2]])
    return out


def test_dry_run_on_the_real_rows_stores_right_and_writes_clarinets_only():
    """Probe DD's 72 transposing staves (Litolff deduplicated across its three reads): every stored pitch is the printed one, one
    abstains (Brahms p0 horns 3-4, where the reader lost 'in Es'), and a `<transpose>` is written on the clarinets only."""
    fx = _fx()
    seen, stored, wrong, abstained, written, invented = set(), 0, 0, [], 0, 0
    for doc, rows in fx.items():
        pub = PUB[doc]
        for s, (r, value, reason, detail) in _replay(rows).items():
            pitch = (value or {}).get("pitch") or detail.get("pitch")
            want = PRINTED[pub].get(r["slot"])
            if PT.written_block(value) is not None:
                if (r["instrument"] or r["part_name"]) != "Clarinet":
                    invented += 1
            if want is None:
                if pitch is not None:
                    invented += 1
                continue
            if (pub, s) in seen:
                continue
            seen.add((pub, s))
            if pitch is None:
                abstained.append((doc, s, reason))
            elif pitch == want:
                stored += 1
            else:
                wrong += 1
            written += PT.written_block(value) is not None
    assert (stored, wrong, invented) == (71, 0, 0)
    assert [a[1] for a in abstained] == ["staff/0/0/6"] and abstained[0][2] == "no_pitch_printed_yet_for_its_part"
    assert written == 23          # Litolff 15 + Brahms 5 + Novello 3, all clarinets


def test_the_litolff_cl_staff_naming_no_pitch_does_not_contradict_the_part():
    """Litolff later systems print 'Cl.': the clarinet part's staves are (Clarinet, B) and (Clarinet, no pitch); the carry holds."""
    got = _replay(_fx()["f013"])
    r, value, reason, detail = got["staff/1/0/2"]
    assert r["labels"][-1] == "Cl." and value["pitch"] == "Bb" and reason == "carried_along_its_part"
    assert value["chromatic"] == -2 and detail["key_check"] == "agrees"


def test_the_novello_clarinet_on_a_page_with_no_names_takes_the_part():
    got = _replay(_fx()["nov"])
    r, value, reason, _d = got["staff/5/0/3"]
    assert r["labels"] in ([], ["-"]) or not PT.read_named(r["labels"][-1])["pitch"]
    assert value["pitch"] == "A" and value["chromatic"] == -3 and reason == "carried_along_its_part"


def test_horns_store_their_pitch_and_write_nothing():
    r, value, reason, detail = _replay(_fx()["br014"])["staff/1/0/6"]
    assert value is None and reason == "interval_awaiting_research" and detail["pitch"] == "Eb"


def test_name_and_key_signature_disagree_abstains_and_marks():
    """Sean's test, made to fail: Novello's system in G (one sharp); a 'Clarinetti in A' staff printing the B-flat clarinet's key (A major,
    three sharps) instead of its own (B-flat major, two flats)."""
    named = PT.read_named("Clarinetti in A.")
    value, reason, detail = PT.decide_staff(named=named, instrument="Clarinet", clef="treble", here=(0, 0), mates=[],
                                            key_written=3, system_concert=1)
    assert value is None and reason == "name_and_key_signature_disagree" and reason in PT.MARKED
    value, reason, _ = PT.decide_staff(named=named, instrument="Clarinet", clef="treble", here=(0, 0), mates=[],
                                       key_written=-2, system_concert=1)
    assert value["chromatic"] == -3


def test_never_a_horn_or_trumpet_key_signature():
    value, reason, detail = PT.decide_staff(named=PT.read_named("Corni in Es."), instrument="Horn", clef="treble", here=(0, 0), mates=[],
                                            key_written=5, system_concert=-3)
    assert detail["key_check"] == "not_checked" and reason == "interval_awaiting_research"


def test_never_past_a_pitch_printed_and_not_read():
    mates = [((0, 0), "staff/0/0/2", PT.read_named("Clarinetti in B.")), ((1, 0), "staff/1/0/2", PT.read_named("Clarinet in Mi b"))]
    value, reason, _ = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(2, 0), mates=mates,
                                       key_written=None, system_concert=None)
    assert value is None and reason == "a_pitch_is_printed_here_and_not_read"


def test_never_two_pitches_at_one_system_and_never_backwards():
    mates = [((0, 0), "a", PT.read_named("Clarinetti in B.")), ((0, 0), "b", PT.read_named("Clarinetti in A."))]
    value, reason, _ = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(1, 0), mates=mates,
                                       key_written=None, system_concert=None)
    assert value is None and reason == "its_part_prints_two_pitches_at_one_system"
    later = [((3, 0), "a", PT.read_named("Clarinetti in B."))]
    value, reason, _ = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(1, 0), mates=later,
                                       key_written=None, system_concert=None)
    assert value is None and reason == "no_pitch_printed_yet_for_its_part"


def test_a_change_printed_for_the_part_holds_from_there():
    mates = [((0, 0), "a", PT.read_named("Clarinetti in B.")), ((2, 0), "b", PT.read_named("Clarinetti in A."))]
    v1, _r, _d = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(1, 0), mates=mates,
                                 key_written=None, system_concert=None)
    v3, _r, _d = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(3, 0), mates=mates,
                                 key_written=None, system_concert=None)
    assert v1["pitch"] == "Bb" and v3["pitch"] == "A"


def test_one_key_instruments_and_unknown_instruments_abstain():
    for inst in ("English horn", "Piccolo", "Contrabassoon", "Contrabass"):
        value, reason, _ = PT.decide_staff(named=PT.read_named("x"), instrument=inst, clef="treble", here=(0, 0), mates=[],
                                           key_written=None, system_concert=None)
        assert value is None and reason == PT.ONE_KEY_REASON
    value, reason, _ = PT.decide_staff(named=PT.read_named("(Es)"), instrument=None, clef="treble", here=(0, 0), mates=[],
                                       key_written=None, system_concert=None)
    assert value is None and reason == "instrument_not_known"


def test_a_clarinet_known_only_by_its_key_signature_abstains():
    value, reason, _ = PT.decide_staff(named=PT.read_named("Clarinetti."), instrument="Clarinet", clef="treble", here=(0, 0), mates=[],
                                       key_written=-1, system_concert=-3)
    assert value is None and reason == "no_pitch_printed_yet_for_its_part"


# ── the real Log: ADJUDICATE files nothing unset; with the switch on, the decision and the carry ──────────────────────────────────
def _log_with(rows):
    from tools.omr.staged.record import Kind, Log, Outcome, Q, Subject, Verdict
    log = Log()
    for r in rows:
        for t in r["labels"]:
            log.observe(Subject.from_key(r["staff"]), Q.MARGIN_LABEL, t, reader="surya", frame="system_margin")
    log.freeze()
    n = [0]

    def put(q, s, value):
        n[0] += 1
        log.record(Verdict(id="vrd:t%05d" % n[0], subject=Subject.from_key(s), quantity=q, outcome=Outcome.DECIDED, value=value,
                           decider="test", reason="test"))
    for r in rows:
        if r["instrument"]:
            put(Q.INSTRUMENT, r["staff"], {"name": r["instrument"]})
        if r["part_name"]:
            put(Q.PART_NAME, r["staff"], r["part_name"])
        if r["slot"] is not None:
            put(Q.SLOT_INDEX, r["staff"], r["slot"])
        if r["clef"]:
            put(Q.CLEF, r["staff"], r["clef"])
        if r["key"] is not None:
            put(Q.KEY_SIGNATURE, r["staff"], r["key"])
    return log


def test_unset_files_nothing(monkeypatch):
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.record import Q
    monkeypatch.delenv(PT.ENV, raising=False)
    log = _log_with(_fx()["f013"][:24])
    adjudicate.run(log, order=(Q.TRANSPOSITION_NAMED,))
    from tools.omr.staged.record import Subject
    assert all(log.verdict(Q.TRANSPOSITION_NAMED, Subject.from_key(r["staff"])) is None for r in _fx()["f013"][:24])
    from tools.omr.staged.consequences import carry_part_transposition
    assert carry_part_transposition(log, None, None) == []


def test_the_real_log_decides_and_carries(on):
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.consequences import carry_part_transposition
    from tools.omr.staged.record import Kind, Q, Subject
    rows = [r for r in _fx()["f013"] if r["staff"].split("/")[1] in ("0", "1")]
    log = _log_with(rows)
    adjudicate.run(log, order=(Q.TRANSPOSITION_NAMED,))
    named = log.verdict(Q.TRANSPOSITION_NAMED, Subject.from_key("staff/0/0/2"))
    assert named.value["pitch"] == "Bb" and named.reason == "pitch_printed_in_its_name"
    cl = log.verdict(Q.TRANSPOSITION_NAMED, Subject.from_key("staff/1/0/2"))
    assert cl.value is None and cl.reason == "prints_no_pitch"
    got = carry_part_transposition(log, Subject.from_key("staff/1/0/2"), cl)
    assert got[0].value["pitch"] == "Bb" and got[0].value["chromatic"] == -2 and got[0].reason == "carried_along_its_part"
    tp = Subject.from_key("staff/0/0/6")
    got = carry_part_transposition(log, tp, log.verdict(Q.TRANSPOSITION_NAMED, tp))
    # "Timpani in C.G." is a tuning, never a transposition: the drums sound as written, by their kind, whatever the tuning says
    assert got[0].value["chromatic"] == 0 and got[0].value["pitch"] is None and got[0].reason == "sounds_as_written_by_its_kind"


# ── EXPORT ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_transpose_block_reads_back_in_music21():
    """The block `_insert_part_transpose` writes: a B-flat clarinet's written D sounds C, its printed note unchanged."""
    music21 = pytest.importorskip("music21")
    from tools.omr.staged import export as E
    attrs = ("      <attributes>\n        <divisions>1</divisions>\n        <clef>\n          <sign>G</sign>\n          <line>2</line>\n"
             "        </clef>\n      </attributes>")
    attrs = E._insert_part_transpose(attrs, "      ", (-1, -2, 0))
    assert "<octave-change>" not in attrs and attrs.index("</clef>") < attrs.index("<transpose>")
    xml = ('<?xml version="1.0"?><score-partwise version="3.1"><part-list><score-part id="P1"><part-name>Clarinet</part-name>'
           '</score-part></part-list><part id="P1"><measure number="1">' + attrs +
           '<note><pitch><step>D</step><octave>5</octave></pitch><duration>4</duration><type>whole</type></note></measure></part>'
           '</score-partwise>')
    s = music21.converter.parse(xml, format="musicxml")
    n = s.parts[0].recurse().notes[0]
    assert n.pitch.nameWithOctave == "D5"            # the printed note is unchanged
    sounding = s.toSoundingPitch().parts[0].recurse().notes[0]
    assert sounding.pitch.nameWithOctave == "C5"     # a tone lower


def test_export_reads_the_verdict_and_marks_only_the_marked_reasons():
    from tools.omr.staged import export as E

    class _Rec:
        def __init__(self, v):
            self.v = v

        def verdict(self, q, key):
            return self.v
    assert E.part_transposition_of(_Rec({"outcome": "decided", "value": BB}), "staff/0/0/2") == ((-1, -2, 0), None)
    assert E.part_transposition_of(_Rec({"outcome": "decided", "value": {"diatonic": 0, "chromatic": 0}}), "k") == (None, None)
    assert E.part_transposition_of(_Rec({"outcome": "abstained", "reason": "interval_awaiting_research"}), "k") == (None, None)
    assert E.part_transposition_of(_Rec({"outcome": "abstained", "reason": "name_and_key_signature_disagree"}), "k") == \
        (None, "name_and_key_signature_disagree")
    assert E.part_transposition_of(_Rec(None), "k") == (None, None)
