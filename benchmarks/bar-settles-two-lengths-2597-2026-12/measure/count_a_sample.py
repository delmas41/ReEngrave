"""2.597 piece A, an UPPER-BOUND COUNT on the saved frozen-sample files (2.593 r8 OFF arm, READ ONLY; NOT a re-run, no gather).

    python3 count_a_sample.py WORKDIR PLATE        (WORKDIR holds <plate>.off.mini-record.json and <plate>.off.symbols.json)

The mini-record holds only the judged quantities (duration, the two not-a-notehead / rest verdicts, arcs): no meter, event grouping, voices or stem
verdict. So this counts the notes that pass the rule's STRUCTURAL guards -- exactly one narrowed non-rest standing note in its bar (a chord of narrowed
heads counts once per head), exactly two lengths of equal dots, every other standing duration of the bar decided and not an INFER / reconcile value, no
box of the bar refused for a real reason, no element abstained -- and CANNOT test the guards that need the log (meter from the print, tuplet, one
voice, the fill itself). The number is therefore the most the rule could settle on the sample, never what it would. Each note is split by the lengths
it holds ({quarter, eighth}: the stemless widening's candidates) and by the page's red-bar kind."""
import collections, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.judged import iter_verdicts
from tools.omr.staged.export import _NOT_A_GAP_REASONS
from tools.omr.staged.red_bar_reasons import _is_piece

W, plate = pathlib.Path(sys.argv[1]), sys.argv[2]
dur, ref = collections.defaultdict(list), collections.defaultdict(list)
for v in iter_verdicts(W / ("%s.off.mini-record.json" % plate)):
    q = v.get("quantity")
    if q not in ("duration", "notehead_is_not_a_notehead", "rest_is_not_a_rest"):
        continue
    p = (v.get("subject") or "").split("/")
    if len(p) < 6 or p[0] != "glyph":
        continue
    (dur if q == "duration" else ref)[v["subject"]].append(v)


def standing(vs):
    sup = {v["supersedes"] for v in vs if v.get("supersedes")}
    live = [v for v in vs if v["id"] not in sup]
    return (live or vs)[-1]


def gone(sub):
    return any(r.get("outcome") == "decided" and r.get("value") is True for r in ref.get(sub, []))


def real_refusal(sub):
    for r in ref.get(sub, []):
        if r.get("outcome") == "decided" and r.get("value") is True:
            pre = "not_a_rest:" if r["quantity"] == "rest_is_not_a_rest" else "not_a_notehead:"
            reason = str(r.get("reason"))
            if pre + reason not in _NOT_A_GAP_REASONS and not _is_piece(reason) and not reason.startswith("owned_by"):
                return True
    return False


bars = collections.defaultdict(list)
for sub in set(dur) | set(ref):
    bars[tuple(sub.split("/")[1:5])].append(sub)
out = collections.Counter()
examples = []
for k, subs in bars.items():
    if any(real_refusal(s) for s in subs):
        continue
    live = []
    for s in subs:
        if s in dur and not gone(s) and (standing(dur[s]).get("reason") != "owned_by_another_staff"):
            live.append(standing(dur[s]))
    if not live or any(v["outcome"] not in ("decided", "narrowed") for v in live):
        continue
    nar = [v for v in live if v["outcome"] == "narrowed"]
    if not nar:
        continue
    isrest = lambda v: any(isinstance(c.get("value"), dict) and (c["value"] or {}).get("is_rest") for c in v.get("candidates") or [])
    if any(isrest(v) for v in nar):
        continue
    others = [v for v in live if v["outcome"] == "decided"]
    if any(str(v.get("decider") or "").startswith(("infer:", "reconcile_duration")) for v in others):
        continue
    sets = set()
    for v in nar:
        vals = [c["value"] for c in v.get("candidates") or [] if isinstance(c.get("value"), dict)]
        sets.add(tuple(sorted((float(x.get("beats") or 0), int(x.get("dots") or 0)) for x in vals)))
    if len(sets) != 1:
        continue
    cs = next(iter(sets))
    lens = sorted({b for b, d in cs})
    if len(lens) != 2 or len({d for b, d in cs}) != 1 or len(cs) != 2:
        continue
    # one event only: heads of one chord are narrowed together, two separate narrowed notes are two unread notes (declined)
    if len(nar) > 1 and len({tuple(sorted(c["value"].get("beats") for c in v["candidates"])) for v in nar}) == 1:
        pass
    out[("quarter|eighth" if lens == [0.5, 1.0] and cs[0][1] == 0 else "other two lengths", "narrowed heads in bar: %d" % min(len(nar), 3))] += len(nar)
    if len(examples) < 5:
        examples.append((k, len(nar), lens))
print("%s: narrowed notes in bars passing the structural guards: %d, by lengths held:" % (plate, sum(out.values())))
for k, n in sorted(out.items()):
    print("  %5d  %s | %s" % (n, k[0], k[1]))
print("  (an UPPER BOUND: meter, tuplet, one voice, event grouping, the stem reader and the fill itself are not in this file)")
