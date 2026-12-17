import json, sys, os, collections, re
W="/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac4d560fe351946b9"
sys.path.insert(0,W); os.chdir(W)
from tools.omr.staged.record_io import load_record
S="/private/tmp/claude-501/s/939606582134/scratchpad/l2591"
def load(plate, arm='off', d='base'):
    r=load_record("%s/%s/%s.%s.readj.record.json"%(S,d,plate,arm))
    return r["record"] if "record" in r else r
