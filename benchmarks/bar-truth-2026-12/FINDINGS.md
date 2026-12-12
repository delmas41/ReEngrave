# Bar truth from Sean's answers (ROADMAP 2.448, 2026-12-12)

**Cause and process lesson.** The only full truth was one Brahms page Sean boxed mark by mark; Litolff progress was
measured by the pipeline's own counts. Box-labelling needs Sean at the computer; answering side-by-side bar tiles does
not. So truth now comes from his answers on bars (what the bar HOLDS: pitches, values, rests), not from boxes.

## Step 1 -- everything Sean has labelled, in one store

`python3 -m tools.omr.hand_truth.truth_store` writes `data/hand-truth/TRUTH-STORE.json` (generated, `--check`).
Keyed by place; a cell is truth for a kind only where his recorded passes swept that kind
(`completeness.families_covered`, conservative). Counts (staff-bars = one bar on one staff), 2026-12-12:

| publisher | every mark judged | some kinds swept | labelled, not swept | single marks answered |
|---|---|---|---|---|
| Breitkopf (Brahms 317803) | 104 (pdf 0) | 55 heads/rests/acc/dots/slurs/ties/hairpins/clefs (pdf 1-3); 11 hollow heads | 10 | 369 |
| Litolff 984073 (Beethoven 5) | 0 | 25 rests+accidentals; 10 hollow heads | 73 (both Litolff eds.) | 448 |
| Litolff 575951 (hi-res Beethoven 5) | 0 | 53 rests+accidentals+hollow heads | | 0 |
| Simrock (Dvorak 405834) | 0 | 109 heads/rests/acc/dots/slurs/ties/dynamics/hairpins/clefs; 24 rests/acc/hollow | 1 | 0 |

No source anywhere says the VALUE or PITCH of a note except the single answered marks (values) -- box truth has
no stems/beams/flags swept outside Brahms p0. 1,536 answered tiles name no page (older galleries) and cannot be placed.

## Step 2 -- Litolff 984073 pdf page 2 (bars 17-48), bar by bar

**Page and why:** pdf 2 is on the held-out list (Sean 2026-10-08) and is the one Litolff page production's weights
never trained on (`INVENTORY.json` held_out_pages_seen_by_production lists only Brahms pdf 1 and Litolff pdf 3).
2 systems x 11 staves x (17 + 15) bars = 352 staff-bars.

**Our reading:** the 20261210-night GATHER re-adjudicated and exported on main f32931ac9 (no flags set),
`read_page.py` (65 s, page 1 loaded for meter/key, never counted). Of 352 staff-bars we write 113 as one whole-bar
rest, 23 red, 57 with a blue mark, 4 nothing written.

**Tiles:** `tiles.py` -> `out/print/2448-bar-truth/litolff-p2/` (29 sheets; `key.json` maps each number to its
place). Left: the printed bar with its staff's clef and key from the system start; nothing of ours drawn. Right:
our written bar engraved by Verovio, blue/red as the product writes them, plus one plain line.
