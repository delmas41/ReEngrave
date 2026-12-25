"""ROADMAP 2.656 round 1 -- THE PAGE of the account of every layer: one self-contained HTML file for a phone or a laptop (no server, no network;
every number and every crop is inside the file). PATH: STAGED tooling; reads account files (`layers`), decides nothing, imported by nothing.

Six views, in a musician's words; each layer is named once, with its gloss (`layers.LAYERS`):
  1  the whole picture -- per publisher, what each layer did, and (where Sean's truth exists) how many of his marks are still right after it;
  2  the same by kind of mark;
  3  bar by bar -- the marks of one bar on a crop of the page, and what each layer said of each, in a sentence;
  4  what changed between two reads, layer by layer, matched by place;
  5  what is left: the marks not in the written file, by the reason on record and the layer that said it (round 2: a wired account);
  6  what the file-writer decided itself: one line for each of EXPORT's own decisions, counted from the rows it filed (round 2).
A fifth tab holds ONE alternative layout of view 1 (a single table) for Sean to choose between.

    python3 -m tools.omr.staged.layers_page SPEC.json --out out/print/layers-1225/layers.html

SPEC: {"title", "made", "publishers": [{"name", "work", "pages": [..], "accounts": [paths], "truth_note": str | null, "ledger": path | null,
"plate": str, "follow": [paths], "crops": {"<page>": png path}, "bars": int}], "compare": {"label", "a", "b", "a_name", "b_name"} | null}.
Every count on the page is `layers.counts` / `layers.truth_table` / `layers.compare` of the account files named: nothing is typed in.
"""
from __future__ import annotations

import argparse
import base64
import collections
import html
import json
import pathlib
import sys
from typing import Any, Dict, List, Mapping, Optional, Sequence

from . import layers as L

DERIVED_CHECK = True

E = L.EVENTS["EXPORT"]
#: the ends as the page says them, with their colour (the file's own blue and red; the rest are this page's)
END_WORDS = collections.OrderedDict([
    (E[0], ("written plain", "#22262b")), (E[1], ("written blue (a guess, marked)", L.BLUE)), (E[2], ("written, in a bar marked red", "#8e1b1b")),
    (E[3], ("written as a hidden copy", "#6b7280")), (E[6], ("given to a written note", "#4f8f6f")),
    (E[4], ("a second box, or another mark's ink", "#a8adb5")), (E[8], ("not a mark of its own: used to read another", "#dcdfe4")),
    (E[5], ("not written; its bar is marked red", L.RED)), (E[10], ("not written; the reason is on record, the file is silent there", "#f0a500")),
    (E[11], ("not written and no reason on record", "#b000b5")), (E[7], ("(an older read) not written and nothing says so", "#c98a00")),
    (E[9], ("end not known", "#ffffff"))])
#: the layer-and-function that filed an end, as the page says it
STAGE_SAYS = {"EXPORT": "the file-writer", "ADJUDICATE": "the layer that decides each mark", "EVALUATE": "the layer of what must follow",
              "INFER": "the best-guess layer", "GATHER": "the layer that looks at the page"}


def who_said(eb: Optional[str]) -> str:
    """'EXPORT: _place_notes, on ADJUDICATE: adjudicate_x' as the page says it: which layer said so, with the function's name kept small."""
    if not eb or eb == "none":
        return "nobody: no layer says what became of it"
    out = []
    for part in eb.split(", on "):
        st, _, fn = part.partition(": ")
        out.append("%s <span class='fn'>%s</span>" % (esc(STAGE_SAYS.get(st, st)), esc(fn)) if fn else esc(part))
    return " &mdash; resting on ".join(out)
GLOSS = dict(L.LAYERS)
SHORT = {"BOXES": "The boxes", "GATHER": "GATHER", "ADJUDICATE": "ADJUDICATE", "EVALUATE": "EVALUATE", "INFER": "INFER", "EXPORT": "EXPORT"}
#: the kinds that are marks of the music (the rest are the stems, beams and lines other marks are read from)
MUSIC_KINDS = ("note", "rest", "ink looked at for a rest", "sign (sharp, flat, natural)", "dot", "tie", "slur", L.CURVE, "hairpin", "articulation",
               "fermata", "ornament", "arpeggio line", "tie box", "slur box",
               "dynamic")      # round 2: a dynamic's letters end with their word (written, blue, or not), so they are counted with the music
#: the kinds the EXPORT tile calls 'notes and rests' (a rest found from ink with no box is a rest)
NOTE_KINDS = ("note", "rest", "ink looked at for a rest")
Q_WORDS = {
    "notehead_is_not_a_notehead": "is it a notehead", "rest_is_not_a_rest": "is it a rest", "duration": "how long it is", "pitch": "its pitch",
    "accidental": "its sharp, flat or natural", "notehead_position": "its line or space", "head_stem": "its stem", "stem_direction": "stem up or down",
    "glyph_owner": "its staff", "accidental_owner": "the note this sign belongs to", "dot_role": "what this dot is", "arc_kind": "tie or slur",
    "tie_pair": "the two notes the tie joins", "arc_owner": "the staff the curve belongs to", "arc_is_not_an_arc": "is it a curve",
    "stem_value": "the value on its stem", "unison_voices": "two voices on one head", "notehead_is_a_whole_rest": "is it a whole rest",
    "wedge_anchor": "where the hairpin starts and stops", "articulation_owner": "the note this articulation belongs to",
    "page_arc_binding": "the notes the curve joins", "unboxed_ink_is_a_rest": "is this ink a rest", "head_ink_is_a_rest": "is this ink a rest",
    "fermata_owner": "the note under the fermata", "ornament_owner": "the note the ornament belongs to", "event": "its place in the bar's rhythm",
    "half_note_head_place": "its line or space (hollow head)", "accidental_is_not_an_accidental": "is it a sharp, flat or natural",
    "dot_is_not_a_dot": "is it a dot", "onset_column": "its beat"}


PATH_WORDS = {"right from the first answer": "right from the first answer", "wrong first, REPAIRED by a later rule": "wrong at first, put right by a later layer",
              "right, then MADE WRONG by a later rule": "right at first, made wrong by a later layer",
              "right, made wrong, repaired": "right, made wrong, then put right again",
              "wrong from the first answer to the end": "wrong from the first answer to the end",
              "the file writes another answer than the record's last decision": "the file writes something other than the last decision on record",
              "cannot tie his item to one written note": "cannot be tied to one written note",
              "the file's answer has no decision of this kind in the record": "written with no decision of this kind on record"}


def esc(x: Any) -> str:
    return html.escape(str(x), quote=True)


def words(x: Any) -> str:
    return esc(str(x).replace("_", " ").replace(":", ": "))


def fmt(n: Any) -> str:
    return "{:,}".format(n) if isinstance(n, int) else str(n)


def _value_words(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, dict) or (isinstance(v, str) and v.startswith("{")):
        q = L._len_of(v)
        return ("%g quarter%s" % (q, "" if q == 1 else "s")) if q is not None else ""
    s = str(v)
    if "glyph/" in s or s.startswith("obs:") or s.startswith("staff/"):
        return ""
    return s if len(s) < 30 else s[:28] + "..."


def sentence(st: Mapping[str, Any]) -> str:
    """One decision as a short sentence."""
    q = Q_WORDS.get(st["q"], str(st["q"]).replace("_", " "))
    ev = L.event_of(st)
    val = _value_words(st.get("v"))
    why = words(st.get("why") or "")
    rule = "" if st["st"] == "ADJUDICATE" else "<i>%s</i>: " % words(str(st["by"]).replace("infer:", ""))
    if ev == "kept":
        return "kept (%s: yes)" % esc(q)
    if ev == "refused as something else":
        return "<b>refused</b> (%s: no &mdash; %s)" % (esc(q), why)
    if st["o"] == "abstained":
        return "%s%s: <b>left open</b> (%s)" % (rule, esc(q), why)
    if st["o"] == "narrowed":
        return "%s%s: <b>narrowed</b> to %s candidates (%s)" % (rule, esc(q), st.get("nc", "several"), why)
    was = st.get("was")
    if st.get("d") == "changed_the_value" and was:
        return "%s%s <b>changed</b> from %s to %s (%s)" % (rule, esc(q), esc(_value_words(was[2]) or "its first answer"), esc(val or "another"), why)
    return "%s%s: %s (%s)" % (rule, esc(q), esc(val) if val else "decided", why)


def sentences(t: Mapping[str, Any]) -> List[List[str]]:
    """[layer, html] for one mark: what each layer said of it."""
    out: List[List[str]] = []
    if "arc" in t:
        out.append(["BOXES", "no box of its own: the curve is read from its ink across the page"])
    elif t.get("cls") is None:
        out.append(["BOXES", "no box was drawn: found from its ink"])
    else:
        by = "" if t.get("by") in (None, "detector") else " by a second look (%s)" % words(t["by"])
        out.append(["BOXES", "a box was drawn%s as <i>%s</i>%s" % (by, esc(t["cls"]), ", confidence %.2f" % t["conf"] if t.get("conf") is not None else "")])
    g = ", ".join(words(r) for r in list(t.get("g") or {})[:5])
    gd = "; ".join(words(r) for r in list(t.get("gd") or {})[:2])
    if g or gd:
        out.append(["GATHER", (("read by " + g) if g else "") + ((("; " if g else "") + "could not say: " + gd) if gd else "")])
    for layer in L.DECIDING:
        ss = [sentence(st) for st in t["s"] if st["st"] == layer]
        if ss:
            out.append([layer, "; ".join(ss[:7]) + ("; and %d more" % (len(ss) - 7) if len(ss) > 7 else "")])
    lab, _col = END_WORDS[t["end"]]
    out.append(["EXPORT", "<b>%s</b>%s%s" % (esc(lab), (" &mdash; " + words(t["why"])) if t.get("why") else "",
                                           ("<br><span class='small'>said by %s</span>" % who_said(t["eb"])) if "eb" in t else "")])
    return out


# ───────────────────────────── the numbers of one publisher ─────────────────────────────

def layer_numbers(c: Mapping[str, Any]) -> Dict[str, Any]:
    """The few numbers view 1 shows for each layer, from `layers.counts`."""
    box = collections.Counter()
    for _k, ev, n in c["boxes"]:
        box[ev] += n
    ev = {lay: collections.Counter() for lay in L.DECIDING}
    for lay, _k, _q, e, n in c["events"]:
        if lay in ev:
            ev[lay][e] += n
    read = sum(n for _k, e, n in c["gathered"] if e == "read by a reader")
    filed = sum(r[-1] for r in c["readers"] if r[2] == "read")
    declined = sum(r[-1] for r in c["readers"] if r[2] != "read")
    ends = collections.Counter()
    for _k, e, n in c["ends"]:
        ends[e] += n
    a = ev["ADJUDICATE"]
    return dict(marks=c["marks"], boxes=box["box drawn"], second=box["second look: box drawn"], ink=box["found from ink, no box"],
                door=sum(r[-1] for r in c["door"]), read=read, filed=filed, declined=declined,
                settled=a["decided"] + a["kept"] + a["refused as something else"] + a["decided again"], refused=a["refused as something else"],
                narrowed=a["narrowed to candidates"], open=a["left open"], ev=dict(ev["EVALUATE"]), inf=dict(ev["INFER"]), ends=dict(ends),
                blue=collections.Counter({r[0]: 0 for r in c["blue"]}) + collections.Counter(
                    {s: sum(r[-1] for r in c["blue"] if r[0] == s) for s in {r[0] for r in c["blue"]}}),
                no_mark=sum(r[-1] for r in c.get("no_mark") or ()), strokes=c.get("stroke_ownership") or {})


def his_running(tt: Mapping[str, Mapping[str, Any]], kinds: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    """His marks over the layers, summed over kinds: how many, first lost at each layer, hanging on another loss, cannot tell, right."""
    tot = dict(his=0, right=0, hangs=0, cannot_tell=0, extra=0, lost=collections.Counter())
    for k, row in tt.items():
        if kinds is not None and k not in kinds:
            continue
        for f in ("his", "right", "hangs", "cannot_tell", "extra"):
            tot[f] += row[f]
        tot["lost"].update(row["lost"])
    left, run = tot["his"], []
    for lay, _g in L.LAYERS:
        left -= tot["lost"].get(lay, 0)
        run.append([lay, tot["lost"].get(lay, 0), left])
    tot["run"] = run
    tot["lost"] = dict(tot["lost"])
    return tot


def pick_bars(account: Mapping[str, Any], page: int, n: int) -> List[List[int]]:
    """Bars of one page worth looking at: first those holding a mark that ends as nothing, then blue, then red, one per staff where it can."""
    by = collections.defaultdict(collections.Counter)
    for t in account["things"]:
        if t["pl"][0] == page and None not in t["pl"] and t["box"]:
            by[tuple(t["pl"])][t["end"]] += 1
    score = lambda c: (3 * min(c[E[7]], 2) + 2 * min(c[E[1]], 2) + min(c[E[5]] + c[E[2]], 2) + (1 if c[E[0]] >= 3 else 0), -sum(c.values()))
    out, staves = [], set()
    for pl, c in sorted(by.items(), key=lambda kv: score(kv[1]), reverse=True):
        if 8 <= sum(c.values()) <= 40 and pl[2] not in staves:
            out.append(list(pl))
            staves.add(pl[2])
        if len(out) >= n:
            break
    return sorted(out)


def bar_block(account: Mapping[str, Any], pl: Sequence[int], image: Any, where: str) -> str:
    """One bar: the crop with a thin box round each mark (coloured by its end, numbered) and the list of marks with each layer's sentence."""
    import cv2
    marks = [t for t in account["things"] if list(t["pl"]) == list(pl) and t["box"]]
    x0 = max(0, int(min(t["box"][0] for t in marks)) - 50)
    y0 = max(0, int(min(t["box"][1] for t in marks)) - 50)
    x1 = min(image.shape[1], int(max(t["box"][2] for t in marks)) + 50)
    y1 = min(image.shape[0], int(max(t["box"][3] for t in marks)) + 50)
    crop = image[y0:y1, x0:x1]
    scale = min(1.0, 1100.0 / max(1, crop.shape[1]))
    if scale < 1.0:
        crop = cv2.resize(crop, (int(crop.shape[1] * scale), int(crop.shape[0] * scale)), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".jpg", crop, [int(cv2.IMWRITE_JPEG_QUALITY), 62])
    uri = "data:image/jpeg;base64," + base64.b64encode(buf.tobytes()).decode()
    h, w = crop.shape[:2]
    shown = [t for t in marks if t["kind"] in MUSIC_KINDS]
    shown.sort(key=lambda t: (t["box"][0], t["box"][1]))
    other = collections.Counter(t["kind"] for t in marks if t not in shown)
    svg = ['<svg viewBox="0 0 %d %d" class="crop" role="img" aria-label="crop of the bar"><image href="%s" width="%d" height="%d"/>' % (w, h, uri, w, h)]
    rows = []
    for i, t in enumerate(shown, 1):
        lab, col = END_WORDS[t["end"]]
        bx = [(t["box"][0] - x0) * scale, (t["box"][1] - y0) * scale, (t["box"][2] - x0) * scale, (t["box"][3] - y0) * scale]
        if "arc" in t:      # a curve has no box of its own: a dashed frame from its first note to its last
            svg.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="1.5" stroke-dasharray="7 5"/>'
                       '<text x="%.1f" y="%.1f" fill="%s" class="num">%d</text>' % (bx[0], bx[1], bx[2] - bx[0], bx[3] - bx[1], col, bx[2] - 16, max(12.0, bx[1] - 3), col, i))
        else:
            svg.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="2.5"/>'
                       '<text x="%.1f" y="%.1f" fill="%s" class="num">%d</text>' % (bx[0], bx[1], bx[2] - bx[0], bx[3] - bx[1], col, bx[0], max(12.0, bx[1] - 3), col, i))
        said = "".join('<div class="say"><span class="lay">%s</span><span>%s</span></div>' % (esc(SHORT[lay].lower() if lay != "BOXES" else "the boxes"), s)
                       for lay, s in sentences(t))
        rows.append('<details class="mark"><summary><span class="chip" style="background:%s"></span><b>%d</b> %s &mdash; %s</summary>%s</details>'
                    % (col, i, esc(t["kind"]), esc(lab), said))
    svg.append("</svg>")
    rest = ", ".join("%d %s%s" % (n, k, "" if n == 1 else "s") for k, n in other.most_common()) if other else ""
    return ('<section class="bar"><h4>%s</h4>%s<p class="small">Each box is drawn at the size of the mark; its colour says how the mark ended (the key is above). '
            'Touch a line to read what each layer said.%s</p>%s</section>'
            % (esc(where), "".join(svg), (" Also in this bar, used to read the notes: " + esc(rest) + ".") if rest else "", "".join(rows)))


# ───────────────────────────── the page ─────────────────────────────

CSS = """
*{box-sizing:border-box}body{font:16px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;color:#1c1f23;margin:0;background:#f6f5f1}
header{padding:18px 20px 6px;max-width:1180px;margin:0 auto}h1{font-size:25px;margin:0 0 6px}h2{font-size:20px;margin:22px 0 4px}h3{font-size:17px;margin:14px 0 6px}
h4{font-size:15px;margin:10px 0 6px}main{max-width:1180px;margin:0 auto;padding:0 20px 60px}.lede{color:#444;max-width:820px;margin:4px 0 10px}
nav{display:flex;gap:6px;flex-wrap:wrap;position:sticky;top:0;background:#f6f5f1;padding:8px 0;z-index:5}
nav button{font:inherit;padding:7px 12px;border:1px solid #b9b6ad;background:#fff;border-radius:18px;cursor:pointer}nav button.on{background:#1c1f23;color:#fff;border-color:#1c1f23}
.view{display:none}.view.on{display:block}.steps{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin:8px 0 4px}
.step{background:#fff;border:1px solid #dcd9d0;border-radius:10px;padding:9px 10px;min-height:118px}.step .nm{font-size:11.5px;letter-spacing:.06em;color:#6a6f76;font-weight:600}
.step .gl{font-size:12.5px;color:#6a6f76;margin-bottom:5px}.step .big{font-size:22px;font-weight:650;line-height:1.1}.step .sub{font-size:13px;color:#33383e;margin-top:3px}
.step .lost{font-size:13px;margin-top:6px;color:#8e1b1b}.step .ok{font-size:13px;margin-top:6px;color:#2f6b4f}
.pub{background:#fbfaf7;border:1px solid #dcd9d0;border-radius:14px;padding:12px 14px;margin:14px 0}.pub h3{margin-top:0}.tag{font-size:12.5px;padding:2px 8px;border-radius:10px;background:#e8e5dc;margin-left:6px;font-weight:500}
.tag.warn{background:#fde9c8}.endbar{display:flex;height:26px;border-radius:6px;overflow:hidden;border:1px solid #c9c6bd;margin:6px 0}.endbar span{display:block;height:100%}
.key{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;margin:6px 0 2px}.key i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:5px;vertical-align:-1px;border:1px solid #b9b6ad}
.run{display:flex;align-items:flex-end;gap:6px;margin:8px 0 2px}.run .col{flex:1;text-align:center;font-size:12.5px}.run .barv{background:#4f8f6f;border-radius:4px 4px 0 0;margin:0 auto;width:70%}
.run .col b{display:block;font-size:14px}.small{font-size:13px;color:#555}.kinds{width:100%;border-collapse:collapse;font-size:14px}.kinds td,.kinds th{padding:5px 6px;border-bottom:1px solid #e3e0d7;text-align:left;vertical-align:middle}
.kinds th{font-size:12px;color:#6a6f76;font-weight:600}.kinds td.n{text-align:right;font-variant-numeric:tabular-nums}.mini{display:flex;height:14px;border-radius:4px;overflow:hidden;min-width:120px;border:1px solid #d3d0c7}
.mini span{display:block;height:100%}.crop{width:100%;height:auto;border:1px solid #c9c6bd;border-radius:6px;background:#fff}.num{font:700 15px sans-serif;paint-order:stroke;stroke:#fff;stroke-width:3px}
.mark{background:#fff;border:1px solid #e0ddd4;border-radius:8px;margin:5px 0;padding:6px 9px}.mark summary{cursor:pointer}.chip{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px;border:1px solid #999}
.say{display:flex;gap:10px;font-size:14px;padding:3px 0 3px 18px}.say .lay{flex:0 0 92px;color:#6a6f76;font-size:12px;letter-spacing:.04em;text-transform:uppercase;padding-top:2px}
.fn{font:12px ui-monospace,Menlo,monospace;color:#7a7f86}.bar{margin:18px 0}.note{background:#fff7e0;border:1px solid #efd9a0;border-radius:8px;padding:8px 10px;font-size:14px;margin:8px 0}
table.alt{border-collapse:collapse;font-size:13.5px;width:100%}table.alt td,table.alt th{border:1px solid #d9d6cd;padding:4px 6px;text-align:right}table.alt th{background:#efede6;font-weight:600}table.alt td:first-child,table.alt th:first-child{text-align:left}
.pub{overflow-x:auto}
@media(max-width:820px){.steps{grid-template-columns:repeat(2,1fr)}h1{font-size:21px}.say{flex-direction:column;gap:0}.say .lay{flex:none}
header ol{columns:1!important}.run{flex-wrap:wrap}.run .col{flex:0 0 23%;margin-bottom:8px}header,main{padding-left:12px;padding-right:12px}.kinds{font-size:12.5px}}
"""

JS = """
function show(v){document.querySelectorAll('.view').forEach(e=>e.classList.toggle('on',e.id==v));document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.v==v));}
document.querySelectorAll('nav button').forEach(b=>b.addEventListener('click',()=>{show(b.dataset.v);history.replaceState(null,'','#'+b.dataset.v)}));
var h=(new URLSearchParams(location.search)).get('v')||location.hash.replace('#','');show(document.getElementById(h)?h:'v1');
if(location.search.indexOf('open')>=0)document.querySelectorAll('details.mark').forEach((d,i)=>{if(i%4==0)d.open=true});
"""


def endbar(ends: Mapping[str, int], cls: str = "endbar", only: Optional[Sequence[str]] = None) -> str:
    tot = sum(n for e, n in ends.items() if only is None or e in only)
    if not tot:
        return ""
    return '<div class="%s">%s</div>' % (cls, "".join(
        '<span title="%s: %d" style="width:%.2f%%;background:%s"></span>' % (esc(END_WORDS[e][0]), ends[e], 100.0 * ends[e] / tot, END_WORDS[e][1])
        for e in END_WORDS if ends.get(e) and (only is None or e in only)))


def key_html() -> str:
    return '<div class="key">%s</div>' % "".join('<span><i style="background:%s"></i>%s</span>' % (col, esc(lab)) for e, (lab, col) in END_WORDS.items() if e != E[9])


def step(layer: str, big: str, sub: str, extra: str = "") -> str:
    return ('<div class="step"><div class="nm">%s</div><div class="gl">%s</div><div class="big">%s</div><div class="sub">%s</div>%s</div>'
            % (esc(SHORT[layer].upper()), esc(GLOSS[layer]), big, sub, extra))


def tag_html(p: Mapping[str, Any]) -> str:
    note = p.get("truth_note")
    return '<span class="tag%s">%s</span>' % (" warn" if "NOT" in (note or "") else "", esc(note or "no marked-up bars: counts only"))


def view1(pubs: Sequence[Mapping[str, Any]]) -> str:
    out = ['<p class="lede">Every mark on the page passes six layers, in this order. For each publisher: what each layer did, counted on the pages named. '
           'Where your marked-up bars exist, the green columns show how many of <b>your</b> marks are still right after each layer.</p>', key_html()]
    for p in pubs:
        n, tt = p["numbers"], p.get("truth")
        run = his_running(tt) if tt else None
        lost = {lay: l for lay, l, _left in run["run"]} if run else {}

        def ls(lay: str) -> str:
            if not run:
                return ""
            return '<div class="%s">%s of your marks first lost here</div>' % ("lost" if lost.get(lay) else "ok", fmt(lost.get(lay, 0)))
        ev, inf = n["ev"], n["inf"]
        so = n["strokes"]
        ink_line = ("; of %s strokes of ink, %s have one owner and %s have none" % (fmt(so["strokes"]), L._pct(so.get("decided", 0), so["strokes"]),
                                                                                   L._pct(so.get("unclaimed", 0), so["strokes"]))) if so.get("strokes") else ""
        nr = {e: sum(c_ for k, e2, c_ in p["counts"]["ends"] if e2 == e and k in NOTE_KINDS) for e in (E[0], E[1], E[2])}      # notes and rests only
        written = sum(nr.values())
        tiles = [
            step("BOXES", fmt(n["boxes"] + n["second"]), "boxes drawn (%s of them by a second look); %s more marks found from their ink with no box"
                 % (fmt(n["second"]), fmt(n["ink"])), ls("BOXES")),
            step("GATHER", fmt(n["filed"]), "readings taken off the page; %s times a reader looked and could not say%s" % (fmt(n["declined"]), ink_line), ls("GATHER")),
            step("ADJUDICATE", fmt(n["settled"]), "questions settled (%s of them &lsquo;this box is not that mark&rsquo;); %s narrowed to a few candidates; %s left open"
                 % (fmt(n["refused"]), fmt(n["narrowed"]), fmt(n["open"])), ls("ADJUDICATE")),
            step("EVALUATE", fmt(sum(ev.values())), "answers that follow from the rest: %s new, %s changed, %s confirmed"
                 % (fmt(ev.get("supplied", 0) + ev.get("filled a gap", 0) + ev.get("settled a narrowing", 0)), fmt(ev.get("changed", 0)), fmt(ev.get("confirmed", 0))),
                 ls("EVALUATE")),
            step("INFER", fmt(sum(inf.values())), "best guesses chosen among candidates; a guess is always written blue", ls("INFER")),
            step("EXPORT", fmt(written), "notes and rests written: %s plain, %s blue, %s in a bar marked red%s"
                 % (fmt(nr[E[0]]), fmt(nr[E[1]]), fmt(nr[E[2]]),
                    ("; plus %s rests and notes with no mark behind them" % fmt(n["no_mark"])) if n["no_mark"] else ""), ls("EXPORT"))]
        music = {e: sum(c for k, e2, c in p["counts"]["ends"] if e2 == e and k in MUSIC_KINDS) for e in END_WORDS}
        nothing = music.get(E[7], 0)
        tot_music = sum(music.values())
        wired = p.get("wired")
        block = ['<div class="pub"><h3>%s <span class="small">%s, pages %s</span>%s</h3>' % (
            esc(p["name"]), esc(p["work"]), esc(", ".join(str(x) for x in p["pages"])),
            '<span class="tag%s">%s</span>' % (" warn" if "NOT" in (p.get("truth_note") or "") else "", esc(p.get("truth_note") or "no marked-up bars: counts only")))]
        block.append('<div class="steps">%s</div>' % "".join(tiles))
        if wired:
            block.append('<h4>How the %s marks of the music ended</h4>%s<p class="small">Every one of them now has its end on record, said by the layer that knew it. '
                         '<b>%s</b> have <b>no reason on record</b>; for <b>%s</b> the end is not known. <b>%s (%s)</b> were not written and the reason is on record, '
                         'but the written file itself says nothing at their place. %s were written plain, %s blue, %s sit in a bar marked red; the grey ones are second boxes '
                         'round ink that is written once, or ink that belongs to another mark.</p>'
                         % (fmt(tot_music), endbar(music), fmt(music.get(E[11], 0)), fmt(music.get(E[9], 0)), fmt(music.get(E[10], 0)), L._pct(music.get(E[10], 0), tot_music),
                            fmt(music.get(E[0], 0)), fmt(music.get(E[1], 0)), fmt(music.get(E[2], 0) + music.get(E[5], 0))))
        else:
            block.append('<h4>How the %s marks of the music ended</h4>%s<p class="small"><b>%s (%s)</b> were not written and nothing on the page of the file says so. '
                         '%s were written plain, %s blue, %s sit in a bar marked red; the grey ones are second boxes round ink that is written once, or ink that belongs to another mark.</p>'
                         % (fmt(tot_music), endbar(music), fmt(nothing), L._pct(nothing, tot_music), fmt(music.get(E[0], 0)), fmt(music.get(E[1], 0)),
                            fmt(music.get(E[2], 0) + music.get(E[5], 0))))
        if run:
            mx = max(1, run["his"])
            cols = ['<div class="col"><b>%s</b><div class="barv" style="height:%dpx"></div>your marks</div>' % (fmt(run["his"]), 70)]
            for lay, _l, left in run["run"]:
                cols.append('<div class="col"><b>%s</b><div class="barv" style="height:%dpx"></div>after %s</div>' % (fmt(left), max(3, int(70 * left / mx)), esc(SHORT[lay])))
            cols.append('<div class="col"><b>%s</b><div class="barv" style="height:%dpx;background:#22262b"></div>right in the file</div>'
                        % (fmt(run["right"]), max(3, int(70 * run["right"] / mx))))
            block.append('<h4>Your marks, still right after each layer</h4><div class="run">%s</div><p class="small">%s more are wrong only because an earlier '
                         'mark in the same bar was lost, and for %s the saved read cannot say where. We also wrote %s marks you do not have.</p>'
                         % ("".join(cols), fmt(run["hangs"]), fmt(run["cannot_tell"]), fmt(run["extra"])))
        fo = p.get("follow")
        if fo:
            ch = collections.Counter()
            for what, _lay, _rule, before, after, c in fo["changes"]:
                ch[(before, after)] += c
            diff = sum(r[-1] for r in fo["table"] if r[2].startswith("the file writes another"))
            block.append('<p class="small">Followed note by note: when a later layer changed an earlier answer on one of your notes, it made <b>%s right</b> '
                         'and <b>%s wrong</b>. On %s notes the file writes a different pitch or length from the last decision on record (the writer '
                         'decided it and left no trace).</p>' % (fmt(ch[("wrong", "right")]), fmt(ch[("right", "wrong")]), fmt(diff)))
        block.append("</div>")
        out.append("".join(block))
    return "".join(out)


def view2(pubs: Sequence[Mapping[str, Any]]) -> str:
    out = ['<p class="lede">The same count, one line for each kind of mark. The bar shows how the boxes of that kind ended.</p>', key_html()]
    for p in pubs:
        c = p["counts"]
        ek = collections.defaultdict(collections.Counter)
        for k, e, n in c["ends"]:
            ek[k][e] += n
        rows = []
        for k in MUSIC_KINDS:
            if not ek.get(k):
                continue
            tot = sum(ek[k].values())
            rows.append('<tr><td>%s</td><td class="n">%s</td><td>%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td></tr>' % (
                esc(k), fmt(tot), endbar(ek[k], "mini"), fmt(ek[k].get(E[10], 0) + ek[k].get(E[7], 0)), fmt(ek[k].get(E[11], 0)), fmt(ek[k].get(E[5], 0))))
        out.append('<div class="pub"><h3>%s <span class="small">%s</span>%s</h3><table class="kinds"><tr><th>kind of mark</th><th>boxes and ink marks</th><th>how they ended</th>'
                   '<th>not written, the file silent there</th><th>no reason on record</th><th>bar marked red</th></tr>%s</table>'
                   % (esc(p["name"]), esc(p["work"]), tag_html(p), "".join(rows)))
        tt = p.get("truth")
        if tt:
            rows = []
            for k, row in sorted(tt.items(), key=lambda kv: -kv[1]["his"]):
                lost = ", ".join("%s %d" % (SHORT[lay], row["lost"][lay]) for lay, _g in L.LAYERS if row["lost"].get(lay)) or "&mdash;"
                rows.append('<tr><td>%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td><td>%s</td><td class="n">%s</td><td class="n">%s</td></tr>' % (
                    esc(k), fmt(row["his"]), fmt(row["right"]), L._pct(row["right"], row["his"]), lost, fmt(row["hangs"] + row["cannot_tell"]), fmt(row["extra"])))
            out.append('<h4>Against your marked-up bars%s</h4><table class="kinds"><tr><th>your marks</th><th>how many</th><th>right</th><th></th><th>first lost at</th>'
                       '<th>hangs on another / cannot say</th><th>ours, not yours</th></tr>%s</table>'
                       % ((' <span class="tag warn">%s</span>' % esc(p["truth_note"])) if "NOT" in (p.get("truth_note") or "") else "", "".join(rows)))
        fo = p.get("follow")
        if fo:
            agg = collections.Counter()
            for what, _v, path, _lay, _rule, n in fo["table"]:
                agg[(what, PATH_WORDS.get(path, path))] += n
            rows = "".join('<tr><td>%s</td><td>%s</td><td class="n">%s</td></tr>' % (esc(what), esc(path), fmt(n))
                           for (what, path), n in sorted(agg.items(), key=lambda kv: (kv[0][0], -kv[1])))
            detail = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td class="n">%s</td></tr>' % (esc(what), esc(PATH_WORDS.get(path, path)), words(rule), fmt(n))
                             for what, _v, path, _lay, rule, n in sorted(fo["table"], key=lambda r: (r[0], -r[-1])))
            out.append('<h4>Each of your notes, followed through the layers</h4><table class="kinds"><tr><th></th><th>what happened to the answer</th><th></th></tr>%s</table>'
                       '<details class="mark"><summary>the same, by the rule that had the last word</summary><table class="kinds">%s</table></details>' % (rows, detail))
        out.append("</div>")
    return "".join(out)


def view4(cmp_: Optional[Mapping[str, Any]]) -> str:
    if not cmp_:
        return '<p class="lede">No second read was given.</p>'
    d = cmp_["data"]
    out = ['<p class="lede">%s</p><p>The marks of the two reads are matched by where they stand on the page, never by box number. '
           '<b>%s</b> marks are in both reads; <b>%s</b> of them have every answer the same.</p>' % (esc(cmp_["label"]), fmt(d["paired"]), fmt(d["unchanged"]))]
    agg = collections.Counter()
    for layer, kind, q, mv, n in d["moved"]:
        agg[(layer, q, mv)] += n
    per = collections.Counter()
    for (layer, q, mv), n in agg.items():
        per[layer] += n
    out.append('<div class="steps">%s</div>' % "".join(
        step(lay, fmt(per.get(lay, 0) if lay in L.DECIDING else (sum(d["only_in_first"].values()) + sum(d["only_in_second"].values()) if lay == "BOXES" else
                                                             (sum(r[-1] for r in d["ends"]) if lay == "EXPORT" else 0))),
             {"BOXES": "marks only one read has", "GATHER": "(readings are not compared mark by mark)", "EXPORT": "marks that ended differently"
              if d.get("ends_compared", True) else "(the older read kept no traced file: ends not compared)"}.get(lay, "answers that differ")) for lay, _g in L.LAYERS))
    plain = lambda mv: mv.replace("abstained", "left open").replace("narrowed", "narrowed to a few").replace("->", "\u2192")
    rows = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td class="n">%s</td></tr>' % (esc(SHORT[layer]), esc(q), esc(plain(mv)), fmt(n))
                   for (layer, q, mv), n in agg.most_common(16))
    out.append('<table class="kinds"><tr><th>layer</th><th>the question</th><th>was &rarr; is</th><th></th></tr>%s</table>' % rows)
    if d["ends"]:
        rows = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td class="n">%s</td></tr>' % (esc(k), esc(END_WORDS[a][0]), esc(END_WORDS[b][0]), fmt(n)) for k, a, b, n in d["ends"][:14])
        out.append('<h4>Marks that ended differently</h4><table class="kinds"><tr><th>kind</th><th>was</th><th>is</th><th></th></tr>%s</table>' % rows)
    return "".join(out)


WHO_BOXED = {"detector": "the first look at the page", "yolo_rescue_stem_head": "a later look at the end of a stem that had no head",
             "yolo_rescue_lowconf": "a later, less sure look", "yolo_detector_view": "a second look at its own size"}


def no_ink_html(wi: Optional[Mapping[str, Any]]) -> str:
    """The other side of 'all ink claimed': notes and rests that are written although the record gives them no ink of their own."""
    if not wi or wi.get("written") is None:
        return ""
    if not wi["without"]:
        return '<p class="small">Every written note and rest has ink of its own on record.</p>'
    return ('<p class="small"><b>Written, with no ink of its own on record:</b> %s of the %s notes and rests that are written. The box was drawn and the note written, '
            'but the record gives the ink under it to no mark, or to another one: %s.</p>'
            % (fmt(wi["without"]), fmt(wi["written"]),
               "; ".join("%s %s%s, boxed by %s" % (fmt(n), esc(k), "s" if n != 1 else "", esc(WHO_BOXED.get(by, words(by)))) for k, by, n in wi["rows"])))


def view_left(pubs: Sequence[Mapping[str, Any]]) -> str:
    """What is left on these pages: the marks that stand for themselves and are not in the written file, by reason and by the layer that said so."""
    out = ['<p class="lede">The marks that stand for themselves and are <b>not in the written file</b>, grouped by the reason on record and the layer that gave it. '
           'A reason is repeated here exactly as the reader filed it; where no layer says what became of a mark, the page says so and counts it.</p>']
    for p in pubs:
        if not p.get("wired"):
            out.append('<div class="pub"><h3>%s</h3><p class="small">An older saved read: it kept no filing, so this list cannot be made for it.</p></div>' % esc(p["name"]))
            continue
        rows = [r for r in p["left"] if r[3] in MUSIC_KINDS]
        tot = collections.Counter()
        for end, _w, _by, _k, n, _s in rows:
            tot[end] += n
        body = []
        for end in (E[11], E[9], E[10], E[5]):
            sel = [r for r in rows if r[0] == end]
            if not sel:
                continue
            body.append('<tr><th colspan="4"><span class="chip" style="background:%s"></span>%s &mdash; %s marks</th></tr>' % (END_WORDS[end][1], esc(END_WORDS[end][0]), fmt(tot[end])))
            for _e, why, by, kind, n, _said in sel[:(40 if end != E[5] else 18)]:
                body.append('<tr><td class="n">%s</td><td>%s</td><td>%s</td><td class="small">%s</td></tr>' % (fmt(n), esc(kind), words(why), who_said(by)))
            if len(sel) > (40 if end != E[5] else 18):
                body.append('<tr><td></td><td colspan="3" class="small">and %d more reasons, each on a few marks</td></tr>' % (len(sel) - (40 if end != E[5] else 18)))
        out.append('<div class="pub"><h3>%s <span class="small">%s, pages %s</span></h3><p class="small"><b>%s</b> marks of the music are left: %s in a bar the file marks red, '
                   '%s with the reason on record and the file silent at their place, <b>%s with no reason on record</b>, %s whose end is not known.</p>'
                   '<table class="kinds"><tr><th></th><th>kind of mark</th><th>the reason on record</th><th>who said so</th></tr>%s</table>%s</div>'
                   % (esc(p["name"]), esc(p["work"]), esc(", ".join(str(x) for x in p["pages"])), fmt(sum(tot.values())), fmt(tot[E[5]]), fmt(tot[E[10]]),
                      fmt(tot[E[11]]), fmt(tot[E[9]]), "".join(body), no_ink_html(p.get("no_ink"))))
    return "".join(out)


#: what the filing's own check of the written file can find, in plain words (`mark_ends.Filing.problems`)
PAYLOAD = "the_file_holds_an_internal_payload_as_the_text_of_a_dynamic"
PROBLEM_WORDS = {PAYLOAD: "in %s place(s) the file holds a line of the reader's own working notes where a dynamic should stand (a bar with no note in it; found here, not mended)"}


def checked_words(problems: Mapping[str, Any]) -> str:
    """What the check of the written file against the rows found."""
    count = {k: v for k, v in (problems or {}).items() if k != PAYLOAD}
    out = ["every note, bar and red mark accounted for" if not count else "<b>NOT all accounted for: %s</b>" % esc(json.dumps(count))]
    for k, w in PROBLEM_WORDS.items():
        if (problems or {}).get(k):
            out.append("<b>%s</b>" % esc(w % fmt(problems[k])))
    return "; ".join(out)


def view_writer(pubs: Sequence[Mapping[str, Any]]) -> str:
    """What the file-writer decided itself: one line for each of EXPORT's own decisions, counted from the rows it filed."""
    out = ['<p class="lede">The last layer does more than copy: it decides things itself while it writes. Each of those decisions now leaves a row. '
           'Counted from the rows of the reads named; the small word is the function that decided.</p>']
    for p in pubs:
        if not p.get("wired"):
            continue
        c = collections.Counter()
        for rule, _about, value, _was, _why in p["decisions"]:
            c[(L.reason_group(str(value)), rule)] += 1
        rows = "".join('<tr><td class="n">%s</td><td>%s</td><td class="small"><span class="fn">%s</span></td></tr>' % (fmt(n), words(v), esc(rule)) for (v, rule), n in c.most_common(60))
        ex = p["export"]
        out.append('<div class="pub"><h3>%s <span class="small">%s</span></h3><p class="small">%s bars written (%s of them marked red); %s notes and rests the writer supplied with no '
                   'mark behind them; %s bars written for a part that has no staff on that system. The file checked against these rows: %s.</p>'
                   '<table class="kinds"><tr><th></th><th>what the file-writer decided</th><th>where</th></tr>%s</table></div>'
                   % (esc(p["name"]), esc(p["work"]), fmt(ex["bars"]), fmt(ex["bars_red"]), fmt(ex["supplied"]), fmt(ex["outside"]),
                      checked_words(ex["problems"]), rows))
    return "".join(out)


def view_alt(pubs: Sequence[Mapping[str, Any]]) -> str:
    out = ['<p class="lede">The alternative: the same numbers as one table for each publisher, no pictures. Tell us which you would rather read.</p>']
    for p in pubs:
        n = p["numbers"]
        tt = p.get("truth")
        run = his_running(tt) if tt else None
        ev, inf = n["ev"], n["inf"]
        cells = [("did", [fmt(n["boxes"] + n["second"]) + " boxes", fmt(n["filed"]) + " readings", fmt(n["settled"]) + " settled",
                          fmt(sum(ev.values())) + " follow", fmt(sum(inf.values())) + " guesses", fmt(sum(c_ for k, e, c_ in p["counts"]["ends"] if e in (E[0], E[1], E[2]) and k in NOTE_KINDS)) + " written"]),
                 ("handed on / left open", [fmt(n["ink"]) + " from ink", fmt(n["declined"]) + " could not say", fmt(n["open"] + n["narrowed"]) + " open",
                                            fmt(ev.get("changed", 0)) + " changed", "&mdash;", fmt(n["ends"].get(E[5], 0)) + " in red bars"]),
                 ("not written, the file silent there", ["&mdash;", "&mdash;", "&mdash;", "&mdash;", "&mdash;",
                                                         fmt(sum(c for k, e, c in p["counts"]["ends"] if e in (E[7], E[10]) and k in MUSIC_KINDS))]),
                 ("no reason on record", ["&mdash;", "&mdash;", "&mdash;", "&mdash;", "&mdash;",
                                          fmt(sum(c for k, e, c in p["counts"]["ends"] if e == E[11] and k in MUSIC_KINDS))])]
        if run:
            cells.append(("your marks first lost here", [fmt(l) for _lay, l, _left in run["run"]]))
            cells.append(("your marks still right after", [fmt(left) for _lay, _l, left in run["run"]]))
        head = "".join("<th>%s<br><span class='small'>%s</span></th>" % (esc(SHORT[lay]), esc(g)) for lay, g in L.LAYERS)
        body = "".join("<tr><td>%s</td>%s</tr>" % (esc(lab), "".join("<td>%s</td>" % x for x in xs)) for lab, xs in cells)
        out.append('<div class="pub"><h3>%s <span class="small">%s</span>%s</h3><table class="alt"><tr><th></th>%s</tr>%s</table></div>'
                   % (esc(p["name"]), esc(p["work"]), tag_html(p), head, body))
    return "".join(out)


def build_page(spec: Mapping[str, Any]) -> str:
    import cv2
    pubs = []
    bars_html = []
    for p in spec["publishers"]:
        accts = [L.load(a) for a in p["accounts"]]
        c = L.counts(accts, p.get("pages"))
        q = dict(p, counts=c, numbers=layer_numbers(c))
        q["wired"] = all((a.get("kept") or {}).get("filing") for a in accts)
        if q["wired"]:
            q["left"] = L.left_table(accts, p.get("pages"))
            q["no_ink"] = L.written_without_ink(accts, p.get("pages"))
            want = set(p["pages"]) if p.get("pages") else None
            q["decisions"] = [d for a in accts for d in a["export"]["decisions"] if want is None or L.place_of(d[1] or "")[0] in want or L.place_of(d[1] or "")[0] is None]
            q["export"] = dict(bars=sum(a["export"]["bars"] for a in accts), bars_red=sum(a["export"]["bars_red"] for a in accts),
                               supplied=sum(a["export"]["supplied"] for a in accts), outside=sum(v[0] for a in accts for v in (a["export"].get("outside") or {}).values()),
                               problems=dict(sum((collections.Counter(a["export"].get("problems") or {}) for a in accts), collections.Counter())))
        if p.get("ledger"):
            q["truth"] = L.truth_table(json.loads(pathlib.Path(p["ledger"]).read_text())).get(p["plate"])
        if p.get("follow"):
            tab, chg = collections.Counter(), collections.Counter()
            for f in p["follow"]:
                d = json.loads(pathlib.Path(f).read_text())
                for r in d["table"]:
                    tab[tuple(r[:-1])] += r[-1]
                for r in d["changes"]:
                    chg[tuple(r[:-1])] += r[-1]
            q["follow"] = dict(table=[list(k) + [n] for k, n in tab.items()], changes=[list(k) + [n] for k, n in chg.items()])
        pubs.append(q)
        blocks = []
        for page, png in (p.get("crops") or {}).items():
            image = cv2.imread(png, cv2.IMREAD_GRAYSCALE)
            acct = next(a for a in accts if int(page) in a["pages"])
            for pl in pick_bars(acct, int(page), int(p.get("bars", 4))):
                blocks.append(bar_block(acct, pl, image, "%s, page %d, system %d, staff %d, bar %d of the system" % (p["name"], pl[0], pl[1] + 1, pl[2] + 1, pl[3] + 1)))
        if blocks:
            bars_html.append('<div class="pub"><h3>%s <span class="small">%s</span></h3>%s</div>' % (esc(p["name"]), esc(p["work"]), "".join(blocks)))
    cmp_ = None
    if spec.get("compare"):
        cs = spec["compare"]
        cmp_ = dict(cs, data=L.compare(L.load(cs["a"]), L.load(cs["b"])))
    layers_key = "".join("<li><b>%s</b> &mdash; %s</li>" % (esc(SHORT[lay]), esc(g)) for lay, g in L.LAYERS)
    views = [("v1", "1 The whole picture", view1(pubs)), ("v2", "2 By kind of mark", view2(pubs)),
             ("v3", "3 Bar by bar", '<p class="lede">A few real bars from each publisher. Every mark the reader boxed or found is outlined on the page and listed below it.</p>'
              + key_html() + "".join(bars_html)),
             ("v4", "4 What changed", view4(cmp_)), ("v5", "5 What is left", view_left(pubs)), ("v6", "6 What the file-writer decided", view_writer(pubs)),
             ("alt", "Other layout", view_alt(pubs))]
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>%s</title><style>%s</style></head>"
            "<body><header><h1>%s</h1><p class='lede'>%s</p><ol class='small' style='columns:2;max-width:820px;margin:6px 0'>%s</ol></header><main><nav>%s</nav>%s"
            "<p class='small'>Made %s from the saved reads named in the lane report. Every number is counted from those reads each time this page is built; none is typed in.</p></main>"
            "<script>%s</script></body></html>") % (
        esc(spec["title"]), CSS, esc(spec["title"]), esc(spec.get("lede", "")), layers_key,
        "".join('<button data-v="%s">%s</button>' % (v, esc(lab)) for v, lab, _h in views),
        "".join('<div class="view" id="%s">%s</div>' % (v, h_) for v, _lab, h_ in views), esc(spec.get("made", "")), JS)


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.omr.staged.layers_page")
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    page = build_page(json.loads(pathlib.Path(a.spec).read_text()))
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    print("wrote %s (%d bytes)" % (out, len(page.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
