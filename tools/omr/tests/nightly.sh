#!/bin/bash
# The whole fast tier once, unattended (ROADMAP 2.771). Writes library/_nightly-suite/<date>/summary.txt.
# Its own throwaway worktree of origin/main; merges and changes nothing. Exit 0 pass, 1 failed, 2 not run.
# Knobs and the summary's shape: tools/omr/tests/nightly.py.
cd "$(dirname "$0")/../../.." || exit 2
exec python3 -m tools.omr.tests.nightly "$@"
