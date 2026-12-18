"""2.597 piece B, a COUNT on the saved frozen-sample files (2.593 r8, READ ONLY; not a re-run): of the bars the OFF arm's red-bar counter calls
`value_narrowed`, how many still hold a note or rest THE BAR OWNS with its length left open, and what the others are left holding.

    python3 count_b.py WORKDIR PLATE        (WORKDIR holds <plate>.off.symbols.json and <plate>.off.mini-record.json)

The mini-record carries no export fate, so the owned test here is the verdict's own: a standing duration verdict that is narrowed or abstained,
not `owned_by_another_staff` (another staff's box), not `not_a_note_mark` and whose box is not DECIDED not-a-notehead / not-a-rest (a refused box).
`red_bar_reasons._narrowed` applies the same test to the export's fates plus the verdict reason. A bar whose only loss is a chord vote
(`chord_value_undecided`: its own value decided, the chord disagrees) shows here as 'no open head' -- the export keeps it (`NARROWED_FATES`), so it is
reported apart and counted as kept in `kept_total`."""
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
dur, refused = {}, collections.defaultdict(list)
for v in iter_verdicts(W / ("%s.off.mini-record.json" % plate)):
    q = v.get("quantity")
    if q not in ("duration", "notehead_is_not_a_notehead", "rest_is_not_a_rest"):
        continue
    p = (v.get("subject") or "").split("/")
    if len(p) < 6 or p[0] != "glyph":
        continue
    k = tuple(int(x) for x in p[1:5])
    if k not in want:
        continue
    slim = {x: v.get(x) for x in ("id", "subject", "outcome", "value", "reason", "supersedes")}
    if q == "duration":
        dur.setdefault(v["subject"], []).append(slim)
    else:
        refused[v["subject"]].append(slim)


def standing(vs):
    sup = {v["supersedes"] for v in vs if v.get("supersedes")}
    live = [v for v in vs if v["id"] not in sup]
    return (live or vs)[-1]


own_open, other_only = collections.Counter(), collections.Counter()
for sub, vs in dur.items():
    st = standing(vs)
    k = tuple(int(x) for x in sub.split("/")[1:5])
    if st.get("outcome") not in ("narrowed", "abstained"):
        continue
    gone = any(r.get("outcome") == "decided" and r.get("value") is True for r in refused.get(sub, []))
    if gone or st.get("reason") in ("owned_by_another_staff", "not_a_note_mark"):
        other_only[k] += 1
    else:
        own_open[k] += 1
kept = sorted(k for k in bars if own_open[k])
dropped = sorted(k for k in bars if not own_open[k])
print("%s: value_narrowed bars %d (%s)" % (plate, len(bars), dict(collections.Counter(bars.values()))))
print("  keep the word (a note the bar owns is open): %d  by kind %s" % (len(kept), dict(collections.Counter(bars[k] for k in kept))))
print("  lose the word: %d  by kind %s" % (len(dropped), dict(collections.Counter(bars[k] for k in dropped))))
print("    of which hold only another staff's / a refused box with an open length: %d; hold no open box at all (a chord vote: the export keeps the word): %d"
      % (sum(1 for k in dropped if other_only[k]), sum(1 for k in dropped if not other_only[k])))
print("  kept_total (own open + chord-vote bars): %d" % (len(kept) + sum(1 for k in dropped if not other_only[k])))
