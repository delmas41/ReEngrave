"""ROADMAP 2.476: Sean's bar truth against the night's exported symbols, bar by bar, pitches only (read only).
Truth: data/hand-truth/bars/<edition>/<page>.json copied out of origin/claude/bar-truth-2448-e2cf67 (`git show`), parsed with that branch's
`fill.parse_bar`. A bar is `pitch-right` when the multiset of (pitch with accidental) written inside the bar's cell box equals Sean's; `pitch-wrong`
otherwise (a note of another pitch, a note missing, an extra note). Bar-level, not note-level: it says WHERE a loss is, never how many notes."""
import sys, json, re, collections, importlib.util, pathlib
sys.path.insert(0, "benchmarks/ink-joined-to-a-barline-2026-12")
import inklib as I

spec = importlib.util.spec_from_file_location("bt_fill", str(I.SCR / "bt_fill.py")); F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
BT = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/bt")
FILES = {("litolff", 2): "imslp984073_2.json", ("litolff", 3): "imslp984073_3.json", ("brahms", 1): "imslp317803_1.json"}


def sympitch(p):
    m = re.fullmatch(r"([A-G])(-1|1)?(\d)", p)
    if not m:
        return None
    return F.pname(m.group(1), int(m.group(3)), {None: 0, "-1": -1, "1": 1}[m.group(2)])


def truth_bars(plate, page):
    d = json.load(open(BT / FILES[(plate, page)]))
    out = []
    for b in d["bars"]:
        ev = b.get("events")
        if not ev:
            continue
        try:
            voices = F.parse_bar(ev)
        except Exception:
            continue
        tp = collections.Counter()
        for v in voices:
            seen = set()
            for e in v:
                if e["rest"]:
                    continue
                for p in e["pitches"]:
                    tp[F.pname(p["step"], p["octave"], p["alter"])] += 1
        out.append(dict(place=b["place"], box=b["place"]["cell_box_page_px"], events=ev, tp=tp))
    return out


def written_in(plate, page, box):
    wp = collections.Counter(); hosts = []
    for h in I.symbols(plate)["hosts"]:
        if h.get("page") == page and h["kind"] == "note" and box[0] <= h["cx"] <= box[2] and box[1] <= h["cy"] <= box[3]:
            p = sympitch(h["pitch"]) if h.get("pitch") else None
            hosts.append((p, h.get("blue"), h.get("rg")))
            if p:
                wp[p] += 1
    return wp, hosts


def bar_of(plate, page, box, bars):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    for b in bars:
        x0, y0, x1, y1 = b["box"]
        if x0 <= cx <= x1 and y0 <= cy <= y1:
            return b
    return None


def status(plate, page, b):
    wp, hosts = written_in(plate, page, b["box"])
    # truth chords are doubled when two voices share a pitch: compare sets of pitch names + counts capped at truth
    ok = set(b["tp"]) == set(wp) and all(wp[k] >= 1 for k in b["tp"]) and sum(wp.values()) >= 0
    exact = b["tp"] == wp
    return dict(set_equal=set(b["tp"]) == set(wp), exact=exact, truth=dict(b["tp"]), written=dict(wp), hosts=hosts)
