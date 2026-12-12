"""Arc ends (page_arcs) that stop ON a staff line, and whether the print shows ink running on from there inside the line (excess over the line <= 1 px) or beyond it."""
import json, numpy as np, collections
import linemodel as M
for pl, p in (('litolff', 4), ('litolff', 10), ('brahms', 4), ('brahms', 5)):
    raw, er, ca, geo, mods = M.page_models(pl, p)
    m = json.load(open(M.D + f"marks_{pl}_{p}.json")); sp = geo["sp"]
    C = collections.Counter(); ex = []
    for a in m["arcs"]:
        pts = a["points"]
        for k, (x, y, *_) in enumerate(a["ends"] or []):
            x, y = int(round(x)), int(round(y))
            hit = None
            for si, ls in mods.items():
                for ml in ls:
                    if ml is None: continue
                    i = x - ml["x0"]
                    if 0 <= i < len(ml["top"]) and ml["top"][i] - 2 <= y <= ml["bot"][i] + 2: hit = ml
            C["ends"] += 1
            if hit is None: continue
            C["end on a line"] += 1
            # direction outward from the arc: away from the other end
            ox = a["ends"][1 - k][0] if len(a["ends"]) > 1 else x
            step = 1 if x >= ox else -1
            # walk along the line on the raw page up to 1.5 sp: per column excess = run height through the band minus the line's thickness
            inside = beyond = 0
            for j in range(1, int(1.5 * sp)):
                xx = x + step * j; i = xx - hit["x0"]
                if not (0 <= i < len(hit["top"])): break
                t, b = int(round(hit["top"][i])), int(round(hit["bot"][i]))
                col = raw[:, xx]
                if not col[t:b + 1].any(): break
                u = t
                while u > 0 and col[u - 1]: u -= 1
                d = b
                while d < len(col) - 1 and col[d + 1]: d += 1
                exc = (t - u) + (d - b)
                if exc > 1.5 * sp: break        # a stem/barline: the walk meets a mark
                if exc <= 1: inside += 1
                else: beyond += 1
            if inside + beyond == 0: C["line ends / paper"] += 1
            elif beyond >= 2: C["ink beyond the line runs on (model sees it)"] += 1
            else: C["only line-thick ink runs on (model cannot tell tail from line)"] += 1; ex.append([x, y, step])
    print(pl, p, dict(C))
    json.dump(ex, open(M.D + f"arcends_{pl}_{p}.json", "w"))
