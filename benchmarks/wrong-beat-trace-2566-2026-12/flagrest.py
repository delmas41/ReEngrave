"""ROADMAP 2.566 -- group E tested against the bars written right: every REST box on the three pages whose box lies mostly over a FLAG
box (the flag's ink read as a rest), whether it was written, and whether its bar's beats are right or slid."""
import collections, json
import look
C = {(r["plate"], r["page"], r["system"], r["staff"], r["cell"]): r["status"] for r in json.load(open("census.json"))}
def ov(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, w) * max(0, h)
tab = collections.Counter(); rows = []
for plate, pages in (("litolff", (2, 3)), ("brahms", (1,))):
    W = look.written_index(plate)
    for pg in pages:
        P = look.page(plate, pg)
        flags = [g for g in P.G.values() if g["cls"].startswith("flag")]
        for g in P.G.values():
            if not g["cls"].startswith("rest"):
                continue
            a = (g["box"][2] - g["box"][0]) * (g["box"][3] - g["box"][1])
            if not any(ov(g["box"], f["box"]) > 0.5 * a for f in flags if f["key"][:2] == g["key"][:2]):
                continue
            st = C.get((plate, pg) + g["key"], "not answered")
            wr = "written" if g["subj"] in W else ("refused" if P.refused(g["subj"]) else "not written")
            tab[(st, wr)] += 1
            rows.append((plate, pg, g["key"], g["cls"], round(g["conf"] or 0, 2), st, wr))
for r in rows: print(r)
print(dict(tab))
