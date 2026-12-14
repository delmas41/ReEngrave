# 2.495 — accidentals never seen on Sean's Litolff pages. STOPPED AT THE TRACE (17 minutes; nothing built). Brahms split owed.

Manager-written from the lane report of 2026-12-14. No code. Replay: `page_accidental_ink` on the saved slice of Litolff p2 + p3
(it reproduces the record's 11 own-ink claims on p2). All 17 are the lane's look and the replay's refusal words -- ours, not Sean's.

## Cause, and the lesson
The by-ink accidental reader the brief expected to be missing EXISTS: `page_accidental_ink.py` (2.285 and later), default ON. The
17 hidden wrong pitches from accidentals are not one fault.
**Lesson: before a brief says "a reader of X is missing", `git log --all -S` for it; the lane's first question was the right one
(why does the reader we have not fire here).**

## Step 0: where each of the 17 is first lost
| first loss | cases |
|---|---|
| the detector boxed the natural; ADJUDICATE did not bind it to its note | 2 signs (p2 Vn I bar 39 beat 0.5; p3 Vn I bar 55 beat 0.5) + 3 notes that carry from them |
| a tie across the barline: the note continues the previous bar's pitch, there is no sign to read | 3 (Ob 54, Fg 54, Fg 55) -- the tie's and the tied chord's ground (2.491, 2.494) |
| never boxed, and the by-ink reader refused the ink | 8 signs + 1 carry (Va 52 beat 1.5) |
The 8 refusals, five causes: a flat's bowl detached from its stem by about 4 px (`one_stem_no_bowl`) 3 (Cl 56, Va 54, Va 52);
bowl fused to the head (`flat_too_small`) 1 (Va 56); ink merged into a blob classed as a head, no upright to seed from 2 (Vn II
21, Vn I 50); a natural whose uprights stand 0.4 sp apart in height (`stagger_between_cutoffs`) 1 (Vn II 49); a natural measured
3.6 sp tall (`size:too_tall`) 1 (Fg 77).

## The danger count for a "sign-sized ink left of a head is blue" net: NOT safe to build yet
Seeds the reader calls unclear with a confident notehead within about 3.6 sp to the right: 81 on p2, 34 on p3; 108 of the 115 are
`one_stem_no_bowl` -- most are probably note stems. Not looked at. 12 of them need a crop look before any net.

## Not done
Brahms p19 (the larger population: 74 flagged by 2.486): only six tiles seen -- the printed sign stands on an EARLIER note in the
bar and the later note is flagged, while the export shows 28 of 33 flagged notes are the first on their line in the bar. Sent
back for a seeded 20 split: sign never read / carry not applied / carrier note not written / tie from the previous bar.
Sean's 12 naturals not run (nothing changed). Which of the 17 2.486 turns blue: by its own trace, 14.

## Where it goes
Smallest useful steps, each under the size rule alone: the flat with its bowl detached or fused (4, same bars); the two boxed
naturals the binder refused (5 notes with carries; 2.473's ground). Crops: `~/Desktop/ReEngrave-manager-briefs/2026-12-13/
2495-sheets/`.
