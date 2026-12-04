"""ROADMAP 2.378 stage 6c: the pairs a replay's env arm re-read, from `<arm>/<plate>.p<N>.reread.json`. usage: reread_pairs.py FILE [WORD ...]"""
import json
import sys

d = json.load(open(sys.argv[1]))
words = sys.argv[2:] or ["bracket"]
for k, v in d["pairs"].items():
    if any(w in k for w in words):
        print(k, {kk: (vv if kk != "first_differences" else vv[:2]) for kk, vv in v.items()})
