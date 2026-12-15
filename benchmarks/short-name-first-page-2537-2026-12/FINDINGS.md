LANE 2.537 REPORT: a staff's short name on a later system, read against the score's own first page (Tchaikovsky 4 scherzo, Jurgenson). STAGED. STOPPED AT STEP 0: nothing built.

CONVENTION ASSUMED (ours, NOT CONFIRMED by Sean): a score that drops resting staves reprints a short name on every system, and the short name is a prefix or contraction of the full name its first page prints. Step 0 shows that the first half is FALSE on this print. Most later systems print no name at all.

CAUSE AND PROCESS LESSON
Cause (STAGED and LEGACY share it, GATHER, the shared margin-label reader `staff_labels_vision.margin_strip`, used by Surya, Tesseract and the vision reader): the reader looks only to the LEFT of the staff, up to 1 staff space past where the staff starts (`OVERLAP_SPACINGS = 1.0`). Jurgenson prints its later-system short names ABOVE the staff, starting about 1 to 9 staff spaces to the right of the staff's start. The name is never inside the crop, so the record files `no_ink` ("nothing printed here"). Measured by ink above each named staff on the 600-dpi page (rough: a band above the top line, so nearby notes can widen it). For example, p137 s0 "V. I." runs from +5.3 to +9.1 spaces and every other named staff from about 0 to +9. One system works as a control that can fail: on p141 s0, three staves' line starts were found about 800 px too far right (median x_start 1175 against a true ~390), so the crop happened to reach the names. That is the ONLY system where a later short name was read (Fl. II., Ob., Cl., Fag.). Fl. I. was missed there too: its own x_start was right, so its name sat outside the crop.
Second fact, from the print: only 35 of the 144 later staves print a short name at all. 14 of the 22 later systems print none, because they continue the system above. So the brief's premise is wrong ("every system reprints short names"; "134 of 139 unnamed although each system reprints short names"). Also, the record holds 144 later staves, not 139.
Process lesson: a count of "unnamed although named on the page" was opened as a lane without anyone counting the names on the print first (rule 7). Ten minutes of looking at the pages shows that a label rule in ADJUDICATE can reach at most 35 of 144 staves, and today it reaches 4. The fault is upstream: (a) GATHER's crop does not contain the names, and (b) most staves carry no name and need the lineup carried from the system above, which is part-join / lineup work (2.527's family, fenced), not label reading. The lexicon is not the problem: `instruments.lookup` already resolves V.I. (low), Vla., Vc., C.B., Fl., Ob., Cl., Fag., Cor. 1.2., Tr., 2.Tr.ten., Tr.basso, Timp. Only "Pic." and "V.II." fail.

STEP 0 TABLE (no code; script /private/tmp/claude-501/s/939606582134/scratchpad/step0.py on rows streamed out of each record)
My matcher: the label's first word is a prefix or contraction of the full name's first word; numbers contradict where both carry them. Clef is not used in the counts.
Tchaikovsky (page 136's 17 names: Piccelo. [OCR of Piccolo] / Flauto I. / Flauto II. / Oboi. / Clarinetti in A. / Fagotti. / Corni in F. 1. 2. / Corni in F. 3. 4. / Trombe in F. / 2 Tromboni ten. / Trombone basso e Tuba. / Timpani As, Des. / Violini I. / Violini II. / Viole. / Celli. / Contra Bassi.)
  later staves in the record                   144
  read and unique                                3  (Fl. II. -> Flauto II.; Ob. -> Oboi.; Fag. -> Fagotti.)
  read and ambiguous                             2  (Cl. -> Clarinetti / Celli: the clef settles it, Clarinetti; 't' -> 4 brass names)
  read, no match (Tesseract noise)              26  ('|' x17, '4' x2, '7 |', 'A', '’ PB', 'chy', 'HH', "id '", ']')
  no text (abstained no_ink)                   113
  of those 113 + 26: the print shows a short name  31 ; prints none  108
  printed short names on later staves (my look, sheet below)  35 ; read  4
  -> FAR BELOW the 60 gate: STOP.
Mozart 40 (Baerenreiter): 386 later staves; no text 369 (no_ink), read no match 17 (Tesseract noise); read and unique 0. Later systems print no names, as expected.
Litolff (Beethoven 5, 12-13 night): 319 later staves; read and unique 188 (Fl., Ob., Cl., Fag., Cor., Tr., Tp.; the lexicon already decides all 188), no text 127, no match 4 (Fig., Oh., Fug., '|'). Litolff prints its short names in the LEFT margin, which the crop reaches.
Brahms (12-13 night): 677 later staves; every one read: unique 462, ambiguous 195 by my naive matcher (1.Viol. also fits Violoncell; K-B./K-Fag. fit three K-names), no match 20; the lexicon already decides 670. A first-page rule adds nothing on either tuned plate.

WHAT WAS BUILT
Nothing. No flag, no code. Only this FINDINGS file is on the branch.

CONTROLS
The p141 s0 natural experiment (above): the crop's reach is the one thing that differs between the system that was read and the systems that were not. The print-only sheet is a check of my own count of 35 (rule 7):
/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2537-sheets/2537_tchaikovsky_later_systems_left_edge_print_only.png (22 later systems, left edge, numbered large, nothing drawn) with key 2537_key.txt (system -> names printed, my look). It is NOT the label -> name landing sheet, because nothing was built.

MEASURE / LANDING TEST
Not run: nothing was built, so there is no OFF against ON. The tree is main 42edbf0ef plus one FINDINGS file. Check, bar_truth, judged score-file and the fast tier cannot move, so none were run.

WHAT THE MANAGER MAY WANT NEXT (proposals, not opened)
1. GATHER (shared margin reader): widen the label crop to cover text ABOVE the staff's left end, up to about 10 spaces in, sorted by which staff the text sits above. This reaches the 35 printed names (4 -> up to 35 of 144). It must be proved not to read tempo, rehearsal letters ("C", "Meno mosso", "Tempo I.") or dynamics there. One gather lane at a time.
2. EVALUATE / part join: a system with no names continues the lineup of the named system above it on the same page, staff for staff, where counts and clefs agree. This covers most of the 108 unnamed staves. It belongs with 2.527's lineup join (fenced, waiting on Sean). The convention would be ours, and Sean should be asked first.

BRANCH: lane-2.537 (sha in the push below). NOT RUN: any build, any re-adjudicate or re-export, any gather or OCR call, check, bar_truth, judged, fast tier. No landing, no push to main, no contact with Sean.
