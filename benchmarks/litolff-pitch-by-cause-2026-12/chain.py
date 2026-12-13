"""ROADMAP 2.454 -- the verdict chain of written glyphs: every observation and verdict on the glyph (and its staff's clef).
    python3 benchmarks/litolff-pitch-by-cause-2026-12/chain.py RECORD.json glyph/2/1/9/14/2 [...]"""
import json
import sys

QS = ("notehead_staff_position", "notehead_position", "pitch", "accidental", "glyph_owner", "notehead_is_not_a_notehead",
      "glyph_class", "ledger", "notehead_fill")


def main():
    r = json.load(open(sys.argv[1]))
    want = set(sys.argv[2:])
    for kind in ("observations", "verdicts", "abstentions"):
        for x in r[kind]:
            s = x.get("subject")
            if s in want:
                d = dict(x.get("detail") or {})
                d = {k: v for k, v in d.items() if not isinstance(v, (list, dict)) or len(json.dumps(v)) < 200}
                print(s, kind[:3], x.get("quantity"), x.get("outcome", ""), json.dumps(x.get("value"))[:80],
                      x.get("decider") or x.get("reader"), x.get("reason", ""), json.dumps(d)[:600])


if __name__ == "__main__":
    main()
