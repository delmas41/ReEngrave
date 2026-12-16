"""ROADMAP 2.560 control: the census's bar states against Sean's bar truth (Litolff p2, p3), matched by PLACE.

    python3 truth_control.py EXTRACT.pkl CENSUS.json [OUT.json] [--edition imslp984073 | imslp317803]

Per answered bar: the census state; Sean's events (voices, durations); the record's live events with their decided beats.
Says per bar which of these the truth shows: a printed event the record has no live box for ('missing'), a record event
the print does not have ('extra'), the same number of events with a value that differs ('value'), or nothing wrong.
The comparison is by duration multiset (chords count once; Sean's voices flattened), so it is a coarse control: it can
tell 'a head or rest never boxed' from 'a value read wrong', not which note."""
import collections
import json
import pathlib
import pickle
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.bar_truth import parse_bar  # noqa: E402


def main(pkl, census, edition="imslp984073"):
    C = json.load(open(census))
    rows = {b["cell"]: b for b in C["bars"]}
    D = pickle.load(open(pkl, "rb"))
    K = D["kept"]
    sup = {r.get("supersedes") for r in K["duration"] if r.get("supersedes")}
    dur = {r["subject"]: r for r in K["duration"] if r["_k"] == "v" and r["id"] not in sup}
    nn = {r["subject"]: r for r in K["notehead_is_not_a_notehead"]}
    rr = {r["subject"]: r for r in K["rest_is_not_a_rest"]}
    ev = {r["subject"]: r for r in K["event"]}
    out = []
    for f in sorted((ROOT / "data" / "hand-truth" / "bars" / edition).glob("*.json")):
        T = json.load(open(f))
        page = int(T["pdf_page_index"])
        for b in T["bars"]:
            pl = b["place"]
            cell = "cell/%d/%d/%d/%d" % (page, pl["system"], pl["staff"], pl["cell"])
            row = rows.get(cell)
            try:
                voices = parse_bar(b["events"])
            except Exception as e:  # noqa: BLE001
                out.append({"cell": cell, "error": str(e)})
                continue
            truth = []
            whole = False
            for v in voices:
                for e in v:
                    if e.get("whole"):
                        whole = True
                    elif not e.get("hidden"):
                        truth.append(round(e["dur_q"], 3))
            rec = []
            refused_n = 0
            e_ = ev.get(cell)
            if e_:
                p = cell.split("/")[1:]
                for e in e_["value"]["events"]:
                    bs = []
                    for g in e["glyphs"]:
                        s = "glyph/" + "/".join(p) + "/%d" % g
                        ref = (nn.get(s) or rr.get(s) or {})
                        if ref.get("outcome") == "decided" and ref.get("value") is True:
                            refused_n += 1
                            continue
                        d = dur.get(s)
                        if d and d["outcome"] != "decided" and d.get("reason") in ("owned_by_another_staff", "not_a_note_mark"):
                            continue
                        bs.append(round(float(d["value"]["beats"]), 3) if d and d["outcome"] == "decided" else None)
                    if bs:
                        rec.append(bs[0] if len(set(bs)) == 1 else max([x for x in bs if x is not None] or [None]))
            rec += [round(float(x), 3) for x in (row or {}).get("extra_rests") or [] if x]
            if whole:
                verdict = "whole_bar_rest" if len(rec) <= 1 else "whole_rest_and_more"
            else:
                ct, cr = collections.Counter(truth), collections.Counter(x for x in rec if x is not None)
                missing = ct - cr
                extra = cr - ct
                if not missing and not extra and None not in rec:
                    verdict = "same"
                elif len(rec) < len(truth):
                    verdict = "missing"
                elif len(rec) > len(truth):
                    verdict = "extra"
                else:
                    verdict = "value"
            out.append({"cell": cell, "bar": pl.get("bar"), "staff": pl.get("staff_name"), "state": (row or {}).get("state"),
                        "truth": b["events"], "truth_q": truth, "rec_q": rec, "refused_in_bar": refused_n, "verdict": verdict})
    c = collections.Counter((o.get("state"), o.get("verdict")) for o in out)
    print("answered bars: %d" % len(out))
    for k, n in sorted(c.items(), key=lambda kv: (str(kv[0][0]), -kv[1])):
        print("  census %-18s truth says %-20s %3d" % (str(k[0]), str(k[1]), n))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    ed = "imslp984073"
    if "--edition" in a:
        i = a.index("--edition")
        ed = a[i + 1]
        del a[i:i + 2]
    res = main(a[0], a[1], ed)
    if len(a) > 2:
        json.dump(res, open(a[2], "w"), indent=0, default=str)
