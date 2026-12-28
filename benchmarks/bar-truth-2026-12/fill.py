"""ROADMAP 2.448 -- my filled reading of a page, bar by bar, and where each event came from.

The filled reading (filled/<plate>-p<page>.txt, format in its header) is a PRE-FILL: it starts from the
program's export and fills what the program left out or got wrong. Only Sean's answer makes truth.

    parse_file(path)            -> {(staff, bar): {"events": str, "ask": str|None}}
    parse_bar(s)                -> [voice: [event]]; event = dict(rest, whole, pitches, dur_q, type, dots, tie, trem)
    program_events(measure_el)  -> [voice: [event]] read off the program's exported <measure>
    provenance(mine, prog)      -> per my event: "program" (the program wrote this event at this onset) or "mine"
    measure_xml(attrs, voices, prov) -> a <measure> for a one-bar score; my events drawn orange
    words(voices, prov)         -> one plain line, my additions marked
"""
from __future__ import annotations

import copy
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple

MINE = "#E07000"
# marks drawn ON the note: staccato dot, staccatissimo wedge, accent (>), marcato (^), tenuto (-)
ARTICS = ("staccato", "staccatissimo", "accent", "marcato", "tenuto")
TYPES = {1: "whole", 2: "half", 4: "quarter", 8: "eighth", 16: "16th"}
DIV = 4                                   # divisions per quarter in the bars we write
STEP_ALT = {"": None, "#": 1, "b": -1, "n": 0, "x": 2, "bb": -2}
KEY_ORDER_SHARP = "FCGDAEB"
KEY_ORDER_FLAT = "BEADGCF"


def parse_file(path) -> Dict[Tuple[int, int], dict]:
    out: Dict[Tuple[int, int], dict] = {}
    staff = None
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"\[(\d+) ([^\]]+)\]", line.strip())
        if m:
            staff = int(m.group(1))
            continue
        m = re.match(r"\s*(\d+):\s*(.*?)\s*(?:\?\s*(.*))?$", line)
        if not m or staff is None:
            raise ValueError("bad line: %r" % line)
        ev = m.group(2).strip()
        mk = re.search(r"\{(.*?)\}", ev)
        marks = mk.group(1).strip() if mk else ""
        ev = re.sub(r"\{.*?\}", "", ev).strip()
        out[(staff, int(m.group(1)))] = {"events": ev, "marks": marks, "ask": (m.group(3) or "").strip() or None}
    return out


def _pitch(tok: str) -> Tuple[str, int, int, bool]:
    # a trailing '!' (Ab5!) is a sign the page PRINTS though the key already gives it -- a courtesy flat or sharp
    # (Sean, Litolff p4 tile 81: "the very last eighth note should have a flat sign in front of it")
    m = re.fullmatch(r"([A-G])(bb|b|#|x|n)?(\d)(!?)", tok)
    if not m:
        raise ValueError("bad pitch %r" % tok)
    acc = m.group(2) or ""
    alt = STEP_ALT[acc]
    return m.group(1), int(m.group(3)), (alt if alt is not None else 0), acc == "n" or m.group(4) == "!"


def pname(step: str, octave: int, alter: int) -> str:
    return "%s%s%d" % (step, {-2: "bb", -1: "b", 0: "", 1: "#", 2: "x"}[alter], octave)


def parse_bar(s: str) -> List[List[dict]]:
    """A pitch is spelled in full, whatever the key: Eb5 is E-flat, E5 is E natural; 'n' (Bn3) is a natural the
    page prints."""
    voices = []
    for vs in s.split("||"):
        evs = []
        for tok in vs.split():
            rep = 1
            m = re.fullmatch(r"(.+?)\*(\d+)", tok)
            if m:
                tok, rep = m.group(1), int(m.group(2))
            if tok == "R":
                evs.append(dict(rest=True, whole=True, pitches=[], dur_q=None, type="whole", dots=0, tie=False, trem=False))
                continue
            m = re.fullmatch(r"(.+)/(\d+)(\.*)(~?)(\**)", tok)
            if not m:
                raise ValueError("bad event %r in %r" % (tok, s))
            body, d, dots, tie, trem = m.group(1), int(m.group(2)), len(m.group(3)), bool(m.group(4)), len(m.group(5))
            q = 4.0 / d * (1.5 if dots == 1 else 1.75 if dots == 2 else 1.0)
            if body in ("r", "s"):     # s: a spacer -- the voice holds the time and nothing is printed
                ev = dict(rest=True, whole=False, pitches=[], dur_q=q, type=TYPES[d], dots=dots, tie=False, trem=False,
                          hidden=body == "s")
            else:
                ps = []
                for p in body.split("+"):
                    # 'F6~' inside a chord: that note alone is tied on (Brahms p25 flute 484: only the top note)
                    ptie = p.endswith("~")
                    step, octv, alt, nat = _pitch(p.rstrip("~"))
                    ps.append(dict(step=step, octave=octv, alter=alt, natural=nat, tie=tie or ptie))
                ev = dict(rest=False, whole=False, pitches=ps, dur_q=q, type=TYPES[d], dots=dots,
                          tie=any(p["tie"] for p in ps), trem=trem)
            for _ in range(rep):
                evs.append(copy.deepcopy(ev))
        voices.append(evs)
    return voices


def bar_sum_problems(voices: List[List[dict]], bar_q: float) -> List[str]:
    bad = []
    for i, v in enumerate(voices):
        if len(v) == 1 and v[0]["whole"]:
            continue
        tot = sum(e["dur_q"] for e in v)
        if abs(tot - bar_q) > 1e-6:
            bad.append("voice %d adds to %g quarters, bar holds %g" % (i + 1, tot, bar_q))
    return bad


def _type_q(t: str, dots: int) -> float:
    base = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25, "32nd": 0.125}.get(t, 0.0)
    return base * (1.5 if dots == 1 else 1.75 if dots == 2 else 1.0)


def program_events(m: ET.Element) -> List[List[dict]]:
    """The program's written bar, as events per voice (written value from the type, as Sean reads the page)."""
    voices: Dict[str, List[dict]] = {}
    for el in m:
        if el.tag != "note" or el.get("print-object") == "no":
            continue
        v = el.findtext("voice") or "1"
        r = el.find("rest")
        if r is not None:
            whole = r.get("measure") == "yes"
            voices.setdefault(v, []).append(dict(rest=True, whole=whole, pitches=[], dur_q=None if whole else
                                                 _type_q(el.findtext("type") or "", len(el.findall("dot"))),
                                                 type=el.findtext("type"), dots=len(el.findall("dot")), tie=False, trem=False))
            continue
        p = el.find("pitch")
        if p is None:
            continue
        pit = dict(step=p.findtext("step"), octave=int(p.findtext("octave")),
                   alter=int(float(p.findtext("alter") or 0)), natural=False)
        tie = any(t.get("type") == "start" for t in el.findall("tie"))
        if el.find("chord") is not None and voices.get(v):
            voices[v][-1]["pitches"].append(pit)
            voices[v][-1]["tie"] = voices[v][-1]["tie"] or tie
            continue
        voices.setdefault(v, []).append(dict(rest=False, whole=False, pitches=[pit],
                                             dur_q=_type_q(el.findtext("type") or "", len(el.findall("dot"))),
                                             type=el.findtext("type"), dots=len(el.findall("dot")), tie=tie, trem=False))
    return [voices[k] for k in sorted(voices)]


def _sig(e: dict) -> tuple:
    return (e["rest"], e["whole"], e["dur_q"], tuple(sorted(pname(p["step"], p["octave"], p["alter"]) for p in e["pitches"])))


def onsets(v: List[dict]) -> List[float]:
    t, out = 0.0, []
    for e in v:
        out.append(t)
        t += e["dur_q"] or 0.0
    return out


def provenance(mine: List[List[dict]], prog: List[List[dict]]) -> List[List[str]]:
    """For each of my events: "program" if the program wrote the same event (rest or the same pitches, same written
    value) at the same onset in any voice; otherwise "mine" (I added it or changed it). Each program event vouches
    for ONE of mine: a second player on the same notes that the program did not write is mine (Sean 2026-12-17,
    Litolff p9 horn 247-249: unison, stems both ways; the added voice showed black)."""
    from collections import Counter
    have = Counter()
    for v in prog:
        for t, e in zip(onsets(v), v):
            have[(round(t, 4),) + _sig(e)] += 1
    out = []
    for v in mine:
        row = []
        for t, e in zip(onsets(v), v):
            k_ = (round(t, 4),) + _sig(e)
            if have[k_] > 0:
                have[k_] -= 1
                row.append("program")
            else:
                row.append("mine")
        out.append(row)
    return out


def key_alters(fifths: int) -> Dict[str, int]:
    if fifths >= 0:
        return {s: 1 for s in KEY_ORDER_SHARP[:fifths]}
    return {s: -1 for s in KEY_ORDER_FLAT[:-fifths]}


def measure_xml(attrs: ET.Element, voices: List[List[dict]], prov: List[List[str]], bar_q: float,
                tie_in: Optional[List[str]] = None) -> ET.Element:
    """A <measure> of my reading, under the attributes in force (divisions replaced by ours). tie_in: pitch names
    tied INTO this bar from the one before (their first-onset notes get a tie stop)."""
    if isinstance(tie_in, dict):
        tie_in_v = {vi: set(x) for vi, x in tie_in.items()}
    else:
        tie_in_v = {0: set(tie_in or [])}
    m = ET.Element("measure", number="1")
    a = copy.deepcopy(attrs)
    d = a.find("divisions")
    if d is None:
        d = ET.Element("divisions")
        a.insert(0, d)
    d.text = str(DIV)
    if a.find("time") is None and bar_q:
        # no meter in force in the program's attributes: a hidden one of the bar's length, or the drawing is sized
        # too narrow and cut off at the right (Sean, Litolff p3 rest tiles)
        tm = ET.Element("time", {"print-object": "no"})
        beats, bt = (int(round(bar_q)), 4) if abs(bar_q - round(bar_q)) < 1e-6 else (int(round(bar_q * 2)), 8)
        ET.SubElement(tm, "beats").text = str(beats)
        ET.SubElement(tm, "beat-type").text = str(bt)
        kids = list(a)
        pos = next((i for i, el in enumerate(kids) if el.tag in ("clef", "staves", "staff-details", "transpose")), len(kids))
        if a.find("key") is not None:
            pos = kids.index(a.find("key")) + 1
        a.insert(pos, tm)
    m.append(a)
    fifths = int(a.findtext("key/fifths") or 0)
    ka = key_alters(fifths)
    bar_div = int(round(bar_q * DIV))
    # a bar in free time holds more than its meter (Sean 2026-12-17, Litolff p9 oboe 268): voice 2 backs up over all
    # of voice 1, and its whole rest lasts the whole bar
    bar_div = max([bar_div] + [int(round(sum(e["dur_q"] for e in v_) * DIV)) for v_ in voices
                               if not (len(v_) == 1 and v_[0]["whole"])])
    for vi, (v, pv) in enumerate(zip(voices, prov)):
        if vi:
            b = ET.SubElement(m, "backup")
            ET.SubElement(b, "duration").text = str(bar_div)
        local: Dict[str, int] = {}
        # beam runs of consecutive eighths (notes, not rests) within the voice
        beams = [None] * len(v)
        beams2 = [None] * len(v)
        # eighths and 16ths beam together; in a compound meter (6/8, 9/8) by dotted-quarter beat (Sean, Brahms p1
        # tile 35: "the 8ths are broken in to groups of 3 and the 16ths are barred as groups of 6")
        compound = bar_q and abs((bar_q * 2) % 3) < 1e-6
        ons = onsets(v)
        beat = (lambda t_: int((t_ + 1e-6) // 1.5)) if compound else (lambda t_: 0)
        beamable = lambda e_: not e_["rest"] and e_["type"] in ("eighth", "16th")
        i = 0
        while i < len(v):
            if beamable(v[i]):
                j = i
                while j + 1 < len(v) and beamable(v[j + 1]) and beat(ons[j + 1]) == beat(ons[i]):
                    j += 1
                if j > i:
                    beams[i] = "begin"
                    for k in range(i + 1, j):
                        beams[k] = "continue"
                    beams[j] = "end"
                    k = i
                    while k <= j:      # the second beam over consecutive 16ths of the group
                        if v[k]["type"] == "16th":
                            l_ = k
                            while l_ + 1 <= j and v[l_ + 1]["type"] == "16th":
                                l_ += 1
                            if l_ > k:
                                beams2[k] = "begin"
                                for x in range(k + 1, l_):
                                    beams2[x] = "continue"
                                beams2[l_] = "end"
                            else:
                                beams2[k] = "forward hook" if k < j else "backward hook"
                            k = l_ + 1
                        else:
                            k += 1
                i = j + 1
            else:
                i += 1
        v1_rests = set()
        if vi:
            tt = 0.0
            for e0 in voices[0]:
                if e0["rest"]:
                    v1_rests.add((round(tt, 4), e0["dur_q"], e0["whole"]))
                tt += e0["dur_q"] or 0.0
        t_here = 0.0
        prev_tied: set = set()     # pitch names the event before tied on: their next note takes the tie's stop
        for e, src, bm, bm2 in zip(v, pv, beams, beams2):
            col = MINE if src == "mine" else None
            on_here = round(t_here, 4)
            t_here += e["dur_q"] or 0.0
            this_tied = {pname(p["step"], p["octave"], p["alter"]) for p in e["pitches"] if ptied(p, e)} if not e["rest"] else set()
            tied_from_before, prev_tied = prev_tied, this_tied
            if e["rest"]:
                n = ET.SubElement(m, "note")
                if e.get("hidden") or (vi and (on_here, e["dur_q"], e["whole"]) in v1_rests):
                    n.set("print-object", "no")
                if col:
                    n.set("color", col)
                r = ET.SubElement(n, "rest")
                if e["whole"] and len(voices) > 1:
                    bl = bottom_line(a)
                    other = [diatonic(p["step"], p["octave"]) for vo in (voices[1:] if vi == 0 else voices[:1])
                             for x in vo if not x["rest"] for p in x["pitches"]]
                    if bl is not None and other and ((vi and min(other) >= bl + 8) or (not vi and max(other) <= bl + 3)):
                        st_, oc_ = undiatonic(bl + 6)
                        ET.SubElement(r, "display-step").text = st_
                        ET.SubElement(r, "display-octave").text = str(oc_)
                if e["whole"]:
                    r.set("measure", "yes")
                    ET.SubElement(n, "duration").text = str(bar_div)
                else:
                    ET.SubElement(n, "duration").text = str(int(round(e["dur_q"] * DIV)))
                ET.SubElement(n, "voice").text = str(vi + 1)
                if not e["whole"]:
                    ET.SubElement(n, "type").text = e["type"]
                    for _ in range(e["dots"]):
                        ET.SubElement(n, "dot")
                continue
            for pi, p in enumerate(sorted(e["pitches"], key=lambda p: (p["octave"], "CDEFGAB".index(p["step"])))):
                n = ET.SubElement(m, "note")
                if col:
                    n.set("color", col)
                if pi:
                    ET.SubElement(n, "chord")
                pe = ET.SubElement(n, "pitch")
                ET.SubElement(pe, "step").text = p["step"]
                if p["alter"]:
                    ET.SubElement(pe, "alter").text = str(p["alter"])
                ET.SubElement(pe, "octave").text = str(p["octave"])
                ET.SubElement(n, "duration").text = str(int(round(e["dur_q"] * DIV)))
                nm_ = pname(p["step"], p["octave"], p["alter"])
                # a tie ends here when it comes in from the bar before, or from the note before IN this bar
                stop = (e is v[0] and nm_ in tie_in_v.get(vi, set())) or nm_ in tied_from_before
                if stop:
                    ET.SubElement(n, "tie", type="stop")
                if ptied(p, e):
                    ET.SubElement(n, "tie", type="start")
                ET.SubElement(n, "voice").text = str(vi + 1)
                ET.SubElement(n, "type").text = e["type"]
                for _ in range(e["dots"]):
                    ET.SubElement(n, "dot")
                where = "%s%d" % (p["step"], p["octave"])
                cur = local.get(where, ka.get(p["step"], 0))
                # a note tied in from the bar before carries its accidental over the tie: none is printed (Sean
                # 2026-12-12, tiles 78/82: "it would be carried over from the tie")
                # 'n' = a natural the page PRINTS: drawn even where the key makes it natural (a courtesy sign), but
                # once a sign has stood at that place in the bar it holds, as on the page (Brahms p19 tiles 196-200)
                if not stop and (p["alter"] != cur or p["natural"] and where not in local):
                    ET.SubElement(n, "accidental").text = {-2: "flat-flat", -1: "flat", 0: "natural", 1: "sharp", 2: "double-sharp"}[p["alter"]]
                # a tie carries its accidental to the tied note only: a later note at that place prints its own
                # (Sean, Litolff p4 tile 16: "a natural sign before the second A")
                if not stop:
                    local[where] = p["alter"]
                if len(voices) > 1:
                    ET.SubElement(n, "stem").text = "up" if vi == 0 else "down"
                if bm and pi == 0:
                    ET.SubElement(n, "beam", number="1").text = bm
                    if bm2:
                        ET.SubElement(n, "beam", number="2").text = bm2
                nots = None
                if stop or ptied(p, e):
                    nots = ET.SubElement(n, "notations")
                    if stop:
                        t_ = ET.SubElement(nots, "tied", type="stop")
                        if len(voices) > 1:
                            t_.set("orientation", "over" if vi == 0 else "under")
                    if ptied(p, e):
                        t_ = ET.SubElement(nots, "tied", type="start")
                        if len(voices) > 1:
                            t_.set("orientation", "over" if vi == 0 else "under")
                if e["trem"] and pi == 0:
                    nots = nots if nots is not None else ET.SubElement(n, "notations")
                    orn = ET.SubElement(nots, "ornaments")
                    ET.SubElement(orn, "tremolo", type="single").text = str(int(e["trem"]))
    return m


def _hidden(pitches: List[str], tie: str, voice: int = 1, stem: Optional[str] = None) -> List[ET.Element]:
    out = []
    for i, nm in enumerate(pitches):
        step, octv, alt, _ = _pitch(nm)
        n = ET.Element("note", {"print-object": "no"})
        if i:
            ET.SubElement(n, "chord")
        pe = ET.SubElement(n, "pitch")
        ET.SubElement(pe, "step").text = step
        if alt:
            ET.SubElement(pe, "alter").text = str(alt)
        ET.SubElement(pe, "octave").text = str(octv)
        ET.SubElement(n, "duration").text = str(DIV)
        ET.SubElement(n, "tie", type=tie)
        ET.SubElement(n, "voice").text = str(voice)
        ET.SubElement(n, "type").text = "quarter"
        if stem:
            ET.SubElement(n, "stem").text = stem
        td = ET.SubElement(ET.SubElement(n, "notations"), "tied", type=tie)
        if stem:
            td.set("orientation", "over" if stem == "up" else "under")
        out.append(n)
    return out


def tied_out_by_voice(voices: List[List[dict]]) -> Dict[int, List[str]]:
    """{voice index: pitch names of its last event tied over into the next bar}."""
    out = {}
    for vi, v in enumerate(voices):
        if v and v[-1]["tie"] and not v[-1]["rest"]:
            out[vi] = [pname(p["step"], p["octave"], p["alter"]) for p in v[-1]["pitches"] if ptied(p, v[-1])]
    return out


def _hidden_bar(number: str, by_voice: Dict[int, List[str]], tie: str, mid: Optional[int] = None) -> ET.Element:
    bar = ET.Element("measure", number=number)
    for i, (vi, names) in enumerate(sorted(by_voice.items())):
        if i:
            b = ET.SubElement(bar, "backup")
            ET.SubElement(b, "duration").text = str(DIV)
        ns = _hidden(names, tie, vi + 1, ("up" if vi == 0 else "down") if len(by_voice) > 1 else None)
        if len(by_voice) == 1 and mid is not None:
            ds = [diatonic(*_pitch(nm)[:2]) for nm in names]
            for n, d_ in zip(ns, ds):
                if len(ds) > 1:
                    o = "over" if d_ == max(ds) else "under" if d_ == min(ds) else ("over" if d_ >= mid else "under")
                else:
                    o = "over" if d_ >= mid else "under"
                n.find("notations/tied").set("orientation", o)
        for n in ns:
            bar.append(n)
    return bar


def tied_out(voices: List[List[dict]]) -> List[str]:
    """Pitch names of the bar's last events that are tied over into the next bar."""
    out = []
    for v in voices:
        if v and v[-1]["tie"] and not v[-1]["rest"]:
            out += [pname(p["step"], p["octave"], p["alter"]) for p in v[-1]["pitches"] if ptied(p, v[-1])]
    return out


def score_xml(attrs: ET.Element, voices: List[List[dict]], prov: List[List[str]], bar_q: float,
              tie_in: Optional[List[str]] = None, marks=None, mprov=None) -> str:
    """A one-part score of the bar. A tie into or out of the bar is drawn the way the page draws it: to a hidden
    note in a short bar before or after (nothing else is drawn there)."""
    if tie_in is not None and not isinstance(tie_in, dict):
        tie_in = {0: list(tie_in)} if tie_in else {}
    # a voice tied in from a bar of one voice (a2 after a single line) takes the tie in every voice that holds it
    tie_in = {vi: names for vi, names in (tie_in or {}).items() if vi < len(voices)}
    m = measure_xml(attrs, voices, prov, bar_q, tie_in)
    add_marks(m, marks or [], mprov or [])
    add_graces(m, marks or [], mprov or [])
    slur_pre, slur_post = m.attrib.pop("_slur_pre", ""), m.attrib.pop("_slur_post", "")
    slur_side = {"start": m.attrib.pop("_slur_place_pre", "above"), "stop": m.attrib.pop("_slur_place_post", "above")}
    slur_double = m.attrib.pop("_slur_double", "")
    mid = middle_line(attrs)
    ms = [m]
    v1_notes = [e for e in (voices[0] if voices else []) if not e["rest"]]

    def first_name(e):
        p = e["pitches"][0]
        return pname(p["step"], p["octave"], p["alter"])

    def add_slur(bar_el, typ):
        n = next((x for x in bar_el.findall("note")), None)
        if n is not None:
            nots = n.find("notations")
            if nots is None:
                nots = ET.SubElement(n, "notations")
            for num, pl in ((("1", "above"), ("2", "below")) if slur_double else (("1", slur_side[typ]),)):
                ET.SubElement(nots, "slur", type=typ, number=num, placement=pl)

    if slur_pre and v1_notes and not tie_in:
        tie_in = {}
        pre = _hidden_bar("0", {0: [first_name(v1_notes[0])]}, "start", mid)
        for n in pre.findall("note"):      # an anchor for the slur only: no tie
            for x in n.findall("tie") + n.findall("notations/tied"):
                (n if x.tag == "tie" else n.find("notations")).remove(x)
        a = m.find("attributes")
        m.remove(a)
        pre.insert(0, a)
        add_slur(pre, "start")
        ms.insert(0, pre)
    elif tie_in:
        a = m.find("attributes")
        m.remove(a)
        pre = _hidden_bar("0", tie_in, "start", mid)
        pre.insert(0, a)
        if slur_pre:
            add_slur(pre, "start")
        ms.insert(0, pre)
    out = tied_out_by_voice(voices)
    if out:
        post = _hidden_bar("2", out, "stop", mid)
        if slur_post:
            add_slur(post, "stop")
        ms.append(post)
    elif slur_post and v1_notes:
        post = _hidden_bar("2", {0: [first_name(v1_notes[-1])]}, "stop", mid)
        for n in post.findall("note"):
            for x in n.findall("tie") + n.findall("notations/tied"):
                (n if x.tag == "tie" else n.find("notations")).remove(x)
        add_slur(post, "stop")
        ms.append(post)
    # a trill line running into the next bar ends on the hidden note after; one running in from the bar before starts
    # on the hidden note before (Litolff p9 timpani 251-252), so the tile draws the line over its own notes
    mk_ = [k_ for k_, _ in (marks or [])]
    if ("trill-line-start" in mk_) != ("trill-line-stop" in mk_) and v1_notes:
        into = "trill-line-start" in mk_
        if into and ms[-1] is m:
            post = _hidden_bar("2", {0: [first_name(v1_notes[-1])]}, "stop", mid)
            for n in post.findall("note"):
                for x in n.findall("tie") + n.findall("notations/tied"):
                    (n if x.tag == "tie" else n.find("notations")).remove(x)
            ms.append(post)
        if not into and ms[0] is m:
            pre = _hidden_bar("0", {0: [first_name(v1_notes[0])]}, "start", mid)
            for n in pre.findall("note"):
                for x in n.findall("tie") + n.findall("notations/tied"):
                    (n if x.tag == "tie" else n.find("notations")).remove(x)
            a = m.find("attributes")
            m.remove(a)
            pre.insert(0, a)
            ms.insert(0, pre)
        n = next((x for x in (ms[-1] if into else ms[0]).findall("note")), None)
        if n is not None:
            nots = n.find("notations")
            if nots is None:
                nots = ET.SubElement(n, "notations")
            orn = ET.SubElement(nots, "ornaments")
            if not into:
                ET.SubElement(orn, "trill-mark").set("print-object", "no")
            ET.SubElement(orn, "wavy-line", type="stop" if into else "start", number="1")
    score = ET.Element("score-partwise", version="4.0")
    sp = ET.SubElement(ET.SubElement(score, "part-list"), "score-part", id="P1")
    ET.SubElement(sp, "part-name").text = ""
    part = ET.SubElement(score, "part", id="P1")
    for x in ms:
        part.append(x)
    return ET.tostring(score, encoding="unicode")


def ev_words(e: dict) -> str:
    if e["rest"]:
        return "whole-bar rest" if e["whole"] else "rest " + ("dotted " if e["dots"] else "") + e["type"]
    ps = "+".join(pname(p["step"], p["octave"], p["alter"]) + (("(natural)" if p["alter"] == 0 else "(sign printed)") if p["natural"] else "")
                  for p in e["pitches"])
    w = "%s %s%s" % (ps, "dotted " if e["dots"] else "", e["type"])
    if e["trem"]:
        w += " with a slash on the stem" if int(e["trem"]) == 1 else " with %d slashes on the stem" % int(e["trem"])
    if e["tie"]:
        part = [p for p in e["pitches"] if not ptied(p, e)]
        w += " tied over" if not part else " (%s tied over)" % "+".join(
            pname(p["step"], p["octave"], p["alter"]) for p in e["pitches"] if ptied(p, e))
    return w


def ptied(p: dict, e: dict) -> bool:
    """Is this note of the event tied on? A chord tied whole ('A4+C5/4~') ties every note; 'A4+C5~/4' only C5."""
    return bool(p.get("tie", e["tie"]))


def words(voices: List[List[dict]], prov: List[List[str]]) -> str:
    parts = []
    for vi, (v, pv) in enumerate(zip(voices, prov)):
        keep = [i for i, e in enumerate(v) if not e.get("hidden")]       # a spacer prints nothing: not named
        v, pv = [v[i] for i in keep], [pv[i] for i in keep]
        ws, k = [], 0
        while k < len(v):
            j = k
            while j + 1 < len(v) and ev_words(v[j + 1]) == ev_words(v[k]) and pv[j + 1] == pv[k]:
                j += 1
            w = ev_words(v[k]) + (" x%d" % (j - k + 1) if j > k else "")
            ws.append(w + (" [added]" if pv[k] == "mine" else ""))
            k = j + 1
        parts.append(("voice %d: " % (vi + 1) if len(voices) > 1 else "") + ", ".join(ws))
    return " | ".join(parts)


# ───────────────────────────── marks: dynamics, words, fermatas ─────────────────────────────

DYNAMICS = {"ppp", "pp", "p", "mp", "mf", "f", "ff", "fff", "sf", "sfz", "fz", "fp", "sfp", "rf", "rfz"}


def parse_marks(s: str) -> List[Tuple[str, Optional[float]]]:
    """'p@0.5 cresc.@0.5 fermata@1' -> [(mark, onset)]; a mark with no @ has no onset (placed at the bar start)."""
    out = []
    for tok in (s or "").split():
        if "@" in tok:
            k, t = tok.rsplit("@", 1)
            out.append((k, float(t)))
        else:
            out.append((tok, None))
    return out


def norm_mark(w: str) -> Optional[str]:
    w = (w or "").strip().lower().replace("é", "e")
    if w in DYNAMICS:
        return w
    if w.startswith("cresc"):
        return "cresc."
    if w.startswith("dim"):
        return "dim."
    return None


def program_marks(m: ET.Element, divisions: int) -> List[Tuple[str, float]]:
    """Dynamics, cresc./dim. words and fermatas the program wrote in a bar, at their onsets (quarters)."""
    out = []
    t = 0
    last_onset = 0
    for el in m:
        if el.tag == "backup":
            t -= int(el.findtext("duration") or 0)
        elif el.tag == "forward":
            t += int(el.findtext("duration") or 0)
        elif el.tag == "direction":
            for d in el.findall("direction-type/dynamics/*"):
                k = norm_mark(d.tag)
                if k:
                    out.append((k, round(t / divisions, 4)))
            w = el.findtext("direction-type/words")
            k = norm_mark(w or "")
            if k:
                out.append((k, round(t / divisions, 4)))
        elif el.tag == "note":
            onset = last_onset if el.find("chord") is not None else t
            if el.find("notations/fermata") is not None and el.find("chord") is None:
                out.append(("fermata", round(onset / divisions, 4)))
            if el.find("chord") is None:
                last_onset = t
                onset = t
                t += int(el.findtext("duration") or 0)
    return sorted(set(out), key=lambda x: (x[1], x[0]))


def marks_provenance(mine: List[Tuple[str, Optional[float]]], prog: List[Tuple[str, float]]) -> List[str]:
    have = set(prog)
    kinds = {k for k, _ in prog}
    return ["program" if ((k, t) in have or (t is None and k in kinds)) else "mine" for k, t in mine]


def add_marks(meas: ET.Element, marks: List[Tuple[str, Optional[float]]], mprov: List[str]) -> None:
    """Put dynamics/words (below the staff) and fermatas (over the voice-1 note or rest) into a measure we built."""
    if not marks:
        return
    notes = [n for n in meas if n.tag in ("note", "backup")]
    # voice-1 notes with their onsets (in our DIV), first of each chord
    v1, t = [], 0
    for el in list(meas):
        if el.tag == "backup":
            break
        if el.tag == "note":
            if el.find("chord") is None:
                v1.append((t, el))
                t += int(el.findtext("duration") or 0)
    # voice 2's notes with their onsets (after the first backup)
    v2, t, in2 = [], 0, False
    for el in list(meas):
        if el.tag == "backup":
            if in2:
                break
            in2, t = True, 0
            continue
        if in2 and el.tag == "note" and el.find("chord") is None:
            if el.find("rest") is None and el.get("print-object") != "no":
                v2.append((t, el))
            t += int(el.findtext("duration") or 0)
    open_slurs, need_pre, need_post = 0, False, False
    need_through = any(k in ("slur-through", "slur2-through") for k, _ in marks)   # a slur from an earlier bar runs on
    double = any(k.startswith("slur2") for k, _ in marks)
    # a slur of one player goes on the notehead side, away from the stems (Sean 2026-12-27: "slurs and ties should
    # be note head side"): below where the stems of both its notes point up, above otherwise. The side is set once
    # every slur of the bar is placed (below); one slur per player in a two-voice bar stays above and below, and a
    # bar Sean read as below stays below.
    forced_below = any(k == "slurs-below" for k, _ in marks)      # the print has this bar's slurs below (Sean, Brahms p1 tile 104)
    stems = stem_dirs(meas)
    placed = []      # (slur element, its note, start/stop) of one player, sided after the loop
    meas.set("_slur_double", "1" if double else "")
    for (k, on), src in sorted(zip(marks, mprov), key=lambda x: (x[0][1] or 0.0, not x[0][0].endswith("-stop"))):
        orig_k = k
        k = k.replace("slur2-", "slur-")
        if k not in ("slur-start", "slur-stop") + ARTICS:
            continue
        q = int(round((on or 0.0) * DIV))
        is_double = orig_k.startswith("slur2-")
        # the mark sits on voice 1's note at its onset; where voice 1 rests there, on voice 2's (Brahms p8 Cl 136)
        t1 = next((el for tt, el in v1 if tt == q and el.find("rest") is None), None)
        t2 = next((el for tt, el in v2 if tt == q), None)
        two_voices = meas.find("backup") is not None
        if is_double and two_voices:
            # one slur per player: each player's own note, never both on one note of a two-voice bar
            ends = [(t_, num_, pl_) for t_, num_, pl_ in ((t1, "1", "above"), (t2, "2", "below")) if t_ is not None]
            for t_, num_, pl_ in ends:
                n_ = t_.find("notations")
                if n_ is None:
                    n_ = ET.SubElement(t_, "notations")
                if k == "slur-stop" and open_slurs == 0:
                    need_pre = True
                el = ET.SubElement(n_, "slur", type="start" if k == "slur-start" else "stop", number=num_, placement=pl_)
                if src == "mine":
                    el.set("color", MINE)
            if k == "slur-start":
                open_slurs += 1
            elif open_slurs > 0:
                open_slurs -= 1
            continue
        target = t1 if t1 is not None else t2
        if target is None:
            continue
        nots = target.find("notations")
        if nots is None:
            nots = ET.SubElement(target, "notations")
        t2 = None if not is_double else t2
        nots2 = None
        if t2 is not None:
            nots2 = t2.find("notations")
            if nots2 is None:
                nots2 = ET.SubElement(t2, "notations")
        if k in ARTICS:
            art = nots.find("articulations")
            if art is None:
                art = ET.SubElement(nots, "articulations")
            el = ET.SubElement(art, {"marcato": "strong-accent"}.get(k, k))
        else:
            if k == "slur-stop" and open_slurs == 0:
                need_pre = True
            elif k == "slur-stop":
                open_slurs -= 1
            else:
                open_slurs += 1
            for num, pl in ((("1", "above"), ("2", "below")) if is_double else (("1", ""),)):
                el = ET.SubElement(nots2 if (num == "2" and nots2 is not None) else nots, "slur",
                                   type="start" if k == "slur-start" else "stop", number=num)
                if pl:
                    el.set("placement", pl)
                else:
                    placed.append((el, target, "start" if k == "slur-start" else "stop"))
                if src == "mine":
                    el.set("color", MINE)
            continue
        if src == "mine":
            el.set("color", MINE)
    need_post = open_slurs > 0 or need_through
    need_pre = need_pre or need_through

    def side(*notes_):
        return "below" if forced_below or all(stems.get(id(n_)) == "up" for n_ in notes_) else "above"
    # pair each start with its stop; a stop with no start here comes from the bar before, a start with no stop runs on
    pre_side = post_side = ""
    pending = []
    for el, n_, typ in placed:
        if typ == "start":
            pending.append((el, n_))
        elif pending:
            el0, n0 = pending.pop()
            pl_ = side(n0, n_)
            el0.set("placement", pl_)
            el.set("placement", pl_)
        else:
            pl_ = side(n_)
            el.set("placement", pl_)
            pre_side = pre_side or pl_
    for el0, n0 in pending:
        pl_ = side(n0)
        el0.set("placement", pl_)
        post_side = pl_
    if need_through:      # a slur from an earlier bar runs over the whole bar: below only if every stem points up
        pre_side = post_side = side(*[el for _, el in v1]) if v1 else "above"
    meas.set("_slur_place_pre", pre_side or ("below" if forced_below else "above"))
    meas.set("_slur_place_post", post_side or ("below" if forced_below else "above"))
    # hairpins: a wedge from its onset to the next hairpin or dynamic, or the bar's end; clef changes at their place
    v1_end = max([tt for tt, _ in v1] + [0])
    # a hairpin runs to the next hairpin, dynamic, cresc./dim. word or its own stop mark, else to the bar's end
    starts = sorted({int(round((on or 0.0) * DIV)) for k, on in marks
                     if is_hairpin(k) or k in DYNAMICS or norm_mark(k) in ("cresc.", "dim.")})
    v1_els = [el for el in meas if el.tag in ("note", "backup")]
    first_backup = next((i for i, el in enumerate(list(meas)) if el.tag == "backup"), None)
    for (k, on), src in zip(marks, mprov):
        q = int(round((on or 0.0) * DIV))
        if k == "hairpin-stop":
            continue
        if is_hairpin(k) and any(k2 == "hairpin-stop" and int(round((o2 or 0.0) * DIV)) == q for k2, o2 in marks):
            continue          # it ends where it stands (a wedge carried in that stops on the bar's first note)
        if is_hairpin(k):
            nxt = next((x for x in starts if x > q), None)
            start_el = next((el for tt, el in v1 if tt >= q), None)
            stop_el = next((el for tt, el in v1 if nxt is not None and tt >= nxt), None)
            if start_el is None:
                continue
            d = ET.Element("direction", placement="below")
            w = ET.SubElement(ET.SubElement(d, "direction-type"), "wedge",
                              type="diminuendo" if ("dim" in k or "decresc" in k) else "crescendo", number="1")
            if src == "mine":
                w.set("color", MINE)
            meas.insert(list(meas).index(start_el), d)
            d2 = ET.Element("direction", placement="below")
            ET.SubElement(ET.SubElement(d2, "direction-type"), "wedge", type="stop", number="1")
            if stop_el is not None:
                meas.insert(list(meas).index(stop_el), d2)
            else:
                fb = next((i for i, el in enumerate(list(meas)) if el.tag == "backup"), None)
                if fb is None:
                    meas.append(d2)
                else:
                    meas.insert(fb, d2)
        elif clef_of(k):
            a_ = ET.Element("attributes")
            c_ = ET.SubElement(a_, "clef")
            sign, line = clef_of(k)
            ET.SubElement(c_, "sign").text = sign
            ET.SubElement(c_, "line").text = str(line)
            tgt = next((el for tt, el in v1 if tt >= q), None)
            if tgt is not None and q > 0:
                meas.insert(list(meas).index(tgt), a_)
            elif tgt is None:
                fb = next((i for i, el in enumerate(list(meas)) if el.tag == "backup"), None)
                meas.append(a_) if fb is None else meas.insert(fb, a_)
    marks_left = [(m_, p_) for m_, p_ in zip(marks, mprov)
                  if not m_[0].startswith(("slur", "key=")) and m_[0] not in ARTICS and not is_hairpin(m_[0])
                  and not clef_of(m_[0]) and m_[0] != FREE_TIME]
    marks, mprov = [m_ for m_, _ in marks_left], [p_ for _, p_ in marks_left]
    meas.set("_slur_pre", "1" if need_pre else "")
    meas.set("_slur_post", "1" if need_post else "")
    dyn_at = {int(round((on or 0.0) * DIV)) for k, on in marks if k in DYNAMICS}
    # words above the staff at one note are drawn as one line ("unis. pizz."), or Verovio prints them on top of
    # each other (Brahms p1 tile 50)
    merged, mprov2, seen = [], [], {}
    for (k, on), src in zip(marks, mprov):
        if k.lower() in WORDS_ABOVE:
            key = on or 0.0
            if key in seen:
                i_ = seen[key]
                merged[i_] = (merged[i_][0] + "\n" + k, on)   # one above the other (Sean, tile 50)
                if src == "mine":
                    mprov2[i_] = "mine"
                continue
            seen[key] = len(merged)
        merged.append((k, on))
        mprov2.append(src)
    marks, mprov = merged, mprov2
    # words below the staff at one note are one line ("dolce sempre"; Brahms p14 tile 172 drew them overlapped)
    merged, mprov2, seen = [], [], {}
    for (k, on), src in zip(marks, mprov):
        if is_word_below(k):
            key = on or 0.0
            if key in seen:
                i_ = seen[key]
                merged[i_] = (merged[i_][0] + " " + k, on)
                if src == "mine":
                    mprov2[i_] = "mine"
                continue
            seen[key] = len(merged)
        merged.append((k, on))
        mprov2.append(src)
    marks, mprov = merged, mprov2
    # dynamics first, so a word at a dynamic's note joins the dynamic's own direction, printed after it ("p dim.")
    order = sorted(range(len(marks)), key=lambda i: marks[i][0] not in DYNAMICS)
    marks, mprov = [marks[i] for i in order], [mprov[i] for i in order]
    dyn_dir: Dict[int, ET.Element] = {}
    for (k, on), src in zip(marks, mprov):
        q = int(round((on or 0.0) * DIV))
        # a word at a dynamic's note: its own direction (a dynamic and words in one direction draw the dynamic as a
        # missing glyph), led by spaces so Verovio sets it under the dynamic, not on top of it
        lead = "\u00a0\u00a0\u00a0" if is_word_below(k) and q in dyn_dir else ""
        target = next((el for tt, el in v1 if tt == q), v1[0][1] if v1 else None)
        if target is None:
            continue
        col = MINE if src == "mine" else None
        if k == "fermata2":       # the lower voice's own fermata, drawn under it (Sean, Litolff p9 oboe 268)
            t2, tgt2, in2 = 0, None, False
            for el in list(meas):
                if el.tag == "backup":
                    if in2:
                        break
                    in2, t2 = True, 0
                    continue
                if in2 and el.tag == "note" and el.find("chord") is None:
                    if t2 == q:
                        tgt2 = el
                        break
                    t2 += int(el.findtext("duration") or 0)
            if tgt2 is not None:
                nots = tgt2.find("notations")
                if nots is None:
                    nots = ET.SubElement(tgt2, "notations")
                f = ET.SubElement(nots, "fermata", type="inverted")
                if col:
                    f.set("color", col)
            continue
        if k == "fermata":
            nots = target.find("notations")
            if nots is None:
                nots = ET.SubElement(target, "notations")
            f = ET.SubElement(nots, "fermata", type="upright")
            if col:
                f.set("color", col)
            continue
        if k == "tr":
            nots = target.find("notations")
            if nots is None:
                nots = ET.SubElement(target, "notations")
            orn = ET.SubElement(nots, "ornaments")
            tm = ET.SubElement(orn, "trill-mark")
            if col:
                tm.set("color", col)
            continue
        if k in ("trill-line-start", "trill-line-stop"):
            # the wavy line after "tr", held over the notes it covers (Sean 2026-12-17, Litolff p9 timpani 251-252:
            # "the trill line extending from the first note over the top of the second note")
            nots = target.find("notations")
            if nots is None:
                nots = ET.SubElement(target, "notations")
            orn = nots.find("ornaments")
            if orn is None:
                orn = ET.SubElement(nots, "ornaments")
            wl = ET.SubElement(orn, "wavy-line", type="start" if k.endswith("start") else "stop", number="1")
            if col:
                wl.set("color", col)
            continue
        if k.startswith("grace-"):
            continue          # drawn as notes below
        if k.startswith("rehearsal-"):
            d = ET.Element("direction", placement="above")
            r_ = ET.SubElement(ET.SubElement(d, "direction-type"), "rehearsal", enclosure="square")
            r_.text = k[len("rehearsal-"):]
            if col:
                r_.set("color", col)
            meas.insert(list(meas).index(v1[0][1]) if v1 else 1, d)
            continue
        # "below:" before a word sets it under the staff where the page prints it there (Sean 2026-12-17, Litolff
        # p9 bassi 262: "the word Bassi underneath it"), though the same word stands above elsewhere
        forced_below = k.startswith(BELOW)
        if forced_below:
            k = k[len(BELOW):]
        d = ET.Element("direction", placement="below" if forced_below else
                       "above" if k.lower().split()[0] in WORDS_ABOVE else "below")
        dt = ET.SubElement(d, "direction-type")
        if k in DYNAMICS:
            dy = ET.SubElement(dt, "dynamics")
            if col:
                dy.set("color", col)
            ET.SubElement(dy, k)
        else:
            w = ET.SubElement(dt, "words")
            w.text = lead + k
            if col:
                w.set("color", col)
        # no note starts where the word is printed (dim. half-way through a held note): set it after the last note
        # begun before it, moved on by the difference, not on top of that note's own marks (Brahms p25 tile 120)
        before = [(tt, el) for tt, el in v1 if tt <= q]
        if before and before[-1][0] < q and not any(tt == q for tt, _ in v1):
            target = before[-1][1]
            ET.SubElement(d, "offset").text = str(q - before[-1][0])
        idx = list(meas).index(target)
        meas.insert(idx, d)
        if k in DYNAMICS:
            dyn_dir[q] = d


def is_word_below(k: str) -> bool:
    """A printed word drawn below the staff (cresc., dim., dolce, espr. ...): not a dynamic, fermata, trill, grace,
    rehearsal letter or one of the words printed above."""
    if k.startswith(BELOW):
        return True
    return bool(k) and k not in DYNAMICS and k not in ("fermata", "fermata2", "tr", "trill-line-start", "trill-line-stop") and not k.startswith(("rehearsal-", "grace-")) \
        and k.lower().split()[0] not in WORDS_ABOVE


# free-time: a bar in no meter, held to no bar sum and never drawn (Sean 2026-12-17, Litolff p9 oboe 268: "The
# cadenza is free time so it has no specific meter")
FREE_TIME = "free-time"

BELOW = "below:"

WORDS_ABOVE = {"adagio.", "adagio", "ten.", "arco.", "1.", "2.", "a2", "a 2", "pizz.", "pizz", "arco", "unis.", "div.", "solo", "tutti",
               "vcl.", "vc.", "basso", "basso.", "bassi", "bassi.", "cb."}


def add_graces(meas: ET.Element, marks: List[Tuple[str, Optional[float]]], mprov: List[str]) -> None:
    """grace-X@t marks as small 16th notes, beamed, in voice 1: before the note at onset t, or after the bar's last
    note when t lies past it (after-graces, e.g. the turn ending a trill: Sean, Brahms p1 tile 35)."""
    gr = [((k[6:], on), src) for (k, on), src in zip(marks, mprov) if k.startswith("grace-")]
    if not gr:
        return
    v1, t = [], 0
    for el in list(meas):
        if el.tag == "backup":
            break
        if el.tag == "note" and el.find("chord") is None:
            v1.append((t, el))
            t += int(el.findtext("duration") or 0)
    by_on: Dict[int, list] = {}
    for (nm, on), src in gr:
        by_on.setdefault(int(round((on or 0.0) * DIV)), []).append((nm, src))
    for q, notes in sorted(by_on.items()):
        target = next((el for tt, el in v1 if tt >= q), None)
        els = []
        for i, (nm, src) in enumerate(notes):
            step, octv, alt, nat = _pitch(nm)
            n = ET.Element("note")
            if src == "mine":
                n.set("color", MINE)
            ET.SubElement(n, "grace")
            pe = ET.SubElement(n, "pitch")
            ET.SubElement(pe, "step").text = step
            if alt:
                ET.SubElement(pe, "alter").text = str(alt)
            ET.SubElement(pe, "octave").text = str(octv)
            ET.SubElement(n, "voice").text = "1"
            ET.SubElement(n, "type").text = "16th"
            if nat or alt:
                ET.SubElement(n, "accidental").text = {-1: "flat", 0: "natural", 1: "sharp"}.get(alt, "natural")
            if len(notes) > 1:
                pos = "begin" if i == 0 else "end" if i == len(notes) - 1 else "continue"
                ET.SubElement(n, "beam", number="1").text = pos
                ET.SubElement(n, "beam", number="2").text = pos
            els.append(n)
        kids = list(meas)
        if target is not None:
            at = kids.index(target)
        else:
            at = next((i for i, el in enumerate(kids) if el.tag == "backup"), len(kids))
        for j, n in enumerate(els):
            meas.insert(at + j, n)


def marks_words(marks: List[Tuple[str, Optional[float]]], mprov: List[str]) -> str:
    if not marks:
        return ""
    ws = []
    for (k, on), src in zip(marks, mprov):
        w = "fermata" if k == "fermata" else k
        ws.append(w + (" [added]" if src == "mine" else ""))
    return "marks: " + ", ".join(ws)


# ───────────────────────────── the program's bar written in this file's grammar (a draft to fill from) ─────────────

_DUR = {4.0: "1", 2.0: "2", 1.0: "4", 0.5: "8", 0.25: "16", 0.125: "32"}


def event_text(e: dict) -> str:
    if e["rest"] and e["whole"]:
        return "R"
    q = e["dur_q"] or 0.0
    base, dots = q, 0
    for d in (0, 1, 2):
        b = q / (2 - 0.5 ** d) if d else q
        if round(b, 4) in _DUR:
            base, dots = round(b, 4), d
            break
    dur = _DUR.get(base, "?") + "." * dots
    if e["rest"]:
        return "r/" + dur
    whole_tie = e["tie"] and all(ptied(p, e) for p in e["pitches"])
    ps = "+".join(pname(p["step"], p["octave"], p["alter"]) + ("~" if ptied(p, e) and not whole_tie else "")
                  for p in e["pitches"])
    return ps + "/" + dur + ("~" if whole_tie else "") + ("*" * int(e.get("trem") or 0))


def voices_text(voices: List[List[dict]]) -> str:
    out = []
    for v in voices:
        toks = [event_text(e) for e in v]
        run = []
        for t in toks:      # X X X -> X*3 only for plain events (no '*' already)
            if run and run[-1][0] == t and "*" not in t:
                run[-1][1] += 1
            else:
                run.append([t, 1])
        out.append(" ".join(t if n == 1 else "%s*%d" % (t, n) for t, n in run))
    return " || ".join(out) if out else "?"


CLEFS = {"tenor": ("C", 4), "alto": ("C", 3), "bass": ("F", 4), "treble": ("G", 2)}


def clef_of(k: str):
    """'clef-tenor', 'tenor-clef', 'clef-bass' ... -> (sign, line); else None."""
    k = (k or "").lower()
    if "clef" not in k:
        return None
    for nm, v in CLEFS.items():
        if nm in k:
            return v
    return None


def is_hairpin(k: str) -> bool:
    return "hairpin" in (k or "").lower()


BOTTOM_LINE = {("G", 2): ("E", 4), ("F", 4): ("G", 2), ("C", 3): ("F", 3), ("C", 4): ("D", 3), ("C", 1): ("C", 4)}


def stem_dirs(meas: ET.Element) -> Dict[int, str]:
    """The stem direction of each of voice 1's notes (first of a chord), keyed by id(): a stem printed in the bar is
    kept; else a beamed group, or a note on its own, takes its stem from the note farthest from the middle line --
    down where that note is on or above the line, up where it is below. A slur or tie goes on the other side."""
    mid = middle_line(meas.find("attributes"))
    out: Dict[int, str] = {}
    if mid is None:
        return out
    groups, cur = [], None
    first = None
    for el in list(meas):
        if el.tag == "backup":
            break
        if el.tag != "note" or el.find("rest") is not None or el.get("print-object") == "no":
            continue
        if el.find("chord") is None:
            first = el
            b = el.findtext("beam[@number='1']")
            if cur is not None:
                cur.append([el, []])
                if b == "end":
                    cur = None
            elif b == "begin":
                cur = [[el, []]]
                groups.append(cur)
            else:
                groups.append([[el, []]])
        if first is None:
            continue
        p = el.find("pitch")
        if p is not None:
            g = cur if cur is not None else groups[-1]
            g[-1][1].append(diatonic(p.findtext("step"), int(p.findtext("octave"))))
    for g in groups:
        pos = [d for _, ds in g for d in ds]
        if not pos:
            continue
        d_ = "down" if max(pos) - mid >= mid - min(pos) else "up"
        for el, _ in g:
            out[id(el)] = el.findtext("stem") or d_
    return out


def diatonic(step: str, octave: int) -> int:
    return int(octave) * 7 + "CDEFGAB".index(step)


def undiatonic(d: int):
    return "CDEFGAB"[d % 7], d // 7


def bottom_line(attrs) -> Optional[int]:
    """The diatonic step of the staff's bottom line under the clef in these attributes."""
    if attrs is None:
        return None
    c = attrs.find("clef")
    if c is None:
        return None
    k = BOTTOM_LINE.get((c.findtext("sign"), int(c.findtext("line") or 0)))
    return diatonic(*k) if k else None


def middle_line(attrs) -> Optional[int]:
    b = bottom_line(attrs)
    return None if b is None else b + 4
