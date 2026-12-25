"""ROADMAP 2.647 -- the two hand-kept tables of the documentation index. Everything else is read from the documents.

`MARKS`: one row per mark the pipeline reads -- (key, plain name, the words that name it). The words are matched, whole
word and case-blind, against HEADLINES only (a DECISIONS line's headline, a ROADMAP row's title, a FINDINGS heading, a
page-facts bullet's first sentence), never against a whole paragraph: a tie lane that mentions a stem in passing is not a
stem lane. A headline that names no mark is listed under `unsorted`, and counted -- never dropped.

`STATE_WORDS` / `DEAD_WORDS` / `QUESTION_WORDS`: the status words the documents themselves use. They are a SEARCH, not a
judgment: the index prints the row's own newest words beside the state it found, and the row is the truth.

The test (`tools/omr/tests/test_docindex_2_647.py`) fails when a mark has no headline at all (its words name nothing in
the tree), when two marks share a key, or when a word list does not compile.
"""
from __future__ import annotations

# (key, plain name, regex of the words that name it) -- matched with re.I on headlines.
MARKS = (
    ("staff", "staff, system, brace and bracket",
     r"staff[- ]lines?|staff frame|five lines|\bsystems?\b|\bbraces?\b|\bbrackets?\b|line finder|\bstaves\b"),
    ("barline", "barline and repeat",
     r"bar ?lines?|repeat (sign|bar|dot)s?|double bar"),
    ("clef", "clef", r"\bclefs?\b"),
    ("key", "key signature", r"key[- ]?sig\w*|\bkeys?\b(?! (get|question|point|finding))"),
    ("meter", "meter (time signature)", r"\bmeters?\b|time[- ]?sig\w*|alla breve|cut time"),
    ("notehead", "notehead inside the staff, and pitch",
     r"note ?heads?|\bheads?\b|\bpitch\w*|a line or space|step[- ]off|note place"),
    ("far-notehead", "notehead beyond the staff (ledger lines)",
     r"ledger\b|ledger lines?|far[- ]heads?|far notes?|beyond the staff|off[- ]staff|off the staff"),
    ("hollow-notehead", "hollow notehead (half note)", r"hollow|half[- ]notes?|half note's|open heads?"),
    ("whole-note", "whole note", r"whole[- ]notes?"),
    ("stem", "stem", r"\bstems?\b"),
    ("beam", "beam", r"\bbeams?\b|\bbeamed\b"),
    ("flag", "flag (eighth and shorter notes)",
     r"\bflags? (on|at|of|was never|is read)|note flags?|flag (ink|direction|join|reader)|\beighths?\b(?! rest)|sixteenth(?! rest)|note lengths?|\bdurations?\b|written value"),
    ("dot", "augmentation dot", r"augmentation ?dots?|\bdots?\b|\bdotted\b"),
    ("rest", "rest",
     r"\brests\b|\b(whole|half|quarter|eighth|sixteenth|bar|measure|printed|lone|found|whole-bar|resting)[- ]rest\b|\brest (is|stands|lost|written|reader|read|alone)\b|\ba rest\b|whole rest"),
    ("accidental", "accidental (sharp, flat, natural)",
     r"accidentals?|\bsharps?\b|\bflats?\b|\bnaturals?\b|\bsigns?\b(?! of)|courtesy"),
    ("tie-slur", "tie and slur", r"\bties?\b|\btied\b|\bslurs?\b|\barcs?\b|\bcurves?\b"),
    ("articulation", "articulation (staccato, accent)",
     r"articulations?|staccat\w*|\baccents?\b|tenuto|marcato"),
    ("dynamic", "dynamic", r"dynamics?|\bsfz?\b|\bfp\b|\bpp\b|\bff\b|più f"),
    ("word", "word (direction text, tempo)",
     r"\bwords?\b|direction text|\bocr\b|surya|lexicon|tempo (mark|word)s?|\btext reader"),
    ("hairpin", "hairpin", r"hairpins?|\bwedges?\b|\bcresc\w*|\bdimin\w*"),
    ("ornament", "ornament, grace note and fermata",
     r"ornaments?|\btrills?\b|fermatas?|mordent|grace notes?|\bgraces?\b|appoggiatura|\bturns?\b(?! (out|to|into|blue|plain|red))"),
    ("tremolo", "tremolo slash", r"tremol\w*|\bslash(es)?\b|\btrem\b"),
    ("tuplet", "tuplet", r"tuplets?|triplets?"),
    ("chord-voice", "chord, second, and two players on one staff",
     r"\bchords?\b|\bvoices?\b|\bseconds?\b(?! (round|code|gather|test|page|publisher|slot|look|dry|lane|read\b))|two players|\ba 2\b|divisi|condensed|resting player"),
    ("instrument", "instrument name and staff identity",
     r"instrument names?|\binstruments?\b|margin labels?|\broster\b|staff (identity|names?)|part[- ]join|transpos\w*|\bcrooks?\b|\bnamed\b"),
    ("bar-number", "bar number and rehearsal letter",
     r"bar numbers?|measure numbers?|rehearsal (letters?|marks?)|printed bar"),
    ("ink-claim", "ink claiming: every mark claimed once, nothing dropped",
     r"\bclaim\w*|unclaimed|accounted for|\bdropped\b|ink map|claim order|seen and not written|red word"),
    ("detector", "the detector and its boxes",
     r"detector|\bweights?\b|fine[- ]tun\w*|\bretrain\w*|never boxed|\blabel(s|ing|ed)?\b|\bgraft\w*"),
)

# The newest status word in a ROADMAP row wins (rows are appended to, so the newest words stand last). Only the forms a
# row uses to DECLARE a state are searched (capitals, or bold at the head of a status): 'stopped' or 'dropped' in a
# sentence about something else is not a state.
STATE_WORDS = (
    ("LANDED", r"\bLANDED\b|\blanded ON\b|\*\*landed\b|\*\*done\b|\bdone \(|\b[Dd]efault ON\b|DEFAULT ON\b|landing commit|\bmerged `"),
    ("BUILT OFF", r"\bBUILT,? OFF\b|\bbuilt,? OFF\b|\bNOT (yet )?(merged|landed)\b|\bnot merged\b"),
    ("DEAD", r"\bDEAD\b|DO NOT REOPEN|\bDISPROVEN\b|\bFALSIFIED\b|\bKILLED\b"),
    ("DROPPED", r"\bDROPPED\b|\*\*dropped\b|\bWITHDRAWN\b|\bSUPERSEDED\b|superseded by"),
    ("CLOSED", r"\bCLOSED\b|NOT A LANE|not a lane|NOTHING BUILT|[Nn]o further round"),
    ("PARKED", r"\bPARKED\b|\*\*parked\b|\bSTOPPED\b|\bHELD\b"),
    ("PROPOSED", r"\bPROPOSED\b|NOT STARTED|\*\*todo\b|^todo\b"),
    ("OPEN", r"\bOPEN\b|\bCLAIMED\b|\bin flight\b|IN FLIGHT|\bBUILDING\b|\bROUND \d+\b|\bin progress\b"),
)

# An investigation that ended without a build -- a search of rows, headings and decision lines.
DEAD_WORDS = (
    r"\bDEAD\b|dead at zero|dead end|do not reopen|do not rebuild|not a lane|NOTHING BUILT|nothing (was )?built|"
    r"\bclosed\b(?! (ring|round|oval|loop|curve|shape|at both|by ink))|\bdropped\b|\bwithdrawn\b|\bdisproven\b|\bfalsified\b|"
    r"\bparked\b|no further round|ruled (it )?out|tried and rejected|\brefuted\b|clean negative|\bretire[sd]\b|\babandoned\b|"
    r"\bFAILED\b|failed its|do(es)? not land|not safe to land|stays? OFF\b|held back|not chased|\bno lane\b|is not a lane|"
    r"nothing buildable|built nothing|not worth|costs more than|does NOT separate|changes no written|\bkilled\b|\bstopped (at|after)\b|"
    r"\bnegative result\b|\bno gain\b|\bnot pursued\b|\bshelved\b|\breverted\b|\bbacked out\b"
)

# A line that says a question is owed to Sean, was not answered, or was passed over.
QUESTION_WORDS = (
    r"not confirmed with sean|put back to him|not yet (been )?put to him|not yet asked|not asked yet|"
    r"waiting on sean|waiting for sean|waits for sean|waits for his (word|go|answer)|owed to sean|owed to him|"
    r"(?<!never )passed over(?! by the manager)|not answered|no answer (yet|on file|recorded)|did not answer|pending sean|"
    r"(?<!no )question for sean|ask sean (whether|if|how|which|what)|needs sean's (word|answer|ruling)"
)
