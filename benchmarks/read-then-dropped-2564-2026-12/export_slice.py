"""ROADMAP 2.564 -- the REAL export on a small page slice of a finished record (no rule copy).

    python3 export_slice.py SLICES_DIR PAGES COUNT_PAGES OUT.json
      PAGES        pages whose rows make the slice record, e.g. 3,4 (the page before gives the carried meter/key/clef)
      COUNT_PAGES  pages whose head/rest fates are kept, e.g. 4

Builds a small record from `extract.py`'s per-page row files (+ every row of no page, + the id-list pools), loads it the
way `record_io.load_record` does (`expand_result`), and runs `export.to_musicxml` once with two read-only taps (the same
two `counted_marks.tapped_export` uses): `_place_notes`' own `fates` out-param, and `lane_report.traced_export` (each
`<note>` stamped with its glyph key). Writes, per glyph key on the counted pages: the exporter's fate, how many `<note>`
elements carry it, rest or note, and its colour (plain / blue guess / red bar); plus the report's red / held / partial /
unread bar lists and its not-written counters. One process; the slice record is a few tens of MB."""
import collections
import json
import os
import re
import resource
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)


def load_slice(d, pages):
    rec = {"format": 2, "observations": [], "verdicts": [], "abstentions": []}
    for kind in ("observations", "verdicts", "abstentions"):
        for name in ["doc"] + ["p%d" % p for p in pages]:
            fn = os.path.join(d, "%s.%s.jsonl" % (name, kind))
            if os.path.exists(fn):
                with open(fn) as fh:
                    rec[kind].extend(json.loads(line) for line in fh)
    pf = os.path.join(d, "pools.json")
    if os.path.exists(pf):
        with open(pf) as fh:
            rec["pools"] = json.load(fh)
    return {"record": rec}


def page_of(k):
    p = (k or "").split("/")
    return int(p[1]) if len(p) > 1 and p[1].lstrip("-").isdigit() else None


def main(d, pages, count_pages, out):
    t = time.time()
    from tools.omr.staged import export as E
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged.record_io import expand_result
    result = expand_result(load_slice(d, pages))
    t_load = time.time() - t
    box = {}
    orig = E._place_notes

    def tapped(*a, **k):
        o = orig(*a, **k)
        box["fates"] = k.get("fates")
        return o
    E._place_notes = tapped
    try:
        with LR.traced_export():
            xml, report = E.to_musicxml(result)
    finally:
        E._place_notes = orig
    fates = box.get("fates") or {}
    cp = set(count_pages)
    notes = collections.defaultdict(lambda: {"n": 0, "rest": False, "colors": []})
    for m in re.finditer(r'<note rg="([^"]*)"([^>]*)>(.*?)</note>', xml, re.S):
        k = m.group(1)
        if page_of(k) not in cp:
            continue
        n = notes[k]
        n["n"] += 1
        n["rest"] = n["rest"] or "<rest" in m.group(3)
        for c in re.findall(r'color="([^"]+)"', m.group(2) + m.group(3)):
            if c not in n["colors"]:
                n["colors"].append(c)
    red = {}
    for b in (report.get("bars_written_red") or {}).get("bars_list") or ():
        if b.get("page") in cp:
            for r in b.get("rows") or ():
                if r.get("glyph"):
                    red[r["glyph"]] = "%s/%s/%s/%s" % (b["page"], b["system"], b["staff"], b["cell"])

    def bars(v):
        if not isinstance(v, list):
            return {"not_a_list": str(v)[:200]}
        return [{k: v for k, v in b.items() if k in ("page", "system", "staff", "cell", "want_quarters", "counted_quarters",
                                                    "reason", "why", "events")}
                for b in v if isinstance(b, dict) and b.get("page") in cp]
    res = {
        "pages": pages, "count_pages": count_pages,
        "fates": {k: v for k, v in fates.items() if page_of(k) in cp},
        "notes": notes, "red_bar_glyphs": red,
        "red_bars": bars((report.get("bars_written_red") or {}).get("bars_list")),
        "held_bars": bars((report.get("bars_held_out_sum") or {}).get("held")),
        "partial_bars": bars((report.get("partial_bars") or {}).get("bars") or (report.get("partial_bars") or {}).get("list")),
        "unread_bars": bars((report.get("unread_empty_bars") or {}).get("list")),
        "partial_summary": {k: v for k, v in (report.get("partial_bars") or {}).items() if not isinstance(v, (list, dict))},
        "notes_not_written": report.get("notes_not_written"), "balance": report.get("balance"),
        "seconds": round(time.time() - t), "load_seconds": round(t_load),
        "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
    }
    with open(out, "w") as fh:
        json.dump(res, fh, default=str)
    with open(out.replace(".json", ".musicxml"), "w") as fh:
        fh.write(xml)
    print("slice %s count %s: %d fates, %d written keys, %d red-bar glyphs, %ds, peak %.2f GB" % (
        pages, count_pages, len(res["fates"]), len(notes), len(red), res["seconds"], res["peak_rss_gb"]), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], [int(x) for x in sys.argv[2].split(",")], [int(x) for x in sys.argv[3].split(",")], sys.argv[4])
