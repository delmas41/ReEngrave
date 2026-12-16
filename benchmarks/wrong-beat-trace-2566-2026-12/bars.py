"""ROADMAP 2.566 -- the bars of Sean's three answered pages, his truth beside the WRITTEN file, per player, each written event
carrying the glyph it came from (rg), its draw flag and its voice. Read-only: the written files and export reports made by lane
2.563 (`export_slice.py`) from the Litolff night record (pages 1-3 sliced) and the saved Brahms page record (read3/on).

    import bars; B = bars.load()          # list of bar dicts, one per answered bar

Nothing here changes the pipeline."""
import json
import os
import pathlib
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import bar_truth as BT  # noqa: E402

SC = "/private/tmp/claude-501/s/939606582134/scratchpad/2563/"
SRC = {
    "litolff": dict(xml=SC + "litolff_night.musicxml", rep=SC + "litolff_night.report.json", pages=(2, 3),
                    record="library/_shared-records/beethoven5-litolff-mvt1-whole-20261216-night.record.json (pages 1-3 sliced, re-exported)"),
    "brahms": dict(xml=SC + "brahms_read3.musicxml", rep=SC + "brahms_read3.report.json", pages=(1,),
                   record="scratchpad/read3/on/brahms.on.gathered.record.json (pages 0-1, saved page record)"),
}


def _q(el):
    return BT._type_q(el.findtext("type") or "", len(el.findall("dot")))


def written_bar(m, div):
    """voices of events like bar_truth.written_events, each event also: rg (list), voice, flag, stem, and its onset t."""
    voices = {}
    cur = "1"
    for el in m:
        if el.tag == "forward":
            v = el.findtext("voice") or cur
            if div and el.findtext("duration"):
                voices.setdefault(v, []).append(dict(rest=True, hidden=True, whole=False, pitches=[], dur_q=float(el.findtext("duration")) / div,
                                                     rg=[], flag="plain", voice=v))
            continue
        if el.tag != "note":
            continue
        v = el.findtext("voice") or "1"
        cur = v
        rg = el.get("rg")
        fl = BT.flag_of(el)
        if el.get("print-object") == "no":
            if el.find("chord") is not None:
                continue
            r = el.find("rest")
            if r is not None and r.get("measure") == "yes":
                q = float(el.findtext("duration")) / div if div else None
            else:
                q = _q(el) or (float(el.findtext("duration")) / div if div else 0.0)
            voices.setdefault(v, []).append(dict(rest=True, hidden=True, whole=False, pitches=[], dur_q=q, rg=[rg] if rg else [], flag=fl, voice=v))
            continue
        r = el.find("rest")
        if r is not None:
            whole = r.get("measure") == "yes"
            voices.setdefault(v, []).append(dict(rest=True, hidden=False, whole=whole, pitches=[],
                                                 dur_q=(float(el.findtext("duration")) / div if (whole and div) else _q(el)),
                                                 type=el.findtext("type"), dots=len(el.findall("dot")), rg=[rg] if rg else [], flag=fl, voice=v))
            continue
        p = el.find("pitch")
        if p is None:
            continue
        nm = BT.pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0)))
        tie = any(t.get("type") == "start" for t in el.findall("tie"))
        last = voices.get(v) and voices[v][-1]
        if el.find("chord") is not None and last and not last.get("rest"):
            last["pitches"].append(nm)
            last["rg"].append(rg)
            last["flags"].append(fl)
            continue
        voices.setdefault(v, []).append(dict(rest=False, hidden=False, whole=False, pitches=[nm], dur_q=_q(el), type=el.findtext("type"),
                                             dots=len(el.findall("dot")), tie=tie, rg=[rg], flag=fl, flags=[fl], voice=v,
                                             stem=el.findtext("stem")))
    out = []
    for k in sorted(voices):
        t = 0.0
        for e in voices[k]:
            e["t"] = round(t, 4)
            t += e["dur_q"] or 0.0
        out.append(voices[k])
    return out


def truth_bar(text):
    vs = BT.parse_bar(text)
    out = []
    for v in vs:
        t = 0.0
        evs = []
        for e in v:
            evs.append(dict(rest=e["rest"], hidden=e.get("hidden", False), whole=e["whole"],
                            pitches=[BT.pname(p["step"], p["octave"], p["alter"]) for p in e["pitches"]],
                            dur_q=e["dur_q"], dots=e["dots"], tie=e["tie"], t=round(t, 4)))
            t += e["dur_q"] or 0.0
        out.append(evs)
    return out


def read_file(xml):
    """(page, system, staff, cell) -> dict(voices, red_marks, number, part) -- placed exactly as bar_truth.read_written places bars."""
    w = BT.read_written(open(xml).read())
    root = ET.fromstring(open(xml).read())
    # re-walk to get our richer events, same placement rule (the bar of a cell = the one bar_truth kept: same part id + number)
    keep = {(b["part"], b["number"]): cell for cell, b in w.bars.items()}
    out = {}
    for part in root.findall("part"):
        div = None
        for m in part.findall("measure"):
            d_ = m.find("attributes/divisions")
            if d_ is not None:
                div = int(d_.text)
            cell = keep.get((part.get("id"), m.get("number")))
            if cell is None:
                continue
            reds = BT.red_marks_of(m)
            blue_words = [(el.text or "").strip() for el in m.iter("words") if (el.get("color") or "").upper() == BT.BLUE.upper()]
            out[cell] = dict(voices=written_bar(m, div), red_marks=reds, blue_marks=blue_words, number=m.get("number"), part=part.get("id"))
    return out


def load():
    bars = []
    for plate, s in SRC.items():
        W = read_file(s["xml"])
        T = BT.load_truth(plate)
        for (pl, page), tbars in sorted(T.items()):
            if page not in s["pages"]:
                continue
            for b in tbars:
                p = b["place"]
                cell = (page, p["system"], p["staff"], p["cell"])
                wb = W.get(cell)
                bars.append(dict(plate=plate, page=page, system=p["system"], staff=p["staff"], cell=p["cell"], bar=p.get("bar"),
                                 name=p.get("staff_name"), truth_text=b["events"], truth=truth_bar(b["events"]),
                                 written=wb["voices"] if wb else None, red_marks=wb["red_marks"] if wb else [],
                                 blue_marks=wb["blue_marks"] if wb else [], box=p.get("cell_box_page_px"), marks=b.get("marks")))
    return bars


def fmt_ev(e):
    if e.get("hidden"):
        return "(hold %g)" % (e["dur_q"] or 0)
    v = "bar" if e["whole"] else "%g" % (e["dur_q"] or 0)
    body = "r" if e["rest"] else "+".join(e["pitches"])
    fl = e.get("flag")
    return "%g:%s/%s%s%s" % (e["t"], body, v, "~" if e.get("tie") else "", "" if fl in (None, "plain") else "[" + fl + "]")


if __name__ == "__main__":
    for b in load():
        if len(sys.argv) > 1 and b["name"] + " " + str(b["bar"]) not in sys.argv[1:] and "%s:%s" % (b["plate"], b["bar"]) not in sys.argv[1:]:
            continue
        print("%s p%d %s bar %s  red=%s" % (b["plate"], b["page"], b["name"], b["bar"], b["red_marks"]))
        print("   TRUTH  " + " || ".join(" ".join(fmt_ev(e) for e in v) for v in b["truth"]))
        print("   WRIT   " + (" || ".join(" ".join(fmt_ev(e) for e in v) for v in b["written"]) if b["written"] else "NONE"))
