"""2.596 r1 population B, SIZE ONLY: on the frozen sample's OFF arm (2.593's 12-17 run, files READ ONLY, machine-local), the heads behind
the bars whose red-bar reason is `value_narrowed`, by the reader that left the length open and by its candidate set. The mini-record is
STREAMED (judged.iter_verdicts), never loaded whole; only standing `duration` and `notehead_is_not_a_notehead` verdicts are kept.

    python3 pop_b.py WORKDIR PLATE > OUT.txt     (WORKDIR holds <plate>.off.symbols.json and <plate>.off.mini-record.json)

A head counts when its standing duration verdict is narrowed or abstained and it is not refused as a head; the candidate set is the
sorted tuple of candidate beats (quarters; a dotted value marked d). Chord-vote losses (own value decided, chord disagrees) are NOT seen
here: the mini-record carries no export fate, so those bars show as 'no open head'."""
import collections, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.judged import iter_verdicts

W, plate = pathlib.Path(sys.argv[1]), sys.argv[2]
sym = json.loads((W / ("%s.off.symbols.json" % plate)).read_text())
bars = {}
for kind, v in sym["red_bar_reasons"].items():
    for b in v["list"]:
        if b["reason"] == "value_narrowed":
            bars[(b["page"], b["system"], b["staff"], b["cell"])] = kind
want = set(bars)
dur, refused = {}, {}
for v in iter_verdicts(W / ("%s.off.mini-record.json" % plate)):
    q = v.get("quantity")
    if q not in ("duration", "notehead_is_not_a_notehead"):
        continue
    p = (v.get("subject") or "").split("/")
    if len(p) < 6 or p[0] != "glyph":
        continue
    k = tuple(int(x) for x in p[1:5])
    if k not in want:
        continue
    slim = {x: v.get(x) for x in ("id", "subject", "outcome", "value", "decider", "reason", "candidates", "supersedes")}
    (dur if q == "duration" else refused).setdefault(v["subject"], []).append(slim)


def standing(vs):
    sup = {v["supersedes"] for v in vs if v.get("supersedes")}
    live = [v for v in vs if v["id"] not in sup]
    return (live or vs)[-1]


def cset(v):
    out = []
    for c in v.get("candidates") or []:
        val = c.get("value") if isinstance(c.get("value"), dict) else {}
        if val.get("beats"):
            out.append("%g%s" % (val["beats"], "d" if val.get("dots") else ""))
    return "{%s}" % ",".join(sorted(set(out), key=lambda s: -float(s.rstrip("d")))) if out else "{}"


heads, by_set, by_reader, bars_with = [], collections.Counter(), collections.Counter(), collections.Counter()
rest_open = collections.Counter()
refused_open = collections.Counter()      # an open length on a box refused as a head (not a note: its duration abstains by construction)
for sub, vs in dur.items():
    st = standing(vs)
    if st.get("outcome") not in ("narrowed", "abstained"):
        continue
    if any(r.get("outcome") == "decided" and r.get("value") is True for r in refused.get(sub, [])) or st.get("reason") == "not_a_note_mark":
        refused_open[tuple(int(x) for x in sub.split("/")[1:5])] += 1
        continue
    if ((st.get("candidates") or []) and all((c.get("value") or {}).get("is_rest") for c in st["candidates"] if isinstance(c.get("value"), dict))) \
            or "rest" in str(st.get("reason") or ""):
        rest_open[tuple(int(x) for x in sub.split("/")[1:5])] += 1
        continue
    k = tuple(int(x) for x in sub.split("/")[1:5])
    heads.append((sub, st.get("outcome"), st.get("decider"), st.get("reason"), cset(st)))
    by_set[(st.get("outcome"), cset(st))] += 1
    by_reader["%s/%s" % (st.get("decider"), st.get("reason"))] += 1
    bars_with[k] += 1
print("%s: value_narrowed bars %d (%s); heads with an open length in them %d; bars holding at least one %d; bars with none (chord vote or a rest) %d"
      % (plate, len(bars), dict(collections.Counter(bars.values())), len(heads), len(bars_with), len(bars) - len(bars_with)))
print("by candidate set:")
for k, n in by_set.most_common():
    print("  %4d  %s %s" % (n, k[0], k[1]))
print("by reader/reason:")
for k, n in by_reader.most_common():
    print("  %4d  %s" % (n, k))
print("heads per bar:", dict(collections.Counter(bars_with.values())))
# a box another staff owns is abstained here by construction (`owned_by_another_staff`): it is not this bar's note, and
# red_bar_reasons' `_narrowed` test counts it all the same. The bars and heads left when those are set aside:
own = [h for h in heads if h[3] != "owned_by_another_staff"]
own_bars = collections.Counter(tuple(int(x) for x in h[0].split("/")[1:5]) for h in own)
print("WITHOUT boxes another staff owns: heads %d in %d bars; bars whose only open heads are another staff's boxes %d; bars with no open head at all %d"
      % (len(own), len(own_bars), len(bars_with) - len(own_bars), len(bars) - len(bars_with)))
print("  by candidate set:", dict(collections.Counter((h[1], h[4]) for h in own).most_common()))
print("  by reader/reason:", dict(collections.Counter("%s/%s" % (h[2], h[3]) for h in own).most_common()))
print("  by bar kind:", dict(collections.Counter(bars[k] for k in own_bars)))
none_bars = [k for k in bars if k not in bars_with]
print("bars with no open head: %d, of which hold an open-length REST %d, an open length on a box refused as a head (not a note) %d, neither %d"
      % (len(none_bars), sum(1 for k in none_bars if rest_open[k]), sum(1 for k in none_bars if refused_open[k] and not rest_open[k]),
         sum(1 for k in none_bars if not refused_open[k] and not rest_open[k])))
for h in sorted(heads):
    print("   ", *h)
