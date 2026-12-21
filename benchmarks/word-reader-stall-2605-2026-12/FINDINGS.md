# ROADMAP 2.605 -- a word crop the reader never answered is "not read", never "nothing there"

Sean, 2026-12-20: *"Fix the word reader."* (told that a stalled word crop in the full re-gather 20261220-night left a Brahms p1
staff without its name and eight Violin bars empty and red).

## Round 1 (2026-12-20 afternoon; Opus; a trace only -- stopped under the brief's stop rule, nothing built; the lane's findings from the night's files, the clean read of the same code and a stub-server probe outside the pipeline, `scratchpad/l2605/deadserver_probe.py`)
- THE MANAGER'S BRIEF HAD THE WRONG CAUSE. The lost bars do not come from the one abandoned crop. On pages 1 and 4 of the night's
  Brahms read EVERY staff name from the word reader (Surya) is missing; every other page read normally. The fallback reader
  (Tesseract) then named the staves badly ("2.Violl}", "« (Es)", "Vel."), the short system 1/1 could not match its staves to
  parts, and First Violin and the two Horns were held out: Violin bars 15-22 and the Horn bars. All 19 extra unnamed staves are
  on pages 1 (11) and 4 (8); nothing carried to later pages.
- CAUSE: ONE WORD-READER SERVER IS SHARED BY EVERY RUN ON THE MACHINE, AND THE RUN THAT STARTED IT STOPS IT WHEN IT EXITS. Every
  Surya worker attaches to the server named in `~/.cache/datalab/surya/llamacpp_server.json`. Lane 2.603 round 2's small page
  reads ran beside the night; they ended at 03:44:09 and 04:12:57, inside the night's page 1 window (03:36-03:49) and page 4
  window (04:10-04:26). With the server gone, Surya's client swallows each failed request and returns an empty block list with
  NO error flag; our worker (`_surya_worker._lines_with_boxes`) hands that on as "no text"; the label cascade takes it as
  "Surya read nothing" and falls to Tesseract. That is "cannot tell" turned into an answer (rule 8), three layers deep. The
  20-second stall in the log is the same event seen later: one word crop's retries against the dead server outlasted the guard,
  which restarted worker and server -- after which the page read normally.
- What the logs cannot tell: which run started each server (the server log has no clock); the failed-request warnings (the
  worker's error output is captured and never read); how many word crops on those pages also read empty before the stall.
- PROCESS LESSONS: (1) a reader that fails without saying so looks like a blank page -- a failed request must be told apart
  from an empty answer at the first layer that can see it; (2) "one large read plus small page reads beside it" (CLAUDE.md §6)
  has been letting any small read's exit cut the word reader out from under the large one -- some of the "OCR timeout" noise we
  were told not to chase is this; (3) the manager wrote the cause into the brief from a log line; the lane's stop rule is what
  caught it.
- UNTIL THE FIX LANDS (the manager's rule, OURS): one word-reader user at a time. No page read is started beside a landing read,
  a baseline or a re-gather; a read already beside one is paused, not ended (done today for Probe AF's read beside the 2.603
  landing read: paused 15:25, resumed by a guard when the landing read's gather is over).
- ROUND 2 (the fix): the worker reports a failed request as UNREAD and asks again on a fresh server; a run owns its own server
  and never stops one it did not start; the label cascade never falls to the second reader because the first was unreachable;
  unread crops are counted in the run's summary.

## Round 2 (2026-12-20 afternoon and evening; Opus; `origin/lane-2.605` 7d24cf557, two commits; shared readers `_surya_worker.py`, `staff_labels_surya.py`, the label read in `contextual._read_labels_for_page`, `staged/run_meter.py`; no new switch; proof = Brahms p1 read three ways, files in the manager's scratchpad `l2605r2/`, compared by the manager): a run owns its own reader; a failed read is unread, asked again, never handed on as "no text"
- CAUSE, confirmed and widened: round 1's shared server, plus two more ways in found in the code -- the old session teardown
  stopped any shared-server pid that had changed (another run's server), and the worker's error output went to a pipe nobody
  read (a full pipe blocks the worker and looks like a stalled read). PROCESS LESSON: a reader that fails without saying so
  looks exactly like a blank margin; "no text" and "no answer" are two different facts and travel as two.
- BUILT: (1) a request the reader marks failed, or a server failing its health check, makes the crop UNREAD (a blank crop on a
  live server is still an empty answer); (2) an unread crop is asked once more on a fresh worker and server; (3) still unread
  is `UnreadText` / `UnreadLabels` / `SuryaUnread` and Tesseract never fills a staff the reader could not read; (4) each worker
  has its own state folder and server, and the stop names only that server (the shared state file is left to keep-alive);
  (5) `run_meter` counts unread crops per page and kind into the run summary, and the page record carries a "reader
  unavailable" row. Controls each fail on the old code (`test_surya_unread_2605.py`). Lane's fast tier 14,113 passed; check 246.
- PROOF (manager's own compare against the shared reading of e56c4c8ce, Brahms p1): the NORMAL read and the read with its
  server stopped at the page's label read (asked again, read) are both identical in the written file and in every symbol
  (only the run's fingerprint and timings differ); the outage cost 28 s. The normal read ran beside a second read of the same
  lane, each on its own server -- two runs at once, neither harmed. With the second ask ALSO failing: 27 staves reported
  unread, the summary says so, nothing is invented and nothing is taken from Tesseract -- five staves of the page's short
  system (bars 15-22) are held out (68 more notes not written) and one Horn part carries a placeholder name.
- LEFT (to the ledger, not this lane): a system whose labels are unread is not named from the systems around it. Held out and
  counted is the rule today (CLAUDE.md section 1, rule 8); naming it from its neighbours is a naming design change.
- Not verified: a server dying in the middle of a request; Litolff; a run killed outright leaves an empty temporary folder.
