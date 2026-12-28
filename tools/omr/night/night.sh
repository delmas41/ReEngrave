#!/bin/bash
# THE NIGHT RE-GATHER (ROADMAP 2.700 puts the launcher in the repo; copied from the 12-26 night's run_night.sh / run_brahms.sh with every
# safeguard kept): the whole Beethoven 5 full-size Litolff (pdf pages 0-15) then Brahms 1 Breitkopf (0-26), THROUGH=infer, in a worktree pinned to
# ONE clean commit, under the shared replay lock, a disk watchdog, and a wait for any lane_report. Run it through wrap.sh (the heavy-job lock);
# start.sh makes the pinned worktree and launches both detached.
#
#   usage: night.sh TAG EXPECT_SHA [both|litolff|brahms]
#     TAG         e.g. 20261230-night (records are <doc>-mvt1-whole-<TAG>.record.json in library/_shared-records)
#     EXPECT_SHA  the 40-char commit the worktree $M/.claude/worktrees/overnight-<TAG> must be at, clean
#     WHICH       both (default) | litolff | brahms (a re-run of one half; summary.txt is then appended to, never replaced)
#   env: RAW (default $M/../ReEngrave-measure-raw-<TAG>/night: logs, summary.txt, night.log, free_gb.series, gather.pid, DISK_ABORT)
#        NIGHT_CASE_BOOK=0 skips the last stage.
# The last stage (only when EVERY score of the night ended ok) runs `python3 -m tools.omr.staged.case_book build-night --tag TAG`; its failure is
# logged in night.log and summary.txt and NEVER changes the night's ALLDONE line.
set -uo pipefail
TAG=${1:?tag}
EXPECT=${2:?40-char sha}
WHICH=${3:-both}
THROUGH=infer
M=${M:-/Users/seanjohnson/Desktop/ReEngrave}
WT=$M/.claude/worktrees/overnight-$TAG
RAW=${RAW:-$M/../ReEngrave-measure-raw-$TAG/night}
OUT=$M/library/_shared-records
LOCK=/private/tmp/claude-501/reengrave-replay.lock
LOG=$RAW
STATUS=fail
GOT_LOCK=0
WD_PID=""
GATHER_PID=""

free_gb() { df -g /Users | awk 'NR==2{print $4}'; }
say() { echo "$(date -u +%FT%TZ) $*" >> "$RAW/night.log"; }

finish() {
  [ -n "$WD_PID" ] && kill "$WD_PID" 2>/dev/null
  [ -n "$GATHER_PID" ] && kill -0 "$GATHER_PID" 2>/dev/null && kill "$GATHER_PID" 2>/dev/null
  if [ "$GOT_LOCK" = 1 ]; then rmdir "$LOCK" 2>/dev/null && say "released lock"; fi
  say "end free_gb=$(free_gb)"
  echo "ALLDONE $STATUS" >> "$RAW/night.log"
}
trap finish EXIT
trap 'STATUS=signal; exit 1' INT TERM HUP

[ ${#EXPECT} = 40 ] || { echo "need the full 40-char sha" >&2; exit 2; }
mkdir -p "$RAW"
say "start script tag $TAG which $WHICH free_gb=$(free_gb)"
mkdir -p "$OUT"
# summary.txt and logs live in $RAW; the library path compare expects is a symlink to it
[ -e "$OUT/overnight-$TAG" ] || ln -sfn "$RAW" "$OUT/overnight-$TAG"

# ---- wait for the lock and for any lane_report (small page reads of one live lane may run beside it) ----
while :; do
  if [ -e "$LOCK" ]; then sleep 60; continue; fi
  if pgrep -f 'tools\.omr\.staged\.lane_report' > /dev/null; then sleep 60; continue; fi
  if mkdir "$LOCK" 2>/dev/null; then
    GOT_LOCK=1
    sleep 20
    if pgrep -f 'tools\.omr\.staged\.lane_report' > /dev/null; then
      rmdir "$LOCK" 2>/dev/null; GOT_LOCK=0; say "another run appeared after mkdir; released, retrying"; sleep 60; continue
    fi
    break
  fi
  sleep 30
done
say "lock taken free_gb=$(free_gb)"

if [ "$(free_gb)" -lt 70 ]; then STATUS=disk; say "under 70 GB free at start"; exit 1; fi
cd "$WT" || { STATUS=nowt; exit 2; }
HEADC=$(git rev-parse HEAD)
if [ "$HEADC" != "$EXPECT" ] || [ -n "$(git status --porcelain)" ]; then
  STATUS=tree; say "worktree is not the clean pinned commit: HEAD $HEADC"; exit 2
fi
export OMR_SURYA_KEEP_ALIVE=0 OMRNED_PYTHON=$M/.venv-omrned/bin/python
if [ "$WHICH" = both ]; then
  echo "ref origin/main commit $HEADC through $THROUGH start $(date -u +%FT%TZ)" > "$LOG/summary.txt"
else
  echo "$WHICH RE-RUN ref origin/main commit $HEADC through $THROUGH start $(date -u +%FT%TZ)" >> "$LOG/summary.txt"
fi
T_ALL=$(date +%s)

# disk watchdog: kill the gather and flag if free space falls under 10 GB; remember the minimum
( while :; do
    f=$(free_gb); echo "$f" >> "$RAW/free_gb.series"
    if [ "$f" -lt 10 ]; then touch "$RAW/DISK_ABORT"; [ -s "$RAW/gather.pid" ] && kill -TERM "$(cat "$RAW/gather.pid")" 2>/dev/null; break; fi
    sleep 60
  done ) &
WD_PID=$!

run() {  # id pdf pages
  local t0=$(date +%s) rc
  python3 -m tools.omr.staged "$2" --pages "$3" --weights auto --through "$THROUGH" \
    --out "$OUT/$1-mvt1-whole-$TAG.record.json" > "$LOG/$1.log" 2>&1 &
  GATHER_PID=$!
  echo "$GATHER_PID" > "$RAW/gather.pid"
  wait "$GATHER_PID"; rc=$?
  GATHER_PID=""
  [ -e "$RAW/DISK_ABORT" ] && { echo "$1 pages $3 exit $rc wall $(( ($(date +%s)-t0)/60 )) min (DISK ABORT)" >> "$LOG/summary.txt"; return 9; }
  grep -q "'duration':" "$LOG/$1.log" || rc=3
  echo "$1 pages $3 exit $rc wall $(( ($(date +%s)-t0)/60 )) min" >> "$LOG/summary.txt"
  # per-movement cleanup: keep records and logs; drop any stray temp files beside the record
  rm -rf "$OUT"/.tmp-"$1"-* 2>/dev/null
  say "$1 done rc=$rc free_gb=$(free_gb)"
  return $rc
}

RC=0
DOCS=""
if [ "$WHICH" = both ] || [ "$WHICH" = litolff ]; then
  DOCS="$DOCS beethoven5-litolff-fullsize"
  run beethoven5-litolff-fullsize $M/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf 0-15 || { r=$?; [ $r = 9 ] && { STATUS=disk; exit 1; }; RC=$r; }
  [ -e "$RAW/DISK_ABORT" ] && { STATUS=disk; exit 1; }
fi
if [ "$WHICH" = both ] || [ "$WHICH" = brahms ]; then
  DOCS="$DOCS brahms1-breitkopf"
  run brahms1-breitkopf $M/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf 0-26 || { r=$?; [ $r = 9 ] && { STATUS=disk; exit 1; }; RC=$r; }
  [ -e "$RAW/DISK_ABORT" ] && { STATUS=disk; exit 1; }
fi

for f in $DOCS; do
  echo "== $f" >> "$LOG/summary.txt"
  grep -E "held|refus|unaccounted|written|DECIDED|NARROWED|ABSTAINED|abstained" "$LOG/$f.log" | tail -25 >> "$LOG/summary.txt"
done
echo "done $(date -u +%FT%TZ) total_wall_min $(( ($(date +%s)-T_ALL)/60 ))" >> "$LOG/summary.txt"
STATUS=ok; [ "$RC" != 0 ] && STATUS="rc$RC"

# ---- last stage (2.700): the case book from this night's records, only when every score ended ok and both records exist. Its outcome is
# logged and never changes STATUS: a failed case-book build must not turn a good night into a failed one. ----
if [ "$STATUS" = ok ] && [ "${NIGHT_CASE_BOOK:-1}" != 0 ]; then
  if [ -s "$OUT/beethoven5-litolff-fullsize-mvt1-whole-$TAG.record.json" ] && [ -s "$OUT/brahms1-breitkopf-mvt1-whole-$TAG.record.json" ]; then
    say "case book build-night start free_gb=$(free_gb)"
    ( for v in $(env | grep '^OMR_' | cut -d= -f1); do unset "$v"; done
      export OMR_SURYA_KEEP_ALIVE=0 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 PYTHONPATH=$WT
      python3 -m tools.omr.staged.case_book build-night --tag "$TAG" --jobs 2 > "$LOG/case_book.log" 2>&1 )
    CB_RC=$?
    echo "case book build-night exit $CB_RC: $(tail -1 "$LOG/case_book.log" | cut -c1-300)" >> "$LOG/summary.txt"
    say "case book build-night exit $CB_RC (a failure here does not change ALLDONE)"
  else
    echo "case book build-night skipped: a record is missing (a re-run of one half)" >> "$LOG/summary.txt"; say "case book skipped: record missing"
  fi
fi
exit 0
