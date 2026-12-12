# ROADMAP 2.428: a printed key is read before it is filled (STAGED ADJUDICATE)

Branch `lane-2.428`, read on main a30bb2de6 (2.423 landed). Flag `OMR_KEY_READ_BEFORE_FILL`, default OFF. Written by the manager from the
lane's final report (the lane's hook refused this file; precedent 2.276, 2.421, 2.426). Probe scripts in this dir; header crops (nothing of
ours drawn) in `out/print/2428/` (L1-L3 Litolff, B1-B2 Brahms).

## Cause and process lesson
The key is printed plainly on every Litolff staff-line viewed (18 of 25) and on 9 Brahms headers. Two causes, one per plate:
- **Litolff: crushed flats counted, not placed.** The detector boxes the first and last flat and misses the middle one (or misses the
  last); the stroke reader (2.201) files crushed flats as naturals. `_marker_run` counts 1-2 slots or abstains on natural/mixed labels,
  and the key object under-counts the same staves.
- **Brahms: the meter digits are read as flats.** Since 2.378 stage 4e (key read before the time signature) the key object counts the
  meter digits as a 4th and 5th flat on p0 (6/8) and p1 (9/8), on every staff, so the system agrees with itself. The 2.256 raise lifts the
  right three flats to 4-5, the document check abstains, and INFER `fill_part_key` fills the key, blue.
- **Lesson:** 2.256, 2.299 and 2.302 each fixed one count and were vetoed downstream; none asked where each boxed sign stands in the
  order, which is how a musician reads a key (the last flat names the count). And a raise from one raster had no second witness, so when an
  upstream order change fed it the meter digits nothing downstream could tell.

## Size (replay on the whole saved records)
Litolff: 7 of 25 lines, 91 of 285 fill notes; no staff moves to a value other than the fill's. Brahms: 16 meter lines on p0/p1, about 165
of 238 notes.

## Build (OFF)
- (a) Signs read by place: the first boxed sign must stand at the first sign's step; a later one is the k-th where it stands k-1 slots to
  the right at the k-th step. Never past the system count, never lowers a count, never reads a staff with no box.
- (b) A raise must be confirmed: where a header-ink raise disagrees with the system or document checks, the boxed count is decided
  instead, only where a check that spoke agrees with it.
- Real-row controls include Sean's judged Litolff 6/1/11 ("F clef, 3 flats"): fails OFF, reads ON; a one-flat clarinet staff does not change.

## Page read (OFF vs ON, `--from adjudicate`, by glyph id)
- Litolff p2 p4: 42 notes blue -> plain (2/1/2, 2/1/9, 4/1/1, 4/1/10); nothing gained or lost, no pitch or value change; red bars 38 -> 38;
  not written 652 -> 652.
- Brahms p0 p1: 145 notes blue -> plain on 12 staves; nothing else; red bars 16 -> 16; not written 605 -> 605.
- Judged: right->wrong 0, unwritten->wrong 0 (236 / 249 tiles on these pages). No question for Sean arose.

## Found outside the fence
Brahms p11 sys0 is D major; the clarinet prints one flat (clarinet in A). The staff reads -1 correctly, but the part's B-flat
transposition makes `fill_part_key` write four sharps: 19 notes on 11/0/2 and 11/1/2 have wrong pitches (crop `out/print/2428/B2.png`).

## Not verified / not reached
Four pages only; no whole movement; no fast tier on the lane; sharp keys untested (no sharp-key page in the sample); (b) has no unit
control, only the page read; `docs/data-flow.md` not regenerated. Not reached: Litolff 8/1/3 (tenor, 32 notes, first sign 0.63 step off)
and lines whose third flat has no box -- next fix is the key object's count at GATHER, stopping it at the time signature (2.378 4e).
