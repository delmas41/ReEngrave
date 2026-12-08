#!/bin/bash
# ROADMAP 2.389 queued measure (NOT run by the lane that wrote it). Waits for the machine lock and the overnight processes, takes the lock itself
# (atomic mkdir), reads three pages with all 2.389 flags OFF then ON, writes summary.txt, deletes its raw output, releases ONLY a lock it made.
#   2.389 (a) has no flag (a counting fix: it changes counters, not the file); (b) OMR_SLASH_NO_PAPER; (c) OMR_DOUBLE_SHARP_NEEDS_A_HEAD.
# usage: nohup bash out/print/small-faults-2389/measure.sh >/dev/null 2>&1 &     (run from the lane-2.389 worktree root)
LOCK=/private/tmp/claude-501/reengrave-replay.lock
OUT="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$OUT/../../.." && pwd)"
WORK="$OUT/raw"
MINE=0
export OMR_SURYA_KEEP_ALIVE=0
cleanup() { rm -rf "$WORK"; if [ "$MINE" = 1 ]; then rmdir "$LOCK" 2>/dev/null; fi; }
trap cleanup EXIT
while true; do
  if [ ! -d "$LOCK" ] && ! pgrep -f "run_nigh[t].sh" >/dev/null && ! pgrep -f "word-proof/ru[n].sh" >/dev/null && ! pgrep -f "run_r[6].sh" >/dev/null; then
    if mkdir "$LOCK" 2>/dev/null; then MINE=1; break; fi
  fi
  sleep 120
done
cd "$ROOT" || exit 1
mkdir -p "$WORK" tools/omr/training/data
M=/Users/seanjohnson/Desktop/ReEngrave
[ -e omr-weights ] || ln -sfn "$M/omr-weights" omr-weights
[ -e .venv-surya ] || ln -sfn "$M/.venv-surya" .venv-surya
[ -e .venv-omrned ] || ln -sfn "$M/.venv-omrned" .venv-omrned
[ -e tools/omr/training/data/weights ] || ln -sfn "$M/tools/omr/training/data/weights" tools/omr/training/data/weights
LIT=/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf
BRA=/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf
ONFLAGS="OMR_SLASH_NO_PAPER=1 OMR_DOUBLE_SHARP_NEEDS_A_HEAD=1"
one() {  # plate pdf page doc
  for arm in off on; do
    if [ $arm = on ]; then E="$ONFLAGS"; else E="OMR_SLASH_NO_PAPER=0 OMR_DOUBLE_SHARP_NEEDS_A_HEAD=0"; fi
    env $E python3 -m tools.omr.staged "$2" --pages "$3" --weights auto --out "$WORK/$1_p$3.$arm.record.json" --musicxml "$WORK/$1_p$3.$arm.musicxml" >"$WORK/$1_p$3.$arm.log" 2>&1
    python3 -m tools.omr.staged.judged score "$WORK/$1_p$3.$arm.record.json" --doc "$4" >"$WORK/$1_p$3.$arm.judged.txt" 2>&1
  done
}
one litolff "$LIT" 4 litolff
one brahms "$BRA" 23 brahms
one brahms "$BRA" 12 brahms
python3 "$OUT/summarize.py" "$WORK" > "$OUT/summary.txt" 2>&1
