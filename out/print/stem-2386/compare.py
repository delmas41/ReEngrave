"""2.386: what changed in the exported file between two probe arms of one page (`*.all.json`: every kept head's fate and what was written).
    python3 out/print/stem-2386/compare.py OFF.all.json ON.all.json"""
import collections
import json
import sys


def w(x):
    ws = [(n.get("type"), n.get("dots"), "blue" if n.get("blue") else "plain") for n in (x.get("written") or []) if not n.get("rest")]
    return ws[0] if ws else ("unwritten:%s" % x.get("fate"),)


def main(a, b):
    A, B = json.load(open(a)), json.load(open(b))
    ch = collections.Counter()
    for g in sorted(set(A) | set(B)):
        wa, wb = w(A.get(g) or {}), w(B.get(g) or {})
        if wa != wb:
            k = "gained" if wa[0].startswith("unwritten") and not wb[0].startswith("unwritten") else \
                "lost" if wb[0].startswith("unwritten") and not wa[0].startswith("unwritten") else "changed"
            ch[k] += 1
            print(k, g, wa, "->", wb)
    print(dict(ch))


if __name__ == "__main__":
    main(*sys.argv[1:3])
