# 2.488 — every clef printed at the start of a line is read. BUILT OFF (`OMR_C_CLEF_BAR_IN_ITS_BOX`); landing test FAILS on its count (8 of 15).

Manager-written from the lane report of 2026-12-14. Branch `lane-2.488` 9377f2943 (on `lane-2.479` + main). STAGED GATHER,
`clef_pagewide.py` (`c_bars`, `read_box`). Manager checked: the branch changes `clef_pagewide.py` (+37), a real-pixel control and its
data, the flags doc; flag default OFF; the control file 6 passed; viewed `smont.png` (five Simrock line starts, each plainly an alto
clef after the opening rule, key of two sharps beside it).

## Cause, and the lesson
On Simrock the THIN bar printed beside a C clef's thick bar comes out of the scan 0-2 px wide or broken, and the thick bar measures
0.40-0.44 space, just under the 0.45 cut measured on Litolff. With no thin twin seen the C box is refused (`c_no_bar_and_bowls`);
the by-ink reader then takes the alto clef's bowls for an F clef's body and dots (Simrock p4 staff 12 read bass, p6 s0 staff 7 read
treble, both written plain). **Lesson: a test that needs two witnesses fails silently when the scan erases one; the C-clef tests
had only been measured on scans where both bars survive.**

## Step 0 (replay of the reader on the pages' own scans, grid flag on; replay reproduces 1021 of 1022 Litolff/Brahms line starts)
| first loss | line starts |
|---|---|
| Simrock C clef, thin bar too faint (thick bar 0.40-0.44; one at 0.32); 2 of the 10 read wrong and plain | 10 |
| Tchaikovsky p2 s0: the DETECTOR drew no clef box on any of 15 staves; the by-ink reader needs another staff's read to find the clef column (given the column it reads 6 of 15) | 15 |
| Novello C clefs: bowl fill 0.25-0.33 against a 0.3 cut | 6 |
| Simrock p7 s0 / p8 s1: staff lines misplaced (staff detector) | 5 |
| Tchaikovsky C clefs printed gray: the thick bar breaks into dots | 3 |
| F clefs read near their cut (Litolff/Brahms dots 0.72-0.79 against 0.8; Simrock 3) | 6 |
| scan-damaged ink with no box (Litolff p5 s0 st0, p15 s0 st3; Brahms p21 s0 st10) | 3 |

## The rule built
A C clef at a line's start is its thick bar and its mirrored bowls. Where the detector drew a C-clef box over a staff-height bar
that is at least 0.35 space thick and starts within 0.5 space of the box's left edge, that bar is the clef's thick bar even with no
thin bar measured; the bowls still decide. NEVER without the box (a treble clef's spine is as thick on Simrock); never thinner than
a barline; never inside a line (only header boxes reach the test).

## Landing test
FAIL: 8 more read and right, not 15 -- Simrock p4 s0 st12 (bass -> alto), p6 s0 st7 (treble -> alto), p5 s0 st7, p6 s1 st7, p6 s1
st12, p8 s0 st7, p9 s0 st12, p9 s1 st12 (unread -> alto). PASS: Simrock p4 staff 12 reads alto. FAIL: the 6 Litolff/Brahms
line-start refusals are the F-dot cut and damaged ink, untouched. PASS by replay: 0 of 1022 acceptance line starts change. 639 fast
clef tests pass; one slow test (`test_clef_carry_2_251_pages::NoBoxBassClef`) fails and was not run on main.
NOT MEASURED: exported pitches under the 8 changed clefs; `staged.judged`, `bar_truth`, `staged.check`, the fast tier; a confirming
2-page read (Simrock p6, p9, both flags on) is owed. CHECKED on the print by the lane and (five of the eight) by the manager; not by Sean.

## Left, by size
Tchaikovsky p2 (15; first loss is the detector, then the clef column); Novello bowl fill (6); F clefs near the dot cut (6);
misplaced staff lines (5); gray C clefs (3). A common shape: each is a cut measured on Litolff refusing a clear clef on another
publisher -- the refusal's own candidate and margin could be the blue guess ahead of the instrument's name (2.481). Not built.
