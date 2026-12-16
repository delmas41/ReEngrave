"""ROADMAP 2.566 -- every answered bar on Sean's three pages sorted by its BEATS: right (every written note and rest stands at an onset
where his truth has a note, resp. a rest, and every one of his stands where the file has one), SLID (a written mark stands at a beat
his truth does not give a mark of its kind), or only-missing (the file lacks marks, but nothing stands at a wrong beat). For SLID
bars, the first onset where truth and file part, with what each holds there.

    python3 census.py OUT.json"""
import collections
import json
import sys

import bars as BR


def evs(voices):
    out = []
    for vi, v in enumerate(voices or []):
        for e in v:
            if e.get("hidden"):
                continue
            out.append(dict(e, vi=vi))
    return out


def kind(e):
    return "r" if e["rest"] else "n"


def status(b):
    T = evs(b["truth"])
    W = evs(b["written"])
    if b["written"] is None:
        return "no_bar", None
    tk = collections.defaultdict(set)
    for e in T:
        tk[e["t"]].add(kind(e))
    wk = collections.defaultdict(set)
    for e in W:
        wk[e["t"]].add(kind(e))
    tp = collections.defaultdict(set)
    for e in T:
        tp[e["t"]].update(e["pitches"])
    allp = {p for e in T for p in e["pitches"]}
    # a written mark at a beat his truth does not give it: no mark of its kind there, or a note none of whose pitches he prints at that
    # beat while he prints one of them at another beat of the bar
    slid = [e for e in W if kind(e) not in tk.get(e["t"], set())
            or (not e["rest"] and not (set(e["pitches"]) & tp.get(e["t"], set())) and (set(e["pitches"]) & allp))]
    missing = [e for e in T if kind(e) not in wk.get(e["t"], set())]
    holds = [e for v in (b["written"] or []) for e in v if e.get("hidden")]
    if slid:
        st = "slid"
    elif missing:
        st = "missing_only"
    else:
        st = "beats_right"
    # first onset where the two part (content: kind + pitch set + value), all voices together
    first = None
    for t in sorted(set(e["t"] for e in T) | set(e["t"] for e in W)):
        a = sorted((kind(e), tuple(sorted(e["pitches"])), "bar" if e["whole"] else str(e["dur_q"])) for e in T if e["t"] == t)
        c = sorted((kind(e), tuple(sorted(e["pitches"])), "bar" if e["whole"] else str(e["dur_q"])) for e in W if e["t"] == t)
        if a != c:
            first = dict(t=t, truth=[BR.fmt_ev(e) for e in T if e["t"] == t], written=[BR.fmt_ev(e) for e in W if e["t"] == t])
            break
    return st, dict(slid=[BR.fmt_ev(e) for e in slid], missing=[BR.fmt_ev(e) for e in missing], holds=len(holds), first=first)


def main(out):
    B = BR.load()
    rows = []
    for b in B:
        st, d = status(b)
        rows.append(dict(plate=b["plate"], page=b["page"], system=b["system"], staff=b["staff"], cell=b["cell"], bar=b["bar"], name=b["name"],
                         status=st, detail=d, red=b["red_marks"], truth=b["truth_text"]))
    c = collections.Counter((r["plate"], r["page"], r["status"]) for r in rows)
    for k in sorted(c):
        print(k, c[k])
    json.dump(rows, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
