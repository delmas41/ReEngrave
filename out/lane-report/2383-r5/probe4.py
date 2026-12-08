from tools.omr.tests.test_ink_gate_r4_2_383 import refused, Ev
from tools.omr.staged import ink_owner as IO
for g in ("glyph/4/1/1/8/1", "glyph/4/1/1/8/0"):
    on, got = refused("litolff", g)
    print(g, on, {k: v for k, v in (got or {}).items() if k != "claims"} if got else got)
ev = Ev("litolff")
for r in ev.rows_:
    if r.subject.to_key().startswith("glyph/4/1/1/8/") and r.quantity in ("glyph_strokes", "page_mark", "glyph_box"):
        print(r.subject.to_key(), r.quantity, str(r.value)[:80], str(r.detail)[:300])
