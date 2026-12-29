# ROADMAP 2.717 -- what the code does against what we think it does

Read-only audit, 2026-12-28. PATH: STAGED. No code changed, no page gathered. Tree: main `e4aec90f4`.
Asked by Sean, 2026-12-28: *"compare our code and actual process with what we think we are doing as far as order
and type of read ... To have explicitly stated it should be in a particular order, and then to find out that words
were being read last. It makes me wonder what other things in the process could be cleaned up."*

**Cause.** His order was built as "whose ink is it when two marks both hold it", never as "what is read first".
A mark whose ink was wiped before it was read has nothing to claim, so moving it up that list cannot help it.
**Process lesson.** The check that guards the order compares our code with our own list, and any lane may add an
exception to that list. It was green while words were read last.

Evidence: file:line on the tree above (`staged/` = `tools/omr/staged/`); row numbers from Brahms p1 of the
2026-12-26 night (readers landed since are not in it); counts on Sean's 13 truth pages (Brahms 1 4 5 14 19 25,
full-size Litolff 1 2 3 5 7 8 9) unless "nine pages" is said (loss ledger `causes.sc`, 512 first losses).
Scripts in `scripts/`; they read the saved slices in the session scratch folder.

---

## 1. One page for Sean

**Your order** (2026-10-28, 10-16, 11-29, and again tonight): easiest and surest first, across the whole page.
Words and expression, the structure (staff lines, barlines, brackets, clefs, key, meter), hairpins and slurs, then
noteheads, stems, beams and flags, chords, slashes, and last the sharps, flats, rests and dots.

**What really happens today**
1. Staff lines, barlines, repeats
2. A box is drawn around everything the box-finder recognizes: heads, rests, sharps, dots, flags, letters
3. Brackets
4. Slurs and ties, first reading
5. Dynamic letters, from the boxes
6. Hairpins
7. Stems and beams, bar by bar, then ledger lines
8. Clefs, then key, then meter
9. Instrument names
10. **Words -- after nearly everything boxed so far, and the hairpins, have been wiped off the picture**
11. Whole rests, sharps and flats, then the noteheads take their ink, beams again, slashes, slurs a second time

**Where it differs from what you asked, the ones that matter first**

| what differs | what it costs on your 13 pages |
|---|---|
| **Words are read near the end, from a picture with holes in it.** | 76 words lost. On nine pages 38 were lost: 11 had a box wiped over them; 16 were never shown to the text reader at all, and we cannot tell why from what we saved. 40 of the 193 words read right also had something wiped over them and survived. |
| **Staccatos, accents and trills are taken from the boxes, one bar at a time.** You said a box only says where to look. | 152 staccatos, 38 accents, 12 trills lost. On nine pages 34 of the 62 staccato losses HAD a box; we saw the dot and then lost it. |
| **A note's length is decided before we settle which stem belongs to it,** and flags are counted from boxes. You said head, stem, beam or flag, then the rest. | 82 notes on nine pages have the wrong length or hang on one that does. |
| **Slurs and ties are read twice, by an old reader and a new one, and both have a say.** You said no old reader beside a new one. | 174 curves lost in all; about 11 on nine pages were decided by the old reader. |
| **Hairpins are read after the slurs' first reading, and neither asks the other.** You said hairpins first. | 37 lost; how many because of the order cannot be told from what we saved. |
| **Dynamics and words are written at the start of the bar.** | About 222 stand later in the bar. The score never counted it. |
| **Sharps and flats with a box now take their ink before the noteheads.** You said after, twice. On December 8 you were told what the change did and said "On"; I find no sign anyone told you it reversed your earlier answer. | 1 note lost for it, and 3 more hang on that one. It also removed false notes. |

**What is in your order and works:** staff lines, barlines, brackets and clefs come early, and they do stop false
notes: on ten pages 457 boxes that looked like noteheads were turned away because the ink was already a barline's, a
bracket's, a clef's, a key's or a meter's. Where a notehead sits on the staff is now read from its ink.

**Were you told?** Partly. On 2026-10-28 you were told words were "read last today, not first" and that fixing it
"comes last". It then never came. On 2026-12-01 you were given a list of 11 differences, "accepted for now", and said
yes to landing the list. That list put words in 8th place, ahead of the noteheads. That was who wins the ink, not when
words are read, and nothing said so.

**The good news.** The reason written down for not moving hairpins and slurs is that the slur reader wipes its ink off
the page. That wiping has been switched off since October. The reason is gone.

---

## 2. Mark by mark

Type of read: BOX = the detector's rectangle or its class name; INK = the mark's own pixels; OCR.
"First losses" are nine-page ledger counts; other counts are 13 pages.

| mark | ruled (Sean) | written in our documents | runs today | match | type of read | cost | evidence |
|---|---|---|---|---|---|---|---|
| staff lines | first; hold ink loosely (12-01) | first | first | yes | INK | none seen | gather.py:19679 |
| barlines | first, structure (10-28, 12-01) | first | before the boxes | yes | INK | refuses 363 heads, 33 rests, 18 signs on ten pages; not checked right/wrong here | gather.py:19682; row 31460 |
| brackets | *first* of structure (10-28) | gap list says "bracket last" | after the boxes, before slurs | yes, document stale | INK | refuses 23 heads | gather.py:19818; row 48302 |
| clef | structure, before heads | gap list: after slurs; its docstring: "AFTER the register, the key claims" | first of the header, after stems, beams, dynamics | partly: before heads' claim, after per-bar stems | INK | 3 clefs lost | gather.py:20026 (page pass); row 96562 |
| key | with the clef | "after the meter object" (docstring) | clef, key, meter | yes, document stale; **two readers both claim** (293+279 and 246+267 rows) | INK + BOX | not countable: which of the two supplied a right key is not kept apart | rows 96718, 96761 |
| meter | structure | before the key | after the key | yes, document stale | INK + template, detector box also | not countable | row 96814 |
| instrument names | words early | step 2 | after the meter, before words | late | OCR / text layer | not countable here | gather.py:20071; row 96842 |
| **words** | **first layer** (10-28, 12-28) | plan 10-28 l.25 "read last"; CLAUDE.md 3.4 "read once ... claim first" | **after boxes, slurs, hairpins, stems, beams, header, names; boxes and hairpin arms wiped first** | **no** | OCR on a wiped picture | 76 lost; see section 4 | gather.py:20074; direction_text.py:390; row 96873 |
| dynamics | with the words (10-28); page-wide (10-29) | page-wide | letters from boxes per bar, before hairpins; ink count of f/p; ink again near the end | **no** | BOX says where, INK counts f and p, box name for s z m r | 68 lost; 16 false ones all began as a box (P 8, F 7, Z 1) | gather.py:19913, 20133; dynamic_page_read.py |
| player numbers ("a 2", "1.") | words | words | with words | no (as words) | OCR | in the 76; 2.710 | -- |
| hairpins | *"read first on the page-wide level"* (11-29) | plan: with arcs, before heads | after slur trace, brackets, dynamics letters; before stems | **no** against the slur trace | INK (145 of 147; 2 BOX) | 37 lost; order's share not countable | gather.py:19916; row 77363 |
| slurs, ties | page-wide, once (10-29, 11-05); no old beside new (11-13) | "read once" | **twice**: early trace seeded by boxes; page reader last | **no** | INK, first trace started from BOX | 174 lost, 93 invented; about 11 first losses on the old path | gather.py:19824, 20128; export.py:4931; rows 48320, 100403 |
| tremolo slash | after chords (10-16) | gap list: before whole rests | read after beams; bound to its note BEFORE the length is decided | read yes, bound no | INK | 19 lost | gather.py:20123; `adjudicate.ORDER` places 39 and 52 |
| whole rest | before heads (10-29) | before heads | before heads' claim | yes | INK, and BOX | in rests | gather.py:20085; row 97282 |
| notehead (is it one) | first of the note marks | tier 1 | boxed second of all; claims its ink after sharps and flats with a box | **no** (see accidental) | BOX finds, INK confirms and claims | extra notes 24 (nine pages) | rows 31887, 97632 |
| its pitch: place in the staff | ink, not box (12-16) | ink | ink on 5,937 heads; box centre kept on 1,225 because the ink reader refused | mostly | INK 83%, BOX 17% | **0 of the 33 first step losses fall on a box-placed head** | `scripts/prov.py`, `c01.py` |
| its pitch: off the staff | ledger lines name it | ledger count | ledger count | yes | INK | 24 of 33 first step losses | `scripts/c01.py`; gather.py:19994 |
| other readers of a head's place | same ink place | same | sign owner, length, clef, export still read the old box place | **no** | BOX | 128 heads where the old place is a different step; marks lost not countable | ownership.py:5951, 6316; `scripts/two.py` |
| ledger lines | with the head | after the heads | stem-end part before slurs, far-head part after stems | nobody wrote it down | INK | in the 24 above | gather.py:19777, 19994 |
| stem | second (10-16); touch by ink (12-16) | after heads | found per bar **before the heads claim**, wiped where a clef/key/digit/sign/flag BOX stands; joined to its head **after** the length | **no** | INK found, BOX joined | in the 82 length losses; 2.687 | gather.py:19930; line_detection.py:1105; rhythm.py:371; ORDER 52, 53 |
| beam | third | after stems | three readers: strokes per bar, detector boxes, page ink | **no** (old beside new) | INK 1,097 rows, BOX 4,245 rows, page INK | in the 82 | gather.py:19930, 20014, 20120 |
| flag | third; count its ink (12-28) | ink | detector box and its class name | **no** | BOX 1,287 | Brahms p25 alone: 284 lengths lean on a box, 10 on ink alone; 2.714 | gather.py:5008; rhythm.py:1033 |
| accidental, boxed | after the notes (10-28; 12-01 *"Keep as is"*) | CLAUDE.md: easy first; list: after heads | claims **before** heads since 2026-12-08 | **no** | BOX finds, INK claims | 1 lost (+3 hanging); its gain was fewer false notes | gather.py:20101; row 97522; DECISIONS 2026-12-08 |
| accidental, never boxed | before heads (12-01) | same | same | yes | INK | -- | gather.py:20097; row 97512 |
| dot | after notes; ink | after notes | box filed early, ink checks it | partly | BOX 2,654 | 28 of 82 length losses were a speck boxed as a dot (2.713, landed) | gather.py:19904 |
| other rests | after notes | last | boxed early, claims last | yes | BOX 3,626, INK for unboxed | 48 lost | gather.py:19908 |
| articulations, fermata, trill | read from ink | CLAUDE.md lists none as per-bar | per bar, BOX only, on the box's own staff | **no** (type of read) | BOX | 152 + 38 + 12 + 4 lost | gather.py:19908; ownership.py:5114 |
| grace notes | -- | -- | no reader | **unread** | none | 10 | class_aliases.py:143 |
| tuplets | only where its marking is seen | same | the detector's 3 | partly | BOX | 1 marker on 13 pages | gather.py:5054 |
| repeats, voltas | page-wide | first | with the barlines | yes | INK | none seen | gather.py:19699 |
| bar numbers | -- | -- | with the barlines | nobody wrote it down | OCR | 7 / 0 rows | gather.py:19695 |
| rehearsal marks | -- | -- | no reader | **unread** | none | 4 | text.py:2377 |

"Place in ORDER" = the position in `adjudicate.ORDER`: curve kinds 36-38, slash binding 39, stem direction 45,
length 52, stem-to-head join 53, chords 57. His 2026-10-16 order is head, stem, beam or flag, chord, *"then trem slash
or anything else."* Item 2.149 listed ten such places in October and is still "todo".

---

## 3. The 11 accepted gaps

All 11 entered in one commit, `02da623fb`, 2026-12-01, by lane 2.378 stage 1 (`claim_order.py`, `ACCEPTED_GAPS`).

**Was he told?** As a group, yes, in chat the same day: 17 places "as the code actually tries it", and "There are 11
named gaps ... Each is accepted for now, and each later fix deletes one", four described and "our own two rankings
disagree in six places". The question put to him was *may stage 1 land*; he said *"Yes"*. He was not asked whether any
one gap was acceptable. None is in DECISIONS as his acceptance. The list told him words are 8th; it did not say they
are READ after nearly everything.

| gap | asked on its own? | still true today? | harmless? |
|---|---|---|---|
| clef asks what is not filed yet | described, not asked | yes, but by design: the clef is now read first, and it now also asks a meter not yet filed | harmless as far as rows show |
| clef reads barline ink | described | **no** -- fixed 2026-12-02 (`OMR_BARLINE_INK_FIRST`); never deleted | closed |
| slur before header and words | crossing question asked; he answered 2026-12-01 *"Both marks"*. **The text still says he has not ruled** | order true; rule not built | touching ink: not countable |
| hairpin read after the slur trace | described; he had ruled *"Hairpins should be read first"* two days before | **yes** | not countable from saved reads |
| time-signature box beats barline | described | **no** -- closed 2026-12-06 (`OMR_BARLINE_CLAIM_FIRST`) | closed |
| header, words, bracket order | described | bracket part closed; slurs still ahead of the header and words | part of the 76 words |
| dynamic box after heads | group mention only | yes for the box; the ink reader is separate | 68 lost, share not countable |
| slur/hairpin box after heads | group mention only | yes; the traced ink is first | small: the box is a pointer |
| slash and sign ink before whole rest | group mention only | slash now read after beams; rank text old | no loss seen |
| stems, beams, flags last of all | group mention only | **yes, and against his 10-16 order** | hides under the 82 length losses; not countable alone |
| dots before rests | group mention only | yes | he ranks them together; harmless |

Two are closed and still listed, one quotes an unanswered question he answered, one is against a ruling two days old.
**Words read last is not among the 11**: the check knows the claim that words file, not the reading
(`claim_order.findings` never names the reader; `scripts/ten.py`, items 8 and 9).

---

## 4. What the list does not hold

1. **The check judges a list of switched-off behaviour.** `check()` uses `CLAIM_ORDER`; the default run uses
   `flagged_order()` plus three side lists. Run against the real order it finds 60 differences, not 32. Most of the
   extra are stale names; two of the old 32 no longer exist (`scripts/realfind.py`).
2. **It compares his order only with who wins the ink, never with what is read first or what is wiped.**
3. **A false reason has blocked the fix.** `page_pass.py`, `claim_order.py`, `gather.py` and the claim-order findings
   all say the slur trace, the hairpin read and their claims cannot move because the trace erases its stroke. The erase
   is default OFF since 2026-10-18 (`arcs_system.py`, `erase_enabled()`, run: False). What did still wipe hairpin arms
   is the word reader's own picture.
4. **Words, by the numbers** (`scripts/wordcut.py`, nine pages, 38 lost): 16 never proposed to the text reader
   (Brahms 11, Litolff 5); 11 with a box wiped over them (9, 2); 11 with nothing wiped (5, 6). Depends on today: 40 of
   193 read words also had something wiped and were still read. So wiping explains at most 27 of 38 and surely
   touches 11. Lane 2.716.
5. **Old readers still beside new ones:** the slur trace, its claim, its owner, kind and tie pair (5), page marks link,
   cluster marks (`flow_map --gaps`: 7); also two key readers and three beam readers.
6. **Filed and never used:** 7 readings (bar-column fit, beam-stem join, beam-stem levels, gap bridging, page beam ink,
   system membership, vertical run).
7. **Whose staccato is it?** Read and owned by the box's own bar and staff. Nine pages, staccato first losses: 22 never
   boxed, 34 boxed then lost, 6 cannot be told.
8. **Documents that say what the code no longer does:** the `gather()` docstring ("anything else about the order is
   kinship, not dependency"); `docs/gather-sequence-2026-10-06.md` section 3, which answers his *"does order matter?"*
   with "No"; the docstrings of the clef and key page readers; every note on the slur erase; the switches note in
   `claim_order.py` that calls the boxed-accidental claim OFF; CLAUDE.md 3.4 ("read once on the page-wide pass, never
   per bar") for slurs, dynamics letters and words.

**Cost of order alone.** On ten pages the structure claims refuse 457 head boxes (barline 363, meter 34, bracket 23, key
21, clef 16); words refuse 5. The visible price of a wrong order is small because a mark
that never got read leaves no conflict to count.

---

## 5. Clean-up list (proposed, nothing built)

| # | change | marks at stake | differences it removes |
|---|---|---|---|
| 1 | **Sure words first, then hairpins, then slurs, off the untouched page** | 76 words + 37 hairpins + 16 false dynamics | 5 |
| 2 | **Staccatos, accents, trills read from ink across the page** | 206 | 1 kind of read, 4 marks |
| 3 | **One slur-and-tie reader** | 174 lost, 93 invented (about 11 directly) | 5 of the 7 old-beside-new |
| 4 | **The note put together by ink in his order, then its length** | 82 on nine pages + 19 slashes | 5 (stem, beam, flag, slash, 2.149) |
| 5 | **Each mark at its note** | about 222, not scored | 1 |
| 6 | **One list of the real order, checked against his** | 0 today; stops the next one | all stale notes, 3 side lists, 2 dead gaps |
| 7 | **Boxed sharps and flats: his order or a written exception** | 1 (+3) lost against false notes removed | 1 |
| 8 | **Drop the old box place of a head** | 0 step losses; 128 heads differ | 1 |
| 9 | **Marks nobody reads** (grace, rehearsal) | 14 | 2 |

**1. Sure words first.** Rule: a word that reads whole off the untouched page is a word, and its ink is taken before
anything is boxed over it; then hairpins; then slurs. Never: gibberish as a word (12-28), or a word taking ink a
touching note needs (12-02). Could break: the 193 words read today, 40 of them through a wiped picture; false words
where notes are left in. Retires: the wiping for sure words, the "hard edge" notes, two or three gaps. Full re-gather:
yes, later; saved pages can prove the word part first (2.716 is doing so). Hairpins: 2.698.

**2. Staccatos and accents.** Rule: a dot or wedge standing over or under a head, clear of the staff-line and stem ink,
belongs to the head it stands by, on whichever staff. Never: a speck, an augmentation dot beside a head, a dot of a
repeat. Could break: 602 + 79 right staccatos, all read from boxes. First step is the 34 that were boxed and lost:
they need no new reading, only the owner. Retires: owner by the box's bar. Re-gather: no for the 34, yes for the 22
never boxed. No lane builds this; 2.718 is studying the same marks.

**3. One slur reader.** Rule: one curve is read once, across the page, and bound to its notes once the heads are read.
Never: an old answer filling in for a refused new one. Could break: right curves that only the old path supplies, not
countable from saved reads. Prove first: re-export the 13 pages from saved records with the old path silent. Retires:
two readers and three decisions. Re-gather: no for the test; yes to land.

**4. The note.** Rule: head, stem, beam or flag, chord, then length; each joined where the ink touches. Never: a box's
edge or overlap as a join. Covered by 2.687 (+69 marks, not final) and 2.714; what neither holds is moving the
stem-to-head join ahead of the length, and the slash's binding after it (2.149). Re-gather: no for the decisions.

**5. At its note.** Covered by 2.715. Rule his, 2026-10-09. Re-gather: no.

**6. The list.** See section 6. Re-gather: no.

**7. Boxed signs.** Put to Sean. Do not reverse: judged right to wrong was 0 when it landed.

**8. Head place.** Hygiene, last. Could break: rules tuned on the old place.

**9.** Not worth a lane on 13 pages; on the ledger.

**Suggested order:** 6 first (cheap, no page read), then 1 as 2.716 and 2.698 report, 3's saved-record test, 2's 34 boxed
dots. 4 and 5 are already moving.

---

## 6. How this could have been caught

One file states HIS order, one line per mark, each with his words and date. The check then compares it with three facts
taken from the real run, not from our list:
1. **When each reader is called** with the switches as they stand by default, page readers included, not only claims.
2. **The row numbers of a gathered page.** If the first word row comes after the first slur row, that is the order,
   whatever any list says. On the 2026-12-26 night this turns red at once: words 96873, slurs 48320, hairpins 77363.
3. **What was wiped or masked before each reader looked.** A mark ruled early may not be shown a picture with a
   later mark's box removed.

**An exception has no home in the code.** It is a DECISIONS line that quotes him and names the pair of marks; the check
looks the line up. A lane's own reason, a roadmap number, or "accepted for now" stays red, and is
shown at every landing until he answers.

**A written reason for not doing something names the switch it depends on**, and the check runs the switch. That alone
would have shown the slur-erase reason dead since October.

It must be seen failing first: today's tree is the control, and must come out red on words, hairpins, the double slur
reading, and boxed signs before heads.

---

## 7. Not countable from saved reads

| what | what would show it |
|---|---|
| which of the 16 never-proposed words were cut off by wiping | the same pages with the word picture left whole (2.716) |
| hairpins and slurs lost to being read in the wrong order | one page read both ways |
| right curves that only the old slur reader supplies | the saved records exported with the old path silent |
| which of two key readers gave a right key | the decided key keeping its source |
| marks lost where touching ink went to the wrong mark | a page's ink with each owner drawn, against his truth |
| what a stem lost to a clef, key or sign box | the same bars with that wiping off |
| accents: why 34 are lost on Brahms p5, where 70 are boxed | a trace of those boxes |
| 5 Brahms slashes and 18 hairpins | their reads were not kept in that ledger run |

## 8. Questions only Sean can answer

His earlier answers were searched first (`docindex sean`, DECISIONS, page-facts, the chats of 10-28, 12-01, 12-08).
1. A sharp, flat or natural with a box takes its ink before the noteheads since 2026-12-08. Keep it as an exception to
   his order, or put the noteheads first again?
2. On 2026-10-28 he wondered whether words should be the very first layer, before barlines, brackets and clefs; on
   2026-12-01 he wanted staff lines and barlines seen first. Words right after the staff lines and barlines, then the
   brackets, clefs, key and meter?

Not a question: whether stems, beams and flags come before sharps, rests and dots. His 2026-10-16 order answers it
(OURS); the claim-order findings still hold it as open.

## 9. Checks on this audit

- Twelve rows re-derived from code alone (`scripts/ten.py`): all twelve hold.
- `claim_order.check()` run on this tree: green, with every difference above in place.
- `staged.check`: 254 open. `flow_map --gaps`: 3 starved, 7 old beside new, 7 filed and never read.
- Corrected during the audit: "no trace of Sean being told of the gaps" was wrong; the chat of 2026-12-01 has it, and
  that of 2026-10-28 tells him words are read last. On boxed signs, the chat of 2026-12-08 told him what the change
  did, not that it reversed his 2026-10-28 and 2026-12-01 answers (searched by lane number and by "accidental"). A box-placed notehead was expected to cost pitches; it costs none
  of the 33 step losses.
- Head refusals are on ten pages (Brahms 1 4 14, Litolff all 7); whether each refusal was right was not checked.

## Boxed sharps and flats before the noteheads, or after: both orders on the same pages (2026-12-28, manager; Sean asked which the data favours)

STAGED. Saved 12-27 gathers of four of his truth pages, re-decided on one tree in both orders: as it runs (`OMR_NOT_A_NOTE_CLAIMS_FIRST` rows kept) and with
those claims taken out. LIMIT: a stand-in for a real read. No page-head row had to give ink back (0 strokes), so a head whose whole ink the sign held has no
claim row of its own in the second arm. Script: `scripts/order_sharps_or_heads_first.py`.

| page | bars that change | noteheads first, against as it runs |
|---|---|---|
| Litolff p3 | 1 | better: the lost note (touched by the flat printed after it) comes back, one red bar goes |
| Litolff p9 | 0 | same file |
| Brahms p14 | 1 (Viola 273) | mixed, better on balance: the later chord and its two slurs right, the first note lost, one false note |
| Brahms p19 | 2 or 3 | worse: a flat written as a half note in a new red bar, one printed sharp lost, one unread mark |

By our look at the print, 9 signs on his 13 pages are kept from being notes by the first order and 1 real note is lost by it; but without that order other
rules already refuse most of the 9. So the DATA DOES NOT CHOOSE an order. What it does show: Litolff p3 breaks his 2026-12-02 ruling (ink that touches a note is
the note's), and that is a defect in the present order, one note with three hanging on it. It goes to the loss ledger; the order is left as it runs.

CORRECTION (manager, 2026-12-28 night): the paragraph above calls Litolff p3 a break of Sean's 2026-12-02 ruling. That ruling's SCOPE is a printed word or
dynamic against a note's ink, not a sharp or flat against a note. For signs and notes only his general principle there applies (contested ink goes to the mark
that would be harder to read without it). Sean tonight, not yet decided: *"when they touch ink they share ink. That way an accidental doesn't lose what it needs
to be read - thoughts?"* Prior evidence: `ink-ownership-study-2026-12-24.md` (head + sign: 59 touching places on 11 pages, 48 bars right, 11 with a loss); the
sign side already reads through other marks' ink (`OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, ON since 12-25); the notehead side does not.
