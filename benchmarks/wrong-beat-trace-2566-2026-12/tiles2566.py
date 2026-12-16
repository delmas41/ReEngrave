"""ROADMAP 2.566 -- two sheets for Sean, print only (the page raster the pipeline read), one staff, the whole bar in view with the staff's
own clef and key pasted at the left, ONE thin box at the FIRST WRONG THING's own ink (tightened to the ink inside the window named in
groups.WALK), a large number. Uses lane 2.563's tile maker unchanged. KEY.txt beside them (for the manager, never drawn).

    python3 tiles2566.py OUT_DIR"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lost-note-ledger-2563-2026-12"))
sys.path.insert(0, HERE)
import groups as G  # noqa: E402
import look  # noqa: E402
import tiles as T  # noqa: E402
from ledger import ink_of, tight  # noqa: E402

EXTRA = {("litolff", 2, 0, 1, 1): [626, 560, 652, 600]}      # Oboes 18: no box drawn; the window where the opening rest's ink stands
SHEETS = [("sheetA.png", "A+E", "Is the boxed mark a rest? (yes / no; if not, what is it?)",
           [k for k in G.WALK if G.WALK[k][0] in "AE"]),
          ("sheetB.png", "B", "Which player does the boxed mark belong to: the upper, the lower, or both?",
           [k for k in G.WALK if G.WALK[k][0] == "B"])]


def main(out):
    os.makedirs(out, exist_ok=True)
    key = []
    for n, (fn, grp, q, ks) in enumerate(SHEETS, 1):
        ks = sorted(ks)
        rows = []
        for k in ks:
            win = G.WALK[k][4] or EXTRA.get(k)
            P = look.page(k[0], k[1])
            ink, ink2 = ink_of(k[0], k[1], P)
            core = tight(ink2, win) or win
            rows.append(dict(plate=k[0], page=k[1], system=k[2], staff=k[3], cell=k[4], ink_box=core))
        T.sheet(rows, fn, out, n)
        key.append("== %s  group %s (%s); question: %s" % (fn, grp, ", ".join(G.NAMES[g] for g in grp.split("+")), q))
        for i, k in enumerate(ks):
            b = [r for r in rows if (r["plate"], r["page"], r["system"], r["staff"], r["cell"]) == k][0]
            key.append("  %2d  %s p%d system %d staff %d cell %d -- group %s: %s | stage: %s | of the 33: %d | box %s" % (
                i + 1, k[0], k[1], k[2], k[3], k[4], G.WALK[k][0], G.WALK[k][1], G.WALK[k][2], G.WALK[k][3], [round(v) for v in b["ink_box"]]))
    open(os.path.join(out, "KEY.txt"), "w").write("\n".join(key) + "\n")
    print("\n".join(key))


if __name__ == "__main__":
    main(sys.argv[1])
