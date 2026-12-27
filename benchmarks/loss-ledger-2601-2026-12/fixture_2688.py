"""ROADMAP 2.688 -- cut `tools/omr/tests/data_refusal_one_heads_ink_2_688.json.gz`: the REAL saved GATHER rows of the head boxes named below
(STAGED; full-size Litolff 12-26 night record, Brahms 12-25 record), nothing drawn.

    python3 benchmarks/loss-ledger-2601-2026-12/fixture_2688.py ROWS_DIR_LITOLFF ROWS_DIR_BRAHMS OUT.json.gz

ROWS_DIR_* hold `whole.rows.p<N>.jsonl.gz` / `read.rows.p<N>.jsonl.gz` (the note-journey's per-page rows of a saved record: one json row a line,
`_k` "o" an observation, anything else a verdict or an abstention). Kept per box: its box, the stem walk's row, its stem-end ledger ink, its
cross-ink row, its `head_ink` row or refusal; per cell: the staff space and every stem row."""
import gzip
import json
import sys

BOXES = {
    "litolff": {
        1: ["glyph/1/1/1/14/8", "glyph/1/1/1/14/2", "glyph/1/1/1/14/4", "glyph/1/0/4/7/6",
            "glyph/1/1/4/11/7", "glyph/1/1/4/11/2", "glyph/1/1/2/11/3", "glyph/1/1/2/11/1"],
        2: ["glyph/2/0/0/2/0", "glyph/2/0/0/2/2"],
        3: ["glyph/3/0/4/4/12", "glyph/3/1/8/0/16", "glyph/3/0/1/12/1", "glyph/3/0/1/12/0"],
        5: ["glyph/5/0/2/9/4", "glyph/5/0/2/9/5"],
        7: ["glyph/7/1/4/6/4", "glyph/7/1/4/6/3", "glyph/7/1/4/6/2"],
    },
    "brahms": {4: ["glyph/4/0/6/10/8", "glyph/4/0/6/10/4"]},
}
GLYPH_Q = ("glyph_box", "half_note_heads_along_stem", "stem_end_head_ledger_ink", "notehead_stem_cross_ink", "head_ink")
CELL_Q = ("cell_staff_space", "stem")


def main(lit_dir, br_dir, out):
    pat = {"litolff": lit_dir + "/whole.rows.p%d.jsonl.gz", "brahms": br_dir + "/read.rows.p%d.jsonl.gz"}
    fx = {"what": "ROADMAP 2.688 fixture: real saved GATHER rows of the named head boxes", "rows": {}}
    for plate, pages in BOXES.items():
        keep = []
        for pg, boxes in pages.items():
            cells = {"cell/" + "/".join(b.split("/")[1:5]) for b in boxes}
            with gzip.open(pat[plate] % pg, "rt") as fh:
                for line in fh:
                    r = json.loads(line)
                    s, q = r.get("subject"), r.get("quantity")
                    if s in boxes and q in GLYPH_Q and (r.get("_k") == "o" or str(r.get("id", "")).startswith("abs:") or q == "head_ink"):
                        if r.get("_k") != "o" and r.get("decider"):
                            continue                      # a verdict of a later stage is never a fixture row
                        keep.append(r)
                    elif q in CELL_Q and r.get("_k") == "o" and (s in cells or any(s.startswith(c + "/") for c in cells)):
                        keep.append(r)
        fx["rows"][plate] = keep
    with gzip.open(out, "wt") as fh:
        json.dump(fx, fh, sort_keys=True)
    print({p: len(v) for p, v in fx["rows"].items()})


if __name__ == "__main__":
    main(*sys.argv[1:4])
