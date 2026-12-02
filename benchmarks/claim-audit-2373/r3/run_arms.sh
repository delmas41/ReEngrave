#!/bin/bash
# 2.373 r3 micro test: the three arms (gate off, r2 tree on, r3 tree on) on ONE saved page at a time, all on the measure's ON gather.
# usage: run_arms.sh R2TREE PLATE:PAGE ...
R2=$1; shift
cd "$(dirname "$0")/../../.." || exit 1
export OMR_SURYA_KEEP_ALIVE=0
for pp in "$@"; do
  pl=${pp%%:*}; pg=${pp##*:}
  PYTHONPATH=. python3 benchmarks/claim-audit-2373/r3/replay_page.py arm "$pl" "$pg" off OMR_INK_OWNER_ASKED=0 OMR_SLASH_OWNS_ITS_INK=0 2>&1 | tail -1
  PYTHONPATH="$R2" python3 benchmarks/claim-audit-2373/r3/replay_page.py arm "$pl" "$pg" r2on OMR_INK_OWNER_ASKED=1 OMR_SLASH_OWNS_ITS_INK=1 2>&1 | tail -1
  PYTHONPATH=. python3 benchmarks/claim-audit-2373/r3/replay_page.py arm "$pl" "$pg" r3on OMR_INK_OWNER_ASKED=1 OMR_SLASH_OWNS_ITS_INK=1 2>&1 | tail -1
done
echo ALLDONE
