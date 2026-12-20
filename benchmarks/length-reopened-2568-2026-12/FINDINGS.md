# 2.568 -- a note's length reopened by a reader that cannot tell (2026-12-16)

Filed by the manager from the lane's report. Code, scripts, fixtures and the sheet: `origin/lane-2.568` 3c40ceaf7.
BUILT OFF (`OMR_CANNOT_TELL_NEVER_OVERTURNS`); NOT LANDABLE: fails Sean's bars on Brahms p1.

CAUSE. Of the notes the 20261216-night held back for value (Litolff 123, Brahms 126), 114 are cases where one reader
settled the length and another left it open (group a). The largest pair (60): the stem's own stroke count read the beams
at its tip, and the page beam band reader could not tell -- mostly because another mark's ink (slur, hairpin, dynamic,
`ff`) sits at the tip. On Sean's pages the stem's own count is right in every truth case (4/4 lost). The second pair (29):
the stem reader (cv_lines Q.STEM) joined a stem the beam counter's stroke map could not take, because another mark CLAIMS
that stroke -- accidentals/accidental ink 12, the head's own ink 3, and (tile 1) a quarter-rest box later refused whose
claim still holds the stem.
PROCESS LESSON. (1) A refused box's claim on ink survives its refusal: a GATHER/stroke-owner fault no ADJUDICATE rule may
undo (claim order). (2) "The stem reader joined a stem" and "the counter's stem" are two readers; 2.563 counted them as one.
(3) Writing a held-back note whose value is right can still wreck a bar through chord grouping (Brahms Flute b12): measure
the bar, not the note.

STEP 1 (both nights' records via 2.564's per-page rows; scripts collect/truthmap/classify/pairs*.py, count.txt)
(a) one settled, another left open/overrode/reopened -- 114
    stem joined / counter found no stem ................ L22 B7  = 29   truth: 1 case (tile 1, eighth; right only with the refused rest's claim lifted)
    stem's own count settled / page band open .......... L27 B33 = 60   truth: stem's own count right 4/4 lost; decided where band open L3/B9
       (claimed ink at tip 2/21, band joins one stem 9/6, open 12/2, doubt 3/4, doubt+open 1/0)
    decided length / unplaced dot cannot be told ....... L5 B15  = 20   truth: 1 case (tile 10), the undotted reading right
    dot ink with no box ................................ L0 B5   = 5
(b) two settled and disagree -- 43 (chord heads differ 12/10, flags disagree 5/12, two stems counted differently 3/0, tip readers 1/0)
    page band vs stem's own count, both read, decided L43/B72: truth sides with the band once (Litolff 2/1/7/11/2), with the cell once
(c) none settled -- 92 (chord head no stem 22/15, flag ink unread 4/12, no stem joined 11/9, head fill 6/5, own count open 2/2, other 0/1)
Sheet: out/print/2568-sheet/ on the lane branch (12 of 60 of the band-open pair, seed 2568, KEY.txt). The lane's own look:
about 10 of 12 the stem's own count right; the band's doubt is another mark at the tip.

BUILT: OMR_CANNOT_TELL_NEVER_OVERTURNS, default OFF (beam_ink.join_count, beam_strokes.beam_count/joined_stem_stroke/
_any_claimed_ink_at_tip, rhythm._one_beam_count/_one_beam_count_on). Dots (rule 3) NOT built: a real dot cannot be ruled out;
the safe blue form is in fenced export code (2.543).
 Rule 1: where the stem's own stroke count has read the beams at its tip, a band reading that cannot tell does not reopen it --
   never where the band reads a count of its own, never where the stem's own count was open.
 Rule 2: where the stem reader joined a stem to the head and neither the bar's nor the page's stem search found one, the count
   reads that stem's tip -- never a stem nobody joined, never a stroke another mark claims, never "no beam" over claimed ink at
   the tip, never against the decided stem side. Supplies no length from the bar.

WRITTEN FILE, OFF -> ON (re-adjudicated saved gathers)
 litolff  plain 876->883 blue 154->150 held-for-value 11->8 red 17->17 (2/1/9/4/8 tile 8 eighth plain, truth eighth; 2/1/4/14/6 half blue, truth half)
 brahms   plain 927->930 blue 101->102 held 12->8 red 12->13 (Flute b12 1/0/0/4/9,11,13,33 written; all eighths in truth)
 mozart   plain 1068->1077 blue 37->37 held 12->2 red 17->18 (first ON run, before the rule-2 reorder) -- new red p7 7/0/1/5: D5 decided quarter by rule 1, bar splits 3/1; unjudged
 tch4     plain 706->743 blue 222->207 held 156->123 red 168->170 (final code; 2 decided verdicts moved, both unwritten "too narrow" fakes)
BAR TRUTH: litolff p2,p3 right->wrong 0, unwritten->wrong 1 (p2 Horns b48 D5 tie unwritten on the newly written blue half), wrong->right 0.
 brahms p1 right->wrong 5, unwritten->wrong 2 -- ALL Flute b12 (now red): extra C6, G5 @3; extra C5, Eb5 @3.5; tie on Ab5 @1.5;
 pitch Eb5->Ab5 @2.5; C6->B5 @2 (blue). Values right; the four new heads are written as separate events, not chord mates. FAILS.
JUDGED: litolff right->wrong 0; brahms right->wrong 0 (1 other change: 1/0/0/4 Sean 8th, not written -> blue eighth).
TESTS: test_cannot_tell_never_overturns_2_568.py 9 (real rows) + 17 beam/stem/duration files: 500 passed OFF, 500 ON.
CHECK: OFF TOTAL 246 ok; ON not completed.
NOT RUN: mozart ON on the final code; check ON; lane_report; judged_claims; Mozart p7 crop; the wider "second reader right" pass
(2 truth controls only, both unchanged).
NEXT: the stem pair belongs upstream (a refused box releases its claim; an accidental's claim stops at its own ink). Rule 1 cannot
land until Brahms Flute b12's chord grouping writes the newly read heads as chord mates.

## Round 2 (2026-12-17, Opus, `origin/lane-2.568-r2` bebef23b8 = main a8e6daaec + lane-2.572 1886856c1 + lane-2.568 3c40ceaf7, clean merges)
CAUSE. The two switches never act on the same bar. On both plates, two-lines -> all on changes the file exactly as
off -> cannot-tell does. Brahms Flute 12 is one line in every arm. Cannot-tell writes a blue B5 and an Ab5 one after
the B5 and Ab5 already written at beats 1 and 1.5 (ours: the two players in unison), which pushes G5/C6 and C5/Eb5 to
beats 3 and 3.5. LESSON (manager's slip: the brief assumed Flute 12 was a two-lines bar): before re-measuring one lane
on top of another, check that the second lane touches the failing bar (2.572 touches Flute 9, Bassoon 9/11-13 and
Horn 8, not Flute 12).
CONTROL: all-off differs from 2.572 r7 OFF on Brahms (red 9 vs 12) because main switched on OMR_REST_NEVER_ON_A_FLAG,
OMR_KEY_OWN_SIGNS and OMR_KEY_TEMPLATE_AT_CLEF after it; with those three set to 0 it is byte-identical on both plates.
ARMS red/blue/notes/not-written: Brahms off 9/111/1039/611, two 9/113/1039/611, cant 10/112/1043/607, all 10/114/1043/607;
Litolff off 17/186/1174/418, two same, cant 17/182/1177/415, all same.
BAR TRUTH two -> all: Brahms right->wrong 5, unwritten->wrong 2, all Flute 12, all marked or blue (unchanged from
round 1); Litolff right->wrong 0, unwritten->wrong 1 (Horns 48 D5 tie, blue). JUDGED right->wrong 0 on both plates.
2.580's seven: Viola 38 B3 now right, plain; Flute 12 Eb5 right value, wrong pitch (Ab5); Viola 18, Horns 59, Oboe 9,
Timpani 8 and Violin 12 still unread in marked bars. CHECK 249 ok. TESTS 20/20 OFF and ON.
VERDICT: still not landable. Flute 12 needs one player's head written beside the other's at the same beat (one line,
not two), a rule neither lane has.
