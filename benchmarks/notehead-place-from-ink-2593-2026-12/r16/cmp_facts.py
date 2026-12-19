import sys, json; sys.path.insert(0, ".")
from tools.omr.staged.judged import iter_array
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
for plate, pages, ref in (("litolff", {8, 10}, "facts_litolff.json"), ("brahms", {4}, "facts_brahms_own.json")):
    R = {k: v for k, v in json.load(open(S + "r16/" + ref)).items() if int(k.split("/")[1]) in pages}
    G, ink = {}, {}
    for o in iter_array(S + "r16/proof/on/%s.on.gathered.record.json" % plate, "observations"):
        if o["quantity"] == "head_place_second_look":
            d = o.get("detail") or {}
            G[o["subject"]] = {"candidates": o["value"], "line_entry": d.get("line_entry"), "page_heads": d.get("page_heads"), **({"silent": d["silent"]} if d.get("silent") else {})}
    same = sum(1 for k in R if G.get(k) == R[k])
    print(plate, "replay", len(R), "page read", len(G), "same", same)
    for k in sorted(set(R) | set(G)):
        if R.get(k) != G.get(k): print("  DIFF", k, R.get(k), G.get(k))
