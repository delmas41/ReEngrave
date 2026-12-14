"""ROADMAP 2.476 (read-only census): pull per-page facts out of the 20261213-night lane-report slices into one small pickle per plate.
    python3 benchmarks/ink-joined-to-a-barline-2026-12/extract.py OUTDIR
Reads only `library/_shared-records/lane-report-slices-20261213-night/*` (saved gather, nothing re-run)."""
import json, sys, pickle, collections, pathlib, re

SL = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261213-night")
# slice dirs by plate and the pages each holds (stamp.json); a page is read from the first slice that holds it
WANT = {"litolff": [1, 2, 3, 4, 6, 8, 9, 10, 11, 16], "brahms": [0, 1, 4, 5, 8, 12, 14, 19, 25]}
Q = {"glyph_box", "staff_lines", "staff_spacing", "staff_extent", "claimed_area", "barline_column_fit", "page_mark", "page_mark_owner",
     "accidental_staff_position", "page_stroke", "mark_group", "notehead_class", "rest", "aug_dot"}


def page_of(subject):
    m = re.match(r"(?:glyph|staff|cell|system|page)/(\d+)", subject or "")
    return int(m.group(1)) if m else None


def slices(plate):
    out = []
    for d in sorted((SL / f"{plate}-keyed").iterdir()):
        st = json.load(open(d / "stamp.json"))
        out.append((d, st["pages"]))
    return out


def main(outdir):
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    for plate, pages in WANT.items():
        got = {}
        for d, have in slices(plate):
            take = [p for p in pages if p in have and p not in got]
            if not take:
                continue
            rows = collections.defaultdict(list)
            for fn in ("observations.jsonl", "verdicts.jsonl", "abstentions.jsonl"):
                for line in open(d / fn):
                    r = json.loads(line)
                    if fn == "observations.jsonl" and r["quantity"] not in Q:
                        continue
                    p = page_of(r.get("subject"))
                    if p in take:
                        # verdict rows are big (considered pools): keep what a census reads
                        if fn != "observations.jsonl":
                            r = {k: r.get(k) for k in ("id", "subject", "quantity", "outcome", "value", "decider", "reason", "candidates")}
                            r["file"] = fn
                        rows[p].append(r)
            for p in take:
                got[p] = rows[p]
        pickle.dump(got, open(out / f"{plate}.rows.pkl", "wb"))
        print(plate, {p: len(v) for p, v in got.items()})


if __name__ == "__main__":
    main(sys.argv[1])
