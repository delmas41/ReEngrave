"""Tally judgments.py against the sampled bars: link -> bars, items; and how many wrong written events were blue (GUESSED).
usage: python3 benchmarks/note-length-census-2026-12/tally.py > benchmarks/note-length-census-2026-12/tally.txt"""
import json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from judgments import LINKS

R = pathlib.Path("out/print/note-length-census")
for plate in ("litolff", "brahms"):
    key = json.load(open(R / plate / "key.json"))
    by_bar = {k["n"]: k for k in key}
    bars, items, blue, plain, conf = collections.defaultdict(set), collections.Counter(), collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    for n, link, evs, extra, c in LINKS[plate]:
        bars[link].add(n)
        conf[link][c] += 1
        items[link] += (len(evs) if evs else 0) + extra
        for e in evs or []:
            s = by_bar[n]["seq"][e - 1]
            (blue if s.endswith("*") else plain)[link] += 1
    judged = {n for n, *_ in LINKS[plate]}
    ct = sorted(set(by_bar) - judged)
    nev = sum(len(k["seq"]) for k in key)
    nblue = sum(1 for k in key for s in k["seq"] if s.endswith("*"))
    print("== %s: 40 bars, %d written events (%d blue); bars with no link named (cannot tell): %d %s" % (plate, nev, nblue, len(ct), ct))
    print("%-11s %5s %6s   written-wrong events blue/plain   confidence" % ("link", "bars", "items"))
    for l, b in sorted(bars.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print("%-11s %5d %6d   %d/%d                          %s" % (l, len(b), items[l], blue[l], plain[l], dict(conf[l])))
    print("bars with exactly one link:", sum(1 for n in judged if len({l for m, l, *_ in LINKS[plate] if m == n}) == 1), "of", len(judged))
    # grouped families
    fam = {"beams+flags": {"BEAM", "FLAG", "FLAG_EXTRA"}, "dots": {"DOT_MISS", "DOT_EXTRA"}, "rests (missed/value)": {"REST_MISS", "REST_VAL"},
           "fake/dup": {"FAKE", "DUP"}, "missing note": {"MISSING"}, "voices": {"VOICE"}, "head fill": {"HF"}}
    print("-- by family (bars):")
    for f, ls in fam.items():
        print("  %-22s %d" % (f, len({n for n, l, *_ in LINKS[plate] if l in ls})))
    only_beam = {n for n, l, *_ in LINKS[plate] if l in {"BEAM"}}
    others = {n for n, l, *_ in LINKS[plate] if l not in {"BEAM"}}
    print("bars where BEAM is the only named link (a beam fix alone could clear):", len(only_beam - others), sorted(only_beam - others))
    print("bars where BEAM+FLAG are the only links:", len({n for n, l, *_ in LINKS[plate] if l in {'BEAM', 'FLAG', 'FLAG_EXTRA'}} - {n for n, l, *_ in LINKS[plate] if l not in {'BEAM', 'FLAG', 'FLAG_EXTRA'}}))
    print()
