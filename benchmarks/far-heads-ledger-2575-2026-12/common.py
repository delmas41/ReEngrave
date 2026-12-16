"""ROADMAP 2.575 (TRACE). Shared loaders: Sean's bar truth -> every note beyond its staff, the saved page record, the written file.
Read-only. Reads the saved PAGE records (3 pages / 2 pages), never a whole-movement record."""
import json, pathlib, re, sys, collections
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import bar_truth as BT

SCR = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad")
ARM = SCR / "read3" / "on"
OUT = SCR / "w"
NIGHT = pathlib.Path.home() / "Desktop/ReEngrave-measure-raw-1216/report"

PLATES = {"litolff": dict(pages=[2, 3]), "brahms": dict(pages=[1])}
PDF = {"litolff": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}

STEP_I = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
TOP_LINE = {"treble": ("F", 5), "bass": ("A", 3), "alto": ("G", 4), "tenor": ("E", 4)}
PN = re.compile(r"([A-G])(bb|b|#|x|n)?(-?\d+)")


def diat(p):
    m = PN.fullmatch(p)
    return int(m.group(3)) * 7 + STEP_I[m.group(1)]


def pos_of(pitch, clef):
    """half steps from the top line, negative above (the record's convention)."""
    s, o = TOP_LINE[clef]
    return (int(o) * 7 + STEP_I[s]) - diat(pitch)


def ledgers_for(pos):
    """printed ledger lines a head at `pos` needs: 0 on the staff or in the first space beyond it."""
    if pos <= -2:
        return (-pos) // 2
    if pos >= 10:
        return (pos - 8) // 2
    return 0


def load_record(plate):
    return json.load(open(ARM / ("%s.on.gathered.record.json" % plate)))


def clefs(rec):
    out = {}
    for v in rec["record"]["verdicts"]:
        if v["quantity"] == "clef" and v.get("outcome") == "decided":
            out[v["subject"]] = v["value"]
    return out


def truth_notes(plate):
    """[{page,system,staff,cell,bar,staff_name,t,pitch,voice,chord_n}] for every pitched note of Sean's bars."""
    out = []
    for (pl, page), bars in sorted(BT.load_truth(plate).items()):
        for b in bars:
            pl_ = b["place"]
            try:
                voices = BT.parse_bar(b["events"])
            except Exception:
                continue
            for vi, ev in enumerate(voices):
                t = 0.0
                for e in ev:
                    q = e["dur_q"] if e.get("dur_q") is not None else 0.0
                    for p in e["pitches"]:
                        out.append(dict(plate=plate, page=page, system=pl_["system"], staff=pl_["staff"], cell=pl_["cell"], bar=pl_.get("bar"),
                                        staff_name=pl_.get("staff_name"), t=t, pitch=BT.pname(p["step"], p["octave"], p["alter"]), voice=vi,
                                        q=q, chord=len(e["pitches"])))
                    t += q
    return out
