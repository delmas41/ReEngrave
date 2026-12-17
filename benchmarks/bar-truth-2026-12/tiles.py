"""2.448 step 2: side-by-side bar tiles -- the printed bar beside OUR reading of it, one staff, one bar each.

    PYTHONPATH=. python3 benchmarks/bar-truth-2026-12/tiles.py --read DIR --plate litolff --page 2 --out OUTDIR

LEFT  the bar cut from the page (600 dpi), with the staff's own clef and key signature from the start of its system
      placed in front of it (cut off by a thin grey gap) so pitch can be read; nothing of ours is drawn on it.
RIGHT our reading of that bar, engraved by Verovio from the WRITTEN MusicXML (one part, one bar, its clef/key/meter),
      blue where the product writes a guess, red where it writes an unread bar -- plus one plain line of text.

Every tile has a number unique on the page; `key.json` maps number -> place (edition, pdf page, system, staff, cell),
the MusicXML part and bar, and the text shown. Our reading is a PRE-FILL, never truth.
"""
from __future__ import annotations

import argparse
import copy
import json
import pathlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple

import fitz
from PIL import Image, ImageDraw, ImageFont, ImageOps

from tools.omr.staged import lane_report as LR

import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("bt_fill", str(pathlib.Path(__file__).with_name("fill.py")))
F = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(F)

GUESS = "#1F6FEB"
RED = "#D00000"
TYPE_WORD = {"whole": "whole", "half": "half", "quarter": "quarter", "eighth": "eighth", "16th": "16th",
             "32nd": "32nd", "64th": "64th", "breve": "breve"}
FONT = "/System/Library/Fonts/Helvetica.ttc"
EDITION = {"litolff": "imslp984073", "brahms": "imslp317803"}


def font(size: int, bold: bool = False):
    try:
        return ImageFont.truetype(FONT, size, index=1 if bold else 0)
    except OSError:
        return ImageFont.load_default()


# ───────────────────────────── the page and its cells ─────────────────────────────

def page_image(plate: str, page: int, dpi: int = 600) -> Image.Image:
    pdf = LR.LIB / LR.PLATES[plate]["pdf"]
    pix = fitz.open(str(pdf))[page].get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
    return Image.frombytes("L", (pix.width, pix.height), pix.samples)


def cell_geometry(slice_dir: pathlib.Path, page: int) -> Tuple[Dict[tuple, list], Dict[tuple, dict]]:
    """`{(system, staff, cell): cell_box}` and `{(system, staff): {x0, header_x1, lines}}` from the record."""
    cells: Dict[tuple, list] = {}
    staves: Dict[tuple, dict] = {}
    pre = "/%d/" % page
    with open(slice_dir / "observations.jsonl") as fh:
        for line in fh:
            o = json.loads(line)
            s = o.get("subject") or ""
            if pre not in s[:12]:
                continue
            parts = s.split("/")
            q = o.get("quantity")
            if parts[0] == "cell" and q == "cell_box" and int(parts[1]) == page:
                cells[(int(parts[2]), int(parts[3]), int(parts[4]))] = o["value"]
            elif parts[0] == "staff" and int(parts[1]) == page:
                k = (int(parts[2]), int(parts[3]))
                st = staves.setdefault(k, {"x0": None, "header_x1": None, "lines": None})
                if q == "staff_extent":
                    st["x0"] = o["value"][0]
                elif q == "staff_lines":
                    st["lines"] = o["value"]
                elif q == "claimed_area" and (o.get("detail") or {}).get("owner") in ("clef", "key_signature") \
                        and isinstance(o["value"], list) and len(o["value"]) == 4 \
                        and all(isinstance(v, (int, float)) for v in o["value"]) \
                        and (o.get("detail") or {}).get("standing") in ("READ", "NARROWED", "GUESSED"):
                    st["header_x1"] = max(st["header_x1"] or 0, o["value"][2])
    return cells, staves


def left_image(img: Image.Image, cells, staves, key: tuple, clef_at: Optional[Tuple[int, float]] = None) -> Image.Image:
    """The bar, after its staff's system-start header (clef, key, meter); `clef_at` = (cell, fraction of that bar)
    of the last clef printed on this staff EARLIER in the system: a piece of print around it goes between the two
    (Sean 2026-12-16, Litolff p6 bassoons: the tenor clef printed at the end of bar 145 was on no later tile, so
    146-152 looked like bass clef -- "in the way that you cut the tiles for me, it was probably impossible to tell")."""
    s, st, c = key
    x0, y0, x1, y1 = cells[key]
    bar = img.crop((int(x0), int(y0), int(x1), int(y1)))
    if c == 0:
        return bar
    sv = staves.get((s, st)) or {}
    c0 = cells[(s, st, 0)]
    x0s = sv.get("x0") or c0[0]
    # a staff whose recorded start lies past its first bar (Litolff p3 system 1): the first bar's own left edge
    hx0 = (x0s if c0[0] <= x0s < c0[0] + 0.5 * (c0[2] - c0[0]) else c0[0]) - 4
    ln = sv.get("lines") or []
    sp = (ln[-1] - ln[0]) / 4.0 if len(ln) == 5 else 16.0
    # clef + key + meter: never past 12 staff spaces, never past the first bar (Sean 2026-12-12: the Fag 18-24 tiles
    # showed the whole system because a clef/key claim on that staff ran across it)
    hx1 = min((sv.get("header_x1") or (hx0 + 90)) + 8, hx0 + 12 * sp, c0[2])
    if hx1 <= hx0 + 4:        # a header box left of where the crop starts (Brahms p4 Cb, system 1): no header read
        hx1 = min(hx0 + 90, hx0 + 12 * sp, c0[2])
    head = img.crop((int(hx0), int(y0), int(hx1), int(y1)))
    pieces = [head]
    if clef_at is not None and clef_at[0] < c and (s, st, clef_at[0]) in cells:
        cx0, _, cx1, _ = cells[(s, st, clef_at[0])]
        # the system's first bar holds the clef/key/meter header: its music starts after it (Sean 2026-12-16,
        # Litolff p8 bassoon 228: the bass clef after the eighth rest was cut from the header's tenor clef instead)
        if clef_at[0] == 0:
            cx0 = max(cx0, hx1)
        px = cx0 + (cx1 - cx0) * min(max(clef_at[1], 0.0), 1.0)
        # a mid-bar clef stands just BEFORE the note it changes, and notes are not evenly spaced: reach further right
        a_, b_ = (cx1 - 5 * sp, cx1 + 2) if clef_at[1] >= 0.999 else (px - 4 * sp, px + 6 * sp)
        a_, b_ = max(a_, cx0), min(b_, cx1 + 2)
        if b_ - a_ > 4:
            pieces.append(img.crop((int(a_), int(y0), int(b_), int(y1))))
    pieces.append(bar)
    gap = 14
    out = Image.new("L", (sum(p.width for p in pieces) + gap * (len(pieces) - 1), bar.height), 255)
    d = ImageDraw.Draw(out)
    x = 0
    for i, p_ in enumerate(pieces):
        if i:
            d.rectangle((x + 4, 0, x + gap - 5, bar.height), fill=200)
            x += gap
        out.paste(p_, (x, 0))
        x += p_.width
    return out


# ───────────────────────────── the written file ─────────────────────────────

def staff_parts(root: ET.Element, page: int) -> Dict[Tuple[int, int], str]:
    """(system, staff) -> the part id whose written notes sit on that staff (most notes wins; ties to the first)."""
    votes: Dict[Tuple[int, int], Dict[str, int]] = {}
    for p in root.findall("part"):
        for n in p.iter("note"):
            m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/", n.get("rg") or "")
            if m and int(m.group(1)) == page:
                k = (int(m.group(2)), int(m.group(3)))
                votes.setdefault(k, {})
                votes[k][p.get("id")] = votes[k].get(p.get("id"), 0) + 1
    return {k: max(v.items(), key=lambda kv: (kv[1], -int(kv[0][1:])))[0] for k, v in votes.items()}


def cell_measures(root: ET.Element, page: int) -> Dict[Tuple[int, int], str]:
    """(system, cell) -> written bar number, by the written notes' own keys (every staff votes)."""
    votes: Dict[Tuple[int, int], Dict[str, int]] = {}
    for p in root.findall("part"):
        for m in p.findall("measure"):
            for n in m.iter("note"):
                g = re.match(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/", n.get("rg") or "")
                if g and int(g.group(1)) == page:
                    k = (int(g.group(2)), int(g.group(4)))
                    votes.setdefault(k, {})
                    votes[k][m.get("number")] = votes[k].get(m.get("number"), 0) + 1
    return {k: max(v.items(), key=lambda kv: kv[1])[0] for k, v in votes.items()}


def mini_score(root: ET.Element, part_id: str, number: str) -> Tuple[Optional[str], Optional[ET.Element]]:
    """A one-part, one-bar MusicXML of the written bar, with the clef/key/meter in force there; and the bar itself."""
    part = [p for p in root.findall("part") if p.get("id") == part_id][0]
    name = [sp for sp in root.iter("score-part") if sp.get("id") == part_id][0]
    state: Dict[str, ET.Element] = {}
    target = None
    for m in part.findall("measure"):
        for a in m.findall("attributes"):
            for ch in a:
                state[ch.tag if ch.tag != "clef" else "clef"] = ch
        if m.get("number") == number:
            target = m
            break
    if target is None:
        return None, None
    m = copy.deepcopy(target)
    for a in m.findall("attributes"):
        m.remove(a)
    for d in list(m.findall("direction")):
        if d.find("direction-type/words") is not None:
            m.remove(d)
    for el in list(m):
        if el.tag in ("print", "barline"):
            m.remove(el)
    attrs = ET.Element("attributes")
    for tag in ("divisions", "key", "time", "staves", "clef"):
        if tag in state:
            attrs.append(copy.deepcopy(state[tag]))
    m.insert(0, attrs)
    m.set("number", "1")
    score = ET.Element("score-partwise", version="4.0")
    pl = ET.SubElement(score, "part-list")
    sp = ET.SubElement(pl, "score-part", id="P1")
    ET.SubElement(sp, "part-name").text = ""
    p = ET.SubElement(score, "part", id="P1")
    p.append(m)
    return ET.tostring(score, encoding="unicode"), target


def _divisions(root: ET.Element, part_id: str, number: str) -> int:
    d = 1
    for p in root.findall("part"):
        if p.get("id") != part_id:
            continue
        for m in p.findall("measure"):
            x = m.findtext("attributes/divisions")
            if x:
                d = int(x)
            if m.get("number") == number:
                break
    return d


def pitch_name(n: ET.Element) -> str:
    p = n.find("pitch")
    if p is None:
        u = n.find("unpitched")
        return "unpitched" if u is None else "%s%s" % (u.findtext("display-step"), u.findtext("display-octave"))
    alt = p.findtext("alter")
    acc = {"-1": "b", "1": "#", "-2": "bb", "2": "x", "0": ""}.get((alt or "0").split(".")[0], alt or "")
    return "%s%s%s" % (p.findtext("step"), acc, p.findtext("octave"))


def value_words(n: ET.Element) -> str:
    t = TYPE_WORD.get(n.findtext("type") or "", n.findtext("type") or "?")
    dots = len(n.findall("dot"))
    tm = n.find("time-modification")
    w = ("double-dotted " if dots == 2 else "dotted " if dots == 1 else "") + t
    if tm is not None:
        w += " (%s:%s tuplet)" % (tm.findtext("actual-notes"), tm.findtext("normal-notes"))
    return w


def plain_words(w: str) -> str:
    m = re.match(r"does not add up: should hold ([\d.]+), counted ([\d./ ]+) \(quarters\)", w)
    if m:
        return "RED bar: our notes add up to %s quarters, the bar holds %s" % (m.group(2), m.group(1))
    return w


def bar_text(m: ET.Element) -> Tuple[str, dict]:
    """One plain line: the events in order per voice, and what the product marks (blue guess, red unread)."""
    voices: Dict[str, List[str]] = {}
    flags = {"blue": 0, "red": 0, "words": []}
    last_chord: Optional[List] = None
    for el in m:
        if el.tag == "direction":
            w = el.find("direction-type/words")
            if w is not None and (w.text or "").strip():
                flags["words"].append(plain_words(w.text.strip()))
                if (w.get("color") or "").upper() == RED:
                    flags["red"] += 1
            continue
        if el.tag != "note":
            continue
        if el.get("print-object") == "no":
            continue
        v = el.findtext("voice") or "1"
        col = (el.get("color") or (el.find("notehead").get("color") if el.find("notehead") is not None else "") or "").upper()
        mark = ""
        if col == GUESS:
            mark = " (blue)"
            flags["blue"] += 1
        elif col == RED:
            mark = " (red)"
            flags["red"] += 1
        if el.find("rest") is not None:
            r = el.find("rest")
            word = "whole-bar rest" if r.get("measure") == "yes" else "rest " + value_words(el)
            voices.setdefault(v, []).append(word + mark)
            last_chord = None
            continue
        tie = " tied over" if any(t.get("type") == "start" for t in el.findall("tie")) else ""
        acc = el.findtext("accidental")
        accw = " (%s printed)" % acc if acc else ""
        if el.find("chord") is not None and last_chord is not None:
            last_chord[0] += "+" + pitch_name(el) + accw
            voices[v][-1] = "%s %s%s%s" % (last_chord[0], last_chord[1], last_chord[2], last_chord[3] or mark)
            continue
        last_chord = [pitch_name(el) + accw, value_words(el), tie, mark]
        voices.setdefault(v, []).append("%s %s%s%s" % tuple(last_chord))
    if not voices:
        txt = "nothing written"
    elif len(voices) == 1:
        txt = ", ".join(next(iter(voices.values())))
    else:
        txt = " | ".join("voice %s: %s" % (k, ", ".join(x)) for k, x in sorted(voices.items()))
    if flags["words"]:
        txt += "   [%s]" % "; ".join(flags["words"])
    return txt, flags


def render_ours(xml: str, tmp: pathlib.Path, name: str) -> Image.Image:
    import verovio
    tk = verovio.toolkit()
    tk.setOptions({"pageWidth": 1400, "pageHeight": 600, "scale": 60, "adjustPageHeight": True, "adjustPageWidth": True,
                   "header": "none", "footer": "none", "breaks": "none", "pageMarginLeft": 20, "pageMarginRight": 20,
                   "pageMarginTop": 10, "pageMarginBottom": 10, "svgViewBox": False,
                   "measureMinWidth": 15})   # a bar of one whole rest was drawn too narrow and looked cut off
    tk.loadData(xml)
    svg = tmp / (name + ".svg")
    png = tmp / (name + ".png")
    svg.write_text(tk.renderToSVG(1))
    (tmp / (name + ".xml")).write_text(xml)
    subprocess.run(["rsvg-convert", "-b", "white", "-z", "1.6", "-o", str(png), str(svg)], check=True)
    im = Image.open(png).convert("RGB")
    bbox = ImageOps.invert(im.convert("L")).getbbox()
    return im.crop(bbox) if bbox else im


# ───────────────────────────── a tile and a sheet ─────────────────────────────

def tile(num: int, title: str, left: Image.Image, right: Image.Image, text: str, h: int = 230, width: int = 1150,
         label: str = "ours", ask: Optional[str] = None) -> Image.Image:
    lf = left.convert("RGB")
    lf = lf.resize((max(1, int(lf.width * h / lf.height)), h), Image.LANCZOS)
    rh = min(h, int(right.height * 1.0)) if right.height < h else h
    rt = right.resize((max(1, int(right.width * rh / right.height)), rh), Image.LANCZOS)
    half = (width - 60) // 2
    if lf.width > half:
        lf = lf.resize((half, int(lf.height * half / lf.width)), Image.LANCZOS)
    if rt.width > half:
        rt = rt.resize((half, int(rt.height * half / rt.width)), Image.LANCZOS)
    f_num, f_lab, f_txt = font(40, True), font(20), font(24)
    # wrap the text line
    words, lines, cur = text.split(" "), [], ""
    d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    for w in words:
        t = (cur + " " + w).strip()
        if d0.textlength(label + ": " + t, font=f_txt) > width - 40 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    top = 56
    body = max(lf.height, rt.height)
    H = top + 24 + body + 14 + 32 * (len(lines) + (1 if ask else 0)) + 16
    out = Image.new("RGB", (width, H), "white")
    d = ImageDraw.Draw(out)
    d.text((16, 8), str(num), fill="black", font=f_num)
    d.text((16 + d.textlength(str(num), font=f_num) + 16, 20), title, fill=(90, 90, 90), font=font(24))
    d.text((20, top), "print", fill=(120, 120, 120), font=f_lab)
    d.text((40 + half, top), label, fill=(120, 120, 120), font=f_lab)
    out.paste(lf, (20, top + 24))
    out.paste(rt, (40 + half, top + 24 + (body - rt.height) // 2))
    y = top + 24 + body + 14
    for i, ln in enumerate(lines):
        d.text((20, y), (label + ": " if i == 0 else "      ") + ln, fill="black", font=f_txt)
        y += 32
    if ask:
        d.text((20, y), "QUESTION: " + ask, fill=(0, 0, 0), font=font(24, True))
        y += 32
    d.line((0, H - 2, width, H - 2), fill=(170, 170, 170), width=3)
    return out


def sheet(tiles: List[Image.Image], header: str, width: int = 1150) -> Image.Image:
    f = font(28, True)
    hl = header.split("\n")
    top = 20 + 40 * len(hl)
    H = top + sum(t.height for t in tiles)
    out = Image.new("RGB", (width, H), "white")
    for i, ln in enumerate(hl):
        ImageDraw.Draw(out).text((16, 14 + 40 * i), ln, fill="black" if i == 0 else (150, 70, 0), font=f)
    y = top
    for t in tiles:
        out.paste(t, (0, y))
        y += t.height
    return out


def filled_entry(root: ET.Element, part: Optional[str], bar: Optional[str], m: Optional[ET.Element],
                 reading: Optional[dict], prev: Optional[dict] = None, clef_start: Optional[tuple] = None) -> dict:
    """My filled reading of one bar: its one-bar score (my additions orange), its plain line, and per event
    whether the program wrote it. A bar with no reading line is an error: every bar of the page is filled."""
    if reading is None:
        raise SystemExit("no filled reading for part %s bar %s" % (part, bar))
    voices = F.parse_bar(reading["events"])
    prog = F.program_events(m) if m is not None else []
    prov = F.provenance(voices, prog)
    attrs = None
    if part and bar:
        xml0, _ = mini_score(root, part, bar)
        if xml0 is not None:
            attrs = ET.fromstring(xml0).find("part/measure/attributes")
    if attrs is None:
        raise SystemExit("no attributes in force for part %s bar %s" % (part, bar))
    if clef_start is not None:     # the clef my reading has in force here (its own clef marks), not the program's
        attrs = copy.deepcopy(attrs)
        for c_ in attrs.findall("clef"):
            attrs.remove(c_)
        c_ = ET.SubElement(attrs, "clef")
        ET.SubElement(c_, "sign").text = clef_start[0]
        ET.SubElement(c_, "line").text = str(clef_start[1])
    for k_, _ in F.parse_marks(reading.get("marks")):    # key=N: the key printed for this staff (N fifths, flats <0)
        mk_ = re.fullmatch(r"key=(-?\d+)", k_)
        if mk_:
            attrs = copy.deepcopy(attrs)
            ke = attrs.find("key")
            if ke is None:
                ke = ET.Element("key")
                attrs.insert(1, ke)
            for c_ in list(ke):
                ke.remove(c_)
            ET.SubElement(ke, "fifths").text = mk_.group(1)
    m_div = attrs.findtext("divisions") or "1"
    beats, bt = int(attrs.findtext("time/beats") or 2), int(attrs.findtext("time/beat-type") or 4)
    bar_q = beats * 4.0 / bt
    bad = [] if any(k_ == F.FREE_TIME for k_, _ in F.parse_marks(reading.get("marks"))) \
        else F.bar_sum_problems(voices, bar_q)
    if bad:
        raise SystemExit("my reading of part %s bar %s does not add up: %s" % (part, bar, "; ".join(bad)))
    tie_in = F.tied_out_by_voice(F.parse_bar(prev["events"])) if prev else {}
    marks = F.parse_marks(reading.get("marks"))
    pm = F.program_marks(m, int(m_div)) if m is not None else []
    mprov = F.marks_provenance(marks, pm)
    xml = F.score_xml(attrs, voices, prov, bar_q, tie_in, marks, mprov)
    n_prog = sum(1 for v in prov for x in v if x == "program")
    n_mine = sum(1 for v in prov for x in v if x == "mine")
    n_prog_events = sum(len(v) for v in prog)
    return dict(_xml=xml, mine_events=reading["events"], mine_ask=reading["ask"],
                mine_marks=reading.get("marks"), program_marks=" ".join("%s@%g" % x for x in pm),
                mine_marks_added=sum(1 for x in mprov if x == "mine"),
                mine_text=F.words(voices, prov) + ("   " + F.marks_words(marks, mprov) if marks else ""),
                mine_events_from_program=n_prog, mine_events_added=n_mine,
                program_events=n_prog_events,
                mine_whole_rest_only=bool(len(voices) == 1 and len(voices[0]) == 1 and voices[0][0]["whole"]))


STAFF_NAMES_LITOLFF_P2 = ["Flutes", "Oboes", "Clarinets", "Bassoons", "Horns", "Trumpets", "Timpani",
                          "Violin I", "Violin II", "Viola", "Cello & Bass"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--read", required=True)
    ap.add_argument("--plate", default="litolff")
    ap.add_argument("--page", type=int, required=True)
    ap.add_argument("--tag", default="20261210-night")
    ap.add_argument("--context", default="1")
    ap.add_argument("--out", required=True)
    ap.add_argument("--filled", help="my filled reading (filled/<plate>-p<page>.txt): draw it on the right instead")
    ap.add_argument("--skip-answered", help="answers/<plate>-p<page>.jsonl: sheets hold only the bars he has not "
                                            "answered (tile numbers unchanged)")
    ap.add_argument("--round", default="", help="a name for this round of sheets, e.g. round2")
    ap.add_argument("--title", help="what the page is, for the sheet header, e.g. 'Beethoven 5, Litolff, page 3 (bars 49-80)'")
    ap.add_argument("--staff-names", help="comma-separated staff names, top to bottom; systems separated by ';' when "
                                          "they differ (default: the export's part names)")
    ap.add_argument("--draft", help="write the program's reading of every staff-bar in the filled grammar to this "
                                    "file (a draft to fill from) and stop")
    ap.add_argument("--bar-offset", type=int, default=0, help="printed bar = the export's measure number + this "
                                                                 "(the export numbers from its first context page)")
    ap.add_argument("--prev-filled", help="the previous page's filled reading: its last bar per staff NAME ties into "
                                          "this page's first bar")
    ap.add_argument("--batch", type=int, default=4, help="sheets per batch sent to Sean (Sean 2026-12-12: no more than four)")
    a = ap.parse_args()
    filled = F.parse_file(a.filled) if a.filled else None
    out = pathlib.Path(a.out)
    (out / "tiles").mkdir(parents=True, exist_ok=True)
    read = pathlib.Path(a.read)
    stem = "%s-p%d" % (a.plate, a.page)
    root = ET.parse(read / (stem + ".musicxml")).getroot()
    pages = sorted({a.page} | {int(x) for x in a.context.split(",") if x})
    sd = LR.ensure_slices(a.plate, pages, a.tag)
    cells, staves = cell_geometry(sd, a.page)
    # a cell's crop reaches every mark the record boxed in it (high ledger notes stand above the product's pad),
    # never more than 7 staff spaces past its own staff's outer lines
    gb = json.loads((read / (stem + ".boxes.json")).read_text())
    for g, v in gb.items():
        m_ = re.match(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/", g)
        k_ = (int(m_.group(2)), int(m_.group(3)), int(m_.group(4))) if m_ else None
        if k_ not in cells or (v.get("cls") or "").startswith(("slur", "tie", "dynamic", "text")):
            continue
        ln = (staves.get(k_[:2]) or {}).get("lines")
        if not ln:
            continue
        sp = (ln[-1] - ln[0]) / 4.0
        b = cells[k_]
        y0 = max(min(b[1], v["box"][1] - 6), ln[0] - 7 * sp)
        y1 = min(max(b[3], v["box"][3] + 6), ln[-1] + 7 * sp)
        cells[k_] = [b[0], y0, b[2], y1]
    img = page_image(a.plate, a.page)
    parts = staff_parts(root, a.page)
    meas = cell_measures(root, a.page)
    names = {sp.get("id"): sp.findtext("part-name") for sp in root.iter("score-part")}
    systems = sorted({k[0] for k in cells})
    # fill a system's bar numbers where no written note names the cell (a bar of rests): consecutive cells
    for s in systems:
        cs = sorted({k[2] for k in cells if k[0] == s})
        known = {c: int(meas[(s, c)]) for c in cs if (s, c) in meas}
        for c in cs:
            if (s, c) not in meas and known:
                c0 = min(known, key=lambda k: abs(k - c))
                meas[(s, c)] = str(known[c0] + (c - c0))
    # the clef in force at each bar's start, from my reading's own clef marks (a staff with none: the program's)
    clef_start: Dict[tuple, tuple] = {}
    if filled is not None:
        for s in systems:
            for st in sorted({k[1] for k in cells if k[0] == s}):
                bars_ = sorted(int(meas[(s, c)]) + a.bar_offset for c in sorted(k[2] for k in cells if k[0] == s and k[1] == st)
                               if (s, c) in meas)
                if not any(F.clef_of(k) for b_ in bars_ for k, _ in F.parse_marks((filled.get((st, b_)) or {}).get("marks"))):
                    continue
                part0 = parts.get((s, st))
                x0b = str(bars_[0] - a.bar_offset)
                xml0, _ = mini_score(root, part0, x0b) if part0 else (None, None)
                c0e = ET.fromstring(xml0).find("part/measure/attributes/clef") if xml0 else None
                cur = (c0e.findtext("sign"), int(c0e.findtext("line"))) if c0e is not None else None
                for b_ in bars_:
                    mk_ = sorted(F.parse_marks((filled.get((st, b_)) or {}).get("marks")), key=lambda x: x[1] or 0)
                    for k, on_ in mk_:      # a clef marked at the bar's first beat is the clef the bar starts in
                        if F.clef_of(k) and not on_:
                            cur = F.clef_of(k)
                    if cur:
                        clef_start[(st, b_)] = cur
                    for k, _ in mk_:
                        if F.clef_of(k):
                            cur = F.clef_of(k)
    prev_page: Dict[str, dict] = {}
    if a.prev_filled:
        name_ = None
        for raw in open(a.prev_filled, encoding="utf-8"):
            mh = re.match(r"\[(\d+) ([^\]]+)\]", raw.strip())
            if mh:
                name_ = mh.group(2).strip()
                continue
            if name_ and re.match(r"\s*\d+:", raw) and not raw.lstrip().startswith("#"):
                ev = re.sub(r"\{.*?\}", "", raw.split(":", 1)[1]).split("?")[0].strip()
                prev_page[name_] = {"events": ev}
    first_bar = min((int(v) + a.bar_offset for v in meas.values()), default=None)
    def prev_bar_of(st, s, c, sname, bar):
        """The bar before, on the same INSTRUMENT: within the system the same staff; at a system's first bar the staff
        of that name in the system before (staff numbers differ between systems); at the page's first bar the
        previous page."""
        if bar == first_bar:
            return prev_page.get(sname)
        if c > 0 or s == systems[0]:
            return filled.get((st, bar - 1))
        s_prev = systems[systems.index(s) - 1]
        occ = sum(1 for (s_, n_, o_) in staff_of_name if s_ == s and n_ == sname and staff_of_name[(s_, n_, o_)] < st)
        st_prev = staff_of_name.get((s_prev, sname, occ))
        return filled.get((st_prev, bar - 1)) if st_prev is not None else None

    staff_of_name: Dict[tuple, int] = {}

    entries: List[dict] = []
    for s in systems:
        sts = sorted({k[1] for k in cells if k[0] == s})
        for st in sts:
            part = parts.get((s, st))
            if part is None:      # a staff of rests only: the part of the same staff in the other system
                part = next((parts[(s2, st)] for s2 in systems if (s2, st) in parts), None)
            for c in sorted(k[2] for k in cells if k[0] == s and k[1] == st):
                xbar = meas.get((s, c))
                bar = str(int(xbar) + a.bar_offset) if xbar else None
                xml, m = mini_score(root, part, xbar) if part and xbar else (None, None)
                text, flags = bar_text(m) if m is not None else ("nothing written for this bar", {"blue": 0, "red": 1, "words": []})
                if a.staff_names:
                    per_sys = a.staff_names.split(";")
                    sname = [x.strip() for x in per_sys[min(s, len(per_sys) - 1)].split(",")][st]
                elif a.plate == "litolff" and a.page == 2:
                    sname = STAFF_NAMES_LITOLFF_P2[st]
                else:
                    sname = names.get(part, "staff %d" % st)
                e_ = dict(edition=EDITION.get(a.plate), plate=a.plate, pdf_page_index=a.page, system=s,
                          staff=st, cell=c, cell_box_page_px=cells[(s, st, c)], part=part,
                          part_name=names.get(part), staff_name=sname, bar=bar, export_bar=xbar, ours_text=text,
                          ours_flags=flags, ours_whole_rest_only=bool(text == "whole-bar rest"), _xml=xml)
                if c == 0 or not any(v == st and k[0] == s for k, v in staff_of_name.items()):
                    occ_ = sum(1 for (s_, n_, o_), v in staff_of_name.items() if s_ == s and n_ == sname and v != st)
                    staff_of_name.setdefault((s, sname, occ_), st)
                if filled is not None:
                    e_.update(filled_entry(root, part, xbar, m, filled.get((st, int(bar))),
                                                prev_bar_of(st, s, c, sname, int(bar)),
                                                clef_start.get((st, int(bar)))))
                entries.append(e_)
    if a.draft:
        lines = ["# %s: the PROGRAM's reading of every staff-bar (draft; grammar in filled/litolff-p2.txt header)."
                 % (a.title or stem), "# Provenance: %s" % (read / (stem + ".provenance.json")), ""]
        by_staff: Dict[tuple, List[dict]] = {}
        for e in entries:
            by_staff.setdefault((e["system"], e["staff"]), []).append(e)
        for sst in sorted(by_staff):
            lines.append("[%d %s]   # system %d, staff %d" % (sst[1], by_staff[sst][0]["staff_name"], sst[0], sst[1]))
            for e in sorted(by_staff[sst], key=lambda e: int(e["bar"])):
                pa = e["part"]
                pm = None
                if pa and e["export_bar"]:
                    p_ = [x for x in root.findall("part") if x.get("id") == pa]
                    mm = [x for x in p_[0].findall("measure") if x.get("number") == e["export_bar"]] if p_ else []
                    pm = mm[0] if mm else None
                ev = F.voices_text(F.program_events(pm)) if pm is not None else "?"
                mk = " ".join("%s@%g" % x for x in F.program_marks(pm, _divisions(root, pa, e["export_bar"]))) if pm is not None else ""
                lines.append("%s: %s%s" % (e["bar"], ev, ("  {%s}" % mk) if mk else ""))
            lines.append("")
        pathlib.Path(a.draft).write_text("\n".join(lines))
        print("draft", len(entries), "staff-bars ->", a.draft)
        return 0
    # sending order: every bar with music (system, staff, bar), then the bars we read as one whole rest
    wkey = "mine_whole_rest_only" if filled is not None else "ours_whole_rest_only"
    music = [e for e in entries if not e[wkey]]
    rests = [e for e in entries if e[wkey]]
    # the last clef printed on a staff earlier in its system, per bar: (cell, where in that bar), from my reading's clef marks
    clef_before: Dict[tuple, Tuple[int, float]] = {}
    if filled is not None:
        def bar_q_of(f_):
            try:
                v_ = F.parse_bar((f_ or {}).get("events") or "")
                return sum(ev["dur_q"] for ev in v_[0]) if v_ and v_[0] else None
            except Exception:
                return None
        qs = sorted(q for q in (bar_q_of(f_) for f_ in filled.values()) if q)
        page_q = qs[len(qs) // 2] if qs else 4.0
        for e in entries:
            f_ = filled.get((e["staff"], int(e["bar"]))) if e["bar"] else None
            for k_, on_ in F.parse_marks((f_ or {}).get("marks")):
                if F.clef_of(k_) and on_ is not None:
                    bq = bar_q_of(f_) or page_q
                    clef_before.setdefault(("at", e["system"], e["staff"]), []).append((e["cell"], on_ / bq))
        for e in entries:
            lst = [x for x in clef_before.get(("at", e["system"], e["staff"]), []) if x[0] < e["cell"]]
            if lst:
                clef_before[(e["system"], e["staff"], e["cell"])] = max(lst)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="bt-"))
    key: List[dict] = []
    for num, e in enumerate(music + rests, 1):
        e["n"] = num
        left = left_image(img, cells, staves, (e["system"], e["staff"], e["cell"]),
                          clef_before.get((e["system"], e["staff"], e["cell"])))
        if e["_xml"] is not None:
            right = render_ours(e["_xml"], tmp, "t%d" % num)
        else:
            right = Image.new("RGB", (300, 120), "white")
            ImageDraw.Draw(right).text((10, 40), "nothing written", fill=(208, 0, 0), font=font(28))
        compact = e[wkey]    # the sheet it goes on decides its width (tile 251 was built wide and cut off)
        if filled is not None:
            t = tile(num, "%s · bar %s" % (e["staff_name"], e["bar"]), left, right, e["mine_text"],
                     h=190 if compact else 300, width=575 if compact else 1200, label="mine", ask=e.get("mine_ask"))
        else:
            t = tile(num, "%s · bar %s" % (e["staff_name"], e["bar"]), left, right, e["ours_text"],
                     h=190 if compact else 300, width=575 if compact else 1200)
        t.save(out / "tiles" / ("%03d.png" % num))
        e.pop("_xml")
        key.append(e)
    # sheets: 10 music bars a sheet; 24 rest bars a sheet, two columns
    if a.skip_answered:
        done = set()
        for l in open(a.skip_answered, encoding="utf-8"):
            if l.strip():
                pl = json.loads(l)["place"]
                done.add((pl["system"], pl["staff"], pl["cell"]))
        music = [e for e in music if (e["system"], e["staff"], e["cell"]) not in done]
        rests = [e for e in rests if (e["system"], e["staff"], e["cell"]) not in done]
    sheets = []
    for i in range(0, len(music), 10):
        sheets.append(("music", [e["n"] for e in music[i:i + 10]]))
    for i in range(0, len(rests), 24):
        sheets.append(("rests", [e["n"] for e in rests[i:i + 24]]))
    sdir = out / ("sheets-" + a.round if a.round else "sheets")
    sdir.mkdir(exist_ok=True)
    title = a.title or ("Beethoven 5, Litolff, page 2 (bars 17-48)" if a.plate == "litolff" and a.page == 2
                        else "%s, page %d" % (a.plate.capitalize(), a.page))
    n_batches = (len(sheets) + a.batch - 1) // a.batch
    for si, (kind, nums) in enumerate(sheets, 1):
        ims = [Image.open(out / "tiles" / ("%03d.png" % n)) for n in nums]
        bi = (si - 1) // a.batch + 1
        head = "%sBatch %d of %d  ·  sheet %d of %d  ·  %s  ·  tiles %d-%d" % (
            (a.round.capitalize() + " · ") if a.round else "", bi, n_batches, si, len(sheets), title, nums[0], nums[-1])
        if filled is not None:
            head += "\nRight side: my reading. Black = the program read it; orange = I added or changed it."
        if kind == "rests":
            rows = [ims[i:i + 2] for i in range(0, len(ims), 2)]
            col = [Image.new("RGB", (1200, max(x.height for x in r)), "white") for r in rows]
            for c_im, r in zip(col, rows):
                for j, x in enumerate(r):
                    c_im.paste(x, (j * 600, 0))
            ims = col
        bdir = sdir / ("batch-%02d" % bi)
        bdir.mkdir(exist_ok=True)
        sheet(ims, head, width=1200).save(bdir / ("sheet-%02d.png" % si))
    (out / ("sheets-%s.json" % a.round if a.round else "sheets.json")).write_text(json.dumps(
        [dict(sheet=i, batch=(i - 1) // a.batch + 1, kind=k, tiles=n) for i, (k, n) in enumerate(sheets, 1)], indent=1))
    num = len(key)
    (out / "key.json").write_text(json.dumps(dict(plate=a.plate, page=a.page, read=str(read),
                                                  provenance=json.loads((read / (stem + ".provenance.json")).read_text()),
                                                  tiles=key), indent=1))
    print("tiles", num, "sheets", len(sheets), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
