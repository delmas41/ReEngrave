import json, sys
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac35652de2987738c")
from tools.omr.staged import arc_open_end as A
F = json.load(open(sys.argv[1]))
for name, m in F.items():
    notes = A.notes_of_page({int(k): v for k, v in m["strokes"].items()}, m["heads"])
    side = m["side"]
    t = m["tip_ends"]
    wit = A.witness_of_run({side: m["tip_ink"][side], "own": m["tip_ink"].get("own") or []}, notes, {"left": t[0], "right": t[1]}, m["sp"])
    home = {k for h in m["heads"] for k in h["members"] if k.startswith(m["home"])}
    pn = A.passed_note(wit[side], side, wit["keys"], home)
    r = A.decide_open_end(wit[side], wit["keys"], home, side)
    hd = A.member_of(r.get("member_keys") or (), [{"key": k} for k in sorted(home)], None) if r.get("note") else None
    print(name, "expect", m["expect"], "got", (hd or {}).get("key"), r.get("by") or r.get("refused"), "| passed", {k: pn.get(k) for k in ("note", "past_spaces", "refused", "gap_spaces")},
          "P keys", wit["keys"].get(pn.get("note")))
