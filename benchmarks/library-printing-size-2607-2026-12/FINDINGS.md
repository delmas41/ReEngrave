# ROADMAP 2.607 -- the library knows how large each scan is printed; the largest printing first

Sean, 2026-12-20: *"I don't want to use pocket size generally so we should move to the larger version from now on."*

## Round 1 (2026-12-20; Sonnet; `origin/lane-2.607` 31a8e2397; the lane's numbers from the files themselves; no reader change; the manager read the diff)
- CAUSE / LESSON: the library held 1,158 editions and no record of how large any is printed. The catalogue's `image_type` is
  IMSLP's label for the scan's colour mode and says nothing of page size. We chose the Beethoven plate without measuring it, and
  four probes ended at its size before anyone did.
- WHAT THE LIBRARY SAYS NOW: every edition's record has a `scan` block measured from the PDF -- page size in inches, the scan's
  pixels, bit depth, effective dots per inch, and (for the 321 editions with a page up to 10.6 in so far; 721 larger ones owe it,
  `python3 -m tools.library.ingest measure-scans` fills them) pixels to a staff space at the pipeline's render, and the staff
  space in millimetres on paper.
- THE TWO ACCEPTANCE WORKS: Beethoven 5 -- Litolff 984073 POCKET 4.8 x 6.3 in, staff space 0.67 mm, 16 px; Litolff 575951 full
  9.0 x 12.0 in, 1.29 mm, 30 px; Breitkopf 52624 full 9.2 x 12.0, 1.07 mm, 25 px; Eulenburg 575952 full 8.0 x 11.0, 1.36 mm,
  34 px. Brahms 1 -- Breitkopf 317803 (our plate) full 9.9 x 13.0 in, 1.17 mm, 25 px; Breitkopf 516790 full, 300 dpi, 13 px;
  Simrock 23098 a thumbnail scan, not measured. (The manager had said "about 34 px" for the Brahms plate: it is 25.)
- THE POCKET RULE (ours; it only warns and orders, never refuses): a pocket score is a page PRINTED small -- long side under
  9 inches; never called pocket because the SCAN is coarse; a page under 5 inches is "unknown" (thumbnail scans). Both sides
  measured on what we hold: largest pocket page 8.99 in (Glinka), smallest full page 9.01 in (Haydn) -- there is NO gap, page
  sizes run continuously, so a page within half an inch of the line is said to be near it. The staff space on paper does not
  decide the class (pocket 0.6-1.0 mm, full 0.6-1.5 mm overlap). Library: 980 full, 154 pocket, 24 unknown; 32 near the line.
- SCAN FINENESS IS ITS OWN FACT: a full-size page can be a coarse scan (Brahms 516790: 13 px to a staff space).
- WIRED: `tools/reengrave/planning.rank_editions` puts a held pocket source last, then larger printing and finer scan first;
  `python3 -m tools.library.printing --work W` lists a work's editions largest first; the staged pipeline prints one NOTE line
  when started on a pocket source, naming the larger edition if held (the lookup is by module name, not a static import, so the
  flow map does not count the library as a reader -- said plainly: that steps around the map's indexer for a line that reads no
  ink).
- NOT VERIFIED BY THE LANE: the whole fast tier after its last fix (the landing's gate); page size is the PDF's own claim; the
  ranking is tested on a mock; `catalog.json` not rebuilt.
