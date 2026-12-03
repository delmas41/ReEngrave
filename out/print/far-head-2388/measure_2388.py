"""ROADMAP 2.388 queued measure (run by `run_2388.sh` under the machine lock; reads Litolff pages 4 and 1 ONLY).

 A. page-dependence: gather Litolff p4 ALONE, then p1+p4 together; diff p4's far-head ledger rows (`far_head_ledger_position`,
    `far_head_owner_ledger`, observations and abstentions) between the two. Same tree, same cell map, same flags.
 B. the refusal: export the p1+p4 record with OMR_FARHEAD_NO_LEDGER_REFUSED OFF then ON; counts of blue marks, notes written, and the
    refused reason in the export's own `notes_not_written`; every refused head listed by subject with its ledger witnesses.
 C. Sean's judged marks: `judged score REC --doc litolff` on the p1+p4 record (the flag is EXPORT-only, so the score reads the same record).
Writes a small summary.txt; the raw records are deleted at the end.
"""
import collections
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
OUT = pathlib.Path(sys.argv[1])
WORK = pathlib.Path(sys.argv[2])
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"

from tools.omr.staged import lane_report as LR          # noqa: E402
from tools.omr.staged import export as E                # noqa: E402
from tools.omr.staged import head_extent as HE          # noqa: E402
from tools.omr.staged.record_io import load_record      # noqa: E402

LR.CELL_MAP = LR.CELL_MAP_ROOT
WORK.mkdir(parents=True, exist_ok=True)
lines = []


def say(s=""):
    print(s, flush=True)
    lines.append(s)


env0 = dict(os.environ)
env0.pop(HE.NO_LEDGER_REFUSED_ENV, None)
rec_a = LR.gather_one("litolff", "p4alone", {}, [4], WORK, env0)
rec_b = LR.gather_one("litolff", "p1p4", {}, [1, 4], WORK, env0)

FAR_Q = ("far_head_ledger_position", "far_head_owner_ledger")


def far_rows(path):
    d = load_record(str(path))["record"]
    out = collections.defaultdict(list)
    for kind in ("observations", "abstentions"):
        for o in d[kind]:
            if o["quantity"] in FAR_Q and str(o["subject"]).split("/")[1] == "4":
                det = o.get("detail") or {}
                out[(o["subject"], o["quantity"], det.get("candidate"))].append(
                    json.dumps([kind[:3], o.get("value"), o.get("reason"), det.get("ledger_reason")], sort_keys=True, default=str))
    return {k: sorted(v) for k, v in out.items()}


a, b = far_rows(rec_a), far_rows(rec_b)
diff = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
nps = lambda m: sum(1 for v in m.values() for r in v if "no_page_shape" in r)
say("== A. page-dependence (Litolff p4 alone vs p1+p4 together)")
say("p4 far-head ledger rows: alone %d keys, together %d keys; DIFFERENT keys %d; no_page_shape rows alone %d, together %d"
    % (len(a), len(b), len(diff), nps(a), nps(b)))
for k in sorted(diff)[:8]:
    say("  %s | alone %s | together %s" % (k, (a.get(k) or ["-"])[0][:90], (b.get(k) or ["-"])[0][:90]))

say("")
say("== B. the refusal (record p1+p4, EXPORT flag OFF then ON)")
res = {}
for arm, val in (("off", "0"), ("on", "1")):
    os.environ[HE.NO_LEDGER_REFUSED_ENV] = val
    result = load_record(str(rec_b))
    if "record" not in result:
        result = {"record": result, "summary": {}}
    xml, report = E.to_musicxml(result)
    nw = report.get("notes_not_written") or {}
    res[arm] = dict(notes=xml.count("<note"), blue=xml.count('color="%s"' % E.GUESS_COLOR),
                    red_words=xml.count("no ledger line seen"), not_written=sum(nw.values()),
                    refused=nw.get(HE.NO_LEDGER_REFUSED_REASON, 0))
    say("%s: <note> %d, blue-marked %d, 'no ledger line seen' words %d, notes_not_written total %d, of which unread:far_head_no_ledger %d"
        % (arm, res[arm]["notes"], res[arm]["blue"], res[arm]["red_words"], res[arm]["not_written"], res[arm]["refused"]))
say("gained/lost by kind (ON minus OFF): notes %+d, blue %+d, refused %+d"
    % (res["on"]["notes"] - res["off"]["notes"], res["on"]["blue"] - res["off"]["blue"], res["on"]["refused"] - res["off"]["refused"]))

d = load_record(str(rec_b))
recd = E.Record(d if "record" in d else {"record": d})
heads = collections.Counter()
refused_rows = []
seen = set()
for v in recd.verdicts:
    if v["quantity"] == "pitch" and v["subject"] not in seen:
        seen.add(v["subject"])
        if E.far_unread_guess_of(recd, v["subject"]) is None:
            continue
        pg = v["subject"].split("/")[1]
        heads[pg] += 1
        ev = HE.no_ledger_line_seen(recd, v["subject"])
        if ev:
            heads["refused_p" + pg] += 1
            heads["expected_%d" % min(ev["ladder_expected"], 6)] += 1
            refused_rows.append((v["subject"], ev["ladder_expected"], (v.get("detail") or {}).get("ledger_abstention")))
say("far-unread heads by page and the ones the rule would refuse (counted by head): %s" % dict(heads))
say("first refused heads (subject, rungs expected, why the ledger count abstained): %s" % refused_rows[:10])

say("")
say("== C. Sean's judged marks (verdict-level; the flag is export-only, so this is the same record for both arms)")
r = subprocess.run([sys.executable, "-m", "tools.omr.staged.judged", "score", str(rec_b), "--doc", "litolff"],
                   cwd=str(ROOT), capture_output=True, text=True)
tail = (r.stdout or r.stderr).strip().splitlines()[-14:]
say("\n".join(tail))
say("")
say("NOT MEASURED: whether any refused head is a real note (no tile to Sean); the judged score cannot move on an export-only change.")

OUT.write_text("\n".join(lines) + "\n")
for p in (rec_a, rec_b):
    for f in WORK.glob(p.name.split(".gathered")[0] + "*"):
        f.unlink()
