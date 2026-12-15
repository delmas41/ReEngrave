LANE 2.540 REPORT: a system that prints no names carries the lineup of the system above, as a marked guess. STAGED (ADJUDICATE / INFER, the part join). STOPPED AT STEP 0: nothing built, no flag.

CAUSE AND PROCESS LESSON
Cause 1 (the gate): the carry can only start from a name the RECORD has read, and on Tchaikovsky the record reads almost none. Later Jurgenson systems print their short names ABOVE the staff, where the shared GATHER margin reader (`staff_labels_vision.margin_strip`, STAGED and LEGACY) never looks (2.537). The record reads names on 136/0 and on 141/0 only. So the staves that are class (A) on the PRINT (58 on the same page, 23 more across a page turn, my look) are class (D) to the code: their "nearest named system above" is the 17-staff first page.
Cause 2 (found by the count, bigger than the carry): the one place where the record does give class (A) staves, 141/1 and 141/2 (the two unnamed systems Sean was shown on printed page 142), is already DECIDED, and decided WRONG. STAGED ADJUDICATE `identity._place_in_family_block` gives a 5-staff system with no names the trailing string block (Violin I .. Contrabass) by count alone. It reads no clef, and here no staff in the system is named, so the "block at the foot" is the whole system. 141/1 and 141/2 are Fl. I, Fl. II, Ob., Cl., Fag. on the print (Sean, 12-15: *"Those are all the same"*). Their 10 staves and 377 decided pitches are written plain in the string parts, with nothing marked. The record's own clefs argue against it: the Viola slot reads treble and the Cello slot reads treble on both systems (2.539's viola-as-bass misread hides the viola witness on the real string systems, but not this one).
Process lesson: (1) a carry's reach is bounded by the names the record READS, not the names on the page. The brief's 108 was a print count (2.537), and the gate had to be counted again on the record before any build. (2) A gap counted as "unnamed" can already be covered by another DECIDED rule. Asking "what does today's code do with these staves" first (Step 0's own column) found a wrong decision upstream, not a missing guess. (3) A carry anchored on a POSITIONAL decision instead of a read name would chain that decision's errors. In the record, the one new staff it would reach (141/0/0, Fl. I. on the print) would take Violin I from 140/1. So the anchor must be a read name, never a decided slot.

STEP 0 TABLE (no code in the tree; scripts `/private/tmp/claude-501/s/939606582134/scratchpad/2540/{ex2,s0,fb}.py`, rows streamed from the saved records)
"named" = the staff's own printed name read and decided (`Q.INSTRUMENT` reason `label`). A system is an anchor if at least half its staves are named or carried. Clef = read off its own mark (`scored`); key = read (markers / fitted / slots); an unread clef or key contradicts nothing. E = the system directly above is on the previous page. Today = the decided `Q.SLOT_INDEX` reason. Held-out notes = decided pitches on staves with no decided slot (the record's join is `slot`).

Tchaikovsky 4 scherzo, Jurgenson (140 later staves with no read name):
  class   prev-page  staves  notes  held out  today
  A       no            10     377      0      family_block 10 (141/1, 141/2: decided as the strings, WRONG on the print)
  A       yes            0
  B       -              0
  C       yes            1       1      1      unnamed_in_short_system 1
  D       no            70    1863    613      family_block 35, unnamed_in_short_system 28, forced_by_constraints 7
  D       yes           59    1737    593      family_block 20, full_lineup 17, unnamed_in_short_system 20, other 2
  -> class (A) = 10 < 60: STOP. No (A) staff is held out today; the carry would add no part. It would CONTRADICT 10 decided verdicts, and the brief forbids overturning them.
  Same count with "named" loosened to "any decided slot" (the unsafe definition): A 45 + 16 across a page turn = 61. But 60 of them already hold exactly the slot the carry would give (family_block, the 11 real string systems 137/0-140/1 and 141/1-2), so 0 change. The 61st, 141/0/0, would take Violin I from 140/1, and the print says Fl. I.
  By the PRINT (my look at 2537_tchaikovsky_later_systems_left_edge_print_only.png and its key; NOT the code's view): A same page 58 (137/1, 137/2, 138/1, 138/2, 139/1, 139/2, 140/1 strings 35; 141/1-2 woodwinds 10; 143/1 brass 6; 144/1 7); A across a page turn 23 (138/0, 139/0, 140/0 strings 15; 144/0 8); C 11 (142/0 five under Picc., also a page turn; 142/1 six woodwinds above the named brass, which match 142/0's six in order, one way); D 17 (145/0, a page turn, already full_lineup by count). 109 unnamed in all (2.537 said 108).
  Clef and key on the record's (A)/(B) pairs: on 141/1 vs 141/0 both are unread on at least one staff (141/0/0's clef abstained, keys from the document majority); on 141/2 vs 141/1 the clefs agree and the keys are unread. The record holds no bracket group on any 5-staff system 137-141 (`Q.STAFF_GROUP` None), and no joined-barline-through-a-family quantity, so neither witness exists for these staves.

Mozart 40, Baerenreiter (385 later staves; names on page 0 only):
  A 171 + 162 across a page turn = 333; B 18 + 27 = 45 (a clef or read key differs, mostly the 4 viola-as-bass staves, 2.539, and keys); C 7 (the short system page 5/0: 65 notes held out; the rest unnamed_in_short_system / ambiguous_pairing).
  Every A and B staff already holds a DECIDED slot today (`full_lineup`: its system prints the widest count). Mozart's 395 parts come from EXPORT's equal-count gate, not from a missing identity. 2.527's `OMR_JOIN_BY_FIRST_LINEUP` (on main, OFF) is what turns them into 9 parts; a carry adds nothing to it.

"muta" / "in ..." words above a staff, all four records (raw grep of each record file for 'muta'; `direction_word` and `margin_label` rows for ' in '): 'muta' 0 in all four. ' in ' only in first-page margin names (Tchaikovsky: Clarinetti in A., Corni in F. 1. 2., Corni in F. 3. 4., Trombe in F.; Mozart: Corno in Sol/G; Litolff: Clarinetti in B., Corni in Es., Trombe in C., Timpani in C.G.; Brahms: 2 Klarinetten in B, 2 Trompeten in C, Pauken in C u. G, all page 0). None stands above a later staff. Other words relevant to a staff's identity: Mozart p11 'Violoncelli' and 'tutti Bassi' (the cello/bass split), and 'a 2', 'Solo' (not a change of instrument).

Whole-system family blocks (Cause 2), four records: Tchaikovsky 13 systems, 11 right (strings 137/0-140/1, 55 staves) and 2 wrong (141/1-2, 10 staves, 377 pitches). Mozart 0 (one foot-block staff on 5/1). Litolff 0 (4 foot-blocks below named staves, all strings, right; its tenor-clef cellos show that "the clef differs from the instrument's usual clef" alone is no contradiction). Brahms 0 (no family-block verdict at all).

WHAT WAS BUILT
Nothing. No flag, no code. The tree is origin/main eb67cd8e3 plus this FINDINGS file.

CONTROLS
No rule was built, so there is no control to run. The Step 0 counts were checked against the print, not against our own reading: the 141/1-2 woodwinds against Sean's 12-15 answer and strips 13-15 of the 2.537 sheet (four treble staves and a bass, no alto clef; the Cl. staff in A prints no sharps), and the strings against strips 1-11. The brief's controls tell the same story. Page 141 systems 1 and 2, the "carried system" control, is exactly where the record already holds a DECIDED wrong verdict. "A named staff keeps its printed name" cannot fail where no name is read.

THE MEASURE / LANDING TEST, line by line
  at least 60 Tchaikovsky staves carried: NOT MET at Step 0 (class A 10 on the record, all decided already; 0 new staves reachable).
  20 of a seeded 20 right on the print: not run (nothing carried). No sheet was cut: the strips needed are 1-22 of the existing `2537-sheets/` sheet.
  every carry marked as a guess / visible in the file: not built. Not checked whether the file can mark a guessed part; that question stays open for the lane that builds the carry.
  Mozart parts fall to the dossier's count: not this lane's mechanism (2.527's flag does it: 395 -> 9).
  the two tuned plates unchanged: trivially, since no code changed.
  fast tier green: not run (no code changed; another pytest, pid 7571, was running on the machine).

CHAIN LENGTHS
None built. Measured anyway: on the print, the longest same-page chain from a printed name is 2 systems (137/0 -> 137/2; 141/0 -> 141/2). Across page turns, the string chain from 137/0 runs 10 systems to 140/1, and 143/0 -> 144/1 runs 3. Under the unsafe decided-slot definition, the record's chain from 137/0 would run 13 systems through 141/2 and cross a change of lineup at 141/0. That one wrong link costs every later system of the chain: the 10 woodwind staves, 377 notes, written plain in the string parts.

WHAT THE MANAGER MAY WANT NEXT (proposals, not opened)
1. ADJUDICATE, a DECIDED wrong verdict (fix at source, bigger than the carry): `_place_in_family_block` applied to a system with NO named staff decides the whole system as the trailing family by count alone. Sean's 09-17 words were about staves that *"showed up last in the system without a name"*, a foot below named staves. Proposed rule: a whole unnamed system is at most NARROWED, never DECIDED, by the block rule, and the decision goes to INFER where clefs may argue. Or (Sean's call) the block is refused where its clefs read off their own marks put a treble staff in a slot whose family block has no treble staff below the violins. Reach: Tchaikovsky 13 systems (11 right, 2 wrong); Mozart and Litolff 0.
2. GATHER (2.537's proposal 1): read the names printed above a later system's staves. This is the precondition for any carry on this print. With them read, the print's class (A) is 58 on the same page plus 23 across a page turn.
3. The carry itself, after (2): anchored only on a read name, never on a decided slot. The question for Sean is still open (prior, not a rule; the research found no source).

BRANCH: lane-2.540 (sha in the push). NOT RUN: any build, re-adjudicate or re-export, check, bar_truth compare, judged score-file, fast tier, print sheet. No gather, no OCR, no landing, no push to main, no contact with Sean.
