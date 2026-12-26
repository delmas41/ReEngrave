# MOLA standards turned into page-reading conventions -- 2026-12-25

Read-only research. Nothing in the repository was changed. Every MOLA statement below is paraphrased, with its
document and page. Anything that is my own inference is marked **(mine)**. Anything stated from memory and not
read in a document is marked **FROM MEMORY - UNVERIFIED**. Every rule here is about MODERN preparation of parts
and scores. The project's plates are mostly nineteenth-century engraved full scores, so each item has a scope
caution, and under CLAUDE.md rule 4.7 each one is at most a **prior until it has been counted**.

Citation keys used below:

| key | document |
|---|---|
| **M17** | MOLA, *Guidelines for Music Preparation*. The MOLA site labels it "Edited in 2017, v. 4". 16-page PDF (11 printed pages plus examples), dated 14 Apr 2017. Printed page numbers are cited. |
| **M06** | MOLA Publication Committee, *Music Preparation Guidelines for Orchestral Music*: 1993 edition, revised 2001 and 2006 (v.3). 8-page booklet, PDF dated 2013. |
| **M01** | *Guía para la preparación de música* (MOLA, Spanish): 1993 edition, "Revisada en 2001, v.2". 8 pages. |
| **McK-S** | A. McKean (Sydney Symphony Orchestra), *Guidelines for student composers*, Jan 2020. Hosted by MOLA as the How-To Guide "Composers: Guide for Students". 15 pages. Section numbers are cited. |
| **McK-P** | A. McKean (SSO), *Music preparation for the Sydney Symphony Orchestra*, 21 Jan 2020. Hosted by MOLA as "Composers: Music Preparation Guide". 4 pages. |
| **Harp23** | MOLA Digital Classroom, *Pedals, Pitches, and Pixels: An Introduction to Harp Notation*, 14 Apr 2023: the handout plus the session slides. |
| **Opera** | MOLA, *Opera: Friend or Foe?* (brochure, 32 pages, PDF dated 2013). |

**How much weight each source carries.** M17, M06 and M01 are MOLA committee publications: they are MOLA's own
standard. McK-S and McK-P are one orchestra librarian's house specifications that MOLA hosts in its How-To
Guides. They are MOLA-distributed, not MOLA-ruled, and they cite Gould's *Behind Bars* throughout. Harp23 is a
recorded MOLA session.

---

## (a) WHAT WAS READ

| document | edition / year | where found | pages read | notes |
|---|---|---|---|---|
| M17 *Guidelines for Music Preparation* | 2017, v.4 | mola-inc.org (resources/11631 -> the MOLA file store). Also mirrored at s2.smu.edu, which is byte-identical (checked with `cmp`) | **All 16 PDF pages**: text pp. 1-11, plus examples 1-7 viewed as images at 200-300 dpi | This is the current edition. Examples 1-2 are score-order templates, 3-5 are part excerpts, 6 is a page of Beethoven 9 finale (bar 851, "Presto"), 7 shows a collision. |
| M06 *Music Preparation Guidelines for Orchestral Music* | 1993, rev. 2001 and 2006 (v.3), printed 2013 | njsymphony.org copy (the site refused a direct download; the copy was taken through the fetch tool's saved PDF) | **All 8 pages** | Same committee text as the French v.3. Its credits page lists the 1993, 2001 and 2006 committees. |
| M01 *Guía para la preparación de música* | 1993, rev. 2001, v.2 (Spanish) | mola-inc.org | **All 8 pages** (read in Spanish) | Differs from M06 on bar numbers in the score (see C20). |
| *Directives concernant la gravure musicale d'œuvres orchestrales* | rev. 2006, v.3 (French) | mola-inc.org | Skimmed (4 pages) and spot-checked against M06 | A translation of M06; it adds nothing new. |
| Japanese edition | file dated 2014 | mola-inc.org | Downloaded, **not read** | |
| Korean edition; two Chinese editions | 2020 uploads | mola-inc.org | **Not opened** | |
| *Opera: Friend or Foe?* | PDF 2013 | mola-inc.org | **Read in part**: the cut-list, rehearsal-system and full-score pages (pp. 8-10) and the bande pages (pp. 13-14). The rest was searched by keyword only | Mostly about sourcing, cuts and transpositions for singers. |
| McK-S *Guidelines for student composers* | Jan 2020 | mola-inc.org (resources/20045) | **All 15 pages of text**. Pages 2, 4, 6 and 7 viewed as images | The richest notation content of anything MOLA hosts. |
| McK-P *Music preparation for the SSO* | 21 Jan 2020 | mola-inc.org (resources/20044) | **All 4 pages of text**. Its music examples were not viewed | |
| Harp23 handout and session slides | Apr 2023 | mola-inc.org (resources/20141) | Handout read in full. The text layer of all 50 slides was read; slide images were not viewed | The session video was not watched. |
| "The Music's Arrived... Now What?" (NZSO, MOLA 2026 pre-conference) | Jul 2026 | mola-inc.org (resources/20211) | Text layer of all 24 slides | Nothing a reader can use. |

**Not read, and why**

- *Rights and Responsibilities Concerning Rental Music*, *The Music We Perform*, *The Performance Librarian*,
  *What is MOLA?*: business and career brochures, with no notation content according to their own descriptions.
- MOLA's errata repository is mentioned in search results as maintained by MOLA. It was not found among the
  public resources, so it is presumably members-only. **Not accessed.**
- Conference session summaries ("Decoding Bruckner", "Unraveling Prokofiev", "Battery's Included" and others):
  edition and session notes, not standards. Not read.
- Girsberger, *A Manual for the Performance Library*, and Del Mar, *Confusion and Error*: listed on MOLA's
  resource page but not MOLA publications. Not read.

**Two findings about the repository's existing MOLA citations (read only; nothing changed)**

- `docs/conventions/from-the-literature.md` (around line 804, the item that a score omits silent staves) and its
  copy in `docs/engraving-conventions.md` (around line 1738) attribute to MOLA a requirement that score pages
  "indicate the prevailing instrumentation". **That phrase is in none of the MOLA texts I read** (M17, M06, M01;
  searched in every extracted text). It appears to be the IU style guide's phrase only.
- The registry harvested **M17 only**. It does not have M06/M01, MOLA's example pages, McK-S, McK-P or Harp23.
  The items below say "REGISTRY" where `docs/engraving-conventions.md` already lists the same MOLA statement as
  literature. The registry is not a page fact.

---

## Where the "two players on one staff" convention comes from (answering the brief directly)

Sean's convention of 2026-12-25 (page-facts §1, "Two players on one staff: ONE SHARED STEM...") is **not stated
by any MOLA document I read.**

- **M17, M06 and M01 (the MOLA committee guidelines)** say nothing about stems, rests, unisons, or dynamics on a
  shared staff. They only say that wind **PARTS** must not put two instruments on one staff (M17 p.5; M06 p.5;
  M01 p.5), which is a parts rule.
- **M17's Resources list (p.10) names Gould, *Behind Bars* (2011)**, so MOLA points the copyist to Gould.
- **McK-S §3.2 (MOLA-hosted)** says to share staves where possible in large orchestras: homophonic writing is
  clear on one staff, and more complicated music is better on two. It refers the reader to "Gould pp. 525ff".
  Its example (my reading of the picture, p.2) shows flutes 1-2 as two-note chords on single stems. It does not
  mention opposite stems, separate rests, merged unisons, or doubled dynamics.
- **M17 Example 6** (a Beethoven 9 finale page, p.9, my reading of the picture) shows the practice without
  stating it. Oboes, clarinets, bassoons and horns in identical rhythm are chords on one stem. The flute staff
  in unison is a single line marked "a 2".
- **Verdict:** the one-stem / opposite-stems rule, the higher note of a second on the right, merged unisons
  (except half notes), each layer's own rests, and dynamics and slurs once versus doubled are **Gould's, not
  MOLA's**. MOLA's only connection is that it recommends Gould and shows a page that follows the practice. The
  page-fact line credits "Behind Bars and MOLA", so it should read "Gould (recommended by MOLA)".

---

## (b) THE CONVENTIONS, grouped by mark

Each item has six fields: **(1)** what MOLA says, **(2)** the reading rule and its never, **(3)** what it
decides, **(4)** how it compares with the page facts on file, **(5)** scope caution, **(6)** how to count it.

### Staves and systems; brackets and braces

**C1. Barlines run through the gaps WITHIN a family and stop between families.**

1. Barlines should be continuous within each family of instruments (M17 p.5, Full Score; "barlines should be
   continuous within each family of instruments"). McK-S §3.1 adds three things. Each family takes a heavy
   bracket, and the barlines follow it. Timpani take no heavy bracket unless there are several timpanists, so
   they stand as their own section, like harp and piano. Identical instruments on more than one staff take a
   light bracket, which may also enclose their auxiliary (piccolo with the flutes). M17 Example 6 (my reading
   of the picture) shows the woodwinds barred through, the brass barred through, timpani alone, triangle and
   cymbals/bass drum barred together, the **chorus staves barred separately** (no barline through the gaps
   where the words go), and the strings barred through.
2. **Rule:** where barline ink crosses the gap between two staves, those staves are one family. Where a gap is
   left empty at every barline, it is a boundary between families. NEVER read an empty gap as a missing barline
   on the staves themselves, since each staff still carries its own. Never read a family boundary from vocal
   staves, which are barred staff by staff because of the words.
3. It decides which staves are one group (woodwind, brass, percussion, strings) before any name is read. That
   narrows identity, and it narrows whose a word between staves can be: a word inside a barred-through gap is
   between two members of one family.
4. **NEW to page facts.** Compatible with "A barline runs from the top line to the bottom line of every staff in
   the system..." (§1), which covers the staves and allows a break between staves for a word. MOLA adds what an
   UNBROKEN gap means. REGISTRY: "Interior barlines STOP at instrument-family boundaries"; "VOCAL staves are not
   joined by barlines".
5. **LIKELY HOLDS** (mine). Example 6 is itself an older engraved Beethoven plate barred this way. The registry
   notes that Litolff and Simrock print one bracket for the whole orchestra, but that is about brackets, not
   barline gaps. Each publisher must be counted.
6. Count on the truth pages, for every gap between neighbouring staves on a system: barline ink crossing at
   most barlines (yes/no), against whether the two staves are in the same family by the roster. Count both
   ways: crossings at a family boundary, and empty gaps inside a family.

**C2. A light inner bracket or brace joins staves of ONE instrument kind; harp and piano take two staves under a brace.**

1. McK-S §3.1: identical instruments on several staves take a light bracket, and an auxiliary may share it.
   McK-S §6.5 and McK-P §4.5: the harp is always on two staves in the score, treble above and bass below where
   possible. In the part only, one staff may stand for a whole system of rests.
2. **Rule:** an inner bracket or brace inside a family groups staves of one kind of instrument, possibly with
   its auxiliary: flutes with piccolo, bassoons with contrabassoon, horns I-II with III-IV. NEVER read it as
   naming the staves by itself, and never across kinds (never horns with trumpets).
3. It decides "same instrument kind or not" for the staves it encloses.
4. **ALREADY ON FILE** in agreement: "A word printed between braced staves names every staff in the brace...
   The brace by itself names nothing -- it also groups Fag./K-Fag. and 1./2. Viol." (§4). McKean's "auxiliary
   in the same bracket" is that same case. Harp and piano as one player per staff is on file ("Timpani, harp
   and piano are one player per staff", §1). The two-staff harp with treble above and bass below is NEW.
5. **UNKNOWN** for nineteenth-century plates. Brace and bracket practice varies by publisher (REGISTRY: "Some
   publishers print NO section bracket at all").
6. Count inner brackets and braces on the truth pages, and for each one whether every enclosed staff is one
   instrument kind (with its auxiliary).

**C3. Score order: woodwind, brass, timpani/percussion/harp/keyboards, voices, strings; inside a family, high to low by sounding pitch.**

1. M17 p.2 gives this as the generally accepted layout, with many exceptions allowed. An instrument that fits
   nowhere goes into the third group. M17 Examples 1-2 give the full template. McK-S §3.1 puts the harp above
   piano and celesta, as the last of the "standard" list. M17 p.2: pitched percussion staves stand next to one
   another, above or below the unpitched ones, and whatever order is chosen is kept through the work.
2. **Rule:** the position of a staff in its system is a prior for its family and instrument. NEVER let it name a
   staff on its own, and never let it overturn a printed name.
3. It decides between two candidate names for an unnamed or worn staff: the one consistent with the order.
4. **NEW to page facts** as a general order. On file are only the string block ("A five-staff string system
   starts its line treble, treble, alto, bass, bass", §4) and the lineup facts (§4). REGISTRY: "SCORE ORDER is a
   convention strong enough to resolve a label by".
5. **LIKELY HOLDS for the families. LIKELY DIFFERS inside them** (mine). Older German scores often put the
   trumpets and timpani between horns and trombones, or the horns among the woodwinds, and put voices or a solo
   instrument in other places. Example 6 shows the chorus between percussion and strings, which is MOLA's order.
6. On the truth pages, list each system's staff order by family and count the systems in MOLA order against
   those out of it, per publisher.

**C4. Usual shared-staff layout in a large orchestra, and horns paired 1+2 / 3+4.**

1. McK-S §3.2 gives the usual shared staves for a triple-wind orchestra: flutes 1-2 share; piccolo or flute 3 on
   its own; oboes 1-2; cor anglais alone; clarinets 1-2; bass clarinet alone; bassoons 1-2; contrabassoon alone;
   horns 1+2 and 3+4; trumpets 1-2; trumpet 3 alone; trombones 1-2; trombone 3 with tuba; timpani alone. Piccolo
   goes on the top staff if it does not double, and on the third flute's staff if it does. McK-S §6.3: horns are
   ALWAYS paired high+low as 1+2 and 3+4, a relic of crooked natural horns, so the horn 3 line may lie above
   horn 2. McK-S §6.2: piccolo is doubled by the lowest-numbered flute part (the principal piccolo sits in the
   lowest chair).
2. **Rule:** a wind staff in a large score usually carries two players of one kind. A staff named "Horns" with a
   second horn staff below holds 1+2 above and 3+4 below, whatever the pitches do. NEVER renumber horn players
   by which line is higher.
3. It decides how many players a wind staff carries (a prior for the "players sharing one staff" facts) and
   which horn pair a staff is.
4. **NEW.** It agrees with "Players sharing one staff..." (§1, 2026-12-16), which says how to read two players
   once the count is known. "The condensed count cannot come from the page" (§4) still stands: this is a prior,
   not a count.
5. **Horn pairing: LIKELY HOLDS** strongly on nineteenth-century plates; McKean's own reason is the old crook
   practice (mine agrees). **Trombone 3 with tuba: UNKNOWN**, since older plates often give trombone III its own
   staff or a bass-clef staff with the alto/tenor pair above.
6. On the truth pages, count horn staves named 1.2 / 3.4 (or I.II / III.IV) against any other pairing; count the
   wind staves holding two players against one.

**C5. Divided strings: complicated divisi go on separate staves, with the barline continuous between them.**

1. M17 p.5 (Parts) and M06 p.5: complicated string divisions on separate staves, with the barline continuous
   between those staves. McK-P §4.6: extended divisi, or any not in simple rhythmic unison, get a staff each.
2. **Rule:** two string staves barred together that carry one section name (or one name and "div.") are one
   section divided. NEVER read them as two different instruments.
3. It decides "two sections or one section divided".
4. **NEW.** It relates to "The condensed count cannot come from the page" (§4).
5. **PARTS ONLY** by MOLA's text. In scores **LIKELY HOLDS** (mine), though older plates often keep divisi on one
   staff with "div." and two stems.
6. On the truth pages, count extra string staves inside the string block, and whether each has its own name or
   shares a section name with "div.".

**C6. Percussion on one staff: low instruments low, high instruments high, one line or space per instrument.**

1. M17 p.2 and M06 p.6: percussion is notated high to low by relative pitch, kept consistently. McK-S §6.4: low
   instruments (bass drum) at the bottom of the staff, high ones (triangle) at the top; similar instruments on
   neighbouring lines or spaces; never one line or space for two instruments.
2. **Rule:** on a shared percussion staff, the line or space names the instrument: the lower the mark, the
   lower the instrument. NEVER read one line or space as two instruments.
3. It decides which instrument a percussion note is.
4. **NEW.**
5. **UNKNOWN** (mine). Nineteenth-century scores mostly give each percussion instrument its own staff or put
   two on one staff with opposite stems. Example 6 shows cymbals stems up and bass drum stems down on one staff,
   which fits "high above, low below".
6. Count shared percussion staves on the truth pages and check stem side and line against the printed names.

### Instrument names and their order

**C7. Full names on the first system, short names after; a doubling player's margin label changes to the instrument he is playing.**

1. M17 p.2, M06 p.4, M01 p.4: full names at the start of the score, abbreviations on later pages. McK-S §3.1: for
   doubling instruments the left margin always names the instrument playing at that time, never "Flute 3/Picc".
   McK-S §6.3: "Trumpet (C)" first, then "Tpt. (C)"; E-flat clarinet and D trumpet are named as different
   instruments ("E♭ Cl.", "D Tpt.").
2. **Rule:** a short name on a later system is the same staff as the full name above it on the first system. A
   margin label that changes to another instrument of the same player (Flute 3 to Piccolo) is the same staff
   and player with a new instrument. NEVER read the change as a new staff.
3. It decides how to match short names to the first page, and how to treat a staff whose label changes.
4. **ALREADY ON FILE** in part: "A score's first page usually names every instrument that plays in the
   movement" (§4, with doubling as Sean's exception). REGISTRY: "An instrument label is printed in the MARGIN --
   in FULL on the first system, ABBREVIATED thereafter".
5. **LIKELY HOLDS** for full-then-short names (mine). The changing doubling label is modern; older plates more
   often write "Piccolo" or "muta in" as a direction above the staff (see C30).
6. Count labels per system on the truth pages: first-system full names against short names later; count
   label changes at a system start.

### Clefs

**C8. Clef (and key) restated at the start of every line.**

1. M17 p.3, M06 p.6, M01 p.6: clefs and key signatures must appear at the beginning of each line (stated for
   parts).
2. **Rule:** every system opens each staff with its clef and that staff's key. NEVER carry the previous
   system's clef onto a system start that shows none: an empty clef place is an unread clef.
3. It decides that an empty clef or key place at a system start is a reading failure, not the absence of a
   clef or key.
4. **ALREADY ON FILE**: "A page truth is not an encoding truth: a clef prints per system" (§2). REGISTRY: "The
   clef and key signature are reprinted at the head of EVERY system".
5. **PARTS ONLY** in MOLA's wording. In full scores **LIKELY HOLDS** (mine, and the registry agrees). The
   exception is horns, trumpets and timpani with no key (C11).
6. Count system-start staves on the truth pages: clef present / key present.

**C9. A warning clef, key or meter after the last barline of a line announces a change at the start of the next line.**

1. M17 p.3 (Parts, Example 3): when a clef, key or time signature changes at the beginning of a line, a warning
   is printed at the end of the previous line. Example 3 (my reading) shows a treble clef after the last barline
   of line 1 and a key plus 3/4 after the last double barline of line 2.
2. **Rule:** a clef, key or meter standing after a system's final barline is a warning. It governs no bar there;
   the next system restates it and the change takes effect there. NEVER count the space after the last barline
   as a bar, and never apply the warning to the bar before it.
3. It decides "is this a bar, and does this clef or key govern these notes?"
4. **ON FILE for meter**: "A cautionary meter after a system's last barline governs no bar" (§2). **Key: in
   DECISIONS only** (2026-10-10/11, Breitkopf p11: a courtesy key signature after the last barline is not a
   bar), not in page facts. **Clef: NEW.** REGISTRY: "A cautionary meter printed after a system's FINAL barline
   governs no bar" notes that MOLA widens it to clef and key.
5. **LIKELY HOLDS for key and meter** (DECISIONS confirms it on Breitkopf). **UNKNOWN for clef** (mine: older
   plates often print a clef change at the next system's start without warning).
6. On the truth pages, count marks after final barlines by kind, and for each one whether the next system starts
   with the same clef, key or meter.

**C10. Each instrument's usual clefs, and their limits.**

1. McK-S §6.1 and McK-P §4.1. Bassoons never use treble clef. Horns read treble clef, with bass clef only for
   the lowest notes, and never ledger lines above the bass staff. For trombones tenor clef is preferred and alto
   is called archaic. Violas read alto, with treble only in the octave above A440 and never below it. Cellos
   take tenor before treble. Double basses read bass clef and sound an octave lower. On a SHARED score staff one
   player's line may be forced into the "wrong" clef; it is re-clefed in his part.
2. **Rule:** the instrument's usual clefs say which clef readings are plausible. NEVER name a clef from the
   instrument; a clef is read. Never take a note's distance from the clef's usual range as evidence against a
   clef reading on a shared staff.
3. It narrows a clef reading that disagrees with the instrument. Example: a viola "treble" reading whose notes
   sit below A4 is a place to look again.
4. **ALREADY ON FILE, and it governs**: "A clef is read, never assumed" (§2) and "A clef nobody saw is a guess"
   (§2). This item may only narrow.
5. **LIKELY DIFFERS** (mine). M17 Example 6 itself shows ALTO clef on trombones I-II, which McKean calls archaic.
   Novello bassoons and trombones print C clefs (page facts §2). An older cello treble clef sometimes sounds an
   octave lower, which is FROM MEMORY - UNVERIFIED. Old bass-clef horn notation is held for research (page facts
   §2, 2.671).
6. On the truth pages, tabulate the read clef against the instrument by publisher before any plausibility check
   is used.

### Key signatures, transposing instruments

**C11. Horns, trumpets, timpani and tuned percussion print no key signature; they write the accidentals.**

1. M17 p.3: traditionally, horns, tuned percussion and timpani use the accidentals they need rather than a key
   signature. McK-P §4.2-4.3 and McK-S §6.3-6.4 add trumpets: horns and trumpets are traditionally written
   without a key signature, and so are timpani. M17 Example 6 (my reading) shows horns, trumpets ("Clno.") and
   timpani with no key in a D-major passage.
2. **Rule:** a horn, trumpet, timpani or glockenspiel staff with an empty key place in a movement that has a key
   is normal. NEVER read it as an unread key, and never take its "no key" as evidence about the concert key or
   about whether the score is transposed.
3. It decides "empty key place: failure or convention?" on these staves.
4. **ALREADY ON FILE (as OURS)**: in "A transposed score is known by its key signatures" (§2) the line reads
   "horns and trumpets, which by old convention print no key signature, are not a witness either way". Timpani
   and tuned percussion are NEW to page facts. REGISTRY: "Timpani, horns and trumpets are conventionally written
   WITHOUT a key signature".
5. **LIKELY HOLDS**, strongest on older plates (mine; MOLA calls it the traditional practice).
6. Count key places on horn, trumpet, timpani and glockenspiel staves on the truth pages: empty against filled.

**C12. Transposing instruments in their written key; octave transpositions print no mark.**

1. M17 p.3, M06 p.6: parts for transposing instruments are written in the transposed key. MOLA's committee text
   does not say whether the SCORE is transposed. McK-S §3.4 and McK-P §1.4: scores should be transposing;
   almost all are, and conductors expect it. The octave transpositions of piccolo, double bass and glockenspiel
   are standard and need no comment and no octave clef. M17 p.4 and M06 p.3: the front matter lists the keys of
   transposing instruments.
2. **Rule:** a transposing staff prints its own written key and pitches. Piccolo, glockenspiel and double bass
   are written an octave away from where they sound, with no mark on the page. NEVER add an "8" to their clef
   for this, and never read their written octave as the sounding one.
3. It decides the sounding octave of piccolo, double bass and glockenspiel without any mark on the page.
4. Written key: **ON FILE** ("A transposing instrument prints its own written key", §2). Octave of transposing
   parts by range, with Adler as the default: **ON FILE** (§2, 2.671). Piccolo/bass/glockenspiel octave with no
   mark: **NEW as a stated convention**.
5. **LIKELY HOLDS** for piccolo and double bass on older plates (mine). Glockenspiel octave practice varies,
   **UNKNOWN**.
6. Read only through the instrument's range check (2.671): count plainly read notes in range under each octave
   reading.

**C13. Naturals before a new key signature belong to the signature (shown, not stated).**

1. M17 Example 4 (p.8, my reading) shows a key change at a double barline printed as naturals cancelling the
   old flats, followed by the new key. The text does not state a rule.
2. **Rule:** the naturals at a key change, before the new key's signs, are part of the signature. NEVER give
   them to a note.
3. It decides "signature or accidental?" at a key change.
4. **ALREADY ON FILE**: "Cancelling accidentals at a key change are part of the key signature" (§2).
5. **LIKELY HOLDS.**
6. Already counted where it is built.

### Time signatures

**C14. Meter and tempo changes appear on every part; multi-bar rests break at them.**

1. M17 p.3, M06 p.6, M01 p.6: tempo and meter changes must appear on all parts, even in long rests. McK-S §5.7:
   parts include every time-signature change, key change, rehearsal figure and tempo indication (including
   rit., accel. and fermatas). McK-S §5.9: multi-bar rests break at each of these.
2. **Rule (for scores, mine):** a meter change is printed on every staff of the system at one bar, and the
   staves that show it say where to look on the others. NEVER take the change from one staff alone when most
   staves show nothing.
3. It decides where to look for a meter on a staff whose meter was not read.
4. **ALREADY ON FILE**: "A key change, and a meter change, is printed at one bar on every staff of the system"
   (§2).
5. **PARTS ONLY** in MOLA's wording; on file for scores already.
6. Already on file.

**C15. Uneven meters are written as groups of 3 and 2, the same in every instrument.**

1. McK-S §4.9: 5, 7, 10, 11 and similar meters are notated as combinations of three-beat and two-beat groups, in
   rests as in notes, and every instrument shows the same grouping.
2. **Rule:** in 5/4 or 5/8, beams, ties and rests divide the bar 2+3 or 3+2, and the same way on every staff of
   the bar. NEVER read a rest that crosses the group boundary.
3. It decides the rest values and beam grouping in uneven meters, and cross-checks one staff's grouping
   against the others.
4. **NEW.**
5. **UNKNOWN**: uneven meters are rare in this repertoire (Tchaikovsky 6, second movement, is one).
6. Count only where such a movement is in the sample.

### Barlines and repeat signs

C1 covers barline gaps. **MOLA says nothing about repeat signs, first and second endings, double barlines or
D.C./segno** (see (d)). Its examples show a double barline at a key change (Examples 3-4, my reading), but no
rule is stated.

### Rehearsal marks and bar numbers

**C16. Bar numbers restart each movement and sit in one place through the work; most often the first bar of each system is numbered at its upper left.**

1. **M17 p.2**: every full score has measure numbers, restarting at each movement, placed the same way
   throughout. If every bar is numbered, the numbers go below the system. Often only the first bar of each
   system is numbered, in the upper left corner, sometimes also above the first violins. **The editions
   differ.** M06 p.4 (2006) says every bar should be numbered, above, below, or on a special line such as above
   the first violins. M01 p.4 (2001) says the first bar of each line should be numbered. McK-S §3.7 and McK-P
   §1.3: above the topmost staff at the first bar of each system, except the very first, and not repeated over
   the strings. M17 Example 6 shows "851" at the upper left of the system.
2. **Rule:** a small number at the upper left of a system, just above the first bar of the top staff (or on the
   same place above the first violins), is that bar's number. A row of small numbers under the system, one per
   bar, numbers every bar. NEVER read it as a tuplet figure, a fingering, a meter or a dynamic. Never number
   bars across a movement boundary.
3. It identifies a small numeral, and gives a check of the bar count: the next system's number minus this
   system's number equals this system's bars. On Breitkopf the second ending reuses the first ending's numbers
   (DECISIONS 2026-10-10).
4. **NEW to page facts.** In DECISIONS (2026-10-10, Breitkopf 317803 prints 188, 194 and 205 at system starts)
   and in REGISTRY: "Measure numbers are printed at system starts".
5. **UNKNOWN per publisher** (mine). Breitkopf prints them, as the DECISIONS line shows. Many older plates print
   no bar numbers at all, only rehearsal letters, or numbers only every five or ten bars.
6. On the truth pages, per publisher: count system starts with and without a number; for those with one,
   whether next number minus this number equals the bars counted.

**C17. Rehearsal letters or numbers stand at musical landmarks, centred over the barline; at a system start, between the key signature and the first note.**

1. M17 p.2: rehearsal letters are used in addition to measure numbers, placed at landmarks. M17 p.3: the
   rehearsal letters and numbers and the measure numbers in the parts match the score. McK-S §3.7: rehearsal
   figures stand horizontally centred over the barline. In the first bar of a system they stand over the
   "missing" left barline, between the key signature and the first note. They are best in a font different from
   the rest of the text (for example sans serif against serif). M17 Example 4 (my reading) shows boxed letters
   C, D, E and F above the staff at barlines. Opera p.9: opera orchestral material often has no rehearsal
   system, and rehearsal figures must be coordinated among score, parts and vocal score.
2. **Rule:** a capital letter or number, often boxed or circled, in a distinct type, above the staff and centred
   on a barline, is a rehearsal mark. It names the bar that begins at that barline. NEVER read it as a note
   name, a dynamic, a word, or part of one.
3. It decides the identity of an isolated large letter above the staff, and which bar it marks.
4. **NEW to page facts.** DECISIONS has only Sean's tile answers naming bits of rehearsal letters as junk boxes
   (2026-11-29, 2026-12-01).
5. **LIKELY HOLDS** (mine): older plates use letters or numbers at barlines, often repeated over the strings.
   Boxing and font differ by publisher.
6. On the truth pages, count rehearsal marks and measure the horizontal distance of each one's centre from the
   nearest barline, against their distance from note columns.

### Noteheads

**C18. Grace notes: stem up, slur below to the main note.**

1. McK-S §4.6: grace notes have stems up, the slur is under them, and a slur into the main note is preferred.
   McKean cites Gould p.130.
2. **Rule:** small notes with up stems just before a full-size note are grace notes, and a short curve under
   them runs to that main note. NEVER count them in the bar. Never read that curve as a tie or as a slur over
   the main notes' phrase.
3. It decides grace note or not, and grace slur or phrase slur.
4. Small size and not counted: **ON FILE** ("A grace note never counts in the bar sum, and is significantly
   smaller", §1). Stem up and slur under: **NEW** (the 2.156 research applies).
5. **LIKELY HOLDS for stems up** (mine). The slur is often missing on older plates.
6. Count grace notes on the truth pages by stem direction and slur presence.

**C19. Cue notes are about three-quarters size, all stems up, the instrument named, and the player's rests still printed.**

1. McK-S §5.10: cue notes are about 75% of normal size; the player's own rests stay printed; the cue instrument
   is named; stems are up throughout; articulations go outside the staff and dynamics below. Cues are in the
   player's own transposition (also M17 p.3, M06 p.6). M17 Example 4 shows a small-note cue with "Viol. I" above
   it and the player's rests printed under it.
2. **Rule:** a line of small notes, stems all up, with the player's own rests in the same bar and another
   instrument's name over it, is a cue. NEVER write it as the player's music and never count it in his bar.
3. It decides "small notes with rests in the same bar: cue or a second voice?"
4. **NEW.**
5. **PARTS ONLY.** Full scores do not print cues (mine), except occasionally for optional instruments.
6. Relevant only if parts are read.

### Stems

**C20. Two players on one staff.** See "Where the 'two players on one staff' convention comes from" above:
MOLA does not state it.

**C21. Slur side follows the stems on short phrases; long phrases go above.**

1. McK-S §4.13: for a phrase under about two bars, the slur goes on the notehead side when all the stems point
   one way, and above when the stems point both ways. A phrase longer than two or three bars is slurred above
   regardless of stem direction.
2. **Rule:** on a one-voice staff, a short slur below stems-up heads, or above stems-down heads, is a slur of
   those notes. Over mixed stems it is above. NEVER decide tie or slur from the side alone.
3. It says where to look for a slur's ink (head side or above). It does not decide what kind of arc it is.
4. **Compatible with what is ON FILE**: "Which side an arc is drawn on never decides tie or slur" (§1) and "In a
   bar of two voices, a tie or slur bends AWAY from the middle" (§1). As a search prior it is NEW.
5. **LIKELY HOLDS** (mine): this placement is old engraving practice.
6. Count slurs on the truth pages by stem pattern and side.

### Beams and flags

MOLA says nothing about beaming except tuplet grouping by the beat (C26) and the 3+2 grouping of uneven meters
(C15). See (d).

### Dots

Nothing in any MOLA document.

### Rests (including multi-bar and whole-bar rests)

**C22. No two-beat rest in a bar or beat of three; no three-beat rest in a bar or beat of four.**

1. McK-S §4.8 ("two-beat rests don't exist in bars or beats of three"; it cites Gould pp.166ff). The images on
   p.6 show the following. In 3/4, a half rest after a quarter note is "no", and two quarter rests are "yes". In
   3/8, a quarter rest is "no" and two eighth rests are "yes". The same holds in triplets. In 4/4, a dotted half
   rest is "no", and a quarter rest plus a half rest is "yes".
2. **Rule:** in 3/4 two silent beats are printed as two quarter rests, never as one half rest. In 4/4 three
   silent beats are a quarter rest and a half rest, never a dotted half rest. A lone rectangle in a 3/4 bar that
   holds nothing else is a whole rest (the bar). NEVER read a rectangle in a 3/4 bar that also holds notes as a
   half rest without checking it against its line.
3. It decides half-rest or whole-rest rectangle in triple meter, and dotted rest or not in 4/4.
4. **NEW.** It agrees with "A whole rest means the BAR whatever the meter" and with "A rest rectangle above a
   line is a half rest; below a line it is a whole rest" (§1). The side-of-line rule still decides; this one
   only narrows.
5. **LIKELY DIFFERS in part** (mine, unverified): older engraving sometimes used a half rest for beats 1-2 in 3/4.
   Count before relying on it.
6. On the truth pages, count half-rest rectangles in triple-meter bars that also hold notes, against two
   quarter-rest pairs in the same places.

**C23. Multi-bar rests: the old "church" rest shapes with the count above; broken at every change.**

1. McK-S §5.9 and McK-P §3.6: multi-bar rests in the old style (a two-bar block, a four-bar block, and so on),
   which players can tell apart at a glance. A one-bar rest is numbered "1". The count is in the time-signature
   font, just above the bar, or below if needed. The rest is broken at every meter, key, rehearsal and tempo
   change. In harp and keyboard parts a multi-bar rest is used only when both hands rest, ideally with one
   number for both staves. M17 p.3 and M06 p.6: a bar-number range ("27-117") over a multi-bar rest helps; McK-S
   §5.8 says it is not needed. M17 Example 4 shows a 9-bar rest (two 4-bar blocks and a 1-bar block) and H-bar
   rests numbered 16, 36, 17 and 20.
2. **Rule:** a thick bar or block on the middle line with a number above it is a run of silent bars, as many
   as the number says. NEVER read the number as a meter or a bar number.
3. It decides the bar count of a multi-bar rest.
4. **NEW to page facts.** REGISTRY: "A multi-bar rest is an H-bar one staff space thick".
5. **PARTS ONLY.** Full scores of this repertoire print each silent bar (mine).
6. Only if parts are read.

**C24. Each layer's own rests on a shared staff** is Gould's rule, not MOLA's (see above).

### Accidentals

**C25. An accidental holds for the rest of its bar and through a tie, and must be restated in the next bar.**

1. McK-S §4.1: accidentals apply throughout the bar. For notes tied across a barline the accidental covers every
   tied note, but a repetition of the note in the following bar must carry it again. The "one accidental per
   note" style is not standard and is to be avoided. McK-P §2.3 says the same and cites Gould pp.78ff. McK-S
   §4.1 also says that courtesy accidentals on tied notes over a system break are nice but not necessary.
   Harp23 (slides): for harp, courtesy accidentals are printed across barlines AND across registers.
2. **Rule:** a sign holds for its line or space to the end of the bar and through any tie from that note, and
   no further. In the next bar, an untied note on that line or space with no sign of its own takes the key
   signature. NEVER carry a sign across a barline except through a tie. Never take a printed sign on a tied-to
   note as a change of pitch.
3. It decides the pitch of every later unmarked note in the bar, and the pitch of a note in the next bar with no
   sign.
4. Tie part: **ON FILE** ("A tie carries its accidental across the barline", "An arc between the same notes is a
   tie", "An accidental stands in the same bar as its note", §1). **The bar-long scope itself is NOT a page
   fact**; it is REGISTRY ("An accidental is a SCOPE to the end of the bar", marked RIGID).
5. **LIKELY HOLDS for the bar and the tie** (mine). Whether the sign applies in OTHER octaves is **UNKNOWN** on
   older plates (the registry notes conventions vary). Courtesy signs are much rarer on older plates.
6. On the truth pages, find each later note in a bar on the same line or space as an earlier sign and count it
   printed again or not, with truth pitch. Separately, count same-letter notes in other octaves.

**C26. Harp enharmonics: the spelling names the string played, not the theoretical note.**

1. Harp23 (slides "Enharmonics"): spell the pitch as played, not as theory would spell it. Enharmonic spellings
   simplify pedalling, avoid awkward spans, and allow repeated notes.
2. **Rule:** on a harp staff, two spellings of one pitch together (B♯ and C, say) are normal. NEVER read one of
   them as a misread accidental.
3. It decides that an odd spelling on a harp staff is not an error.
4. **NEW.**
5. **UNKNOWN** for nineteenth-century harp parts.
6. Only on harp staves on the sample.

### Ties and slurs (incl. across a line or page break)

MOLA's committee texts say nothing. McK-S covers slur side (C21) and the grace slur (C18). **Ties across a
system or page break: nothing in MOLA** (see (d)).

### Articulations

**C27. Bowing marks are printed only by special intent.**

1. M17 p.3: string bowings are printed only in educational music, or where the composer wants a specific
   effect. M06 says nothing on it. McK-S §6.6: bowings need not be in the part unless they are a special effect;
   the bowings in the Mahler 1 part are Rosé's, not Mahler's.
2. **Rule (mine):** down-bow and up-bow signs, where printed, are editorial or a special effect. NEVER read a
   bowing sign as an accent or a staccato.
3. It warns that printed bowings vary by edition.
4. **NEW.**
5. **UNKNOWN**: nineteenth-century editions vary.
6. Not worth counting before the bowing-sign reader exists.

### Dynamics and hairpins, and their placement

**C28. Dynamics stand as close as possible to the notes they belong to, in the special dynamics font.**

1. McK-S §4.3: dynamics are placed as close as possible to their notes, not at a uniform distance. McK-S §4.2 and
   McK-P §2.2: use the standard dynamics glyphs (bold italic f and p), not text letters; McKean calls f a graphic
   symbol rather than a letter.
2. **Rule:** a dynamic belongs to the note it is printed beside, and its letters are the bold dynamic shapes.
   NEVER read a plain text "f" inside a word as a dynamic.
3. It decides which note a dynamic belongs to, and dynamic letter or word letter.
4. **ON FILE** for the anchor: "A dynamic on a note anchors to it; between notes, to the NEXT one" and "A dynamic
   is under its staff, unless the bar holds more than one voice" (§1). The font distinction is NEW.
5. **LIKELY HOLDS** (mine): engraved plates use special dynamic punches.
6. Count dynamic letters set in the dynamic face against text italics on the truth pages.

**C29. Hairpins are short (a couple of bars at most; longer swells are written as words), and a hairpin leading to a downbeat stops before the barline.**

1. McK-S §4.4: hairpins are for a couple of bars at most; a longer crescendo is written "cresc." or "dim." A
   hairpin aimed at a dynamic on the next bar's first beat stops before the barline; one that runs on past the
   barline is not standard and leaves stray pieces at a system break. Hairpins sit level with the middle of the
   dynamics' letters.
2. **Rule:** a hairpin ending just before a barline with a dynamic on the next downbeat leads into that dynamic.
   A long swell is more likely the word "cresc." than a hairpin. NEVER extend such a hairpin into the next bar.
3. It decides where a hairpin ends and what it leads to. A hairpin's height in line with the dynamics row also
   helps tell it from an accent.
4. **Compatible with what is ON FILE**: "A hairpin printed across a barline is ONE hairpin" (§1) covers older
   plates where they do cross; "Accent or hairpin by length" (§1). The endpoint meaning is NEW.
5. **LIKELY DIFFERS** (mine): Sean's Brahms tiles show hairpins crossing barlines.
6. On the truth pages, count hairpins ending within a short gap before a barline that has a dynamic after it,
   against hairpins crossing barlines.

**C30. Dynamics, tempo and expression words are in a conventional language.**

1. M17 p.2: instructions for tempo, dynamics, technique and expression are in a conventional language such as
   English, Italian, German or French. M06 and M01 say the same for tempo and dynamics.
2. **Rule:** a word in the music is Italian, German, French or English. NEVER read a string outside those
   lexicons as a word without looking again.
3. It decides the lexicon for word reading.
4. **NEW to page facts.** REGISTRY: "Direction words are printed INSIDE the system, in a conventional language".
5. **LIKELY HOLDS.**
6. Count word reads on the sample by language.

### Text directions (tempo, a 2, 1., div., unis., solo, mutes, "muta in")

**C31. A tempo word is printed twice on a score page: above the top staff and above the first violins.**

1. M17 p.2, M06 p.4, M01 p.4: every tempo indication appears above the top staff AND above the first violins (or
   a similarly placed staff where there are no strings) on each score page. M17 Example 6 shows "Presto ♩ = 132"
   above the piccolo and above Viol. I.
2. **Rule:** the same tempo word above the top staff and above the first violins at one bar is ONE system-wide
   tempo marking printed twice. NEVER write it as two tempo changes, and never give the lower copy only to the
   violins or to the staff above them.
3. It decides one tempo or two, and that the copy above the violins governs the whole system.
4. **ON FILE for placement**: "tempo and technique words are printed ABOVE the staff they govern, so one in the
   gap belongs to the LOWER staff" (§1; DECISIONS 2026-10-08). That puts the copy with the violins, not the
   staff above, which agrees. **NEW**: the copy is a repeat of the system tempo. Caution: if the reader writes
   the violin copy as the violins' own tempo, MOLA says that is half of one system mark. Nothing conflicts;
   "governs the lower staff" and "is a copy of the system tempo" are both true. REGISTRY: "Tempo marks stand
   above the top staff AND above the first violins".
5. **LIKELY HOLDS** (mine): Breitkopf repeats tempo over the strings, and Example 6 is an older plate.
6. On the truth pages, count tempo words above the top staff and words above Violin I at the same bar.

**C32. A doubling player gets a warning to change instrument in the rests, and the new instrument's name at his entry.**

1. M17 p.3 (Example 5) and M06: in a doubling part, mark clearly when to change, then name the instrument at the
   next entry. Example 5 shows "to piccolo" over a half rest, a 4-bar rest, then "Piccolo" over the entry. McK-S
   §3.1: in the score the left margin names the instrument playing at the time.
2. **Rule:** "to X" or "muta in X" printed in a rest is a warning. The staff's instrument changes at the entry
   labelled "X", not at the warning. NEVER change the instrument (or its transposition) at the warning.
3. It decides where a staff's instrument and transposition change (for example clarinet in B♭ to A, which
   changes the key signature).
4. **NEW.** It relates to "A score's first page usually names every instrument" (§4, doubling exception).
5. **LIKELY HOLDS** (mine): older scores print "muta in A" or "muta in F" for clarinet and horn changes, with the
   new key at the entry.
6. On the truth pages, count "muta" and "to" words and whether a new name or key follows at the next entry.

**C33. Mutes and changes of technique stand at the first note they apply to, not in advance.**

1. McK-S §4.14-4.15: "con sord." is written at the first muted entry and "senza sord." at the first unmuted
   entry. Players pencil in an earlier warning themselves. The same holds for pizz., arco, sul tasto, col legno
   and similar words.
2. **Rule:** a technique word governs from the note it stands over. NEVER date it back into the rests before.
3. It decides the start of a technique.
4. **NEW.** Compatible with "pizz. and arco name only a STRING staff" and with tempo and technique words standing
   above the staff (§1).
5. **LIKELY DIFFERS in part** (mine): older plates often print "con sordini" or "mettete sordini" over rests as
   a warning.
6. Count technique words on the truth pages by whether a note stands under them.

**C34. Abbreviations and octave marks: avoided, so rare, but they exist.**

1. M17 p.3 and M06 p.6: take care with 8va and 8va basso and avoid them if possible. McK-S §6.6: avoid S.T., S.P.,
   M.S.P. and C.L. and write sul tasto, sul pont., molto sul pont. and col legno in full. Harp23: in harp music
   8va/8vb is used for more than four ledger lines.
2. **Rule:** "S.T.", "S.P.", "M.S.P." and "C.L." are string technique abbreviations, and "8va" over a dashed line
   is an octave mark. NEVER read them as dynamics or as instrument names.
3. They extend the word lexicon.
4. **NEW.**
5. **LIKELY HOLDS** for the words.
6. Lexicon only.

**C35. Opera: a stage band appears in the score as a two-staff reduction; cuts are cited as page/system/bar.**

1. Opera p.13: stage bands (bande) had no fixed instrumentation, so their music is printed in the orchestral score
   in a reduced two-staff form. Pit parts sometimes carry the band music as cues marked "In mancanza della
   Banda". Opera p.8: cuts are written as page number / system / bar (for example 134/2/3).
2. **Rule:** a two-staff "Banda" system inside an opera score is a reduction like a piano score, not one
   instrument. NEVER count players from it.
3. It decides identity and player count for a band system.
4. **NEW.**
5. **LIKELY HOLDS** for Italian nineteenth-century opera (MOLA's own historical account).
6. Only if opera scores enter the sample.

**C36. Harp pedal marks are rarely printed; a pedal diagram is a row of seven strokes about a divider.**

1. M17 p.3, M06 p.6, McK-S §6.5: harp pedalling is left to the performer and not printed. Harp23: where pedal
   charts are printed, they stand between or above the system, consistently, in the fixed order D C B | E F G A,
   and a pedal change is written as late as possible.
2. **Rule:** a row of seven short strokes either side of a vertical divider, near a harp staff, is a pedal
   diagram. NEVER read it as notes, ledger lines or rests.
3. It decides "harp diagram or noise?"
4. **NEW.**
5. **LIKELY HOLDS** (mine): pedal diagrams are mostly absent on older plates.
6. Count only if a harp is in the sample.

**What MOLA does NOT say about "a 2", "1.", "div.", "unis.", "solo"**: nothing in any document read, except that
Example 6 shows "a 2" on a unison flute line (my reading of the picture). See (d).

### Tuplets and their numerals

**C37. A tuplet number goes on the stem side by convention, and tuplets are grouped by the beat.**

1. McK-S §4.11: by convention the tuplet bracket goes on the stem side (McKean prefers above the staff). McK-S
   §4.10: group tuplets by the beat (two sextuplets rather than four triplets in 2/4).
2. **Rule:** look for a tuplet's numeral on its stem and beam side, centred over its group. NEVER take it as a
   rule for where a tuplet exists: a tuplet exists only where the number is seen.
3. It says where to look for the numeral.
4. **Compatible with what is ON FILE**: "The written value comes from the shape; ... A tuplet exists ONLY where
   its printed marking ... is SEEN" (§1). The search position is NEW.
5. **LIKELY HOLDS** (mine): older plates print a bare "3" on the beam side.
6. Count tuplet numerals on the truth pages by side.

### Tremolo

**C38. On a note without a stem (a whole note), the tremolo strokes stand where the stem would be.**

1. McK-S §4.12: for notes without stems the tremolo sign is placed where the stem would have been, centred
   horizontally. McK-S §4.12 also warns that it must not collide with heads, ledger lines or flags.
2. **Rule:** slanted strokes standing above or below a whole note, in line with where its stem would be, are that
   note's tremolo. NEVER read them as a beam or as a stray mark because they cross no stem.
3. It decides whether slashes near a stemless head are a tremolo.
4. **CONFLICTS with the wording on file** (no winner picked). Page facts §1: "A tremolo slash is a rectangle
   slanted across its stem, on both sides of it, joined to no other stem" (2026-12-22) and "It crosses one stem
   and joins no other note". McKean describes tremolo strokes on a note that has no stem. The facts were worded
   for stemmed notes; whether a stemless whole-note tremolo is in scope is a question for Sean.
5. **LIKELY HOLDS** (mine): whole-note tremolos are common in nineteenth-century string writing.
6. On the truth pages, count slashes near stemless heads, and whether the truth names them as tremolos.

### Glissando (not on the list, but a confusion it settles)

**C39. A glissando is a straight line from notehead to notehead, a little thicker than a staff line.**

1. McK-S §4.5: a straight line is enough (no wavy line and no "gliss." unless space demands it). It aims at the
   noteheads, is a little thicker than a staff line, never collides with heads or accidentals, and starts at the
   beginning of the first note. A line aimed at a downbeat stops before the barline.
2. **Rule:** a straight diagonal from one head to another with no stems joined is a glissando. NEVER read it as a
   beam: a beam joins stem tips.
3. It decides glissando or beam.
4. **NEW.** Compatible with "A beam must not only connect to its note but also to another note" (§1).
5. **LIKELY DIFFERS** (mine): glissandi are rare on these plates and often wavy with "gliss.".
6. Only where present.

### Cues

See C19 (PARTS ONLY).

### Transposing instruments and their key signatures

See C11 and C12. M17 p.3 adds: if a part is supplied in a popular transposition (horn in E♭ rewritten for horn
in F), the part in the original key is also supplied. That is **PARTS ONLY**, and it implies the score keeps the
original crook (mine).

### Page turns and layout

**C40. Page numbers: odd numbers on right-hand pages at the upper right, even numbers on left-hand pages at the upper left.**

1. M17 p.5 and M06 p.4-5: odd numbers on right-hand pages in the upper right corner, even numbers on left-hand
   pages in the upper left.
2. **Rule:** a numeral at the outer top corner of the page, outside the systems, is the page number. NEVER read it
   as a bar number or rehearsal number.
3. It identifies a numeral outside the music.
4. **NEW.**
5. **LIKELY HOLDS** (mine): engraved plates put page numbers at the top outer corners, and plate numbers at the
   foot.
6. Count numerals at the page corners on the sample.

**C41. The first line of each movement is indented.**

1. M17 p.5 (Parts): the first line of each movement is indented.
2. **Rule:** a system set in from the left margin compared with the page's other systems may begin a movement.
   NEVER take that as proof, since on a full score the first system is also indented for the full names.
3. It is a candidate signal for a movement start.
4. **NEW to page facts.** REGISTRY: "The first line of each movement is indented" (LITERATURE ONLY, with this
   caution).
5. **PARTS ONLY** in MOLA's wording; **UNKNOWN** for scores.
6. Count indented systems and movement starts.

**C42. Running head: the instrument name on every later page of a part.**

1. M17 p.5: include the instrument name as a header on each later page (parts).
2. **Rule:** text at the top of a part's page above the first staff is the instrument name. NEVER read it as a
   direction.
3. It identifies the header text.
4. **NEW to page facts.** REGISTRY: "A running head names the instrument on every page of a part".
5. **PARTS ONLY.**
6. Only if parts are read.

**C43. Front matter lists the instruments, doublings, transposition keys and percussion.**

1. M17 p.4, M06 p.3: a page at the front gives the full instrumentation, doublings, the keys of transposing
   instruments, every percussion instrument and the number of players. Explanations of any non-standard
   notation follow the instrumentation page.
2. **Rule:** where an instrumentation page is printed, it is a second source for the lineup and the
   transpositions. NEVER take its absence as evidence about the lineup.
3. It gives a second witness for identity and transposition.
4. **ALREADY ON FILE**: "...an instrumentation page before the music, where one is printed, is a second source
   for the lineup" (§4, OURS line).
5. **LIKELY DIFFERS** (mine): most nineteenth-century plates have no such page.
6. Count the works in the library with an instrumentation page.

---

## (c) THE TEN MOST USEFUL FOR A READER

Ranked by how many reader decisions each one settles, with the question it lets the program stop asking.

1. **C1. Barlines bridge the gaps within a family and stop between families; vocal staves are barred separately.**
   It stops the question "are these two staves one family?" -- NEW to page facts (REGISTRY).
2. **C25. An accidental holds to the end of its bar and through a tie, and is restated in the next bar.** It stops
   "what pitch is this later unmarked note on the same line or space?" -- the tie half ON FILE; the bar scope NEW
   to page facts (REGISTRY, rigid).
3. **C11. Horns, trumpets, timpani and tuned percussion print no key signature.** It stops "is this empty key
   place an unread key?" -- ON FILE as OURS for horns and trumpets; timpani and tuned percussion NEW.
4. **C9. A warning clef, key or meter after a line's last barline governs no bar; the change starts on the next
   line.** It stops "is this a bar, and does this clef or key govern these notes?" -- ON FILE for meter; key in
   DECISIONS only; clef NEW.
5. **C16. A bar number stands at the upper left of a system, over its first bar, and restarts each movement.** It
   stops "what is this small numeral, and does this system's bar count agree with the next number?" -- NEW
   (DECISIONS evidence on Breitkopf).
6. **C17. A rehearsal letter stands centred over a barline, or after the key at a system start, often boxed.** It
   stops "is this capital letter a word, a note name, or a rehearsal mark, and which bar does it mark?" -- NEW.
7. **C31. A tempo word is printed twice on a system: above the top staff and above the first violins.** It stops
   "is the second tempo word a separate change for the staff it stands over?" -- ON FILE for placement; the
   duplicate is NEW.
8. **C32. "to X" / "muta in X" in the rests is a warning; the instrument changes at the entry named "X".** It stops
   "where does this staff's instrument, and key, change?" -- NEW.
9. **C38. Tremolo strokes on a stemless note stand where its stem would be.** It stops "are these slashes beside a
   whole note a tremolo or junk?" -- CONFLICTS with the page-fact wording "across its stem".
10. **C4. Large-orchestra wind staves usually carry two players, and horns are paired 1+2 / 3+4.** It stops "how
    many players and which horn pair is this staff?" -- NEW.

Next in line: C3 score order (REGISTRY), C22 no two-beat rest in triple meter (NEW, likely differs on older
plates), C18 grace notes stem up with slur under (partly ON FILE), C40 page numbers at the top outer corner (NEW).

**Conflicts with the page facts on file** (none resolved here):

- **C38 against §1 tremolo facts.** The facts say "A tremolo slash is a rectangle slanted across its stem, on both
  sides of it" and "It crosses one stem". McK-S §4.12 places tremolo strokes on stemless notes where the stem
  would be.
- **Source attribution (not a convention conflict).** The §1 fact "Two players on one staff" credits "Behind Bars
  and MOLA". MOLA's own guidelines do not state it; it is Gould's, and MOLA only recommends Gould.
- **Not conflicts, but worth reading together:** C29 (a hairpin aimed at a downbeat stops before the barline,
  modern) with "A hairpin printed across a barline is ONE hairpin". C10 (McKean calls the trombone alto clef
  archaic) with Novello and Example 6 printing alto and tenor C clefs. C22 (no half rest in 3/4) against older
  practice.

---

## (d) WHERE MOLA IS SILENT (so nobody goes looking again)

None of M17, M06, M01, McK-S, McK-P, Harp23 or Opera says anything a reader can use about:

- **Two players on one staff**: stems, opposite stems, merged unisons, separate rests, doubled dynamics. That is
  Gould (see above). The same goes for **"a 2", "a 1", "1.", "2.", "Solo", "Soli", "div.", "unis."**: what they
  mean and how long they hold.
- **Ties and slurs across a system or page break**, and how to tell a tie from a slur in general.
- **Repeat signs, first and second endings, D.C., D.S., segno, coda, double and final barlines**, and how endings
  are numbered.
- **Beaming** (beats, half-bar, beams across rests or barlines), **flags**, **stem direction** and stem length.
- **Notehead shapes**, head size by kind, **augmentation dots**.
- **Rest positions on the staff**, whole-bar rests in a score, two voices' rests.
- **Articulation placement** (which side, which note) and accent against hairpin.
- **Dynamics placement in a full score** beyond "close to the notes" (McK-S): above or below, between staves,
  shared staves.
- **How far an accidental reaches into other octaves**, and courtesy accidentals in general (beyond "optional on
  tied notes over a system break" in McK-S, and harp across registers in Harp23).
- **Key signature restatement in the SCORE** (stated for parts only), and key signatures for clarinets and other
  transposing winds in scores.
- **Ornaments, trills, turns, arpeggio signs, fermata placement** (McK-S only lists fermatas among the tempo
  changes a part must show), **breath marks, caesuras** (Opera only mentions them as edits librarians add).
- **Grace-note value, slash, or their notes after a trill.**
- **Cue notes in a full score**, **multi-bar rests in a full score**, and **condensed or cut-away scores** (staves
  dropped when silent; the registry's "indicate the prevailing instrumentation" is not MOLA's).
- **Octave marks**: MOLA says avoid 8va/8vb, not what they mean or how far they reach.
- **Clef octave conventions** (old cello treble clef, old bass-clef horn notation).
- **Anything about nineteenth-century or publisher-specific engraving**: MOLA describes modern preparation only.

---

## (e) Appendix: copyist-only items (headings only)

- Purpose and foreword; PDF as the delivery format (M17 p.1)
- Cover: title, composer, arranger, publisher, catalogue number, print date (M17 p.4; M06 p.3)
- Front matter: durations, movement list, contents, staging and diagrams, electronics, prepared instruments
  (M17 p.4)
- Part covers and what the first page must state (M17 p.4)
- Double-sided printing (M17 p.5)
- Staff sizes: score at least 4 mm; parts 7.0-8.5 mm, 7.5 mm best (M17 p.5); older editions' figures (M06 p.5-6;
  M01 p.6); SSO's sizes (McK-P §3.4; McK-S §5.5)
- Margins and image area (M17 p.5; M06 p.7; McK-P §1.2, §3.3; McK-S §5.2)
- Staves per page in parts (M17 p.5; M06 p.5)
- Page turns, fold-outs, blank pages (M17 p.5; M06 p.5; McK-S §5.6; Harp23 page-turn slides)
- Consistent amount of music per system (M17 p.5)
- Percussion score part versus separate parts; timpani apart from percussion (M17 p.3, p.5; M06 p.6)
- Notation key for percussion (M17 p.3)
- Tacet rules (M17 p.3; M06 p.6)
- Doubling kept out of principal parts (M17 p.3)
- Number of keyboard players stated (M17 p.3)
- Proofreading by a professional; collisions after part extraction (M17 p.6, Example 7; M06 p.6)
- Paper weight and finish (M17 p.6; M06 p.5)
- Paper sizes for scores and parts (M17 p.6; M06 p.7; M01 p.7)
- Binding: saddle stitch, coil, tape, accordion folds (M17 p.6; M06 p.7)
- Hand copying in ink with ruled stems and barlines (M06 p.5)
- File naming of parts (McK-P §3.1; McK-S §5.4)
- Copyright notice (McK-S §3.3)
- Instrumentation-list wording; multiple ensembles' numbering; stage plan (McK-S §3.5-3.6)
- Time-signature spacing; no large floating time signatures (McK-S §3.8)
- Microtone arrow accidentals (McK-P §2.4; McK-S §4.7)
- Mallet instructions and pictograms (McK-P §4.4; McK-S §6.4)
- Harp: no ledger lines between the staves; glissando notation; pedal chart placement (McK-S §6.5; Harp23)
- Spacing of a good part (Mahler 1 violin part) (McK-S §5.1)
- Opera: cut lists, reference scores, binding, bande logistics, singer transpositions (Opera pp. 8-14 and
  others)
- Freight, proofing and distribution workflow (NZSO 2026 slides)
