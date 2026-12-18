"""2.597 probe: re-adjudicate a saved gathered page record with BOTH switches OFF (main's defaults), keep nothing but a list, and for every
bar that still holds a NARROWED note ask `inferences.two_lengths_decline` what it would do and why. Population, not effect: the effect arms are
`arm.py` (2.594's driver) with the switches in NOT_DROPPED_ON.

    python3 probe.py ROOT GATHERED PLATE OUT.json

One row per narrowed (non-rest) note: subject, bar key (page, system, staff, cell), reason, stem-reader verdict, candidate (beats, dots, levels),
the decline word, and where it got that far the plan (shorter, longer, which fills, stemless)."""
import json, os, pathlib, sys
ROOT = pathlib.Path(sys.argv[1]); GATH = pathlib.Path(sys.argv[2]); PLATE = sys.argv[3]; OUT = pathlib.Path(sys.argv[4])
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
for n in ("OMR_BAR_FILLS_WITH_THE_LONGER", "OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD"):
    os.environ[n] = "0"
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import inferences as I
from tools.omr.staged.record import Kind, Outcome, Q

# PROBE_RELAX=refusal,voices: a SENSITIVITY run only -- drop those guards to count what each one holds back (never a result)
_relax = [w for w in os.environ.get("PROBE_RELAX", "").split(",") if w]
if "refusal" in _relax:
    I._real_refusal_in_bar = lambda *a: None
if "voices" in _relax:
    from tools.omr.staged import one_note as _on
    _on.one_voice = lambda *a: True
res = load_record(str(GATH))
rec = res["record"] if "record" in res else res
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
del rec, res
RR.run_stages(log)
rows = []
seen = set()
for v in list(log._vrd.values()):
    if v.quantity != Q.DURATION or v.outcome is not Outcome.NARROWED:
        continue
    if v.subject.glyph is None:
        continue
    cell = v.subject.at(Kind.CELL)
    cur = log.verdict(Q.DURATION, v.subject)
    if cur is None or cur.id != v.id:
        continue
    cands = [(c.value.get("beats"), c.value.get("dots"), c.value.get("beam_levels")) for c in (v.candidates or ()) if isinstance(c.value, dict)]
    if any(isinstance(c.value, dict) and c.value.get("is_rest") for c in (v.candidates or ())):
        continue
    why, plan = I.two_lengths_decline(log, cell)
    hs = log.verdict(Q.HEAD_STEM, v.subject)
    basis_why = None
    if plan is not None and why is None:
        from tools.omr.staged.consequences import _standing
        basis_why = I._missed_dot_basis(log, cell, plan["members"], list(_standing(log, cell, Q.DURATION)))[0]
    rows.append({"subject": v.subject.to_key(), "bar": [cell.page, cell.system, cell.staff, cell.cell], "decider": v.decider, "reason": v.reason,
                 "cands": cands, "head_stem": [hs.outcome.value, hs.reason] if hs is not None else None, "head": (v.detail or {}).get("head"),
                 "decline": why, "basis_why": basis_why, "plan": ({k: plan[k] for k in ("shorter", "longer", "fills", "stemless", "expected_beats")} if plan else None)})
OUT.write_text(json.dumps(rows, indent=1, default=str))
import collections
print(PLATE, "narrowed notes", len(rows), dict(collections.Counter(r["decline"] for r in rows).most_common()))
