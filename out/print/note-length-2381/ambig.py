"""2.381: the value_undecided heads of each probed page, by cause (duration reason + the one beam count's per-stem causes / state).
    python3 out/print/note-length-2381/ambig.py TAG [--list CAUSE]"""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
VALUE_FATES = {"duration_narrowed", "chord_value_undecided", "duration_abstained"}


def cause(h):
    d = h.get("dur") or [None, None]
    w = h.get("why") or {}
    ob = w.get("one_beam_count") or {}
    if d[1] == "beams_ambiguous":
        st = ob.get("state")
        if st == "narrowed":
            cs = sorted({c for s in ob.get("stems") or () for c in s.get("causes") or ()})
            return "beams_ambiguous/narrowed:" + "+".join(cs)
        if st == "silent":
            return "beams_ambiguous/silent:" + str(ob.get("why"))
        if st == "read":
            return "beams_ambiguous/read0_pending(no flag read)"
        return "beams_ambiguous/" + str(st)
    return "%s:%s" % (d[0], d[1])


def main(tag, want=None):
    cnt = collections.Counter()
    lists = collections.defaultdict(list)
    for f in sorted((HERE / tag).glob("*.json")):
        d = json.loads(f.read_text())
        ph = d.get("page_heads")
        if not ph:
            continue
        for c in d["value_undecided"]:
            g = [m for m in c["members"] if m in ph and ph[m]["fate"] in VALUE_FATES]
            if not g:
                continue
            k = cause(ph[g[0]])
            cnt[(d["plate"], k)] += 1
            lists[k].append((d["plate"], g[0], ph[g[0]]))
    for (p, k), n in sorted(cnt.items(), key=lambda t: -t[1]):
        print("%3d %-8s %s" % (n, p, k))
    if want:
        for p, g, h in lists.get(want, []):
            print(p, g, json.dumps(h)[:1500])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--list" else None)
