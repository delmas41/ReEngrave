import sys, json, random, collections
plate = sys.argv[1]
d = json.load(open(f"/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-reengrave-manager-20261124-12f953/35f75218-68a4-4d67-aae9-7c7cdda49059/scratchpad/work/{plate}.lost.json"))
rows = d["rows"]


def vr(key, q):
    return [r for s, r in rows.get(key, []) if s == "verdicts" and r.get("quantity") == q]


def ab(key, q=None):
    return [r for s, r in rows.get(key, []) if s == "abstentions" and (q is None or r.get("quantity") == q)]


def sub(cause, members):
    """sub-cause string: exporter fate + deciding reader/reason."""
    ms = members
    fates = sorted(set(str(m["fate"]) for m in ms))
    key = ms[0]["key"]
    # pick the member whose fate names the cause
    pick = ms[0]
    for m in ms:
        if str(m["fate"]) not in ("owned_by_another_staff", "written", "None"):
            pick = m
            break
    key = pick["key"]
    f = str(pick["fate"])
    out = [f]
    if cause == "value_undecided":
        dv = vr(key, "duration")
        if dv:
            v = dv[0]
            out.append("duration:%s/%s" % (v["outcome"], v["reason"]))
            c = v.get("candidates") or []
            out.append("ncand=%d" % len(c))
        else:
            out.append("no duration verdict")
    elif cause == "no_pitch":
        pv = vr(key, "notehead_position")
        out.append("position:%s" % ("/".join("%s/%s" % (v["outcome"], v["reason"]) for v in pv) or "none"))
        a = ab(key, "far_head_ledger_position")
        if a:
            out.append("ledger:%s" % a[0].get("detail", {}).get("ledger_reason"))
    elif cause in ("too_narrow", "clipped"):
        nv = vr(key, "notehead_is_not_a_notehead")
        out.append("not_note:%s" % ("/".join("%s/%s" % (v["outcome"], v["reason"]) for v in nv) or "none"))
    elif cause == "other":
        nv = vr(key, "notehead_is_not_a_notehead")
        out.append("not_note:%s" % ("/".join("%s/%s" % (v["outcome"], v["reason"]) for v in nv) or "none"))
    elif cause == "dropped_at_render":
        out.append("owned" if any(str(m["fate"]) == "owned_by_another_staff" for m in ms) else "own")
    elif cause == "owned_no_twin":
        gv = vr(key, "glyph_owner")
        out.append("glyph_owner:%s" % ("/".join("%s/%s" % (v["outcome"], v["reason"]) for v in gv) or "none"))
    return " | ".join(out)


if __name__ == "__main__":
    for cause, cl in d["lost"].items():
        rnd = random.Random("lost-notes-rank-1202-" + plate + "-" + cause)
        idx = list(range(len(cl)))
        samp = idx if len(cl) <= 30 else rnd.sample(idx, 30)
        c_all = collections.Counter(sub(cause, cl[i]) for i in idx)
        c_s = collections.Counter(sub(cause, cl[i]) for i in samp)
        print("==", plate, cause, "n=%d sample=%d" % (len(cl), len(samp)))
        for k, v in c_s.most_common(8):
            print("   sample %2d  (all %3d)  %s" % (v, c_all[k], k))
