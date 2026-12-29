#!/bin/bash
# all.sh ARM SW : litolff two at a time, then brahms one at a time
L=/private/tmp/claude-501/s/939606582134/scratchpad/l2719
export arm=$1 sw=$2 L
if [ "$3" != bra ]; then printf '%s\n' 8 1 2 3 5 7 9 | xargs -P 2 -n 1 bash -c '$L/one.sh $arm "$sw" lit:$0'; fi
if [ "$3" != lit ]; then for p in ${4:-4 1 5 14 19 25}; do $L/one.sh $arm "$sw" bra:$p; done; fi
echo ALLDONE $arm
