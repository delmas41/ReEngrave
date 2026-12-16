"""ROADMAP 2.578 -- one streaming pass over a page record (read-only, plain ijson; never the project's record loader) keeping, for the listed pages,
the FULL detail of every notehead refusal verdict and every mark_group / stacked_head_fit / head-line-cut observation (2.563's extract cut the
detail at 400 characters, which lost `duplicate_of`).   python3 extract2.py RECORD.json OUT.pkl 2,3"""
import pickle, sys, time
from decimal import Decimal
import ijson
from ijson.common import ObjectBuilder

def plain(x):
    if isinstance(x, Decimal): return float(x)
    if isinstance(x, list): return [plain(v) for v in x]
    if isinstance(x, dict): return {k: plain(v) for k, v in x.items()}
    return x

OBS = {"mark_group", "stacked_head_fit", "head_line_cut", "notehead_ink", "head_oval"}
VER = {"notehead_is_not_a_notehead"}

def main(src, out, pages):
    keep = set(pages); t = time.time()
    res = {"obs": [], "ver": []}
    b = None; depth = 0; arr = None
    with open(src, "rb") as f:
        for prefix, ev, val in ijson.parse(f):
            if b is None:
                parts = prefix.split(".")
                if ev == "start_map" and len(parts) == 3 and parts[0] == "record" and parts[2] == "item" and parts[1] in ("observations", "verdicts"):
                    b = ObjectBuilder(); b.event(ev, val); depth = 1; arr = parts[1]
                continue
            b.event(ev, val)
            if ev in ("start_map", "start_array"): depth += 1
            elif ev in ("end_map", "end_array"): depth -= 1
            if depth: continue
            o = b.value; b = None
            sp = (o.get("subject") or "").split("/")
            if len(sp) < 2 or not sp[1].lstrip("-").isdigit() or int(sp[1]) not in keep: continue
            q = o.get("quantity")
            if arr == "observations" and q in OBS:
                o.pop("basis", None); o.pop("correlated", None)
                res["obs"].append(plain(o))
            elif arr == "verdicts" and q in VER:
                res["ver"].append(plain(o))
    pickle.dump(res, open(out, "wb"))
    print("done %.0fs obs=%d ver=%d" % (time.time() - t, len(res["obs"]), len(res["ver"])), flush=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")])
