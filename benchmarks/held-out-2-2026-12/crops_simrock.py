"""2.471: crops for the Simrock header failures (meter digits detected but no meter; clefs filled by INFER). READ ONLY."""
import json, subprocess, sys, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
P = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/dvorak/symphony-9-op95/dvorak--symphony-9-op95--simrock-1894--imslp405834.pdf"
REC = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/held-out-2471/simrock-dvorak9.record.json"
R = load_record(REC)["record"]
ts = collections.defaultdict(list)
clefv = collections.defaultdict(list)
for o in R["observations"]:
    if o["quantity"] == "glyph_box" and str(o["value"][0]).startswith("timeSig"):
        _, pg, sy, st = o["subject"].split("/")[:4]
        ts[(int(pg), int(sy), int(st))].append(o["detail"]["bbox_page_px"])
for v in R["verdicts"]:
    if v["quantity"] == "clef":
        _, pg, sy, st = v["subject"].split("/")
        clefv[(int(pg), int(sy), int(st))].append((v["outcome"], v["decider"], v["value"], v["reason"]))
def run(pg, sy, st, box, out):
    cmd = ["python3", "benchmarks/held-out-2-2026-12/crop.py", "--pdf", P, "--page", str(pg), "--record", REC,
           "--staff", f"{sy}.{st}", "--out", out, "--header", "1500"]
    if box: cmd += ["--box", ",".join(str(x) for x in box), "--pad", "700"]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
import os
os.makedirs("out/print/2471-simrock", exist_ok=True)
# A: meter digits: one staff per system, the digit glyph union as the box
picks = [(4,0,0),(5,0,2),(7,0,3),(8,1,1),(9,1,5),(10,0,5)]
man = {}
for pg, sy, st in picks:
    bs = ts.get((pg, sy, st))
    box = None
    if bs:
        box = [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]
    out = f"out/print/2471-simrock/meter_p{pg}_s{sy}.{st}.png"
    run(pg, sy, st, box, out); man[out] = {"digits_detected": [str(o) for o in bs] if bs else None}
# B: clefs: staves whose ADJUDICATE clef did not decide
cands = [k for k, v in clefv.items() if not any(x[0] == "decided" and not x[1].startswith("infer") for x in v)]
cands.sort()
print(len(cands), "staves with no ADJUDICATE clef")
sel = cands[::max(1, len(cands)//6)][:6]
for pg, sy, st in sel:
    out = f"out/print/2471-simrock/clef_p{pg}_s{sy}.{st}.png"
    run(pg, sy, st, None, out)
    man[out] = {"verdicts": [list(map(str, x)) for x in clefv[(pg, sy, st)]]}
json.dump(man, open("out/print/2471-simrock/manifest.json", "w"), indent=1)
print(json.dumps(man, indent=0)[:2500])
