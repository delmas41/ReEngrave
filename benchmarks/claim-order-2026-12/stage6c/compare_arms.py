"""ROADMAP 2.378 stage 6c: OFF against ON, the saved gathered records row for row (ids of rows set aside only where the ON arm adds rows; timing stamps and env entries set aside) and the MusicXML byte for byte.
usage: compare_arms.py WORKDIR PLATE"""
import hashlib
import json
import re
import sys

w, plate = sys.argv[1], sys.argv[2]
ID = re.compile(r"\b(?:obs|abs|ver|vrd):\d+\b")


def load(arm):
    return json.load(open("%s/%s.%s.gathered.record.json" % (w, plate, arm)))["record"]


def norm(r):
    d = {k: r.get(k) for k in ("subject", "quantity", "value", "reader", "frame", "score", "detail", "reason", "note")}
    return ID.sub("#", json.dumps(d, sort_keys=True, default=str))


off, on = load("off"), load("on")
for kind in ("observations", "abstentions", "verdicts"):
    a, b = off.get(kind, []), on.get(kind, [])
    from collections import Counter
    ca, cb = Counter(norm(r) for r in a), Counter(norm(r) for r in b)
    only_off, only_on = ca - cb, cb - ca
    print(plate, kind, "OFF", len(a), "ON", len(b), "only in OFF", sum(only_off.values()), "only in ON", sum(only_on.values()))
    for label, c in (("OFF", only_off), ("ON", only_on)):
        kinds = Counter()
        for s in c:
            j = json.loads(s)
            kinds[(j["quantity"], j["reader"], (j.get("detail") or {}).get("owner"), (j.get("detail") or {}).get("unit"))] += c[s]
        for k, n in kinds.most_common(8):
            print("   only", label, n, k)
for arm in ("off", "on"):
    b = open("%s/%s.%s.musicxml" % (w, plate, arm), "rb").read()
    print(plate, arm, "musicxml", len(b), hashlib.sha256(b).hexdigest()[:12])
