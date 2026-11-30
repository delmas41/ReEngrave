# scratch (outside the tree): ONE page, adjudicate once, export BASELINE + up to 5 PROBES (monkeypatches, nothing tracked is edited).
#   python3 probe_run.py PLATE PAGE
import sys, os, json, pathlib, re, time, shutil
T = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aa328b15766d07b08"
sys.path.insert(0, T)
S = pathlib.Path("/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-reengrave-manager-20261124-12f953/35f75218-68a4-4d67-aae9-7c7cdda49059/scratchpad/trace")
plate, page = sys.argv[1], int(sys.argv[2])
sd = S / "slice1" / ("%s_%d" % (plate, page)) / plate
ctx = {"brahms": 0, "litolff": 1}[plate]
if not (sd / "stamp.ok").exists():
    sd.mkdir(parents=True, exist_ok=True)
    for kind in ("observations", "abstentions", "verdicts"):
        with open(sd / (kind + ".jsonl"), "w") as out:
            for key in ("doc", ctx, page):
                p = S / "pages" / plate / str(key) / (kind + ".jsonl")
                if p.exists():
                    with open(p) as fh:
                        shutil.copyfileobj(fh, out)
    (sd / "stamp.ok").write_text("ok")
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.record import Q
from tools.omr.staged.judged import boxes_overlap
from tools.omr.staged.review import rerun as RR
rec = LR.load_slices(sd)
boxes = LR.glyph_boxes(rec["observations"])
glyph_obs = [o for o in rec["observations"] if o.get("quantity") == "glyph_box"]
canon = {o["subject"]: o["value"] for o in glyph_obs}
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
from tools.omr.staged.judged import _QUANTITIES as JQ
mini = {"observations": glyph_obs, "abstentions": [], "verdicts": [v for v in result["record"]["verdicts"] if v["quantity"] in JQ]}
tiles = [t for t in json.load(open(S / "tiles.json")) if t["plate"] == plate and t["page"] == page]

# ---------------- probes ----------------
orig_plan, orig_one = E._partial_bar_plan, E._plan_one_stream
NOTE_LIKE = ("duration", "chord_value", "no_pitch", "unread:wide", "owned", "relocation")
def _head_boxes(events):
    out = []
    for ev in events:
        for h in ev.get("noteheads") or ():
            b = h.get("bbox")
            if b:
                out.append((h.get("glyph"), [float(b[0]), float(b[1]), float(b[0]) + float(b[2]), float(b[1]) + float(b[3])]))
    return out
def on_a_written_head(u, events):
    cb = canon.get(u["sub"])
    if not cb or len(cb) != 5:
        return False
    ub = [float(cb[1]), float(cb[2]), float(cb[1]) + float(cb[3]), float(cb[2]) + float(cb[4])]
    return any(g != u["sub"] and boxes_overlap(ub, hb)[0] for g, hb in _head_boxes(events))
def is_scrap(reason):
    return reason.startswith(("not_a_rest:", "rest_")) or reason in ("not_a_notehead:too_narrow", "not_a_notehead:clipped_fragment") or reason.startswith("not_a_notehead:stem_end") \
        or reason in ("not_a_notehead:taller_than_a_filled_head", "not_a_notehead:is_an_arc_tail")
def mk_plan(filt=None, tol_scale=None):
    def plan(events, streams, divisions, meter, unplaced):
        un = list(unplaced)
        if filt:
            f = filt(un, events)
            un = f if f else un          # never empty it: the old behaviour stands where nothing is left
        if tol_scale is not None:
            def one(stream, want, div, gap_xs, tol):
                return orig_one(stream, want, div, gap_xs, tol * tol_scale)
            E._plan_one_stream = one
        try:
            return orig_plan(events, streams, divisions, meter, un)
        finally:
            E._plan_one_stream = orig_one
    return plan
f_p1 = lambda un, ev: [u for u in un if not on_a_written_head(u, ev)]
f_p3 = lambda un, ev: ([u for u in un if not is_scrap(u["reason"])] or un)
f_p13 = lambda un, ev: f_p3([u for u in f_p1(un, ev)] or un, ev)
PROBES = {"N2_only_return_to_header_family_blue": "n2", "N1_family_default_blue": "n1"}
from tools.omr.staged import consequences as C
from tools.omr.staged import clef_pagewide as CP
from tools.omr.staged import head_extent as HE
from tools.omr.staged.record import Subject, Verdict, Outcome, Candidate
from tools.omr.pitch_resolver import _pitch_from_position
added_log = []
def add_guesses(mode):
    n = 0
    heads = [o["subject"] for o in result["record"]["observations"] if o["quantity"] == Q.NOTEHEAD_CLASS]
    for g in heads:
        gs = Subject.from_key(g)
        if log.verdict(Q.PITCH, gs) is not None:
            continue
        p = g.split("/")
        st = Subject.from_key("staff/%s/%s/%s" % (p[1], p[2], p[3]))
        clef = log.verdict(Q.CLEF, st)
        if clef is None or clef.value is None or clef.outcome is not Outcome.DECIDED:
            continue
        header = str(clef.value)
        changes = C._clef_changes(log, st); cands = C._clef_candidates(log, st)
        inf = C._clef_change_at(log, gs, changes, cands, header)
        if inf is None or inf[0] is not None:
            continue
        fam = (getattr(inf[1], "detail", None) or {}).get("family")
        kinds = CP.F_KINDS if fam == "F" else CP.G_KINDS if fam == "G" else None
        if not kinds:
            continue
        if mode == "n2" and header not in kinds:
            continue
        default = header if header in kinds else ("bass" if fam == "F" else "treble")
        for row in log.rows(Q.NOTEHEAD_STAFF_POSITION, gs, scope=C.Scope.SELF_AND_DESCENDANTS):
            pos = int(round(float(row.value)))
            far = log.verdict(Q.NOTEHEAD_POSITION, row.subject)
            if far is not None and far.outcome == Outcome.DECIDED and far.value is not None:
                pos = int(far.value)
            names = [(k, _pitch_from_position(pos, k)) for k in ([default] + [k for k in kinds if k != default])]
            names = [(k, nm) for k, nm in names if nm]
            if not names:
                continue
            basis = (row.id, clef.id)
            log.record(Verdict(id=log._next_id("vrd"), subject=row.subject, quantity=Q.PITCH, outcome=Outcome.DECIDED, value=names[0][1],
                               decider="restate_pitch", reason=HE.FAR_GUESS_PITCH_REASON, considered=basis, basis=basis,
                               candidates=tuple(Candidate(nm, 1.0) for _k, nm in names),
                               detail=dict(far_unread=True, ledger_abstention="clef_kind_unread", candidate_sources=["clef:" + k for k, _ in names], box_position=pos)))
            added_log.append((g, mode, names[0]))
            n += 1
    return n

def export(label, plan_fn=None):
    calls = []
    o_hold, o_place = E._bar_holds_out, E._place_notes
    def ids(events):
        return [("rest" if ev.get("kind") == "rest" else "note", ev.get("glyph") if ev.get("kind") == "rest" else [h.get("glyph") for h in ev.get("noteheads") or []],
                 ev.get("x_position"), ev.get("duration_beats")) for ev in events]
    base_plan = plan_fn or orig_plan
    def plan(events, streams, divisions, meter, unplaced):
        r = base_plan(events, streams, divisions, meter, unplaced)
        calls.append({"fn": "_partial_bar_plan", "events": ids(events), "unplaced": [dict(u) for u in unplaced], "ok": r.get("ok"), "why": r.get("why"),
                      "written": ids(r.get("written", [])), "unwritten": ids(r.get("unwritten", [])), "gap_units": r.get("gap_units"), "want_units": r.get("want_units")})
        return r
    def hold(events, streams, divisions, meter):
        r = o_hold(events, streams, divisions, meter)
        if r is not None:
            calls.append({"fn": "_bar_holds_out", "events": ids(events), "detail": json.loads(json.dumps(r, default=str))})
        return r
    fb = {}
    def place(*a, **k):
        out = o_place(*a, **k); fb["fates"] = k.get("fates"); return out
    E._partial_bar_plan, E._bar_holds_out, E._place_notes = plan, hold, place
    try:
        with LR.traced_export():
            xml, report = E.to_musicxml(result)
    finally:
        E._partial_bar_plan, E._bar_holds_out, E._place_notes = orig_plan, o_hold, o_place
    return xml, report, calls, fb["fates"]

NOTE_RE = re.compile(r'<note rg="([^"]*)"[^>]*>(.*?)</note>', re.S)
def notes_of(xml):
    d = {}
    for m in NOTE_RE.finditer(xml):
        body = m.group(2)
        if "<rest" in body:
            continue
        typ = re.search(r"<type>(\w+)</type>", body); dots = len(re.findall(r"<dot/>", body))
        pit = re.search(r"<step>(\w)</step>(?:\s*<alter>([-\d.]+)</alter>)?\s*<octave>(-?\d+)</octave>", body)
        d[m.group(1)] = (typ.group(1) if typ else None, dots, "".join(x or "" for x in pit.groups()) if pit else None, 'reengrave:guessed' in body)
    return d
ANS = {}
for t in tiles:
    a = t["answer"].lower()
    typ = "half" if "half" in a else "quarter" if "quarter" in a else "eighth" if "eighth" in a else "16th" if "16th" in a else None
    ANS[t["glyph"]] = (typ, 1 if "dotted" in a else 0)

out = {"plate": plate, "page": page, "probes": {}}
xml0, rep0, calls0, fates0 = export("base")
xml0b, *_ = export("base2")
out["control_base_twice_identical"] = (xml0 == xml0b)
n0 = notes_of(xml0)
out["base"] = {"calls": calls0, "tiles": [{"tile": t["tile"], "sheet": t["sheet"], "glyph": t["glyph"], "fate": fates0.get(t["glyph"]), "written": t["glyph"] in n0} for t in tiles],
               "n_notes": len(n0), "red": LR._count((rep0.get("bars_written_red") or {}).get("bars") if isinstance(rep0.get("bars_written_red"), dict) else rep0.get("bars_written_red"))}
(S / "probes").mkdir(exist_ok=True)
(S / "probes" / ("%s_%d.np.base.musicxml" % (plate, page))).write_text(xml0)
sym0 = LR.parse_symbols(xml0, boxes)
for name, fn in PROBES.items():
    try:
        add_guesses(fn)
        result.update({"record": log.to_json(), "summary": log.summary()})
        xml1, rep1, calls1, fates1 = export(name, None)
    except Exception as ex:
        out["probes"][name] = {"error": repr(ex)[:300]}; continue
    n1 = notes_of(xml1)
    gained = sorted(set(n1) - set(n0)); lost = sorted(set(n0) - set(n1))
    changed = [g for g in n0 if g in n1 and n0[g][:3] != n1[g][:3]]
    tile_res = []
    for t in tiles:
        g = t["glyph"]; w = n1.get(g)
        ok = None
        if w and ANS[g][0]:
            ok = (w[0] == ANS[g][0] and w[1] == ANS[g][1])
        tile_res.append({"tile": t["tile"], "sheet": t["sheet"], "glyph": g, "written": g in n1, "was_written": g in n0, "value": w and w[:2], "pitch": w and w[2], "blue": w and w[3], "matches_sean": ok})
    # gained notes' value against Sean where he judged them, and every gained note's blue flag
    sym1 = LR.parse_symbols(xml1, boxes)
    jm = None
    try:
        wd = S / "probes" / ("%s_%d.np.%s" % (plate, page, name)); wd.mkdir(exist_ok=True, parents=True)
        (wd / "off.mini.json").write_text(json.dumps(mini, default=str)); (wd / "on.mini.json").write_text(json.dumps(mini, default=str))
        jm = LR.judged_moves(wd / "off.mini.json", wd / "on.mini.json", plate, sym0["hosts"], sym1["hosts"])
        jm = {k: (len(v) if isinstance(v, list) else v) for k, v in jm.items() if k in ("worse", "lost", "better", "unwritten_wrong", "unwritten_right", "matched")}
    except Exception as ex:
        jm = {"error": repr(ex)[:200]}
    shutil.rmtree(S / "probes" / ("%s_%d.%s%s" % (plate, page, "np." if 'np' in __file__ else "", name)), ignore_errors=True)
    out["probes"][name] = {"gained": len(gained), "lost": len(lost), "changed_value_or_pitch": len(changed), "changed": changed[:10],
                           "gained_blue": sum(1 for g in gained if n1[g][3]), "tiles": tile_res, "judged": jm,
                           "gained_list": gained[:60], "red_bars": LR._count((rep1.get("bars_written_red") or {}).get("bars") if isinstance(rep1.get("bars_written_red"), dict) else rep1.get("bars_written_red")),
                           "notes_not_written": rep1.get("notes_not_written_total")}
(S / "probes" / ("%s_%d.np.json" % (plate, page))).write_text(json.dumps(out, default=str))
print(plate, page, "ctl", out["control_base_twice_identical"], "base_written", sum(1 for t in out["base"]["tiles"] if t["written"]), "/", len(tiles),
      {k: (v.get("gained"), v.get("lost"), v.get("changed_value_or_pitch"), sum(1 for t in v.get("tiles", []) if t["written"] and not t["was_written"])) for k, v in out["probes"].items()})
