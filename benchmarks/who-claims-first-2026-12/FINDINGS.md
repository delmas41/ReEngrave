# ROADMAP 2.431 -- who claims first (STAGED GATHER)

Read on lane-2.431 = origin/main 238dcd6ee (2.423 and 2.428 landed). Nothing built is kept; no flag, no default, no tiles.
Pages looked at: Litolff 6, 12; Brahms 16 (the most slash cases); 2.427's one-page records (main a30bb2de6) for
Litolff 6/12, Brahms 6/16; the night export `overnight-20261210-night/compare` for what reaches the file.

## Cause, per case (Sean: "Why are the previous readers not finding those dynamics? That should have been ink claimed long before measure math.")

The earlier claim was not filed for three different reasons. None of them is claim ORDER: in every case the claim
that should hold the ink was never made, so `page_heads.file_one_claims` had nothing to obey.

1. **A dynamic with no dynamic box** (Litolff 6/1/1/10/5 -- Sean, 2418-question: "part of an F"; Litolff 12/0/10/8/4,
   an ff inside the staff). The detector drew only a head box. The word reader (`direction_text`) blanks every
   detector box before it looks, so the letter under the head box is gone and no candidate is proposed; no word
   claim is ever filed. Export: a note whose duration narrows (`beams_ambiguous`), not written. 6/1/2/10/4 (the f's foot)
   is already refused `clipped_fragment`.
2. **A sharp boxed as `dynamicF`/`dynamicP` plus a head** (Litolff 12/1/2/11/14; 6/1/8/12/4 under dynamic box
   6/1/7/12/9; 6/0/6/12/5 under 6/0/5/12/6). The word claim spares the head box (`_file_sparing`: all the ink is on a
   mark), and `page_accidental_ink` holds every `dynamic*` box as an earlier read (`EARLIER_READ_PREFIXES`), so the
   sharp is never claimed as an accidental. Nobody claims it; the head claim takes it. Export: 6/0/6/12/5 is WRITTEN
   as a note. A word claim here would be wrong -- the fix belongs to `page_accidental_ink` (outside this fence).
3. **Tremolo slashes boxed as heads, heavy plate** (Brahms 16: stems 920, 1207, 1670, 1942, 2258, 2433, 2527, 2562,
   4808 -- crops `p_b16_stretch_a/b.png`). Two causes stacked:
   a. the stroke map ends the stem's vertical stroke at the first slash (the stem through the slashes goes to a blob
      and to "horizontal" strokes); `page_tremolo` reads only the stroke's own rows and never meets the slashes;
   b. even where the stem is followed on past its stroke, the stacked slashes are fused into one run on one side
      (920 left 1.85 sp, 2258 right 1.78 sp, 2527 right 2.25 sp, all over `STEM_SLASH_MAX_CONTACT_SPACES` 1.6), so
      no left/right pair forms. 16/0/10/4/6 is a third kind (one_sided, reach 0.26-0.33 < 0.35). 16/0/11/2/12 is a
      real slashed head (beam-count family, not this lane).
4. **Rests**: 6/1/0/5/10 and 6/1/2/7/6 (whole rests, no rest box) are already decided `notehead_is_a_whole_rest` at
   ADJUDICATE and written as rests -- not a loss. 6/0/7/9/3 (an eighth rest in our eye, no rest box) cannot be claimed:
   the rest claim starts from a detector rest box.

## Size (these pages, by what the exported file does)
- 2 unboxed f/ff: notes narrowed and not written (Litolff 6, 12).
- 3 sharps boxed dynamic+head: 1 written as a wrong note (Litolff 6/0/6/12/5), 2 refused or narrowed.
- Brahms 16: 9 slashed stems carry head boxes with no slash claim; ~4 of those reach the export as narrowed notes.
- Rests: 1 eighth rest unread (no box anywhere).

## The build tried, and why it is not kept (`run_on_trial.patch`)
`OMR_SLASH_STEM_RUNS_ON` (built OFF): follow the stem on past both ends of its stroke while its own columns (read on
the stroke's thin rows) stay ink, up to 3 sp, and look for slashes there. Offline on the saved Brahms 16 gather inputs:
OFF 78 slashes, ON 78; new 0, gone 0. Cause (b) stops every target. And the run-on stretch is shared with real chord
heads: of 18 stems whose followed-on stretch crosses ink on both sides with a head box there, 9 are slashes and 9 are
real chord heads (1382, 1695, 1794, 1958, 4947, 4951, 5020, 5126, 5201). A contact split for (b) would be a cut-off
tuned on one heavy page; not built.

## Process lesson
"Claimed long before measure math" fails where the claim's READER never sees the mark: a reader that blanks boxes
before it looks (words), a reader that treats another reader's box as a reading (accidentals under `dynamic*`), and
a reader that looks only where the stroke map put the stem (slashes). The order is right; each reader's own input is
narrowed by someone else's box or stroke. Next steps sit in other fences: `direction_text` candidate finding under
head boxes; `page_accidental_ink` not holding `dynamic*` boxes as reads; the stroke map's stem through stacked slashes.
