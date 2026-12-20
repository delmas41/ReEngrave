# ROADMAP 2.606 -- the Beethoven plate moves from the pocket printing to the full-size one

Sean, 2026-12-20: *"I don't want to use pocket size generally so we should move to the larger version from now on."* and, asked
whether the truth session may carry his seven answered pages across once the map is proven: *"Yes, carry them"*.

## Step 3 groundwork: a place map between the two scans (2026-12-20; Opus; `origin/lane-2.606` be4d9220e; the lane's numbers; the manager ran `plate_map table` -- 16 pairs ok, the figures below -- and the lane's 8 tests, which pass)
- CAUSE / LESSON: two scans of one print differ by more than size -- scale (1.93 to 1.95), a different straightening turn (the
  pipeline straightens each page in quarter-degree steps, so two renders of one page can be turned differently), staves that tilt
  by up to 0.9 staff space across the page, and paper that stretches unevenly. One scale-and-shift per system left barlines 0.3 and
  staff lines 1 space off. A staff line is followed ALONG the staff, never read at one height for the whole staff (page-facts:
  measure against the staff locally); with a gentle bend per system every pair fits.
- THE FULL-SIZE LITOLFF (`imslp575951`) CARRIES THE POCKET PLATE'S PLACES PAGE FOR PAGE: pocket pdf page N = full-size N-1 for all
  16 first-movement pages, the same systems and staves on every pair. Map per system from each staff line's own ink and each
  barline's ink inside each staff: staff lines median 0.02-0.04 staff space, worst 0.36 (p6); barlines worst 0.28 (p5); the same
  on anchors held out of the fit. The refusal limit (95% within a quarter space, nothing past half) was set before any fit was
  seen; every wrong pair tried is refused, by staves per system or by an error of 1.6-5.5 spaces.
- HIS SEVEN BAR PAGES: all 2,314 cell boxes map; each mapped box holds exactly one full-size staff. The map itself moves 3 of
  4,506 box edges by more than a quarter space (a stem and a barline nearly equal there). Most edges that miss a barline's ink
  already missed it on the pocket page (the pocket cell box, not the map).
- HIS JUDGED TILES: of 454 Litolff tiles 323 carry a page box and all map; the lane's look at 40 side-by-side pairs: the same mark
  in the middle of both in all 40 (the lane's look, not Sean's). 105 have their box only in a saved record; 26 name no page.
- WHAT DOES NOT CARRY BY PLACE: `TRUTH-STORE.json`'s 111 old training cells (no page position kept); about 35 test fixtures and 21
  tests that hold pocket PIXELS stay pocket controls.
- FOR THE TRUTH SESSION: the map carries a place, never an id. Each carried box is matched to the full-size cell that holds the
  same staff and whose barlines lie within a quarter space of the box's edges, never to the cell with the same index; bars per
  system and staves per system must be equal on both plates on every page, and every carried box must find exactly one cell --
  any miss is listed for Sean.
- Tool: `tools/omr/staged/plate_map.py` (`map_point`, `map_box`, inverse; `python3 -m tools.omr.staged.plate_map build | table`);
  maps in `data/plate-maps/imslp984073-to-imslp575951/p1..p16.json`. Not verified: pages outside the first movement; that the
  short-ledger-line guard's test fails without the guard.
