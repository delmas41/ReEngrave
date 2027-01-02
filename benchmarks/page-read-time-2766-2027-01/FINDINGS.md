# ROADMAP 2.766 -- Probe EN: where the time goes in a page read (STAGED; read-only, nothing built, no default changed)

Sean, 2027-01-01: *"8 hr page read is redicoulus"*. Tree d49f3342e. Work files: `library/_manager-reads-0101/probeEN/`
(`samp.py`, `samp2.py` the in-process stack sampler, `an.py` its reader, `retake.sh`, `*.an.txt`, `*.samp.json`).

## Cause, and the process lesson
- CAUSE: the read is one single-threaded Python job per slice, 93% of it GATHER, and on Litolff more than half of GATHER is ONE
  search: sliding a drawn notehead over every note outside the staff to find its place. That search is asked about 1,475 times on
  Litolff p5 for 459 different questions, because 2.240 (owner looked for toward each staff, with and without the not-a-ledger
  filter) and 2.255 (the system's own gap limit) each re-read the head from scratch. 0 of the 1,016 repeat answers differed.
- On top of that the check reads everything twice: both arms gathered, and 9 of the 23 pages per arm are neighbours nobody scores.
- PROCESS LESSON: the gather log has no seconds per reader (said on 12-23 in the loss ledger's scoping note, still true), so a reader
  that grew to 20 minutes a page was invisible. The 12-23 note named the far-head reader first (70 of 176 s, pocket page) and no row followed.

## How the numbers were taken
- Logs: `_manager-reads-1231/landing/*.log` and `status.txt` (18 jobs, 46 page reads).
- Profile: `full.py` of the landing runner with a 20 ms stack sampler in the process (not cProfile; `py-spy` is not installed), one page alone,
  one profile process. A first Litolff p5 run (11:24-12:11) was taken with the load between 16 and 179 and IS NOT USED for shares;
  it was retaken 12:23 at load 10-20 (average 14). Other lanes' jobs still ran beside the retake: calm, not empty.
- One page alone is not the runner's two-page slice: pages before it give context. A page's seconds here are not the slice's seconds.

## The 12-31 check by stage (from its logs; 57,104 job-seconds, two at a time = 8.4 h)
- GATHER pages 51,582 s (90%), after the last page 1,226 s (2%), page rendering and cutting 441 s (1%).
- ADJUDICATE 2,813 s (5%). EVALUATE + INFER + gaps 472 s (1%). Start-up, writing and EXPORT: the remaining 570 s (1%).
- 46 page reads for 28 scored ones: the 18 neighbours cost 39% of the page seconds.
- No sign of waiting on a lock between slices; the runner started each job within a second of the last.

## One page, ranked (calm retake; share of wall)
Litolff full-size p5: 2,133 s wall, 1,849 s CPU, peak 5.3 GB. File byte-identical to the crowded run's.
1. Far-head ledger reader 1,292 s = 61%. Of it 1,172 s is the head-shape search, and 1,108 s (52% of the page) is cutting and resizing its windows.
2. The detector, all passes, 167 s = 8%. It runs on the CPU (`select_device(None)` -> cpu on this machine). Five passes take nearly all of it (views 47, main 41, wedge rescue 33, letter look 30, arc strip 15).
3. OCR helper waits 67 s = 3%.
4. Place of each notehead 69 s = 3% (`gather_notehead_positions`).
5. Page-wide clef scan 58 s = 3%. ADJUDICATE through INFER 53 s = 2.5%. About 50 other readers share the rest, each under 3%.

Brahms p19: 1,455 s wall, 1,345 s CPU, peak 5.1 GB.
1. Far-head ledger reader 343 s = 24% (the head search 188 s; the ledger counting 131 s).
2. The detector 147 s = 10%.
3. ADJUDICATE through INFER 141 s = 10%.
4. Letter fills after the last page 78 s = 5%.
5. Signs before notes 68 s = 5%; beam ink 62 s = 4%. No other reader over 4%.
The Brahms search is cheaper per call (0.09 s against 0.79 s for a first look). Why was not traced (the window grows with the staff size).

Small: rendering and cutting 11-14 s; writing the record 1-3 s; LilyPond is not run by this runner.

## Is the page-wide ink read once? (rule 3.4)
In time, mostly yes: no page map or component pass showed as a big repeated cost. The big repeat is the far-head search above.

## The machine
- M1 Max, 8 fast + 2 slow cores, 64 GB. A job uses 0.87-0.92 of ONE core over a page (up to about 1.2 during detector passes). Two
  landing jobs do not starve each other for CPU on a quiet machine: most cores would be idle.
- Memory is the limit. One page alone peaks at 5-6 GB; the 12-31 slices peaked at 5 to 16.5 GB each (bra35, three pages, 16.5).
- TODAY AT ABOUT 12:10: about ten heavy Python jobs from six agents, two landing gathers among them, beside Pro Tools and Vienna Ensemble
  Pro (the manager's count; my 12:11 snapshot caught seven heavy jobs, 18 GB resident). Load 161 by the manager, 179 in my sampler.
  Swap 19.8 of 21.5 GB used.
- What the crowd cost: Litolff p5 2,842 s against 2,133 s calm (+33%), CPU 1,997 against 1,849. (A stretch with almost no CPU appears in both
  runs at the same place: that is the job waiting for its OCR helper, not the crowd.) The lit69 gather took 102 minutes on 12-31 and 150 today. Swap's own share was not separated from CPU queueing.

## The cuts, ranked
A. FREE, no reading changes
1. Gather once, decide twice. PROVED by the landing today: lit45 re-decided = the gathered file, byte-identical (its letter rows were borrowed
   from the real ON gather). Re-deciding took 269 s (2 pages), 421 s and 406 s (4 pages each): about 110 s a Litolff page. Saves one whole gather arm.
   Holds when no switch acts inside GATHER, or only after the page loop with its state kept.
2. Keep the gathers (2.765). A change after GATHER then needs no page read. IT CANNOT COVER: a switch inside GATHER; any merge that
   changes GATHER code (the kept read is stale: the record carries its commit, so this can be refused by tool); new pages.
   `claim_order_replay` (2.632) covers changes in the page-wide pass; readers before it have no replay.
3. Switch on the detector cache in the runner (it exists since 2.189; the runner does not set it). Saves 147-167 s a page on every read
   after the first, as long as boxes, weights and crops do not move. Proven byte-identical in 2.189; not re-proved here.
4. Fewer heavy jobs at once. Today's crowd cost a third more time. Three gathers fit only if about 45 GB is really free (my estimate).
B. ENGINEERING, no output bit changes
5. Ask the far-head search once per question, and stop cutting a second window the search never looks at (the `raw` template has no line part,
   `LINE_MASK_COMPONENTS["raw"] = []`, yet its line window is resized every time). TRIED on Litolff p5 by patching the probe's own process, not the pipeline:
   CPU 1,849 -> 1,068 s (-42%); far-head reader 1,292 -> 414 s; exported file BYTE-IDENTICAL; 47,370 + 5,861 + 15,161 record rows equal except six
   rows' stopwatch/memory fields. Wall 2,133 -> 1,436 s though the second run had twice the load (29 against 14).
   Brahms p19, same patch: 2,090 questions, 692 different, 0 repeats differed; CPU 1,345 -> 1,211 s (-10%); wall 1,455 -> 1,289 s (-11%) at the same
   load; far-head reader 343 -> 190 s; file BYTE-IDENTICAL; 75,078 + 8,509 + 23,846 rows equal except the same six kinds of stopwatch field.
   Roughly 12 minutes of a Litolff p5 and 3 of a Brahms p19. Risk low: one answer kept per page, head, box, kind, spacing and staff lines.
6. After that the time is flat. The next single items are 50-140 s a page each (clef scan, notehead places, sign and beam ink, letter fills, ADJUDICATE).
C. NOT PROPOSED AS SPEED-UPS, they can change readings: the detector on the GPU (other rounding); a coarser search step; dropping the neighbour pages
   (they carry clef, key, meter, head sizes, words); a smaller picture.

## A reading that depends on the clock
`direction_text.SLOW_WIDE_BUDGET_S = 17.0` skips a slow word look once 17 s of WALL time have passed, so a busy machine can read fewer words than a quiet
one. Not seen to fire: the crowded and calm Litolff p5 files were byte-identical. Every "byte-identical" proof and every two-arm compare rests on it.

## The 14-page, both-arms check (my estimates, from the 12-31 seconds, two jobs at once, machine otherwise quiet)
- As on 12-31: 8.4 h measured.
- Gather once, re-decide the other arm: about 4.2 h.
- A change that does not touch GATHER, gathers kept: about half an hour for one arm, an hour for both.
- Gather once + cut 5: about 3.3 h. With the detector cache warm as well: about 2.8 h.
- Cut 5's share is taken as 40% on Litolff and 10% on Brahms from one page each; Litolff pages differ (p2 and p8 took half of p5's time), so the
  Litolff figure may be high.

## Proof that a cut changes nothing
Same commit, fixed hash seed, one Litolff and one Brahms page: exported file byte-identical AND record rows equal except stopwatch fields, with a planted change that
must turn it red. My trial had no planted change.

## Not measured
- Pages other than Litolff p5 and Brahms p19; a two-page slice under the profiler; an empty machine.
- Waiting on `.record-load.lock` (not held when I looked; this runner's gathers do not show it).
- Three or four gathers at once; swap's cost apart from CPU; the detector cache or cell map in this runner (full-size Litolff has no cell map: the one Litolff map is the pocket score's).
- Why Litolff's search costs nine times Brahms' per call; when the far-head reader grew.

## Already tried
2.189 detector cache (built, off in the runner). 2.191 (-17% / -8% CPU: beam ink, windows shared between templates inside one search). gather-time-1030
(memory pressure, far-head reader then the largest single reader at ~35 s a Brahms page). 2.249 pages prepared one at a time. 2.262 page-map cost. 2.632 replay from a
page-wide step. The repeated far-head question was not in any of them.

## 2.768 -- built: the head search asked once, the saved detector answers (STAGED GATHER, speed only)

CAUSE: as above (2.240 and 2.255 ask the same head again). PROCESS LESSON: the gather log still prints no seconds per reader.

**Built.** `FarHeadPage._standard_box` keeps each answer of `search_standard_box` for the page. That function is the whole search
(counter fill, template slide, oval-against-ink gate) and takes everything it reads as arguments: head box, kind, spacing, line
thickness, page head shape, the five lines and every excluded box; the raster and templates are compared by identity. The key is the
argument list. Dropped when the page's heads are filed; at most 4096 answers. Also `head_template.match_head_template` now cuts the
line-ink window only for a template that has line bands (`raw` has none). No switch.

**Controls** (`tests/test_head_box_asked_once_2768.py`, real crops of Litolff p5 and Breitkopf p19, answers made on `origin/main`):
fresh and kept answers equal main's; for each of the seven parts of the question, changing it gets its own answer; PLANTED: a key that
leaves that part out returns a wrong answer and the comparison fails, all seven. Detector cache: changed weights (other file, or
overwritten in place) and changed pixels, conf, imgsz miss (`tests/test_detector_cache.py`).

**Proof.** `landing/full.py` (all five stages), `origin/main` 1e8ed4eac against 0842592f9, one read at a time, load under 20 at each
start. Both pages: exported MusicXML, coverage and account files byte-identical; record rows equal in number and content except
`detail.ms`, `detail.seconds`, `detail.seconds_runs`, `detail.peak_rss_gb` on a few observations and `provenance.commit`, `.dirty`
(Brahms branch arm: an uncommitted `docs/running.md` edit), `.run` seconds and memory. The main arm wrote the detector cache (all miss),
the branch arm read it (all hit), so the identity covers the saved answers too.

Litolff p5: 2,014 s -> 1,034 s wall (33.6 -> 17.2 min), CPU 1,855 -> 885 s; peak RSS 5.14 -> 5.38 GB. Detector 80 s read, 4 s from
cache. Brahms p19: 1,498 s -> 1,141 s wall (25.0 -> 19.0 min), CPU 1,395 -> 1,052 s; peak RSS 6.88 -> 6.73 GB. Detector 120 s read,
4 s from cache. So without the cache the search cut alone is about 18.5 min (Litolff) and 21 min (Brahms): an estimate by adding the
detector seconds back. The Brahms main read ended with the load at 26, so its "before" may be a little high. Kept answers hold about
15 MB a page (estimate from their size); the RSS differences are within what two runs vary by.

**Why a Litolff search costs about nine times a Brahms one (not changed).** Each window is shrunk or stretched to a fixed grid of
30 px a space with OpenCV's area resize. Litolff p5's space is 30.75 px, so every window (129x71) is shrunk by about 2%, and that
fractional shrink costs 143 us a window; Brahms p19's 27.4 px space is stretched, 8 us a window (timed alone on random windows).
Litolff also slides over more positions (2,325 against 1,909). The resize was 91 s of a sampled 278 Litolff searches. Any other way of
resizing gives different last bits, so no cut was taken; changing the grid or window would change readings.

**Saved detector answers.** `--detector-cache DIR` (`docs/running.md` 2); nothing passes it by default, the landing runner included.

Not checked: pages other than these two; a multi-page slice or a held page (no head shape yet) in a real read; timing on a quiet
machine; the whole fast tier; the record of a read with the cache against one with no cache variable at all (2.189 did that).
