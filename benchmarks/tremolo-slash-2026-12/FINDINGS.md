# 2.458 — a tremolo slash is never a note, and is written as the repeat it means (STAGED; `OMR_SLASH_TREMOLO_ON_ITS_NOTE`, landed ON 2026-12-12)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.458` ec93afe6d (base main 1e5f3b9af, 2.449 in). Scratch
(machine-local): `/private/tmp/claude-501/s/885800263654/scratchpad/2458`. Code: `tools/omr/staged/tremolo_note.py`,
`adjudicators/tremolo_binding.py`, `export.py` (`_place_slash_tremolos`, `_head_ornaments`); test `test_tremolo_note_2_458.py` (9 pass).

## Cause and lesson
The page reader (2.276, GATHER) CLAIMS each slash and nothing after it binds the slash to its note; the only route to `<tremolo>` was the
detector's tremolo classes, which it has never drawn. Both night whole-movement files hold zero `<tremolo>`.
**Lesson:** a mark that is claimed is not a mark that is written. `flow_map --mark tremolo` said "open gaps: none" because nothing asks
whether a read mark reaches the file. The 2.448 scorer also hard-codes trem=False for the program (patched only in the lane's scratch).
- Face (a), slash written as a note: all 8 of 2.449's Brahms cells sit on slashes the page reader never claimed -- Brahms slash ink is fused
  with the stem and the stroke map cuts the stem above the slashes (GATHER recall; not built). Census 10 Litolff + 14 Brahms pages: 0 written
  notes inside a claimed slash's area.
- Face (b), slash read but no tremolo written: Litolff 107, Brahms 234 claimed slashes on the census pages.

## Built (OFF)
ADJUDICATE `Q.TREMOLO_BINDING` (one verdict per page): each stem's slashes bound by ink to the head the stem touches; EXPORT writes
`<tremolo type="single">N</tremolo>`. Never where the slash's own ink touches a head (a tie or a hollow rim: Brahms p0's one false claim);
the count only where told -- unread ink on the stem near the slashes gets nothing (the reader may have claimed one of two). Real-row
controls: Litolff p2 (6 of 7 slashed chords), Brahms p0 (Sean's 15 labelled tremolos + 1 ours), Brahms p11 (a two-slash stem claimed once).

## Measures (adjudicate-only, Litolff 1-2, Brahms 0, 11; same tree OFF vs ON)
Only `<tremolo>` added: Litolff p2 +6, Brahms p0 +16, p11 +25 (9 one-slash, 16 two). No red/unread/blue/note change. Judged right->wrong 0;
judged score and Brahms p0 truth score identical. Bar truth Litolff p2 slash 0 -> 7 of 14 right, 0 wrong; the other 7 lost to viola chord
heads misread/missing (Va 45 pitch; 46, 48 a head lost) and one slash missed (Va 47).
CHECKED RIGHT: Sean -- Litolff p2 truth, Brahms p0 (15 on his labelled heads); ours -- 36/36 random claims are real slashes, p11's 9 one-slash
writes. CHECKED WRONG (ours): a one-claim Brahms stem printing two slashes still written as one (2 of 20 crops pp11-16). NOT CHECKED: other
pages ON; whether any two-claim stem prints three.
Next: count slashes by ink inside the page reader at GATHER (also face (a)). `docs/data-flow.md` shows one extra gap
("tremolo_binding filed and read by no stage") because the map does not see the flag check; it clears when ON.
