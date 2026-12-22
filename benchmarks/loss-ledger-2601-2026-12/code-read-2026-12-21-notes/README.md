# Working notes of the 2026-12-21 code read (ROADMAP 2.601)

The report is `../code-read-2026-12-21.md`. These are the Fable agent's and its Sonnet helpers' own working files, copied
by the manager from the session scratchpad on 2026-12-22 so they survive a reboot (Sean: *"I want to make sure that we
don't lose any of the work the other fable agent did."*). They are inventories made by script on `origin/main` d812fee6f;
NOT verified by the manager beyond the ten path:line claims listed at the top of the report. Names are the agent's.

- **Every switch and its default** (report B8): `res.json` (flag -> ON/OFF), `F.json` (flag -> where its default is read),
  `staged.tsv` / `staged2.tsv` / `staged3.tsv` and `helpercalls.tsv` (each read site, through helper functions),
  `missing.txt`, `allnames.txt`, `readnames.txt`, scripts `census*.py`, `helpers.py`, `callsites.py`, `final*.py`.
- **Comments that state a default the code contradicts** (report B8, the 61 lines): `stale_all.json`, `stale_all2.json`
  (file, line, what the comment says, flag, the comment, what the code does), script `stale.py`.
- **Old reader still beside a new one / what each switch guards** (report B8): `sites.json`, `part3b.json`,
  `part3rows.json`, scripts `part3*.py`, `run3.py`, `big.txt`.
- **What STAGED imports from the shared and frozen readers** (report B9, B10): `imports.tsv`, `direct.txt`, `closure.txt`,
  `shared_direct.txt`, `shared_closure.txt`, scripts `imports.py`, `closure.py`, `run_shared.py`.

Not kept: the agent's local copy of this benchmark's FINDINGS. The helpers' longer inventories (the forty head-size
constants, the line-thickness measurers, the pixel constants, the box-first joins) were returned to the agent as text and
live only in the report's sections B1-B7 -- they were never files.
