"""ROADMAP 2.553 -- the second read measured from 2.535's saved reads, no gather (STAGED; EXPORT run on saved records).

    python3 benchmarks/second-read-2553-2026-12/measure.py PLATE ARM OUTDIR      # PLATE litolff|brahms, ARM xm1|xp1|xp2

The FIRST read is 2.535's BASE gathered record (`<plate>.base1.gathered.record.json`), the SECOND its shifted arm. Both are exported
by THIS tree (traced), compared by place with the product's own `second_read.compare`, and the doubts attached to the first read;
then the first read is exported again with `OMR_SECOND_READ=1`. Written to OUTDIR: `<plate>.off.musicxml` / `.on.musicxml` (traced),
`<plate>.off.symbols.json` / `.on.symbols.json` (the lane_report arm shape, for `judged score-file`), `<plate>.<arm>.diff.json`, and
`<plate>.<arm>.measure.json`: per page the blue before / after, the content control (every written host and loose mark identical
OFF -> ON apart from colour), and Sean's bar truth OFF -> ON by kind.
"""
import collections
import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.omr.staged import bar_truth as BT  # noqa: E402
from tools.omr.staged import export as E  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged import second_read as SR  # noqa: E402
from tools.omr.staged.record_io import load_record  # noqa: E402

W = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a421747247311f11b/out/2535/w")
TRUTH_PAGES = {"litolff": [2, 3], "brahms": [1]}


def load(plate, arm):
    r = load_record(str(W / ("%s.%s.gathered.record.json" % (plate, arm))))
    return r if "record" in r else {"record": r, "summary": {}}


def export_traced(result):
    with LR.traced_export():
        xml, rep = E.to_musicxml(result)
    sym = LR.parse_symbols(xml, LR.glyph_boxes(result["record"]["observations"]))
    return xml, sym, rep


def content(h):
    """What a written host IS, colour left out."""
    return (h["kind"], h.get("part"), h.get("measure"), h.get("rg"), h.get("onset"), h.get("pitch"), h.get("type"),
            json.dumps(h.get("sub"), sort_keys=True), h.get("chord"), h.get("voice"))


def main(plate, arm, out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    os.environ.pop(SR.ENV, None)
    t0 = time.time()
    first = load(plate, "base1")
    xml_off, sym_off, _ = export_traced(first)
    second = load(plate, arm)
    _x2, sym_arm, _ = export_traced(second)
    del second, _x2
    t1 = time.time()
    diff = SR.compare(sym_off, sym_arm)
    SR.attach(first, diff, arm=arm)
    os.environ[SR.ENV] = "1"
    xml_on, sym_on, rep_on = export_traced(first)
    # flag OFF with the doubts still attached: the file must be the OFF file byte for byte
    os.environ[SR.ENV] = "0"
    xml_off2, _s, _r = export_traced(first)
    os.environ.pop(SR.ENV, None)
    t2 = time.time()
    (out / ("%s.%s.diff.json" % (plate, arm))).write_text(json.dumps(diff, default=str))
    for tag, x, s in (("off", xml_off, sym_off), ("on", xml_on, sym_on)):
        (out / ("%s.%s.%s.musicxml" % (plate, arm, tag))).write_text(x)
        (out / ("%s.%s.%s.symbols.json" % (plate, arm, tag))).write_text(json.dumps(dict(hosts=s["hosts"], loose=s["loose"]), default=str))

    # the content control: OFF and ON hosts identical apart from colour; loose identical; and no blue lost
    a = collections.Counter(content(h) for h in sym_off["hosts"])
    b = collections.Counter(content(h) for h in sym_on["hosts"])
    lo = collections.Counter(json.dumps({k: d.get(k) for k in ("kind", "value", "part", "measure")}, sort_keys=True) for d in sym_off["loose"])
    ln = collections.Counter(json.dumps({k: d.get(k) for k in ("kind", "value", "part", "measure")}, sort_keys=True) for d in sym_on["loose"])
    blue_lost = sum(1 for x, y in zip(sym_off["hosts"], sym_on["hosts"]) if x.get("blue") and not y.get("blue"))
    strip = lambda x: x.replace(' color="%s"' % E.GUESS_COLOR, "")
    import re
    carrier = re.compile(r"\s*<other-notation type=\"single\">reengrave:guessed [^<]*</other-notation>")
    empty_notations = re.compile(r"\s*<notations>\s*</notations>")
    control = dict(hosts_off=len(sym_off["hosts"]), hosts_on=len(sym_on["hosts"]), host_content_differs=sum(((a - b) + (b - a)).values()),
                   loose_differs=sum(((lo - ln) + (ln - lo)).values()), blue_lost=blue_lost,
                   off_with_marks_attached_byte_identical=(xml_off2 == xml_off),
                   musicxml_identical_once_colour_and_carriers_removed=(empty_notations.sub("", carrier.sub("", strip(xml_on)))
                                                                         == empty_notations.sub("", carrier.sub("", strip(xml_off)))))

    # blue per page, before and after (written notes / rests with a place)
    per_page = collections.defaultdict(lambda: dict(hosts=0, blue_off=0, blue_on=0, newly_blue=0))
    for x, y in zip(sym_off["hosts"], sym_on["hosts"]):
        p = per_page[x.get("page")]
        p["hosts"] += 1
        p["blue_off"] += bool(x.get("blue"))
        p["blue_on"] += bool(y.get("blue"))
        p["newly_blue"] += bool(y.get("blue")) and not x.get("blue")

    # Sean's bar truth, OFF -> ON, item by item by place
    pages = TRUTH_PAGES[plate]
    io = {BT._key(i): i for i in BT.score_file(xml_off, plate, pages)["items"]}
    inn = {BT._key(i): i for i in BT.score_file(xml_on, plate, pages)["items"]}
    by_kind = collections.defaultdict(collections.Counter)
    moved = []
    for k in sorted(set(io) | set(inn), key=str):
        x, y = io.get(k), inn.get(k)
        kind = k[0]
        if x is None or y is None or (x["verdict"], x.get("got")) != (y["verdict"], y.get("got")):
            by_kind[kind]["VERDICT_OR_WRITTEN_CHANGED"] += 1
            moved.append(dict(key=list(map(str, k)), off=x and (x["verdict"], x.get("got"), x.get("flag")),
                              on=y and (y["verdict"], y.get("got"), y.get("flag"))))
            continue
        c = by_kind[kind]
        c["written" if x["verdict"] in ("right", "wrong") else "unwritten"] += 1
        if x["verdict"] == "wrong":
            c["wrong"] += 1
            if x.get("seen") == "hidden":
                c["hidden_wrong"] += 1
                if y.get("flag") == "blue":
                    c["hidden_wrong_now_blue"] += 1
            if x.get("flag") != "blue" and y.get("flag") == "blue":
                c["wrong_plain_to_blue"] += 1
        if x["verdict"] == "right":
            c["right"] += 1
            if x.get("flag") != "blue" and y.get("flag") == "blue":
                c["right_plain_to_blue"] += 1
        if x.get("flag") == "blue" and y.get("flag") != "blue":
            c["BLUE_TO_PLAIN"] += 1
    tot = collections.Counter()
    for c in by_kind.values():
        tot.update(c)
    res = dict(plate=plate, arm=arm, seconds_load_export=round(t1 - t0, 1), seconds_mark_export=round(t2 - t1, 1),
               diff_counts=diff["counts"], bars_not_aligned=diff["bars"], paired=diff["paired"], first_hosts=diff["first_hosts"],
               second_hosts=diff["second_hosts"], tolerance_px=diff["tolerance_px"], control=control,
               per_page={str(k): v for k, v in sorted(per_page.items(), key=lambda kv: str(kv[0]))},
               truth_by_kind={k: dict(v) for k, v in sorted(by_kind.items())}, truth_total=dict(tot), truth_moved=moved,
               guessed_report=rep_on.get("guessed") if isinstance(rep_on, dict) else None)
    (out / ("%s.%s.measure.json" % (plate, arm))).write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(dict(plate=plate, arm=arm, control=control, truth_total=dict(tot), per_page=res["per_page"],
                          diff_counts=diff["counts"]), default=str))


if __name__ == "__main__":
    main(*sys.argv[1:4])
