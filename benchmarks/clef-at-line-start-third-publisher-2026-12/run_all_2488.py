"""ROADMAP 2.488 -- replay the line-start clef reader on every held-out page (grid ON, 2.479) and the acceptance pages (grid as recorded:
2.479 changes no boundary there), one JSON per page. TEST TOOLING.

    python3 run_all_2488.py SLICEDIR OUTDIR [held|accept|all] [TAG]
"""
import json, os, sys
sys.path.insert(0, "benchmarks/clef-at-line-start-third-publisher-2026-12")
import replay_2488 as RP

E = "library/editions"
ST = "benchmarks/first-bar-at-the-opening-rule-2026-12/step0"
DOCS = {
    "simrock": (f"{E}/dvorak/symphony-9-op95/dvorak--symphony-9-op95--simrock-1894--imslp405834.pdf", "on"),
    "novello": (f"{E}/dvorak/symphony-8-op88/dvorak--symphony-8-op88--novello-1892--imslp405841.pdf", "on"),
    "tchaik": (f"{E}/tchaikovsky/symphony-4-op36/tchaikovsky--symphony-4-op36--jurgenson--imslp377460.pdf", "on"),
    "litolff": (f"{E}/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf", "record"),
    "brahms": (f"{E}/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf", "record"),
}

if __name__ == "__main__":
    sd, od = sys.argv[1], sys.argv[2]
    which = sys.argv[3] if len(sys.argv) > 3 else "all"
    tag = sys.argv[4] if len(sys.argv) > 4 else "replay"
    os.makedirs(od, exist_ok=True)
    for name, (pdf, grid) in DOCS.items():
        if (which == "held" and grid != "on") or (which == "accept" and grid == "on"):
            continue
        sp = os.path.join(sd, f"{name}.json")
        if not os.path.exists(sp):
            print("no slice", name); continue
        sl = json.load(open(sp))
        step0 = json.load(open(f"{ST}/{name}.json")) if grid == "on" else None
        pages = sorted({int(s.split("/")[1]) for s in sl["staff_lines"]})
        out = {}
        for p in pages:
            out.update(RP.replay(sl, pdf, p, grid, step0))
        json.dump(out, open(os.path.join(od, f"{name}.{tag}.json"), "w"))
        print(name, len(out), "staves", flush=True)
