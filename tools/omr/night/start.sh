#!/bin/bash
# Makes the pinned worktree for one night and launches the night detached. Manager only (Sean runs the overnight; never ask about it).
#   usage: start.sh TAG SHA40 [both|litolff|brahms]
set -euo pipefail
TAG=${1:?tag}; SHA=${2:?40-char sha}; WHICH=${3:-both}
M=${M:-/Users/seanjohnson/Desktop/ReEngrave}
RAW=${RAW:-$M/../ReEngrave-measure-raw-$TAG/night}
WT=$M/.claude/worktrees/overnight-$TAG
HERE=$(cd "$(dirname "$0")" && pwd)
[ ${#SHA} = 40 ] || { echo "need the full 40-char sha"; exit 2; }
[ -e "$WT" ] && { echo "worktree exists already: $WT"; exit 2; }
[ -e "$RAW/night.log" ] && [ "$WHICH" = both ] && { echo "night.log exists already: a night was started"; exit 2; }
git -C "$M" fetch -q origin
git -C "$M" merge-base --is-ancestor "$SHA" origin/main || { echo "sha is not on origin/main"; exit 2; }
git -C "$M" worktree add -q --detach "$WT" "$SHA"
cd "$WT"
ln -sfn $M/.venv-surya .venv-surya
ln -sfn $M/.venv-omrned .venv-omrned
ln -sfn $M/library library
ln -sfn $M/omr-weights omr-weights
mkdir -p tools/omr/training/data
ln -sfn $M/tools/omr/training/data/weights tools/omr/training/data/weights
[ -z "$(git status --porcelain)" ] || { echo "worktree not clean:"; git status --porcelain | head; exit 2; }
[ "$(git rev-parse HEAD)" = "$SHA" ] || { echo "HEAD mismatch"; exit 2; }
mkdir -p "$RAW"
cd "$RAW"
for v in $(env | grep '^OMR_' | cut -d= -f1); do unset "$v"; done
export RAW M
# a running bash reads its script as it goes: the night runs from COPIES in $RAW, so nothing that changes this checkout can change the night
cp "$HERE/night.sh" "$HERE/wrap.sh" "$RAW/"
nohup bash "$RAW/wrap.sh" "$TAG" "$SHA" "$WHICH" > "$RAW/nohup.out" 2>&1 &
echo "launched wrap pid $!"
