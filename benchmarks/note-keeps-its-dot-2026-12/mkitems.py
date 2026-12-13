"""ROADMAP 2.456 -- build crop items for crops.py from a census prefix: (a) every glyph whose dotted reading was lost (`*.lostdot.json`,
the record's own chain) and (b) every plain written note with dot-shaped ink in its dot place (`probe.py` output). Usage:
    python3 mkitems.py PLATE CENSUS_PREFIX PROBE.json OUT.json [START_N]
"""
import json, re, sys
from tools.omr.staged import lane_report as LR


def key_to_rg(k):
    m = re.search(r"page=(\d+), system=(\d+), staff=(\d+), cell=(\d+), glyph=(\d+)", k)
    return "glyph/%s/%s/%s/%s/%s" % m.groups()


def main(plate, prefix, probe, out, n0=1):
    u = LR.PLATES[plate]["unit"]
    hosts = {h["rg"]: h for h in json.load(open(prefix + ".hosts.json"))}
    items, n = [], n0
    for k, ch in json.load(open(prefix + ".lostdot.json")).items():
        rg = key_to_rg(k)
        h = hosts.get(rg)
        if not h or not h["box"]:
            items.append(dict(n=n, kind="A", rg=rg, page=int(rg.split("/")[1]), written=False, chain=[(c["decider"], c["outcome"], c["dots"]) for c in ch])); n += 1
            continue
        hb = h["box"]
        items.append(dict(n=n, kind="A", rg=rg, page=h["page"], part=h["part"], measure=h["measure"], type=h["type"], blue=h["blue"],
                          host_box=hb, dot_box=[hb[2] + 0.2 * u, (hb[1] + hb[3]) / 2 - 0.1 * u, hb[2] + 0.5 * u, (hb[1] + hb[3]) / 2 + 0.1 * u],
                          chain=[(c["decider"], c["outcome"], c["dots"]) for c in ch])); n += 1
    for h in json.load(open(probe))["hits"]:
        items.append(dict(n=n, kind="P", rg=h["rg"], page=h["page"], part=h["part"], measure=h["measure"], type=h["type"], blue=h["blue"],
                          host_box=h["host_box"], dot_box=h["dot_box"], rows=h["rows"])); n += 1
    json.dump(items, open(out, "w"), indent=1)
    print(out, len(items))


if __name__ == "__main__":
    main(*sys.argv[1:5], *(int(a) for a in sys.argv[5:6]))
