"""2.594 r4: every page-arc run ADJUDICATE wrote (both ends bound): is it in the file? fate.py RECORD PLATE OUT.json  (env: switches)"""
import json, os, re, sys, inspect, collections, textwrap
ROOT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af"
sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record
from tools.omr.staged import lane_report as L
import xml.etree.ElementTree as ET
RECP, PL, OUT = sys.argv[1:4]
PAGES = {"litolff": ("page/2", "page/3"), "brahms": ("page/1",)}[PL]
LOG = []
E._LOG = LOG
def transform(fn, tag, keyvar, pat):
    src = textwrap.dedent(inspect.getsource(fn))
    lines = []
    for ln in src.splitlines():
        lines.append(ln)
        m = re.match(pat, ln)
        if m:
            lines.append("%s_LOG.append((%r, %s, %s))" % (m.group(1), tag, keyvar, m.group(2)))
        m2 = re.match(r"^(\s*)if curve in written or start not in index or stop not in index:$", ln)
        if m2:
            lines.append("%s    _LOG.append(('slurseen', curve, ('in_written' if curve in written else 'start_in' if start in index else 'stop_in' if stop in index else 'none')))" % m2.group(1))
    ns = E.__dict__
    exec(compile("\n".join(lines), E.__file__, "exec"), ns)
transform(E._page_bound_slur_spans, "slur", "curve", r'^(\s*)counters\[(".*?")\] \+= 1$')
transform(E._record_tie_spans, "tie", "orig", r'^(\s*)dropped\[(.*?)\] \+= 1$')
def gl(s): return (s[2].get("glyph"), s[3].get("glyph"))
def wrap(name, idx_spans, mod=E):
    f = getattr(mod, name)
    def w(*a, **k):
        before = list(a[idx_spans])
        out = f(*a, **k)
        got = {gl(s if len(s) == 4 else s[1]) for s in out}
        for s in before:
            if gl(s) not in got: LOG.append(("down", gl(s), name))
        return out
    setattr(mod, name, w)
wrap("_drop_unison_same_pitch_slurs", 0)
wrap("_hold_arcs_on_guessed_step_heads", 0)
wrap("_with_across_system_joins", 1)
wrap("_number_spans", 0, E._legacy)
res = load_record(RECP)
if "record" not in res: res = {"record": res, "summary": {}}
with L.traced_export():
    xml, report = E.to_musicxml(res)
root = ET.fromstring(xml)
marks = collections.defaultdict(list)
for part in root.findall("part"):
    for meas in part.findall("measure"):
        group = []
        def flush(g):
            ms = [(x.tag, x.get("type")) for n in g for x in n.iter() if x.tag == "slur"]
            for n in g:
                if n.get("rg"):
                    marks[n.get("rg")].extend([(x.tag, x.get("type")) for x in n.iter() if x.tag == "tied"] + ms)
        for n in meas.findall("note"):
            if n.find("chord") is None and group:
                flush(group); group = []
            group.append(n)
        if group: flush(group)
R = res["record"]
runs = []
for v in R["verdicts"]:
    if v["quantity"] == "page_arc_binding" and v["subject"] in PAGES:
        for r in v["detail"]["runs"]:
            runs.append(dict(r, page=v["subject"]))
json.dump(dict(runs=runs, log=[list(map(lambda x: x if isinstance(x, (str, int, float, type(None))) else list(x) if isinstance(x, tuple) else str(x), l)) for l in LOG],
               marks=marks, counters={k: v for k, v in (report.get("written") or {}).items()}, dropped=report.get("dropped") or report.get("dropped_counts") or {}),
          open(OUT, "w"), default=str)
print("runs", len(runs), "log", len(LOG))
