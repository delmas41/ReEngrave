"""L2631 r5 STEP 4 -- BLACK OR HOLLOW FROM THE HEAD'S OWN INK (outside the pipeline).

In a musician's words (ours; his 2026-12-14/16 words on worn hollow heads): a hollow head has PAPER ENCLOSED inside it -- white with
the head's ink met straight to its left, right, above and below (the stem counts, so a ring that stops a hair short of its stem is
closed by it; a line through the ring cutting the paper in two still leaves paper); a black head has none, or only scan specks.
NEVER: a kind from the box or the record's type; a call where the enclosed paper is more than a speck but less than a slit (cannot
tell); paper that is not inside this head's own core (the white between two touching heads is nobody's hole).
The two numbers that decide, both sides shown on his heads (r5 report): black below 1 line-thickness squared of enclosed paper
(his black heads: 887 of 889 Litolff below 0.70, all 421 Brahms below 0.32); hollow from 2 (his hollow heads: 313 of 321 Litolff from
2.28, all 7 Brahms from 5.86; the 8 Litolff hollow-typed heads below 1 are black on the print -- the record's type is wrong there)."""
import numpy as np

BLACK_BELOW = 1.0
HOLLOW_FROM = 2.0


def enclosed(B, m):
    """enclosed paper inside our head's core (step A), in line-thickness squares; None where step A has no core"""
    if not m or "cores" not in m: return None
    c = m["cores"][m["i0"]]; D = m["D"]; lt = m["lt"]
    y0, y1, x0, x1 = max(0, c[0] - D), c[1] + D, max(0, c[2] - D), c[3] + D
    sub = B[y0:y1 + 1, x0:x1 + 1]
    Lh = np.maximum.accumulate(sub, axis=1); Rh = np.maximum.accumulate(sub[:, ::-1], axis=1)[:, ::-1]
    Uv = np.maximum.accumulate(sub, axis=0); Dv = np.maximum.accumulate(sub[::-1, :], axis=0)[::-1, :]
    enc = (~sub) & Lh & Rh & Uv & Dv
    return float(enc[c[0] - y0:c[1] - y0 + 1, c[2] - x0:c[3] - x0 + 1].sum()) / float(lt * lt)


def kind_of(e):
    if e is None: return None
    if e < BLACK_BELOW: return "black"
    if e >= HOLLOW_FROM: return "hollow"
    return "cannot"
