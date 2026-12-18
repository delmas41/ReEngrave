"""2.599 step 0: stream the rows of a few pages out of a whole-movement record (no load of the whole file).
Keeps observations / abstentions / verdicts whose subject is on one of PAGES (or `document`); drops the pooled id lists
(`considered`, `basis`, `correlated`) of verdicts -- this count reads values, reasons and details only.
usage: python3 slice_pages.py RECORD.json PAGES(2,4,6) OUT.json"""
import json, sys, ijson

rec, pages, out = sys.argv[1], {int(p) for p in sys.argv[2].split(",")}, sys.argv[3]


def keep(row):
    s = str(row.get("subject") or "")
    if s == "document":
        return True
    p = s.split("/")
    return len(p) > 1 and p[1].isdigit() and int(p[1]) in pages


res = {}
with open(rec, "rb") as f:
    for section in ("observations", "abstentions", "verdicts"):
        f.seek(0)
        rows = []
        for row in ijson.items(f, "record.%s.item" % section, use_float=True):
            if keep(row):
                for k in ("considered", "basis", "correlated"):
                    row.pop(k, None)
                rows.append(row)
        res[section] = rows
        print(section, len(rows), flush=True)
json.dump({"record": res}, open(out, "w"))
