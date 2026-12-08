"""Step 1 (cause): on a saved record slice, every duration verdict of a head: how the one beam count got its beams (STAGED ADJUDICATE
`beam_strokes.beam_count` via `rhythm._one_beam_count`), and the causes of the narrowed ones."""
import json, sys, collections

S, pages = sys.argv[1], set(sys.argv[2].split(","))
c = collections.Counter()
causes = collections.Counter()
outcome = collections.Counter()
for line in open(S + "/verdicts.jsonl"):
    if '"duration"' not in line:
        continue
    r = json.loads(line)
    if r.get("quantity") != "duration" or r["subject"].split("/")[1] not in pages:
        continue
    ob = (r.get("detail") or {}).get("one_beam_count")
    if not ob:
        continue
    st = ob.get("state")
    stems = ob.get("stems") or []
    if st == "silent":
        path = "silent:" + str(ob.get("why"))
    elif ob.get("stemless"):
        path = "read0:stemless"
    else:
        tags = set()
        for s in stems:
            if (s.get("two_bars") or {}).get("read") == "two":
                tags.add("two_bars")
            if s.get("thin_beam"):
                tags.add("thin_beam")
            if s.get("short_beam"):
                tags.add("short_beam")
            for k in s.get("causes") or ():
                causes[k] += 1
        n = ob.get("certain")
        path = "%s:%s%s" % (st, "0" if n == 0 else ("1+" if n else "?"), ("/" + "+".join(sorted(tags))) if tags else "/stroke_walk")
    c[path] += 1
    outcome[(r.get("outcome"), r.get("reason"), st)] += 1
print("by path:")
for k, v in c.most_common():
    print("  %5d %s" % (v, k))
print("narrowing causes (per stem):", dict(causes.most_common()))
print("beams_ambiguous verdicts:", sum(v for k, v in outcome.items() if k[1] == "beams_ambiguous"))
