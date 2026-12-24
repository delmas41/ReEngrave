"""L2631 r4 STEP A, the decision: how many heads stand at this stem, from the heads' cores (c4b.py). Outside the pipeline.

In a musician's words (ours): a head is a solid oval the size of this page's own heads (a hollow head by its outline); count the
ovals stacked along the stem on its side, a merged lump by how many of this page's heads fit in its length (one head's length, and
a line-spacing more for each further head a third away). Heads at one stem touch or nearly touch (a third; a fourth just clears);
the next head of a fifth or more stands clear by most of a space.
NEVER: a count from a piece of ink smaller than any head (where thick strokes cross); a count where a lump's length falls between
two whole numbers of heads; a count where the paper to the next oval is neither clearly a near neighbour's nor clearly clear.

The numbers that DECIDE (each shown both sides on his heads in the report, d4.py):
  LO/HI  -- the part of a head-spacing a lump may run over or under a whole number of heads (cut, both sides shown)
  G1/G2  -- the paper between two ovals: under G1 the same stem's stack (a third or fourth), over G2 clear; between: cannot tell
  sizes  -- this page's own head height and width per kind, its line thickness (page facts, Q.PAGE_SIZE)"""
import os
LO = float(os.environ.get("LO", "0.48")); HI = float(os.environ.get("HI", "0.90"))
G1 = float(os.environ.get("G1", "0.40")); G2 = float(os.environ.get("G2", "1.00"))


def heads_of(m):
    """-> (n or None, why, stack[(y0, y1, k)]) """
    if "cores" not in m: return None, "cannot:" + (m.get("why") or "?"), []
    sp = m["sp"]; h1 = m["h1"]; C = m["cores"]; i0 = m["i0"]
    a = b = i0
    gap = lambda i, j: (C[j][0] - C[i][1] - 1) / sp
    if os.environ.get("R5_TOUCH", "0") == "1" and "touch" in m:
        # r5: page-facts s3 (Sean 2026-12-23, asked whether two heads on one stem standing straight above one another and touching are
        # always a third apart: "I think so. I can't imagine. 4th touching"): the stack is the ovals whose ink meets ours with no row of paper between them
        # in the head's own columns; an oval with paper between is another note, never counted into ours. NEVER a distance.
        T_ = m["touch"]
        while a - 1 >= 0 and T_[a - 1][0] == 0: a -= 1
        while b + 1 < len(C) and T_[b][0] == 0: b += 1
    else:
        while a - 1 >= 0 and gap(a - 1, a) < G1: a -= 1
        while b + 1 < len(C) and gap(b, b + 1) < G1: b += 1
        for g in ([gap(a - 1, a)] if a - 1 >= 0 else []) + ([gap(b, b + 1)] if b + 1 < len(C) else []):
            if g < G2: return None, "cannot:the_next_oval_neither_near_nor_clear", []
    tot = 0; st = []
    for c in C[a:b + 1]:
        h = (c[1] - c[0] + 1 - h1) / sp
        fr = h - (h // 1)
        if LO < fr < HI: return None, "cannot:a_lump_between_whole_heads", []
        k = max(1, 1 + int(round(h)))
        tot += k; st.append((c[0], c[1], k))
    return tot, "count", st
