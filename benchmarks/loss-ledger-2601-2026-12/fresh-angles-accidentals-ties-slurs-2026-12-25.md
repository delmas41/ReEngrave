# Fresh angles on accidentals, ties and slurs (ROADMAP 2.666)

Study only. Nothing in the repository was changed, nothing was built in the pipeline, no page was read again.
Written 2026-12-25 (clock stamp at the end of the file). Path: STAGED throughout unless a line says LEGACY.

Sean, 2026-12-25 18:28: *"We have tried so many lanes on accidentals, ties and slurs. We need a new approach, a fresh
perspective. ... suggest 12 new angles or approaches we could try for each symbol along with a suggested starting point
for each. Bonus if we can find an approach that looks at all of them differently ... It doesn't need to prove it works
yet ... think opposite approaches, borrowing approaches from other reading methods that is working, look for strange
irregularities that might spark an idea."*

**How to read this.** Part 1 is what was tried and what all of it has in common. Part 2 is a short list of oddities I
counted myself. Part 3 is the angles: 12 for signs, 12 for ties, 12 for slurs, 6 that serve all three, then a ranking.
Every number of mine comes from the fresh loss ledger of today
(`/private/tmp/claude-501/s/939606582134/scratchpad/fresh-1225/ledger/`) joined to the bar truth, by scripts in
`/private/tmp/claude-501/s/939606582134/scratchpad/fresh-angles/` (`irr.py` to `irr13.py`). The Litolff truth is the
truth CARRIED from the pocket edition, not approved by Sean, so every Litolff count is NOT VERIFIED on the print.
Nothing here is proven. A "sign" means a sharp, flat or natural printed before a note.

**The three additions from the manager, and what I did with them.**
1. The fresh ledger is used everywhere (first losses 552: Litolff 377, Brahms 175; ties 52 | 18, slurs 46 | 28).
2. The manager's count of what lost ties and slurs share is quoted as his where I use it (about half the lost ties,
   64 of 126, are lost only because one of their two notes is wrong; only 6 of 231 curves were never seen; 62 were read
   at the note and left unattached; 23 leave the last note of a system; 36 of 81 own-cause slurs have ends not named or
   on another note; 28 bars hold both a lost tie and a lost slur; 10 ties written as slurs and 8 slurs as ties).
3. The end of a system is treated as TAKEN (Sean's 18:39 words, marked POSSIBLE; Probe DA is counting them). I counted
   nothing there. Where one of my angles builds on it, the angle says so (T2, T4, X1).

---

# PART 1 — What was tried, and what it all has in common

Sources for the tables: two history sweeps made for this study
(`/private/tmp/claude-501/s/939606582134/scratchpad/fresh-angles/sweep_accidentals.md`, 58 entries;
`/private/tmp/claude-501/s/939606582134/scratchpad/fresh-angles/sweep_ties_slurs.md`, 64 entries) and a read of today's
code (`/private/tmp/claude-501/s/939606582134/scratchpad/fresh-angles/code_how.md`). The sweeps were made by helper
agents from ROADMAP, the FINDINGS files, DECISIONS and page-facts; I read them whole but did not re-check each line
against its source. "LL" = `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`.

## 1a. Accidentals — every distinct try

| Idea | Lane or probe | What it reached | Why it stopped / state |
|---|---|---|---|
| Read the detector's sign box, give it a line or space, tie it to the head just right of it, carry it along the bar | 2.7 (09-23..27) | 0 signs before; Sean judged 25 of 25 pairings right | Landed; still the spine |
| A head far from a staff with no ledger lines belongs to another staff, so no sign ties to it | 2.7b | 293 + 421 newly refused | Landed; later hurt ledger-line notes (fixed by 2.622) |
| Key sign or note sign decided by where it stands, not by the detector's class | 2.12a / 2.201 | Sean: "treat all accidentals the same ... Yes" | Landed |
| Two boxes on one ink are one mark | 2.186 | Sean's tiles 6/9 vs 1/9 | Landed ON |
| A second look at two corners of the box picks among the detector's own candidates | 2.190 | tiles 7/9 vs 0/9 | Landed ON |
| No sign on a rest's ink (eighth rests boxed as double sharps) | 2.192 | 9 of 9 stopped were rests | Landed ON; 17 of 22 double-sharp boxes are rests |
| Keep the detector's weak natural score as a second candidate | 2.193 | tiles 8/9 vs 0/9 | Landed ON, blue |
| Why naturals score low; retrain? | 2.196 | natural 52% right by detector alone | Retraining parked by Sean: "too early" |
| Tie the sign to a head but keep the detector's label | 2.199 | 2 right, 5 wrong | Parked |
| Census of refusals (stem tips, rests, slivers boxed as signs) | 2.197, 2.200 | of 167 "no note found", about 56 are real signs | Sean: "not a helpful direction" (no lanes on refusal buckets) |
| One sign family; the kind is read from its own two uprights (how far one stands above the other) | 2.201 | 54 of 58 right, 0 wrong; detector class right only 25 of 58 | Landed ON; Sean: "you can go with the stroke" |
| A sign is one piece, sign-sized, and yields to a head's ink | 2.242 | of 8 called whole: 4 signs, 1 part of a flat, 3 not signs | Landed ON |
| Kind by shape limits (a flat must be flat-sized, and so on) | 2.247, three rounds | Sean 6/12 then 10/12 | Landed ON; a natural whose lower stroke is lost still reads flat |
| A natural with a clear stagger is written plain | 2.263 | Sean 12/12 | Landed ON; cut-off fitted on two plates |
| The family reading outranks the one-ink guess | 2.266 | natural right 10/10 | Landed ON; blue fell 264 + 49 |
| Order of claiming: signs before or after heads | 2.282, 2.378 bench | 2/6 vs 1/6; neither helps | Order unchanged; the cause was signs never boxed |
| A sign with no box claims its own ink on the page-wide pass | 2.285 | round 2: kind 12/12, owner 10/10 | Landed ON |
| A sharp or natural fused to a head, read as one ink cluster | 2.336 | Sean 12/12 | Landed ON; never reads plain |
| A sign boxed as a rest or head is still a sign | 2.340 | 4 rests gone | Landed ON; head side not built |
| A head box drawn on a sign's ink is not a note | 2.347 | would turn 1 of Sean's right notes wrong | OFF |
| A stack of heads with a broken stem is not a sharp | 2.352 | "paper between the uprights" frees a real sharp | Partly; fate not found |
| "Always same bar"; "a flat never carries a notehead" | page facts 11-25, 12-02 | — | In use |
| A sharp fused with the letters of "più" | 2.390 | 22 of 711 Litolff signs | Landed ON |
| A filled natural is a squared box, ink up at left and down at right (Sean's words) | 2.599 | 36 new naturals, 34 right; pitch wrong to right 48 | Landed ON, blue; a "touching sign" reader read 0 of 52 and was backed out |
| Read a no-box sign from its ink alone, written blue | Probe CB | 25 of 25 on two plates; 5 of 5 WRONG on a third publisher | Not a lane as worded |
| Read a sign by its open middle (the square of a sharp or natural, the bowl of a flat) | Probe CI | reads 3 | Too small alone |
| Lost-sign reader from ink; one sign belongs to one note | Probe CU | 21 of 34 lost right, 0 of 763 right changed | Fed 2.653; borrowing shapes across pages left as a question to Sean |
| An ink layer: fit the page's OWN sign shapes on the raw page, look in a learned place left of each head | 2.653 (landed 12-25) | pitch wrong to right 14 + 3; right to wrong 0 | ON, add-only; leftovers: pages that show too few of a sign, natural-or-flat unsure, 12 wrong signs it may not replace |
| Fit all the page's shapes together and account for all the ink | ink-ownership study | sign joined to a barline or stem: 13 of 17 read, 1 wrong | A study; fed 2.653 |
| A sign belongs to a note of the staff it stands on; goes with its note, not the nearer staff | page fact 10-23; 2.622 | Brahms p4 pitch wrong to right 10 | Landed ON |
| A half-seen chord head takes the sign before it | 2.469 | — | Landed; state unclear in the index |
| Signs side by side before a chord: each to the note at its own height | 2.473 | Sean's tiles 7/12; landing test failed | OFF |
| The lower flat of a chord read from its own upright | 2.652 | 6 notes blue to plain, all right | Landed ON |
| A sign seen but not tied to a note makes that note blue | 2.638 | 6 wrong plain notes now blue; 0 right turned blue | Landed ON (Sean: "Yes, blue") |
| Stacked sign columns on a two-player staff, cut by ink | Probe BU | 5 right, 3 wrong, 12 of 20 cannot tell | Not a lane |
| Mark a note blue where another instrument sounds the same letter differently | 2.486 | — | CLOSED. Sean: "Leave it plain", "Not always" |
| Spell by the part's own key | 2.432, 2.556 | 19 pitches wrong to right | Landed ON (key work) |
| Carry along the bar; a tie carries the sign across the barline and inside the bar | 2.7, 2.252, 2.611 | carry right on Sean's tiles; small gains | Landed ON |
| A tied far head placed by counting its ledger lines | Probe CJ / 2.651 | reads 8 of 9 | Built small |
| Shape rules for natural vs flat vs sharp; kind from the ends of the uprights | Probe CJ | rules read 5 + 1; "ends of uprights" would turn 110 right signs wrong | Blue only; second idea dead |
| The staff-line eraser cuts a flat's bowl; join it back | Probe CJ r3, CV | reads 4, changes 0, but 2,187 cut pairs page-wide | Passed to 2.653; reach never counted |
| Lost signs measure like right ones (size, gap to the head) | Probes A, AD, 2.559, 2.577 | "sign-sized ink left of a head" fires on 1,161 of 2,746 empty places; gap median 0.19 for lost and right alike | Not lanes; size and closeness dead as causes |
| Where the lost signs are lost (after the box) | Probe BC | chords 17% lost vs singles 4% on Litolff only; the sign's height is a box value | Named, not started |

**What all the accidental tries have in common.** Every one starts from a mark that might be a sign (a detector box,
or sign-shaped ink) and works one sign at a time, inside one bar of one staff: sign, then its kind, then its height,
then the head to its right. The evidence trusted is the sign's own shape, and the answer is given once, early (GATHER
or ADJUDICATE); no later stage may ask the page again. Even the newest reader (2.653), the only one that starts from the
note, still asks only "is one of this page's sign shapes standing left of this head?" and may only add. Nobody has
started from what the music needs: what the other staves sound at that moment, what the key and the bar allow, what the
same figure looked like a bar ago, or the chord's column of signs as one printed object. **The shared assumption to
break: a sign is settled by its own ink, on its own staff, alone.**

## 1b. The curve, before it is called a tie or a slur — every distinct try

| Idea | Lane or probe | What it reached | Why it stopped / state |
|---|---|---|---|
| Train detector heads for tie and slur | rounds 6-7 (09-04) | 260 of 268 candidates fake | Dead |
| Classical shape reader on a bar crop | OMR_ARC_CV | shape closes 72 of 72 line-jag fakes | Never landed |
| The detector's box, bar by bar, is the curve | old path | still writes 23 right ties, 16 right slurs, 13 wrong | Retired (Sean: "I don't want the old arc reader"); residue still writes |
| A curve box that is really a staff line or barline is refused | 2.60 | 7,946 refused, 0 of 20 real | Landed |
| A head box at a bar's left edge with no oval is a cut tie's tail | 2.164 | Sean 18 of 18 | Built |
| Curves read once per system, then erased | 2.166 | 649 + 666 curves on 8 pages | Read part kept; erase OFF |
| The curve claims its own ink as "arc"; tie or slur later | 2.205 / 2.240 | the base all later lanes stand on | Landed |
| A beam is straight, never a curve | 2.74, 2.170 | small | Guards kept |
| Page-wide tracer: thin bowed runs, thin ends and a thick middle | 2.274 (four rounds) | 88.3% whole on hold-out | "A strong finder, not a replacement"; became today's reader |
| The half of a curve a barline cuts, boxed on the staff row | 2.273 | — | Landed ON |
| Hairpin versus slur | hairpin reader; 2.377 | straightness does not separate them | Partly; "hairpin first" built OFF |
| Trace through staff lines, stems, barlines | 2.595 r2 | 0 of 25 open ends continue past a crossing | Refuted |
| Two pieces meeting end to end at a barline are one curve | Probe CF | reads 2; follower through the barline reads 4 of 8 | Tiny |
| The curve ends where its ink ends; if it stops short its line carried on meets its note (Sean's rule) | Probes X, AI, AJ, AK → 2.608 | reads 53 on held-out pages, 0 right changed | Landed ON, blue |
| Tip lying along a staff line; the curve's own thickness | 2.429; 2.252 | "a tie a staff line swallowed" | Part ON, part OFF |
| Erase what is accounted for and read the rest | Probes CV r2, CY | every tie, slur and hairpin's ink was already claimed by something | Closed |
| A curve seen but not joined is drawn blue, dashed, kind open | 2.621 | 57 curves on nine pages | ON (Sean: "should be blue") |
| Red words for a curve the file cannot hang | Probe CZ | 26 useful of 77; 14 of those at a page's last system | Not a lane |
| Fit a smooth curve instead of boxes; outside limits for a curve's shape | research 12-25 | — | Never built or probed |

## 1c. Ties — every distinct try

| Idea | Lane or probe | What it reached | Why it stopped / state |
|---|---|---|---|
| Two neighbouring notes of the same pitch with a curve between are tied (Sean 10-01) | 2.54, 2.75, 2.344, 2.460 | the foundation | Landed |
| Pair a tie across a system break | 3.2b / 3.2c | few; tied chords zero | Kept |
| Tie chain; pairing by pitch; a tie per chord note | Sept lanes | chain argued negative | Mixed (not re-read by the sweep) |
| A tie over a two-note chord joins the notes on its own side (Sean 10-09) | 2.75, 2.252 r2 | Brahms inner curve is his tie 73 of 78 | Landed |
| Each note of a chord carries its own tie; the other curve is the second witness | 2.474 | "that is not the mechanism"; +1 of +12 | Landed anyway |
| The second tie of a tied chord | Probes AH, BZ | 33 of 37 tie-reading losses are on a tied two-note wind chord | Named, not closed |
| The tie bends away from the middle in two voices (Sean 12-12) | 2.465 | — | Per history |
| A same-pitch curve is a tie, never a slur (Sean 10-09) | 2.620 / Probe AR | 19 same-pitch pairs that are NOT ties (slurs over repeated notes, own-sign pairs) | Counted |
| Of two stacked curves the one nearest the notes is the tie | 2.595 | — | Landed ON; three wordings settled 12-25 |
| Tie or slur judged by the heads' own ink | 2.637 | 64 blue (47 right); silent ink keeps the box answer | Landed ON |
| A tie read at one right note points to the far note | 2.586, 2.591 | about 30 of 50 lost ties had such a curve; a tied third a line or space off looks like a slurred third | Measured; nothing built |
| A sure note sets the unsure tied note | ties study; Sean 12-25 12:07, 12:34 | dry runs read 5, change 0 | Ruling in place; not built |
| Chain vote; read the head again | ties study | 0 changes; re-read moves 346 right notes | Dead |
| The tie carries the accidental | 2.252, 2.611 | 16 of 17 carries worked | Landed ON |
| A curve that leaves a note and reaches the barline, same note after, is its tie | 2.586 micro test | reads 8, 3 gained, 1 WRONG | Not built |
| Tie at a system edge joined to the next first note | 2.421, 2.595 r4, CZ r3 | ties right 196 → 202 | Landed; rest is Probe DA's now |
| Both ends of a curve bind one note | Probe CZ | 24 of 58 | Cause named; not built |
| Tied notes are one voice | 2.544 | +19 vs +30 | Dead |
| A tie follows its head; a tie drawn blue when its head is a guess | 2.536, 2.593 r7 | would turn 11 right ones wrong | Step 1 ON |
| Two curves at one place (one curve per place was assumed) | 2.633, 2.595 R1 | small | Small gains |
| How far the two heads differ in height as a tie / slur test | Probes AR, BY | 270 of 282 Litolff ties lie inside the slurs' range | Dead as a separator |

## 1d. Slurs — every distinct try

| Idea | Lane or probe | What it reached | Why it stopped / state |
|---|---|---|---|
| Re-class by rule: more than two notes, or different pitch, is a slur (LEGACY era) | OMR_ARC_RECLASS | +149 edits on a scan | OFF: "we cannot read the pitch" |
| Joined to the stem's far edge means slur | arc grammar S4 | refuted on its document | Record only |
| End by ink; end at the stem's ink | 2.338, 2.369, 2.594 | whole-end rule re-bound every end | Stem ends ON; whole-end OFF |
| The end takes the note whose column its ink stands in | 2.595 r5-r9, 2.620 | 8 wrong for 4 right; "no empty band" | OFF |
| Sean's continued-curve rule | → 2.608 | see 1b | ON |
| A slur ends at a stem tip (Sean 12-17 idea) | 2.595, 2.637 fix | names the right bar and beat for 7 of 20 open ends | Partly built |
| A slur over its own tie; it ends on the tied group's FIRST note (Sean 12-25 12:32) | 2.595 r5; 2.659 R3 | Brahms 4 against 0 | Partly; the convention is not in code |
| Two notes a line or space apart kept unread | 2.460, 2.591 | of 76 such curves: 10 ties, 60 slurs | Held |
| Kind from anchors; split at a barline | 2.379 and others | 0 splits on 650 runs | OFF / withdrawn |
| Two slurs on one note; two columns at the end | Probe AH | Brahms 3 of 12 right | Partly |
| An end too far from its head (2.0 spaces from a BOX centre) | 2.595 R4 | beyond it: 17 right refused, 2 wrong | Cut-off stays; still a box value |
| "Closest note works" (Sean 11-05) | 2.271, CF r2 | changes 27 right ends for 5 gained | OFF |
| The page-wide binder | 2.223, 2.250, 2.252, 2.281 | ties +34 / +70, slurs +92 / +142 | Landed; the core |
| Chord ends (equally near two notes) | 2.620 | refusals | No probe past dry runs |
| Blue every unsure kind | Probe BY | marks 11 wrong, turns 32 right blue | Dead |

**What all the tie tries have in common.** Every one starts from the curve: find it (a box, then a traced run), ask
each END "which head are you at?", then ask the two heads "are you on the same line or space?". A tie is decided
last, as a by-product of four things all being right: the trace, two bindings and two pitches. That is why about half
the lost ties are lost through a wrong note (the manager's count), though Sean said on 12-21 that *"the arc should
carry the accidental and help establish the note, not the note itself."* Finding the curve is nearly solved (6 of 231
never seen), so better tracing is aimed at the wrong place. Nobody has started from the PAIR of notes, from the barline
a tie must cross, or from the fact that staves tie together. **The shared assumption to break: the tie is something
the curve tells us about two heads we already trust.**

**What all the slur tries have in common.** The same curve-first chain, with one more weakness: a slur has no
definition of its own. It is "the curve that is not a tie", and its two ends are "the head nearest each traced tip".
So its losses are ends not named, ends one note off, and curves seen but left kind-open. Nobody has used what a slur
is for: it groups a run of notes, the same slur stands on the doubled parts, and the patterns repeat bar after bar.
**The shared assumption to break: a slur is two tips, each looking for the nearest head.**

**What today's code does (from the code read).** Signs: detector box → kind from its strokes (ink) → line or space
from the box's extent (box) → the head to its right by box rows (box) → carry along the bar → the tie carries it; plus
the no-box readers and the 2.653 ink layer. Curves: page-wide traced runs (ink) → each end to a head (end point is ink;
the candidate heads are mostly box centres) → tie or slur from the two heads' places → stacked rule → judged by ink
(2.637) → written; a seen but unjoined curve is drawn blue and dashed between the nearest written notes. There is no
reader that starts from two neighbouring notes, none that looks across staves, and Sean's two rulings of 12-25 (a sure
note sets the unsure tied note; a slur ends on the tied group's first note) were not found in code.

---
# PART 2 — Strange irregularities (a handful, each counted)

How seen: every count below is from the fresh ledger joined to the bar truth by my scripts (named per item, all in
`/private/tmp/claude-501/s/939606582134/scratchpad/fresh-angles/`). No page was read again. Litolff = the full-size
plates (pp 1, 2, 3, 5, 7, 8, 9), truth carried; Brahms = pp 0, 1, 4. "First loss" = the loss counted by its first cause.
NOT VERIFIED on the print unless a crop is named.

**I1. The staves agree with each other, and nobody asks them.** (`irr3.py`, `irr5.py`, `irr4.py`, `irr9.py`, `irr12.py`)
- Signs. Of the 36 Litolff notes first lost by their sign, 26 have the same letter with his sign written RIGHT on
  another staff at the same moment (18 of 26 on concert-pitch staves; 8 of 10 on the B-flat clarinet once its written
  note is turned into the sounding note). Brahms: 4 of 4. Both ways: among right notes, another staff sounding the same
  letter at that moment disagrees 3 times in 1,412 on Litolff and 0 times in 679 on Brahms. The one clarinet case that
  disagrees (Clarinet bar 221, E-flat) was already suspected as a truth slip.
- Ties. 450 of 505 Litolff ties (89%) and 161 of 187 Brahms ties (86%) have a right tie on another staff starting at
  the same moment. Both ways, for two same-pitch notes across a barline on Litolff: when another staff ties at that
  moment, 449 are tied and 59 are not; when no other staff ties, 36 are tied and 276 are not. Brahms inside a bar:
  78 tied / 57 not, against 4 tied / 172 not. Of the ties lost for their own cause, 25 of 44 (Litolff) and 6 of 16
  (Brahms) have a right tie on another staff at that moment.
- Slurs. 86 of 104 Brahms slurs have a slur with the same start and stop moments written right on another staff;
  so do 11 of the 15 Brahms slurs lost for their own cause. Litolff: 39 of 102, and 12 of the 35 lost. (My slur pairing
  from the truth marks is approximate: 2 Litolff and 7 Brahms ledger rows did not match.)
- A real pair to look at: `out/print/questions-1224/signs_six_lost_six_right.png`, tile 9 (LOST, Litolff p1 Oboes
  bar 21, a B natural pressed against the barline) and tile 10 (RIGHT, Violin I bar 21, the same note on the same beat).
  Key to the sheet: `out/print/questions-1224/signs_six_and_six_KEY.txt`.

**I2. A held two-note chord is tied on both notes or on neither. Never on one.** (`irr10b.py`)
Two-note chords whose two notes both come again in the next chord: Litolff 164 tied on both, 218 on neither, 0 on
exactly one; Brahms 20, 62, 0. That is 0 exceptions in 464. Yet the ties we lose pile up exactly there: 36 of the 44
Litolff ties lost for their own cause stand on a two-note chord (10% lost against 5% for single notes), and earlier
probes found it is the SECOND tie of the chord that goes missing. Crop:
`/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/sheet2_ties_in_chords_and_under_slurs.png` (Litolff
Flutes 45 and 46: the upper tie bows up, the lower bows down into the staff and crosses the barline on the lines).

**I3. Half the answers are already on the table.** (`irr6.py` and the candidate check in the session)
- Signs: 26 of the 36 Litolff first losses are already written blue, and on 17 of them his sign is one of the
  candidates the note carries in our own file (Brahms 2 of 4). 13 of those 17 also have a right witness (another staff
  at that moment, or the same figure within two bars). The reader had the answer and picked the other one.
- Curves: of 39 "seen, drawn blue, kind open" curves that count as lost slurs, 16 are drawn between exactly his
  slur's two notes (Litolff 12, Brahms 4) and 7 more are drawn where he has a TIE (Flutes 45, 46, 49, 50, Oboe 86,
  Oboe 296, Brahms Clarinet 10). They are lost only because the kind was left open. The drawing rule at EXPORT
  (nearest written note to each tip, by ink) landed where the binder at ADJUDICATE had refused.

**I4. The same figure, read right two bars away.** (`irr6.py`, `irr8.py`)
A right twin on the same staff within two bars (same pitch, same chord size, same mark): signs 16 of 36 (Litolff)
and 2 of 4 (Brahms); ties lost away from a system end 17 of 29 and 5 of 8; slurs with the same start beat and length
21 of 35 on Litolff (72 of its 102 slurs repeat a pattern nearby) but only 1 of 15 on Brahms. Examples: Viola 54
(lost) against 52 (right); Bassoon 84 against 83; Flutes 45/46 against 44; Horns 53/54 against 52.

**I5. On Litolff every tie crosses a barline.** (`irr2.py`, `irr7.py`)
All 505 ties on the seven pages cross a barline and 502 join half notes; of 888 same-pitch neighbours inside a bar,
none is tied. Across a barline 485 are tied and 335 are not. Brahms is different: 82 ties inside a bar, and there the
lengths tell: two neighbours of DIFFERENT length are tied 42 times of 50, of the SAME length 40 of 261; and where
either note carries a staccato dot, 0 of 72 are tied.

**I6. Lost signs come in clumps, on thirds, and with odd spellings.** (`irr3.py`, `irr6.py`)
- 31 of the 36 Litolff first losses sit in ten short passages; bars 168-170 alone hold 6, on four staves.
- 27 of 36 are one note of a two-note chord (chords are 42% of notes). Printed naturals lost: 7 of 39 on chords a
  third apart (18%), 3 of 171 on single notes (2%). On Brahms 0 of 27 thirds: a Litolff-only effect.
- 30 of 36 are "the sign's effect is missing": 16 are a natural on a note the key flats, written as the key's flat;
  14 a sharp or flat written plain.
- 6 of the 40 first losses were written as a spelling a musician would not expect in this key: B sharp, A sharp
  (twice), E double-flat, F flat, B double-sharp (Litolff Bassoons 49, 52, 81, Clarinet 283, Violin I 25; Brahms
  Bassoon 62).
- 9 are hidden (plain and wrong, no candidate); 5 of those are sharps or flats on the clarinet staff, and 4 more
  carry the reader's own words `page_lacks_a_sign_shape` (the page shows fewer than five of that sign, so the ink
  layer learned no shape for it).

**I7. What the binder says when it refuses.** (word counts in `fresh-1225/*.main.mini-record.json`; these count
how often the word stands in the saved records, not curves)
`end_unbound` 173 | 52, `system_edge` 97 | 79, `two_columns_at_end` 88 | 25, `continues_in_another_curve` 79 | 49,
`nearer_note_on_another_staff` 78 | 30, `step_conflict` 39 | 0, `chord_end_equidistant` 11 | 0. The middle three are
all "the tip alone cannot say which note": the place where a second kind of evidence would enter.

**I8. Slur habits.** (`irr4.py`, `irr8.py`; approximate pairing)
On Litolff 96 of 102 slurs start on the first beat of a bar and 99 on a whole beat; pages 2 and 3 hold 29 of the 35
lost; woodwind slurs are lost 14 of 23, string slurs 21 of 79; a slur that starts or stops on a two-note chord 10 of
15. His truth never holds two slur starts at one moment in a bar: a slur end is written as a moment, not as a chord
note. Slur ends one note off run both ways (Violin I 42, Violin 100, 108, 286 stop one note late; Oboe 268,
Clarinet 101, Brahms Violin 8, Contrabass 72 start one note off).

**I9. Two small facts that close doors.**
- The plate scans are one-bit: Litolff 599 dots per inch, Brahms about 533, black or white only (`pdfimages -list`).
  There is no grey to read, so any "faint ink" idea is dead before it starts.
- Our files never write half a tie: starts and stops match in all four saved files (150/150, 228/228, 107/107,
  217/217).

**Counted and dropped** (so nobody opens them): a later natural proving an earlier lost sharp or flat (0 of 17);
a lost tie standing between two right ties of one held note (3 of 44); "a run of repeated notes is tied throughout
or not at all" (120 of 893 runs are mixed, so it is not a rule); the sign as a witness for a head a line or space off
(only 5 of 49 such notes carry a sure sign); "first note of the bar" for signs (6% lost against 3%, weak).

---
# PART 3 — Angles not yet tried

Each angle: the IDEA in a musician's words; WHY DIFFERENT (the nearest earlier try and how this differs); START
(where it would connect, and a one-hour read-only probe with the one count that says promising or dead); NEVER and
RISK; REACH (rough and honest). "Truth pages" = Litolff full size pp 1, 2, 3, 5, 7, 8, 9 and Brahms pp 0, 1, 4.
Saved data the probes can use without reading a page: `fresh-1225/*.gathered.json`, `*.main.symbols.json`,
`*.main.musicxml`, `*.main.mini-record.json`, the ledger, the truth, and the ink-with-owners arrays for 11 pages in
`/private/tmp/claude-501/s/939606582134/scratchpad/probe-CH/r3/ro/*_ro.npz`.

In the START lines `ownership.` means `tools/omr/staged/adjudicators/ownership.py`; every other file named is in
`tools/omr/staged/`.

All of them keep the house rules: a guess is written blue with its candidates; "cannot tell" stays "cannot tell";
INFER chooses only among readings a reader already filed; no plain reading is overturned; nothing is trained.

## 3A. Accidentals — twelve angles

### A1. Ask the other staves
- **Idea.** Before a blue sign is left as a guess, look at what the other instruments play at that same moment. If
  the oboe's note could be B natural or B flat and the violins have a plain B natural on that beat, take the natural.
- **Why different.** Nearest: 2.486 (closed; Sean "Leave it plain", "Not always"). That lane turned PLAIN notes blue
  wherever two staves disagreed. This never touches a plain note and marks no doubt: it settles a note that is already
  blue, choosing among the candidates its own reader filed.
- **Start.** A rule in `tools/omr/staged/inferences.py` (INFER), reading the candidates carried by
  `sign_before_note_ink.py`, `sign_by_its_ink.py`, `accidental_family.py`, and the other staves' written notes at the
  same bar and onset. The candidates are ink readings; the witness is music from another staff. Probe: saved files
  only; lost = the 40 first losses; right = every blue note with sign candidates that is right today. Count: picks
  his sign on 10 or more lost and turns 0 right blue notes wrong. Dead if it turns more than 1.
- **Never / risk.** Never changes a plain sign; never adds a candidate; silent when no other staff sounds the letter
  or two of them disagree; never across a transposing staff until A11. Risk: two parts can sound one letter
  differently (3 in 1,412 here). Needs Sean's word, because of 2.486.
- **Reach.** As a pure chooser about 10 of the 36 Litolff and 1 of the 4 Brahms (his sign is on the table and a
  staff is right). If it may also bring the candidate (Sean's call), up to 18 of the 26 on concert staves.

### A2. The working scale of the passage
- **Idea.** A passage sits in a scale. If every A within two bars, on all the staves around, is A natural, a blue A
  that could be flat or natural is almost surely natural.
- **Why different.** Same chooser as A1, but the witness is the neighbourhood in time, not the same moment. Nothing
  earlier uses it.
- **Start.** Same INFER place. Counted on truth (`irr11.py`): on Litolff the neighbourhood agrees with his sign for
  20 of 26 lost (5 mixed); among right notes it agrees 2,587 times and says otherwise 11. On Brahms it fails: the
  letters are mixed (441 mixed, 34 otherwise) and all 3 lost fall in mixed letters. Probe on our own files: picks his
  sign on 12 or more blue lost, turns at most 1 right, and stays silent on Brahms.
- **Never / risk.** Silent wherever the letter is mixed in the passage (measured on the page itself); blue. Risk:
  the lost note is exactly the chromatic exception.
- **Reach.** Up to about 20 of 26 on Litolff; about 0 on a chromatic page.

### A3. The same figure a bar later
- **Idea.** When the same note with the same sign was read right one or two bars away on the same staff, lay that
  right example's ink over the doubtful place. Same lines, same head, same punch: only a sign really there matches.
- **Why different.** Nearest: 2.653 fits the AVERAGE picture of a sign over the whole page (and fails where the
  page shows too few); lending between pages was worse. Here one nearby example at the same line or space is the
  pattern, so the staff lines and the head sit in the same place in both and cancel.
- **Start.** `ink_shape_layer._clean_example` / `_measure`, given a picture cut from the twin (all ink). Probe:
  the ro.npz ink; lost = the 18 with a right twin; right = 18 other twin pairs; empty = 18 same-pitch notes nearby
  printed without a sign. Count: matches 12 or more of 18 lost, fires on at most 1 of 18 empty.
- **Never / risk.** No twin, no answer; same staff and system only; blue. Risk: the twin is itself wrong.
- **Reach.** Up to 16 of 36 + 2 of 4, including 4 of the 9 hidden ones.

### A4. Subtract the plain neighbour
- **Idea.** Find the same note printed WITHOUT a sign nearby on the staff and take its ink away from the doubtful
  place. Lines, ledger lines and head vanish; what is left is the sign alone, never cut by the line eraser. Read that
  remainder with the stroke reader we already trust.
- **Why different.** Nearest: the staff-line eraser (it cuts a flat's bowl: Viola 54, 212) and the ink-ownership
  study's subtract-and-restore (it subtracts fitted average shapes). Here a real neighbour is the eraser.
- **Start.** A second look at GATHER feeding `accidental_family.read_type` (ink). Probe: ro.npz; 40 lost, 40 right
  (with the 3 eraser-cut flats), 40 unsigned notes. Count: the remainder reads his sign on 20 or more of 40 lost and
  is blank on 38 or more of 40 unsigned.
- **Never / risk.** A remainder that is not sign-sized is "cannot tell". Risk: a one-pixel shift leaves line ghosts.
- **Reach.** Aimed at "sign read as another sign" (12 + 17 | 3 + 1); how much of it is a cut or fused stroke is unknown.

### A5. The legal table
- **Idea.** (a) An engraver does not print a flat before a note the key already flats, unless a natural stood on
  that line or space earlier in the bar or in the bar before. So where the reader hesitates between flat and natural
  on such a note, it is a natural. (b) A reading that makes B sharp, F flat or a double sign in this key is a place to
  look again, never something to write plain.
- **Why different.** Borrowed from the clef reader ("which small table fits"). Nearest: the blue-guess study kept
  such notes blue; Probe CB named "the key as a witness" and never ran it. Nothing lets the key choose.
- **Start.** The bar's state is in `consequences.apply_printed_accidental` (EVALUATE); the choice is an INFER rule
  among `accidental_family` candidates. CONVENTION ASSUMED: (a). WHAT WOULD FALSIFY IT: redundant flats on his pages.
  NOT CONFIRMED: one line to Sean. Probe: saved files; every sign read "flat" on a key-flat note with no natural
  before it: how many are his naturals? Promising at 9 in 10.
- **Never / risk.** Silent where the key is unread or a natural came before; blue. Risk: courtesy flats.
- **Reach.** About 6 of 36 by (a) (Violin 101, 168; Oboe 170, 283, 300; Bassoon 170); 6 of 40 flagged by (b).

### A6. The chord's sign column, laid out from its heads
- **Idea.** Two signs before a two-note chord are set by a house habit: for notes a third apart they cannot stand
  one above the other, so one is pushed left. The heads tell the interval, so the heads tell where each sign must
  stand. Look in those two places, one sign each, instead of cutting a black lump.
- **Why different.** Nearest: 2.473 (OFF) and Probe BU (not a lane) both began with the lump and cut it. Here the
  heads predict the two places first, like the slots of a key signature.
- **Start.** `ink_shape_layer.learn_sign_places` learns one place per sign per page; let it learn a place for
  "upper of a chord" and "lower of a chord" by interval (sign place and head place both from ink). Probe: gathered
  `sign_before_note_ink` rows; right = 86 right naturals on Litolff chords, lost = 12. Count: the right ones' places
  are tight per interval (spread under half a space), and the predicted place holds ink at 8 or more of 12 lost.
- **Never / risk.** Single notes untouched; a sign tied plain is not moved. Risk: Litolff-only (Brahms loses 0 of
  27 thirds); the layout rule itself is an outside rule not checked on our plates.
- **Reach.** Up to about 16 (the first losses on chords a third apart).

### A7. The sign's line or space from its open middle
- **Idea.** The square of a natural or sharp and the bowl of a flat sit exactly on their note's line or space. Read
  the sign's height from that opening against the staff lines right there, as a head's place is read from its ink.
- **Why different.** Probe BC named it and never started; Probe CI used the opening to tell the KIND. Today the
  height is a fraction of the box's extent (`gather.file_accidental_position`): a box value.
- **Start.** `gather.file_accidental_position`, borrowing `head_hole_position.py`. Probe: ro.npz + gathered rows;
  right = about 340 Litolff signs tied right; lost = the 15 "tied to another note or left open". Count: the opening
  names the tied head's line or space on 98 in 100 right, and his note on 8 or more of 15.
- **Never / risk.** No opening (a filled natural): today's value stays. Risk: Litolff fills openings.
- **Reach.** Up to about 15 (9 + 6 | 0), and about 5 notes a line or space off that carry a sure sign.

### A8. Seat all the bar's signs at once
- **Idea.** Each sign now looks for its nearest head alone. Seat the whole bar instead: every sign gets exactly one
  note, no note gets two, higher signs go to higher notes. Sean: "If there are accidentals then there are notes."
- **Why different.** Nearest: `ownership.adjudicate_accidental_owner`, one sign at a time, with its refusals.
- **Start.** That function (ADJUDICATE). Probe: mini-records; bars with two or more signs on truth pages. Count:
  the seating equals today's on every right bar and names his note on half or more of the 15.
- **Never / risk.** Two seatings equally good: cannot tell. Risk: stem tips and rests still boxed as signs.
- **Reach.** Up to about 15, the same 15 as A7 from the other side.

### A9. The engraver made room
- **Idea.** A sign needs room, and all staves share their columns. Where the gap before a moment is narrower than a
  sign on every staff, no staff can have a sign there. That would rescue the old net ("any sign-sized ink left of a
  head"), which fired on 1,161 empty places, by letting it look only where room was made.
- **Why different.** Probe AD and 2.495 tested the ink; this tests the spacing of the whole system.
- **Start.** A system fact at GATHER (columns from `barline_columns.py`, `cell_map.py`). Probe: head positions in
  `*.main.symbols.json` + truth: gap before each moment, split by "some staff has a sign here" or not. Promising if
  8 in 10 sign-free moments are narrower than the page's sign; dead if the groups overlap by half. No count yet.
- **Never / risk.** Says only "cannot be here" or "look here". Risk: the busiest staff's rhythm sets the spacing.
- **Reach.** Indirect: the 9 hidden and 14 never-read signs.

### A10. Borrow only the punch the page lacks
- **Idea.** The ink layer learns each sign from the page and needs five clean examples. A C-minor page has many
  flats and few sharps, so it learns no sharp at all. Lend a page ONLY the sign it has none of, from the nearest page
  of the same printing.
- **Why different.** 2.653 round 1 lent everything and got worse; the narrower question to Sean was never answered.
- **Start.** `ink_shape_layer.lend_type_case` and `MIN_EXAMPLES`. Probe: the 2.653 dry-run harness on saved inputs
  for Litolff pp 1, 2, 5, 9; lost = the 4 `page_lacks_a_sign_shape` + the 9 hidden; right = the 763 right signs.
  Count: reads 6 or more of 13, changes 0 right.
- **Never / risk.** A lent shape writes blue only; never across printings. Risk: size differs page to page.
- **Reach.** Up to about 13.

### A11. Turn the clarinet into sounding pitch
- **Idea.** The B-flat clarinet's written C sharp is the bassoon's B natural. Once its notes are turned into what
  they sound, the clarinet can be checked against every other staff, and can check them.
- **Why different.** 2.432 spelled the clarinet's key. Nothing compares sounding pitch across staves.
- **Start.** The transposition from the staff's name (roster, `staff_family.py`), feeding A1. Counted on truth
  (`irr12.py`): 356 right clarinet notes agree with a concert staff at the same moment and 0 disagree (Brahms 99, 0);
  8 of 10 lost Litolff clarinet signs have his sounding note right elsewhere. Probe on our files: picks his sign for
  5 or more of the 10, turns 0 right.
- **Never / risk.** Only where the transposition is read from the page; horns and trumpets one crook at a time.
- **Reach.** Up to 8 of 10 clarinet first losses (5 of them hidden today).

### A12. Pool the column's ink
- **Idea.** When five staves play A natural on one beat, the same natural punch was struck five times. Each copy is
  damaged differently. Lay the five places on top of each other and read the sum: what they share is the sign.
- **Why different.** 2.653 averages one sign's examples over a page to LEARN its shape. This pools the doubtful
  places themselves, across the staves of one moment. A1 uses the others' answers; this uses their ink.
- **Start.** `ink_shape_layer._mean_picture` over windows lined up by head ink. Probe: ro.npz; the ten clumps of
  I6; controls: moments with the sign right on three or more staves, and moments with none. Count: the pooled reading
  names his sign in 6 or more of 10 clumps and nothing in sign-free moments.
- **Never / risk.** Fewer than three staves: silent; blue. Risk: staves in different clefs sit differently on lines.
- **Reach.** Up to about 31 (the clumps); mostly the same notes as A1, reached when no staff is right.

## 3B. Ties — twelve angles

### T1. Start from the two notes
- **Idea.** List every pair of neighbouring notes on the same line or space. For each, look at the strip of paper
  between the two heads and ask one thing: is there a thin bowed line from the first head to the second? Three
  answers: yes; clean paper; cannot tell. The notes fix where to look, so the staff lines and barline in the strip are
  known and can be set aside.
- **Why different.** Nearest: 2.586's micro test and "a tie names its other note" (2.591); both began from a found
  curve. No reader starts from the pair (code read). It is the turn 2.653 made for signs, made for ties.
- **Start.** A page-wide step after the heads, beside `page_arc_bind.closest_binder`; it files {tie, none} with its
  evidence (strip: ink; head places: ink). Probe: ro.npz + our written notes; Litolff 485 tied and 335 untied pairs
  across barlines, Brahms 170 and 298. Count: 9 in 10 tied strips hold the thin run, at most 1 in 20 untied do, and
  half or more of the 37 ties lost away from a system end pass.
- **Never / risk.** Never a tie on "cannot tell"; never between two notes on one beat. Risk: a slur over two
  repeated notes; the lower tie lying on a staff line.
- **Reach.** Up to about 29 + 8 lost for their own cause away from a system end; some of the 62 "read at the note,
  left unattached".

### T2. The barline is a gate
- **Idea.** On Litolff every tie crosses a barline. At each barline of each staff, count the thin strokes that
  cross it sideways. The count must equal the ties and slurs our file carries across that barline. Where it differs,
  a curve is missing or invented, at a known spot.
- **Why different.** Tracing through crossings was refuted (0 of 25); the follower through the barline reads 4
  of 8. This traces nothing: it counts at a known place, as ledger lines are counted before a head is placed.
- **Start.** A count per barline and staff from `barline_ink.py` (GATHER); the comparison at EXPORT beside
  `seen_not_written.py`. Probe: ro.npz; truth gives 505 ties and 34 or more slurs crossing. Count: equals truth at 95
  in 100 barlines and flags half or more of the lost second ties.
- **Never / risk.** A count names no notes: it marks the spot. Risk: a tie riding a staff line shows only as a
  thicker line. **Builds on Probe DA** at a system's last barline (curves leaving = ties to find on the next system).
- **Reach.** Marks the spot for up to about 36; reads none by itself.

### T3. Both or neither
- **Idea.** When both notes of a two-note chord are held into the next chord, both are tied or neither is (0
  exceptions in 464 on his pages). So one tie read on a held two-note chord means the other is there. Check it in ink:
  flip the tie we read about the middle of the chord and look for its mirror on the other side.
- **Why different.** 2.474 needed both curves traced and found "that is not the mechanism". This uses the read tie
  as the pattern for the missing one, and a convention nobody had counted.
- **Start.** `ownership._chord_note_own_ties` (ADJUDICATE), mirror check on `page_arc` points (ink). CONVENTION
  ASSUMED: both or neither. WHAT WOULD FALSIFY IT: one held chord with one tie. NOT CONFIRMED by Sean. Blue until he
  confirms; after that it follows (EVALUATE). Probe: saved files; two-note chords with exactly one tie written in OUR
  file on truth pages. Count: his truth has both in every one, and the mirror place holds thin ink in 8 of 10.
- **Never / risk.** Only when both notes repeat; not three-note chords (Litolff p5 Flute 168 has two ties on three
  notes). Risk: one of two players striking again.
- **Reach.** Up to about 36 of the 44 (those on two-note chords), fewer once the system-end ones go to Probe DA.

### T4. Ties come in choirs
- **Idea.** Winds and horns hold together. When another staff ties across this barline, a same-pitch pair here is
  tied about 9 times in 10; when none does, about 1 in 10. Use it to know where to look hard, and as a third way to
  know a curve is a tie when one of its notes was read a line or space off.
- **Why different.** Nothing earlier looks across staves for ties.
- **Start.** An INFER rule on the kind candidates of a seen curve (`tie_or_slur_by_ink.guessed_carrier`,
  `arc_seen_not_joined.guess_of`). Probe: saved files; curves written kind-open, or as a slur between neighbours a
  line or space apart with a blue head, where a choir ties: his tie in 9 of 10?
- **Never / risk.** No curve seen, no tie written; blue. **Touches Sean's 12:34 ruling** (a tie "can only be known
  ... if it is on the same line or space or if there is already a slur above it"): put to him. **Builds on Probe DA**
  at system ends, where the whole choir leaves together.
- **Reach.** 25 of 44 + 6 of 16 lost for their own cause have a choir; also part of the 64 lost through a wrong note.

### T5. The same tie a bar earlier
- **Idea.** Flutes bar 44 is tied and read right; bars 45 and 46 are the same chord tied the same way, and lost.
  Lay the right bar's strip over the lost one.
- **Why different.** The chain vote (dead) voted on pitch. This compares ink with ink.
- **Start.** A second look beside T1. Probe: ro.npz; lost = 17 + 5 with a twin; right = 22 twin pairs; untied =
  22 same chords not tied. Count: matches 15 or more of 22, fires on at most 1 of 22 untied.
- **Never / risk.** Same staff, same chord, within two bars; blue.
- **Reach.** 17 of 29 + 5 of 8.

### T6. The rhythm asks for it
- **Idea.** A tie makes a length one note cannot show. On Litolff that means across a barline, always. On Brahms
  inside a bar: neighbours of different length are tied 42 of 50, of the same length 40 of 261. Learn the page's own
  habit from its sure ties; use it to rank where a tie is likely and to choose tie or slur for a kind-open curve.
- **Why different.** The kind is decided from pitch alone today.
- **Start.** INFER; the habit table is learned per page from plain ties. Probe: saved files + truth; for blue or
  kind-open curves between neighbours, the habit picks his kind in 9 of 10?
- **Never / risk.** A habit never writes a curve nobody saw; fewer than 20 sure ties on the page: silent.
- **Reach.** The 10 ties written as slurs, the 8 slurs written as ties, the 7 kind-open ties.

### T7. A fresh attack forbids a tie
- **Idea.** A tied note is not struck again. A staccato dot on either note, an accent, or its own printed sign on
  the second note says "not a tie", whatever the pitches look like. Brahms: 0 of 72 same-pitch pairs with a dot are
  tied.
- **Why different.** Only the "is a tie" side has rules. 2.620 counted 19 same-pitch pairs that are not ties.
- **Start.** The kind step of `ownership._page_binding`, reading `staccato_ink.py`. Probe: saved files; same-pitch
  pairs written as ties in OUR file where either note has a dot or the second has a sign; his ties among them
  (expected 0).
- **Never / risk.** A blue dot forbids nothing. **Disagrees with the letter of Sean's 10-09 rule** ("same pitch ...
  can only be a tie - never a slur") for a curve over two dotted repeated notes: listed for him, not resolved.
- **Reach.** Small: the 19 pairs and part of the 8 slurs written as ties.

### T8. The tie points at the note
- **Idea.** Sean, 10-02: "If we can't easily see the note then the tie should be an obvious pointer to go looking
  for a note." A curve leaving a sure note and ending where no note was read, or beside a head read a line or space
  away, tells the head reader where to look and which line or space to expect.
- **Why different.** Only dry runs of "the sure note sets the unsure one" exist (reads 5). It was never built as a
  pointer that hands the head reader a place and a height.
- **Start.** After binding, a request to `head_place_second.py` / `dyad_head_rescue.py`; the tied place enters the
  far head's candidates. Probe: mini-records; ties lost through a missing chord note (8) or a note a line or space off
  (19): is a run traced from the right note to the lost note's place, and is his place already among that head's
  candidates? Promising at 15 of 27.
- **Never / risk.** It adds a candidate, never decides a head alone; Sean's 12:34 limit holds.
- **Reach.** Up to about 27 on Litolff.

### T9. The thick middle
- **Idea.** A tie is a lens: thin tips, thickest in the middle. A traced piece that is thickest at its END has been
  cut there (by a barline, a line, a stem); the true far tip lies as far past the thick point as the near tip lies
  before it.
- **Why different.** The lens shape is used only to say "this is a curve"; 2.608 carries the end's direction on.
  Thickness was never used as a ruler for where the curve ends.
- **Start.** `arc_open_end.tip_of` / `_thick_at` (GATHER, ink). Probe: gathered `page_arc` rows + ro.npz; right =
  about 500 bound ties (is the thickest point in the middle fifth for 9 in 10?); lost = the runs "read at this note,
  not bound" and the 10 "end lost at the barline". Count: the mirrored tip lands at his note in half or more.
- **Never / risk.** It says where to look; binding still needs ink or a head there. Risk: Litolff's merged ink.
- **Reach.** Up to about 20.

### T10. Three witnesses for one line or space
- **Idea.** Two tied heads and the tie between them are three separate pieces of ink saying one thing. Learn from
  the page's sure ties how a tie sits against its notes (stem up or down, upper or lower note of a chord), read the
  tie's own height against the lines, and when two of the three agree, the third is the odd one.
- **Why different.** 2.591 used the tips' heights to tell tie from slur (failed); the ties study compared the two
  heads. The tie's own height was never a third vote. It is Sean's 12-21 sentence ("the arc should ... help establish
  the note") made into a measure.
- **Start.** `tie_or_slur_by_ink.curve_steps_apart` already measures tips against the lines. Probe: gathers +
  symbols; on right ties, is the spread of "tip height minus head height" under half a space within one role? If
  not, dead.
- **Never / risk.** Two against one only turns the odd one blue with candidates. Open since 2.591, for Sean: may a
  tie turn a plain head blue?
- **Reach.** Up to about 25 (ties lost through a note a line or space off, the manager's count).

### T11. Seat every curve on the staff at once
- **Idea.** Each end picks its nearest head alone, so both ends of a curve can land on one note. Seat all curves
  of a staff together by the plain rules: the two ends are at different moments; a head takes at most one tie in and
  one out; slurs nest or follow like brackets and never cross.
- **Why different.** Nearest: `page_arc_bind.closest_binder` (each end alone).
- **Start.** `ownership._page_binding`. Probe: mini-records; runs refused `one_head_both_ends`,
  `two_columns_at_end`, `continues_in_another_curve`. Count: a joint seating is unique and equals truth for half or
  more, and equals today's on every right curve.
- **Never / risk.** Two legal seatings: cannot tell (Sean 11-15: "we don't choose").
- **Reach.** Unknown; part of the 62 left unattached.

### T12. Kind from the curve's own build
- **Idea.** A tie and a two-note slur may be cut differently: how deep the bow, how thick for its length. Learn
  both from this page's sure ties and sure two-note slurs; where a blue head leaves the kind open, let the build
  suggest.
- **Why different.** Height differences were tried and are dead. Bow depth and thickness were never compared.
- **Start.** `tie_or_slur_by_ink.judge`; `page_arc` rows already hold bow depth and thickness. Probe: one hour on
  the gathered files; if the two groups overlap by more than half on both publishers, dead. It may well be.
- **Never / risk.** Chooses only between tie and slur on a curve with a blue head; blue.
- **Reach.** The 18 kind confusions.

## 3C. Slurs — twelve angles

Ties and slurs are read by one chain, so some of these would help ties too. Each is listed once, under the mark
where its counted reach is larger, and says so.

### S1. Name it last
- **Idea.** 16 lost slurs and 7 lost ties are already drawn in our file, as a blue dashed curve between exactly the
  two notes he has. The binder refused early; the drawer, working at the end on the finished notes, found them. So for
  a curve nobody bound: bind it and name it at the end, on the notes as written, by his plain rule (neighbours on the
  same line or space: a tie; otherwise a slur).
- **Why different.** 2.621 draws these curves kind-open on purpose. "Closest note" (OFF) re-bound ends that were
  already bound and changed 27 right ones; this touches only curves left unbound, so it cannot change a right one.
- **Start.** `arc_seen_not_joined.choose` / `guess_of` (EXPORT); stays blue. Probe: saved files; every kind-open
  curve on truth pages: do the two drawn notes and the rule's kind equal his? My first look at the 39 that count as
  lost slurs: 23 right, 4 with another end, 6 where he has nothing, 6 unclear.
- **Never / risk.** Add-only; never where both tips land on one note. Risk: the 6 where he has no curve are
  already drawn today; naming them adds nothing wrong but nothing right.
- **Reach.** About 16 slurs and 7 ties. Also serves ties.

### S2. A slur is a chain of bridged gaps
- **Idea.** Walk the notes of a staff. At each gap between two neighbours ask: does a curve pass over (or under)
  the middle of this gap? A slur is a run of bridged gaps, and its ends are simply where the bridging starts and
  stops. A curve that stops a little short still bridges its last gap (Sean: "It's implied that it should go to that
  next note").
- **Why different.** The column rule (8 wrong for 4 right) and "closest note" both judge the TIP, the least sure
  part of a trace. This judges the body, at the middle of a gap, where the trace is sound. It is the notes-outward
  turn for slurs: one yes or no per pair of neighbours.
- **Start.** A page-wide step after the heads; ADJUDICATE files the chain. Probe: `page_arc` points in the gathers
  + note positions in `*.main.symbols.json` (curve: ink; note columns: today box centres, to be ink). Count: the
  chains give back 95 in 100 of the slurs we write right, name both ends for half or more of the 35 + 15 lost, and
  invent fewer than 5.
- **Never / risk.** One bridged gap between notes on the same line or space is a tie question, not a slur. Two
  curves meeting over a gap are two slurs. Risk: stacked curves; a hairpin's arm.
- **Reach.** Up to the 36 slurs whose ends are unnamed or a note off (the manager's count).

### S3. A slur end names a moment, not a chord note
- **Idea.** His truth writes a slur's ends as moments. Our binder refuses when it cannot tell WHICH note of a chord
  an end belongs to, and calls a slur a tie when the two chord notes it happened to pick have the same pitch. For a
  slur, bind the end to the chord; call a curve a tie only when it joins one repeated note tightly; otherwise compare
  the whole chords.
- **Why different.** The chord-end refusals were kept as refusals. Nobody asked whether the question needs an
  answer at all.
- **Start.** `page_arc_bind.closest_binder` (the chord refusals) and the kind step of `ownership._page_binding`.
  Probe: mini-records; refusals at chord ends on truth pages: with "the chord" as the answer, how many equal his
  moments? Counted so far: slurs starting or stopping on a two-note chord are lost 10 of 15; their reasons include
  "different pitch" 3 and "bound as a tie" 2.
- **Never / risk.** A TIE must still name its note. Risk: MusicXML hangs a slur on one note; any note of the chord
  serves, and the side rule (Sean 10-09) picks it.
- **Reach.** Up to about 10 on Litolff.

### S4. The twin slur on another staff
- **Idea.** Doubled parts are slurred alike. On Brahms 86 of 104 slurs have a twin with the same start and stop on
  another staff, and 11 of the 15 lost ones have a twin read right. Where our curve's end hesitates between two notes,
  or its kind is open, let the twin choose.
- **Why different.** Nothing earlier looks across staves for slurs.
- **Start.** An INFER rule over the two candidates the binder files at `two_columns_at_end`. Probe: saved files;
  refusals with two candidates on truth pages where a right twin exists: the twin picks his note in 9 of 10?
- **Never / risk.** A twin never creates a slur where no curve was seen; blue. **Touches Sean's 11-15 ruling**
  ("Where two notes are about equally close, we don't choose"): the ink still does not choose; a second witness
  does. His word is needed.
- **Reach.** 11 of 15 on Brahms, 12 of 35 on Litolff.

### S5. The same slur a bar earlier
- **Idea.** Litolff's slurs repeat: 72 of 102 have the same start beat and length within two bars on the same
  staff, and 21 of the 35 lost ones have such a twin read right. Use it as S4 uses the other staff.
- **Why different.** Nothing earlier uses repetition.
- **Start.** As S4, the witness being the staff's own neighbouring bars. Probe: first count that the two bars hold
  the same rhythm; then the same count as S4.
- **Never / risk.** Different rhythm in the two bars: silent; blue.
- **Reach.** 21 of 35 on Litolff; 1 of 15 on Brahms.

### S6. The page's slur dictionary
- **Idea.** A page uses few kinds of slur. On Litolff 96 of 102 start on the bar's first beat. Learn from the
  page's sure slurs where slurs start and stop (first note of the bar, first and last of a beamed group, never on a
  rest, on the FIRST note of a tied group as Sean ruled 12-25 12:32). A tip that hesitates takes the legal place.
- **Why different.** Every end rule so far is geometry. This is the ledger-line lesson: count the legal places first.
- **Start.** INFER; the table is learned at ADJUDICATE from plain slurs. Probe: saved files + truth; the 9 ends one
  note off (I8) and the two-candidate refusals. Count: picks his note in 8 of 10 and agrees with 98 in 100 right ends.
- **Never / risk.** Fewer than 15 sure slurs on the page: silent; never moves a plain end. Risk: Brahms starts
  slurs anywhere (42 of 104 on a whole beat), so its table may be empty.
- **Reach.** About 9 ends one note off, and part of the refusals.

### S7. Ties first, then slurs on what is left
- **Idea.** 28 bars hold both a lost tie and a lost slur; the reader was built for one curve per place. Find the
  ties first, from the note pairs (T1), take their ink off the page, then trace slurs on what remains.
- **Why different.** `_stacked_tie_and_slur` chooses between two curves both already traced. Erase-and-read
  (closed) hunted unknown marks in the leftovers. This changes the order of reading between two known kinds.
- **Start.** Claim order on the page-wide pass: tie ink claimed before `page_arcs.read_runs`. Probe (after T1's):
  in the 28 bars, with the tie strips blanked in the ro.npz ink, does one clean run remain over his slur? Promising
  at 14 of 28.
- **Never / risk.** Only the ink of a tie answered "yes" by ink is removed. **Builds on T1.**
- **Reach.** Up to 28 bars. Also serves ties.

### S8. Which one does it land on?
- **Idea.** A slur hugs the tops (or bottoms) of its notes and comes down to its last note. When a tip stands
  between two notes, measure how close the curve comes to each note's own ink (the head, or the stem tip if that
  faces the curve) and compare the two. Not "is it within reach" but "which of these two, and by how much".
- **Why different.** The reach of 2.0 spaces is taken from a box centre; the column rule found "no empty band"
  (no one distance separates right from wrong). A comparison between two candidates needs no such distance.
- **Start.** `page_arc_bind.closest_binder` at `two_columns_at_end` (both values from ink). Probe: mini-records +
  gathers; each such refusal on truth pages: is the nearer-by-ink note his in 8 of 10? On the 611 right bound ends
  does the same test agree 98 in 100?
- **Never / risk.** The margin is recorded and the answer stays blue; "about equally close" still refuses.
- **Reach.** The `two_columns_at_end` refusals (the word stands 88 | 25 times in the saved records).

### S9. One smooth curve through all its pieces
- **Idea.** Breitkopf shatters: one slur arrives in pieces (Sean 11-09: "they're all chopped up"). Pieces belong
  together when one smooth bow passes through all of them. Fit one bow to a group of pieces; if it fits, they are one
  curve, and the bow's middle says where the other end must be.
- **Why different.** A fitted curve is named in the 12-25 research and was never built or probed. Joins so far:
  "end to end at one height at a barline" (reads 2) and crossing small holes.
- **Start.** The join step of `page_arcs.read_runs` (ink). Probe: gathers; runs refused
  `continues_in_another_curve` (79 | 49 mentions): which pairs lie on one bow, and are those his single slurs?
- **Never / risk.** Pieces that fit two bows equally: cannot tell. A beam is straight and is never fitted.
- **Reach.** Unknown. Also serves ties.

### S10. Trace it from both ends
- **Idea.** The tracer walks left to right, and its known fault is running on past the true end. Walk the same ink
  right to left too. Where the two walks agree the curve is sure; where they differ, the doubtful end is known, and
  the end each walk STARTED from is the one to trust.
- **Why different.** Never tried. 2.608 trims an end after one walk.
- **Start.** `page_arcs.read_runs`. Probe (scratch only): mirror the ro.npz ink of the truth pages and call the
  tracer. Count: for the 9 ends one note off, the other walk gives his end in 5 or more; on right ends the two walks
  agree 95 in 100.
- **Never / risk.** A disagreement only marks: two readings of one ink are one witness.
- **Reach.** The ends one note off and part of `end_unbound`.

### S11. The page's own tip habit
- **Idea.** Each engraver ends his curves his own way (Litolff starts a tie under the left head and ends it at the
  side of the right one). Learn from the page's sure curves where a tip sits against its note, by stem direction and
  by head side or stem side; then bind a tip to the note whose expected tip place it matches.
- **Why different.** Today: the nearest note within fixed reaches (2.0 and 1.6 spaces), numbers that were "never
  the rule". An outside rule about tips was checked and is not true of our plates as written; the page's own habit
  was never learned.
- **Start.** The candidates of `arc_claim.bind_end`. Probe: gathers + symbols; on right bound ends, is the spread
  of tip-to-note offset under half a space within one role? Then: does the learned place pick his note on refused ends?
- **Never / risk.** Fewer than 20 sure curves in a role: today's rule.
- **Reach.** Part of `end_unbound` (173 | 52 mentions). Also serves ties.

### S12. Two curves, one slur
- **Idea.** On a staff two players share, a slurred passage in thirds may carry one curve above for the first
  player and one below for the second. His truth writes one slur per moment. If the print does show two, they are one
  slur seen twice, and each confirms the other's ends.
- **Why different.** 2.474 used "the other curve as second witness" for chord ties only.
- **Start.** A question to Sean first, with one crop sheet of the 10 lost slurs on two-note chords. Then
  `ownership._page_binding`.
- **Never / risk.** NOT CHECKED on any crop: only hints (woodwind slurs lost 14 of 23 against strings 21 of 79; 6
  seen curves stand where he has no slur). It may be nothing.
- **Reach.** Unknown; at most about 10 to 14.

## 3D. Cross-cutting — six ways that serve all three marks

### X1. The column of staves  (try this one first)
- **Idea.** An orchestral score says most things several times at once: the same sign on five staves, the same tie
  in all the winds, the same slur in both violins. Read the system as columns of moments, and let each staff's doubt
  be settled by what the others show at that moment.
- **Why different.** Every reader so far works on one staff. The column is the one unit nobody has used.
- **Start.** One INFER rule family in `inferences.py`: A1 + A11 for signs, T4 for ties, S4 for slurs; the same
  moment index serves dynamics and staccato dots (not counted here). One probe covers all three, on saved files only.
- **Never / risk.** It only chooses among candidates on a mark already blue or kind-open; it never creates a mark
  and never touches a plain one. Risk: parts that really differ. Needs Sean's word (2.486; his 11-15 and 12:34 rulings).
- **Reach.** Signs: 26 of 36 + 4 of 4 have the witness (about 11 as a pure chooser). Ties: 25 of 44 + 6 of 16.
  Slurs: 12 of 35 + 11 of 15. **Builds on Probe DA** at system ends for ties.
- **Why first.** One hour on saved files settles it for all three marks; it has the largest counted reach; its
  both-ways numbers are already clean for signs (3 in 1,412; 0 in 679) and strong for ties (449 to 59 against 36 to
  276); and it breaks the shared assumption of all three histories at once.

### X2. The same figure again
- **Idea.** Music repeats. When the same figure is read right on one bar and differently two bars later on the
  same staff, the right one is the pattern for the other (A3, T5, S5), and the pair also shows the cause.
- **Why different.** The twin test was used by hand to find causes (a 3 by 4 pixel speck). It was never a reader.
- **Start.** A page-wide "same figure" index after the notes are written; second looks in GATHER / ADJUDICATE.
  Probe: ro.npz; the pairs are listed by `irr6.py` and `irr8.py`.
- **Never / risk.** Never across staves or systems; blue. Risk: copying a wrong twin.
- **Reach.** Signs 16 of 36 + 2 of 4; ties 17 of 29 + 5 of 8; slurs 21 of 35 + 1 of 15. Later the same idea reaches
  the repeat of a whole section, not counted here.

### X3. A second printing of the same music
- **Idea.** Two readings of one scan fail together. A second scan of the same plates, another edition, or the
  orchestral parts is a witness from a different source. Read both and let one settle the other's blue marks.
- **Why different.** The pocket and full-size Litolff were compared only to find causes. That comparison showed the
  two scans fail on DIFFERENT ties: of 231, the pocket reads 152 right, the full size 142, and 29 lost on one are
  right on the other.
- **Start.** `tools/library/` (finding the second source) and a bar-by-bar match at EXPORT. Probe: the saved
  pocket and full-size files of the same pages; how many blue or lost signs, ties and slurs on one are plain and right
  on the other.
- **Never / risk.** A second source chooses among candidates only; editions differ in slurs. **Sean ruled 12-20
  against pocket-size scores** for reading; using one only as a witness is his call.
- **Reach.** Ties: about 29 on these pages by the earlier count. Signs and slurs: not counted.

### X4. Notes outward: one yes or no at a time
- **Idea.** Stop asking a mark "which note are you for?". Ask each note and each gap between neighbours one small
  question of the paper next to it: a sign before this head? a tie between these two? a curve over this gap? a dot
  above this head?
- **Why different.** 2.653 did it for signs on 12-25 and it is the one sign lane with 0 right turned wrong. Ties
  (T1) and slurs (S2) have no such reader. Outside work on assembling notation does exactly this: yes or no for pairs.
- **Start.** One page-wide step after the heads, shared by T1, S2 and S7. Probe: the T1 probe is the first hour.
- **Never / risk.** Each question keeps three answers (yes, clean paper, cannot tell).
- **Reach.** The 62 curves "read at the note and left unattached" and the 36 slurs with unnamed or wrong ends are
  the population; the share is unknown.

### X5. Group the doubts
- **Idea.** Many blue marks are the same doubt printed several times: the clump of six signs in bars 168-170, the
  choir of ties leaving a system, the slur that repeats four bars running. Link them, so that one answer (from Sean
  at cleanup, or from one sure reading) settles the group.
- **Why different.** Every blue mark stands alone today. The goal is counted in fix-actions per page, and this
  cuts fix-actions without any reader getting better.
- **Start.** EXPORT: a group id on blue marks sharing a column (X1) or a figure (X2). Probe: saved files; how many
  groups do the 36 lost signs, 52 | 18 ties and 46 | 28 slurs fall into? For signs I count about ten clumps.
- **Never / risk.** A group is offered, never applied silently. Risk: a group that mixes two causes.
- **Reach.** No mark more is read; the fixes may fall to a third for signs.

### X6. One small puzzle per knot
- **Idea.** Sean, 12-25: "The tie/slur/pitch off by a space all seem interrelated." So settle them together. For
  a tied pair with a slur above: each head has its candidates, the sign has its candidates, the curve is tie or slur;
  his rulings (12:07, 12:13, 12:32, 12:34) are the rules; the column and the twin are outside witnesses. Find the one
  filling that breaks no rule; if two fill it, cannot tell.
- **Why different.** The dry runs so far applied one rule at a time (the sure note sets the unsure one: reads 5).
- **Start.** INFER (`infer.independent_groups` already tells which witnesses share a source, so two readings of
  one ink are not counted twice). Probe: saved files;
  the 28 bars with both a lost tie and a lost slur: with today's filed candidates, is there exactly one legal filling,
  and is it his? Promising at 10 of 28.
- **Never / risk.** Only filed candidates; one filling or none. Risk: his candidate is often not on the table.
- **Reach.** Up to the 28 bars and the 25 ties lost through a note a line or space off.

## 3E. Ranking — a judgement, nothing proven

Ranked by (likely reach) x (cheapness of the first probe) x (how different it is from what failed).

**Accidentals**
1. A1 Ask the other staves (with A11, the clarinet, as its second half): largest reach, saved files only.
2. A5 The legal table: one question to Sean and one count; about 6 by its first rule alone.
3. A3 The same figure a bar later: reaches hidden losses the others cannot.

**Ties**
1. T3 Both or neither: 0 exceptions in 464, and it sits exactly where ties are lost.
2. T1 Start from the two notes: the most different; the population to test it both ways is large and ready.
3. T4 Ties come in choirs: cheap, and it is the tie half of X1.

**Slurs**
1. S1 Name it last: about 23 curves are already standing on his notes.
2. S4 The twin slur on another staff: the slur half of X1; 11 of 15 on Brahms.
3. S2 A slur is a chain of bridged gaps: the most different; fits the ends that are a note off.

**Cross-cutting**
1. X1 The column of staves — the one to try first across everything.
2. X2 The same figure again.

Least sure of all: A9, T12, S12 (each says so in its own lines).

---

# Where rulings, or a ruling and the code, do not agree (listed, not resolved)

1. Sean 10-09: a curve between two notes of the same pitch "can only be a tie - never a slur". Against it: 19
   same-pitch pairs that are not ties (2.620), and on Brahms no same-pitch pair with a staccato dot is tied (0 of 72).
   Whether a curve over two dotted repeated notes is a slur is his to say (T7).
2. Sean 11-15: "Where two notes are about equally close, we don't choose." Angles S4, S5, S6, S8 choose there with
   a second witness, in blue. His word is needed.
3. Sean 12-15 on 2.486: "Leave it plain", "Not always". A1, A2, A11 use the other staves, but only on notes already
   blue. His word is needed.
4. Sean 12-25 12:34: a tie "can only be known to be a tie if it is on the same line or space or if there is already
   a slur above it". T4 and T6 would be a third way.
5. Sean 12-20: no pocket-size scores. X3 would use one as a witness only.
6. Sean's 12-25 rulings (12:07 the first note and tie set the next note; 12:32 a slur ends on the tied group's first
   note) were not found in code. An outside engraving rule in the 12-25 research ends such a slur on the LAST tied
   note; his pages say first (4 to 0).
7. "Boxes identify; the ink is read" (12-16) against values still read from a box: the sign's line or space
   (`gather.file_accidental_position`), the head a sign is tied to, the 2.0-space hold of `end_far_beyond_head`, and
   most candidate heads of the curve binder.
8. Sean was told the reach numbers "were never the rule" (11-15, "That is the way"); the binder still holds them.
9. The chord rule of 10-09 ("if the arc is above it needs to match the notes at the top ...") is cited in
   `arc_claim.py` but, by the sweep, not in page-facts.
10. Three wordings of the stacked rule (bottom; closer to the staff; nearest the notes): settled by him 12-25 12:13.
11. 2.469 is "landed ON" in one place and "built OFF" in the index.
12. The Litolff truth is carried, not approved. Clarinet bar 221 (E-flat) is the one clarinet note of 379 that
    disagrees with the other staves: a likely truth slip, not checked on the print.

# NOT VERIFIED

- Every count of mine: from the fresh ledger and the truth files, never looked at on the print. Litolff truth is
  carried from the pocket edition.
- My pairing of slur starts and stops from the truth marks is my own and approximate (9 ledger rows unmatched).
- The Part 1 tables rest on two helper sweeps I read whole but did not re-check line by line; the sweep of curves
  did not open about 20 older sources (the 2026-09 queue directories, `arcs-combined-2026-11`,
  `tie-bends-away-in-two-voices`, `same-pitch-arc-is-a-tie`, `tie-the-record-holds`), so an "untried" claim could be
  wrong for something tried there. I grepped ROADMAP, DECISIONS, page-facts and the ledger FINDINGS for the key words
  of each angle (corridor, skeleton, second scan, collate, portato, both or neither, bridged, gap between) and found
  no earlier use.
- The refusal words in I7 are counts of the word in saved records, not counts of curves.
- "Both or neither" (I2, T3), the redundant-flat rule (A5) and the sign-column layout (A6) are conventions ASSUMED
  from counts or outside rules; Sean has confirmed none of them.
- Whether any right mark would be disturbed: unknown for every angle except where a both-ways count is given.
- The saved gathers are today's; a reader landed later is not in them.
- Probe DA's result was not in when this was written; T2, T4, X1 only say where they would build on it.
- Bassoons 81 (E-flat written as E double-flat with the single candidate "flat") looks like a spelling fault after
  the reading, not a reading fault. Not traced.
- A9, T12 and S12 have no count behind them at all.

# Sources read

Rules and rulings: `/private/tmp/claude-501/s/939606582134/scratchpad/PROBE_RULES_1224.md`; CLAUDE.md;
`docs/DECISIONS.md` (the 2026-12-25 lines directly, the rest through the sweeps); `docs/page-facts.md` and
`docs/ink-rules.md` (through the sweeps).
History: `python3 -m tools.docindex mark accidental | mark tie-slur | losses | sean ...`;
`benchmarks/loss-ledger-2601-2026-12/FINDINGS.md` (Probe CY rounds 1 and 2 directly; the rest through the sweeps);
ROADMAP rows and lane FINDINGS (through the sweeps).
Ledger and truth: `fresh-1225/ledger/` (`fs/ledger.json`, `bra/ledger.json`, `table.txt`, `fs/summary.txt`),
`fresh-1225/side_by_side.txt`, `ledger-1224/ledger.py`, `cause.py`, `ledger-1224/truth/`.
Saved reads: `fresh-1225/*.main.musicxml`, `*.main.symbols.json`, `*.main.mini-record.json` (searched, not re-run).
Code (read, not changed): `tools/omr/staged/` — `ink_shape_layer.py`, `sign_before_note_ink.py`, `arc_claim.py`,
`page_arc_bind.py`, `arc_seen_not_joined.py`, `tie_or_slur_by_ink.py`, `arc_open_end.py`, `infer.py` (function lists
and the lines quoted), `bar_truth.py` (used to parse the truth).
Crops looked at: `out/print/questions-1224/signs_six_lost_six_right.png` with its KEY;
`/private/tmp/claude-501/s/939606582134/scratchpad/ties-study/sheet2_ties_in_chords_and_under_slurs.png`.
The two library PDFs: only `pdfimages -list` (image type and resolution).
Outside reading (generic searches, no project detail sent): work on assembling music notation as yes-or-no links
between pairs of symbols (Hajič and Pecina 2017; a 2024 paper on a more complete recognition pipeline); line-drawing
vectorization papers on which stroke continues through a crossing.
Written for this study, all under `/private/tmp/claude-501/s/939606582134/scratchpad/fresh-angles/`:
`sweep_accidentals.md`, `sweep_ties_slurs.md`, `code_how.md`, `irr.py` … `irr13.py`, `irr.pkl`,
`acc_first_losses_witnesses.json`, `acc_rows_fs.json`, `acc_rows_bra.json`, the `mark_*.txt` and `losses.txt` index
outputs.

---
Clock stamp from `date`: Fri Dec 25 19:24:52 MST 2026. Study file written by the 2.666 study agent; nothing in the repository was changed.
