"""ROADMAP 2.426 (read-only): count every blue (GUESSED) mark of the exported MusicXML by the deciding rule written on it.
python3 census_blue.py MUSICXML OUT.json   -- never touches tool code."""
import json, re, sys, collections
import xml.etree.ElementTree as ET
BLUE = "#1F6FEB"
def guesses(el):
    out = []
    for o in el.iter("other-notation"):
        t = o.text or ""
        if t.startswith("reengrave:guessed"):
            out.append(json.loads(t[len("reengrave:guessed"):].strip()))
    for o in el.iter("other-direction"):
        t = o.text or ""
        if t.startswith("reengrave:guessed"):
            out.append(json.loads(t[len("reengrave:guessed"):].strip()))
    return out
def main(path, out):
    tree = ET.parse(path); root = tree.getroot()
    res = collections.defaultdict(collections.Counter)   # kind -> primary rule
    also = collections.defaultdict(collections.Counter)
    qty = collections.defaultdict(collections.Counter)
    ex = collections.defaultdict(list)
    for part in root.iter("part"):
        pid = part.get("id")
        for m in part.iter("measure"):
            mn = m.get("number")
            for ch in m:
                kind = None
                if ch.tag == "note":
                    kind = "rest" if ch.find("rest") is not None else "note"
                    blue = ch.get("color") == BLUE
                    g = guesses(ch)
                    if not (blue or g): continue
                elif ch.tag == "direction":
                    g = guesses(ch); blue = any(e.get("color") == BLUE for e in ch.iter())
                    if not (blue or g): continue
                    kind = "direction"
                elif ch.tag == "attributes":
                    blue = any(e.get("color") == BLUE for e in ch.iter()); g = guesses(ch)
                    if not (blue or g): continue
                    kind = "attributes"
                else:
                    continue
                if g:
                    first = g[0]; r = first.get("rule", "?")
                    for x in g[1:]: also[kind][x.get("rule", "?")] += 1
                else:
                    r = "NO_GUESS_JSON"
                res[kind][r] += 1; qty[kind][(g[0].get("quantity") if g else None, g[0].get("stage") if g else None)] += 1
                if len(ex[(kind, r)]) < 30: ex[(kind, r)].append((pid, mn))
    json.dump({"primary": {k: v.most_common() for k, v in res.items()}, "also": {k: v.most_common() for k, v in also.items()},
               "quantity_stage": {k: [(list(a), b) for a, b in v.most_common()] for k, v in qty.items()},
               "examples": {f"{k[0]}|{k[1]}": v for k, v in ex.items()}}, open(out, "w"), indent=1)
    for k, v in res.items():
        print(k, sum(v.values()))
        for r, n in v.most_common(): print("   ", n, r)
main(sys.argv[1], sys.argv[2])
