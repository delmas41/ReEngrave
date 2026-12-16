"""2.576 print sheets, one per group: each tile is ONE staff, its opening clef + key beside the bar, print only, a thin orange box at
the detector's box for the head asked about (the title says whose boxes). Numbers sit in the margin, off the print. KEY.txt beside."""
import json, cv2, numpy as np
SC = "/private/tmp/claude-501/s/939606582134/scratchpad"
OUT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af41aed5f437d9d58/out/print/2576-one-step-off"
rows = json.load(open(SC + "/2576/w/list27.json"))
r = json.load(open(SC + "/2576/slim_lit.json"))
cell = {o["subject"]: o["value"] for o in r["observations"] if o["quantity"] == "cell_box"}
RG = {p: cv2.cvtColor(np.load(SC + "/rgb_litolff_%d.npy" % p), cv2.COLOR_RGB2GRAY) for p in (2, 3)}
GROUPS = {
    "B_far_heads": ([6, 10, 11, 12, 18, 19, 20], "far heads beyond the staff"),
    "C_stacked_heads": ([16, 14, 13, 17, 21, 22, 23, 25, 26], "heads stacked on one stem"),
    "D_box_off_the_head": ([7, 15, 27, 8, 9, 24], "single heads and chord members"),
}
S = 3
key = ["2576 -- notes the file writes one step off his bar-by-bar answers (Litolff pp 2-3, 20261216-night file). Print only.",
       "The thin orange box on each tile is the DETECTOR's box for the head asked about (ours, not the page's). Left panel: the same",
       "staff's opening clef and key; right panel: the bar. Question for each tile: which line or space is the boxed head on?", ""]
for name, (items, title) in GROUPS.items():
    tiles = []
    key.append("== sheet %s.png (%s)" % (name, title))
    for n, i in enumerate(items, 1):
        o = rows[i - 1]; p = o["page"]; g = RG[p]; sp = o["sp"]; L = o["lines"]
        x0, y0, x1, y1 = o["page_box"]
        ya = int(min(L[0], y0) - 1.2 * sp); yb = int(max(L[-1], y1) + 1.2 * sp)
        s, st = o["glyph"].split("/")[2:4]
        c0 = cell["cell/%d/%s/%s/0" % (p, s, st)]
        op = g[ya:yb, int(c0[0]):int(c0[0] + 6.5 * sp)]
        cx = (x0 + x1) / 2; bx0 = int(cx - 5 * sp)
        bar = g[ya:yb, bx0:int(cx + 5 * sp)]
        op = cv2.cvtColor(cv2.resize(op, None, fx=S, fy=S, interpolation=cv2.INTER_NEAREST), cv2.COLOR_GRAY2BGR)
        bar = cv2.cvtColor(cv2.resize(bar, None, fx=S, fy=S, interpolation=cv2.INTER_NEAREST), cv2.COLOR_GRAY2BGR)
        cv2.rectangle(bar, (int((x0 - bx0) * S), int((y0 - ya) * S)), (int((x1 - bx0) * S), int((y1 - ya) * S)), (0, 140, 255), 2)
        margin = np.full((op.shape[0], 70, 3), 255, np.uint8)
        cv2.putText(margin, str(n), (12, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 0, 0), 3)
        gap = np.full((op.shape[0], 24, 3), 255, np.uint8)
        t = np.hstack([margin, op, gap, bar])
        tiles.append(t)
        key.append("  %d. p%d %s, beat %g (glyph %s): his bar truth %s; the file writes %s (%s)%s" % (
            n, p, o["where"], o["t"], o["glyph"], o["truth"], o["got"], o["flag"], ""))
    W = max(t.shape[1] for t in tiles)
    head = np.full((60, W, 3), 255, np.uint8)
    cv2.putText(head, "2576 %s (orange = detector box)" % title, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    body = [head]
    for t in tiles:
        body.append(np.pad(t, ((0, 16), (0, W - t.shape[1]), (0, 0)), constant_values=255))
    cv2.imwrite(OUT + "/%s.png" % name, np.vstack(body))
    key.append("")
open(OUT + "/KEY.txt", "w").write("\n".join(key) + "\n")
print("ok")
