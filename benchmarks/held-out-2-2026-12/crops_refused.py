"""2.471: crops of heads/rests a reader refused for one reason. READ ONLY.
python3 crops_refused.py REC PDF REASON OUTDIR [N=6] [quantity=notehead_is_not_a_notehead]"""
import json, subprocess, sys, os, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
rec, pdf, reason, outd = sys.argv[1:5]
N = int(sys.argv[5]) if len(sys.argv) > 5 else 6
qty = sys.argv[6] if len(sys.argv) > 6 else "notehead_is_not_a_notehead"
R = load_record(rec)["record"]
g = {o["subject"]: o for o in R["observations"] if o["quantity"] == "glyph_box"}
hits = [v["subject"] for v in R["verdicts"] if v["quantity"] == qty and v["outcome"] == "decided" and v["value"] is True and v["reason"] == reason]
hits = [h for h in hits if h in g]
by_page = collections.defaultdict(list)
for h in hits: by_page[int(h.split("/")[1])].append(h)
print(len(hits), "refused for", reason, {p: len(v) for p, v in sorted(by_page.items())})
pick = []
pages = sorted(by_page)
i = 0
while len(pick) < N and any(by_page.values()):
    p = pages[i % len(pages)]
    if by_page[p]:
        L = by_page[p]; pick.append(L.pop(len(L) // 2))
    i += 1
os.makedirs(outd, exist_ok=True)
man = {}
for h in pick:
    _, pg, sy, st = h.split("/")[:4]
    b = g[h]["detail"]["bbox_page_px"]
    out = f"{outd}/{reason}_p{pg}_s{sy}.{st}_{h.split('/')[-1]}.png"
    subprocess.run(["python3", "benchmarks/held-out-2-2026-12/crop.py", "--pdf", pdf, "--page", pg, "--record", rec, "--staff", f"{sy}.{st}",
                    "--box", ",".join(str(x) for x in b), "--out", out, "--header", "1300", "--pad", "800"], check=True, stdout=subprocess.DEVNULL)
    man[out] = {"glyph": h, "class": g[h]["value"][0], "bbox": b}
json.dump(man, open(f"{outd}/manifest_{reason}.json", "w"), indent=1)
print("\n".join(man))
