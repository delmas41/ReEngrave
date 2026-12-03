"""ROADMAP 2.369 r5b -- what one subject has in two gather records (OFF vs ON): every observation / verdict / abstention naming a substring.

    python3 benchmarks/hairpin-claim-2026-12/row_diff.py OFF_rec.json ON_rec.json SUBSTRING
"""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import record_io  # noqa: E402


def pick(path, sub):
    rec = record_io.load_record(path)["record"]
    out = {}
    for kind in ("observations", "abstentions", "verdicts"):
        out[kind] = [r for r in rec.get(kind) or () if sub in json.dumps(r, default=str)[:20000] and sub in str(r.get("subject"))]
    return out


if __name__ == "__main__":
    a, b = pick(sys.argv[1], sys.argv[3]), pick(sys.argv[2], sys.argv[3])
    for kind in a:
        print("==", kind, "OFF", len(a[kind]), "ON", len(b[kind]))
        for tag, rs in (("OFF", a[kind]), ("ON ", b[kind])):
            for r in rs:
                d = dict(r)
                d.pop("detail", None)
                print(" ", tag, json.dumps(d, default=str)[:420])
