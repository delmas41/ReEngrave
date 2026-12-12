"""ROADMAP 2.437: cut a real-pixel test fixture from a saved night slice -- every GATHER row of the named cells, their staff, system,
page and the document (no verdicts: the test re-decides them). Usage:
    python3 benchmarks/value-marks-joined-2026-12/make_fixture.py SLICE_DIR OUT.json.gz CELL [CELL ...]   # CELL = page/system/staff/cell
"""
import gzip, json, re, sys

_ID = re.compile(r'"((?:obs|abs|vrd):\d+)"')


def keep(subject, cells):
    s = subject or ""
    for c in cells:
        pg, sy, st, _ce = c.split("/")
        if s in ("page/%s" % pg, "system/%s/%s" % (pg, sy), "staff/%s/%s/%s" % (pg, sy, st)) \
                or s == "cell/" + c or s.startswith("cell/%s/" % c) or s.startswith("glyph/%s/" % c):
            return True
    return not s or s.startswith("document")


def main(argv):
    slice_dir, out, cells = argv[0], argv[1], argv[2:]
    rows = {"observations": [], "abstentions": [], "verdicts": []}
    for kind in ("observations", "abstentions"):
        with open("%s/%s.jsonl" % (slice_dir, kind)) as fh:
            for line in fh:
                o = json.loads(line)
                if keep(o.get("subject"), cells):
                    rows[kind].append(o)
    # A page-wide row (a claim, a mark) that names a row of a cell left out would dangle on replay: leave it out too, until none does.
    while True:
        kept = {o["id"] for k in ("observations", "abstentions") for o in rows[k]}
        before = sum(len(v) for v in rows.values())
        for k in ("observations", "abstentions"):
            rows[k] = [o for o in rows[k]
                       if all(i in kept or i == o["id"] for i in _ID.findall(json.dumps({x: y for x, y in o.items() if x != "id"})))]
        if sum(len(v) for v in rows.values()) == before:
            break
    with gzip.open(out, "wt") as fh:
        json.dump(rows, fh)
    print(out, {k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(sys.argv[1:])
