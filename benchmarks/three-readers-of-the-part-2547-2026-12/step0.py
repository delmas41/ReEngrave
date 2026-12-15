"""ROADMAP 2.547 STEP 0 -- the count, no pipeline code changed. STAGED. Streams one saved record (verdicts, then the owner-contest rows) and
says, for the three readers 2.530 left on a staff's own printed name:
  range veto (`ownership._range_veto`), clef instrument term (`clef.adjudicate_clef`), EVALUATE `name_part`:
how many staves each is asked about, on how many it has an instrument today (own name) and would have one through `staff_family.part_of`
(split by HOW the part's slot was decided), and which verdicts would change.
usage: python3 step0.py RECORD OUT.json"""
import collections, json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from tools.omr.staged.judged import iter_array
from tools.omr.staged import staff_family as SF
from tools.omr import instruments as I

WANT = {"instrument", "slot_index", "clef", "part_name", "glyph_owner"}
#: slot reasons that rest on a printed name or a lineup carried from named staves (the build's gate); the others rest on count / position
NAME_SLOT = {"named", "paired_by_name", "paired_by_crook", "paired_by_bare_crook", "full_lineup"}
W_RANGE, W_INSTR, FLOOR = -6.0, 1.0, 1.0


def standing(rows):
    sup = {r["supersedes"] for r in rows if r.get("supersedes")}
    out = {}
    for r in rows:
        if r["id"] in sup:
            continue
        out[r["subject"]] = r
    return out


def pitch_midi(pos, clef):
    from tools.omr.pitch_resolver import _pitch_from_position, pitch_to_midi
    n = _pitch_from_position(int(round(float(pos))), str(clef))
    return pitch_to_midi(n) if n else None


def main(rec, out):
    rows = collections.defaultdict(list)
    for v in iter_array(pathlib.Path(rec), "verdicts"):
        if v["quantity"] in WANT and v["subject"].startswith(("staff/", "glyph/")):
            keep = {k: v.get(k) for k in ("id", "subject", "quantity", "outcome", "value", "decider", "reason", "supersedes", "detail", "candidates", "margin")}
            if v["quantity"] == "glyph_owner":
                keep["detail"] = {k: (v.get("detail") or {}).get(k) for k in ("scores", "would_win_on_distance")}
            elif v["quantity"] == "clef":
                keep["detail"] = {k: (v.get("detail") or {}).get(k) for k in ("scores", "clef_rests_on")}
            else:
                keep["detail"] = v.get("detail")
            rows[v["quantity"]].append(keep)
    for k in rows:
        rows[k] = [r for r in rows[k]]
    for a in iter_array(pathlib.Path(rec), "abstentions"):
        if a.get("quantity") == "glyph_owner" and a["subject"].startswith("glyph/"):
            rows["glyph_owner_abs"].append({"subject": a["subject"], "reason": a.get("reason"), "detail": {}})
    inst = standing([r for r in rows["instrument"] if r["subject"].startswith("staff/")])
    slot = standing([r for r in rows["slot_index"] if r["subject"].startswith("staff/")])
    clef = standing([r for r in rows["clef"] if r["subject"].startswith("staff/")])
    pname = standing([r for r in rows["part_name"] if r["subject"].startswith("staff/")])
    owner = standing([r for r in rows["glyph_owner"] if r["subject"].startswith("glyph/")])
    staves = sorted(set(inst) | set(slot) | set(clef))
    nm = SF._name_of
    # the part's name WITHOUT the staff's own clef (the clef reader is deciding the clef; asking its own answer would be circular)
    by_slot = collections.defaultdict(list)
    for k, v in slot.items():
        s = SF._int_value(v)
        n = nm(inst.get(k))
        if s is not None and n:
            by_slot[s].append((k, n, SF._str_value(clef.get(k))))
    fam = SF.families_from_rows(inst, slot, clef, staves, rule=SF.part_of)

    def part_name_noclef(k):
        s = SF._int_value(slot.get(k))
        if s is None:
            return None, "no_slot"
        mates = [m for m in by_slot.get(s, ()) if m[0] != k]
        if not mates:
            return None, "no_named_mate"
        names = {m[1] for m in mates}
        if len(names) != 1:
            return None, "mates_disagree"
        n = next(iter(names))
        i = I.instrument_named(n)
        if i is None or SF.family_of_name(n) not in SF.KINDS_A_PART_GIVES:
            return None, "kind_gives_nothing"
        return n, None

    def slot_reason(k):
        v = slot.get(k)
        return v.get("reason") if v and v.get("outcome") == "decided" else None

    res = {"record": pathlib.Path(rec).name, "staves": len(staves)}
    own = {k for k in staves if nm(inst.get(k))}
    res["staves_with_own_instrument"] = len(own)
    res["slot_reasons_of_nameless"] = dict(collections.Counter(slot_reason(k) for k in staves if k not in own))
    # ---------------- 3. name_part ----------------
    np_new = []
    for k in staves:
        if k in own:
            continue
        f = fam.get(k, {})
        if f.get("source") == SF.SOURCE_SAME_PART and f.get("name"):
            np_new.append((k, f["name"], slot_reason(k), nm(pname.get(k)) if k in pname else None))
    res["name_part"] = {"asked_today": len(own), "part_name_decided_today": sum(1 for k in pname if pname[k].get("outcome") == "decided"),
                        "new_names_through_part_of": len(np_new),
                        "new_by_slot_reason": dict(collections.Counter(x[2] for x in np_new)),
                        "new_by_slot_reason_name_gate": sum(1 for x in np_new if x[2] in NAME_SLOT),
                        "had_part_name_already": sum(1 for x in np_new if x[3])}
    # ---------------- 2. clef instrument term ----------------
    changes, asked = [], 0
    gain = collections.Counter()
    for k, c in clef.items():
        asked += 1
        if k in own:
            continue
        n, why = part_name_noclef(k)
        gain[("has_part_instrument" if n else why or "none", slot_reason(k))] += 1
        if not n:
            continue
        exp = I.instrument_named(n).default_clef
        scores = dict((c.get("detail") or {}).get("scores") or {})
        old_top = max(scores.items(), key=lambda kv: kv[1]) if scores else None
        new = dict(scores); new[exp] = new.get(exp, 0.0) + W_INSTR
        srt = sorted(new.items(), key=lambda kv: -kv[1])
        top, tops = srt[0]; run = srt[1][1] if len(srt) > 1 else 0.0
        osrt = sorted(scores.items(), key=lambda kv: -kv[1])
        otop = osrt[0][0] if osrt else None
        omargin = (osrt[0][1] - (osrt[1][1] if len(osrt) > 1 else 0.0)) if osrt else None
        nmargin = tops - run
        newout = "decided" if nmargin >= FLOOR else "narrowed"
        oldout = c.get("outcome")
        kind = None
        if oldout in ("decided", "narrowed") and otop is not None:
            if top != otop:
                kind = "winner_changes"
            elif oldout == "decided" and exp != otop:
                kind = "rival_boost_no_flip"       # the part's clef is not the decided one; margin shrinks
            elif oldout != newout:
                kind = "outcome_changes"
            elif exp == otop:
                kind = "agrees_margin_up"
        elif oldout == "abstained":
            kind = "abstained_gains_a_clef"
        if kind:
            changes.append(dict(staff=k, kind=kind, today=oldout, today_value=c.get("value"), today_reason=c.get("reason"), part=n, part_clef=exp,
                                part_slot_reason=slot_reason(k), part_decided_by_name_or_lineup=slot_reason(k) in NAME_SLOT,
                                scores=scores, new_value=top, new_outcome=newout, old_margin=omargin, new_margin=nmargin))
    res["clef"] = {"asked": asked, "own_instrument": sum(1 for k in clef if k in own), "would_gain_instrument_through_part": sum(v for (a, _), v in gain.items() if a == "has_part_instrument"),
                   "gain_by_slot_reason": {str(k): v for k, v in gain.items()},
                   "changes_by_kind": dict(collections.Counter(c["kind"] for c in changes)),
                   "changes_by_kind_name_gate": dict(collections.Counter(c["kind"] for c in changes if c["part_decided_by_name_or_lineup"])),
                   "outcome_or_winner_changes": [c for c in changes if c["kind"] in ("winner_changes", "outcome_changes", "abstained_gains_a_clef")],
                   "contradictions_part_clef_differs_from_decided": [c for c in changes if c["kind"] == "rival_boost_no_flip"][:400]}
    # ---------------- 1. range veto ----------------
    bands = collections.defaultdict(list)
    cat = {}
    for o in iter_array(pathlib.Path(rec), "observations"):
        if o.get("quantity") == "glyph_box":
            cat[o["subject"]] = (o.get("detail") or {}).get("category") or (o.get("value") or [None])[0]
        elif o.get("quantity") == "glyph_band_distance":
            d = o.get("detail") or {}
            bands[o["subject"]].append((d.get("candidate"), d.get("position_in_candidate"), o.get("value")))
    cand_staves, cand_own, cand_part = set(), set(), set()
    newly, reown, tied_decides, vetoes_on_winner = [], [], [], []
    seen_reason = collections.Counter()
    for g, bl in bands.items():
        ow = owner.get(g)
        reason = ow.get("reason") if ow else None
        seen_reason[reason] += 1
        scoring = reason in ("distance", "range_veto", "ladder", "hairpin_separates", "tied")
        newv = {}
        for cand, pos, _d in bl:
            if cand is None:
                continue
            cand_staves.add(cand)
            if cand in own:
                cand_own.add(cand)
                continue
            n, why = part_name_noclef(cand)
            # the veto reader needs the candidate's clef: clef_agrees with the part's named staves is required for a NAME (part_of)
            f = fam.get(cand, {})
            nm_through_part = f.get("name") if f.get("source") == SF.SOURCE_SAME_PART else None
            if not nm_through_part:
                continue
            cand_part.add(cand)
            if not scoring or pos is None:
                continue
            c = clef.get(cand)
            if not c or c.get("value") is None:
                continue
            midi = pitch_midi(pos, c["value"])
            i = I.instrument_named(nm_through_part)
            if midi is None or i is None or i.unpitched:
                continue
            lo, hi = i.written_range
            if not (lo <= midi <= hi):
                newv[cand] = dict(position=pos, midi=midi, range=[lo, hi], part=nm_through_part, slot_reason=slot_reason(cand))
        if not newv:
            continue
        for gate in ("all", "gated"):
            nv = newv if gate == "all" else {c_: v for c_, v in newv.items() if v["slot_reason"] in NAME_SLOT}
            if not nv:
                continue
            rec_row = dict(glyph=g, gate=gate, category=cat.get(g), today_owner=ow.get("value") if ow else None, today_reason=reason, vetoed=nv, band_candidates=[c_ for c_, _p, _d in bl])
            newly.append(rec_row)
            sc = ((ow or {}).get("detail") or {}).get("scores")
            if reason == "tied":
                tied_decides.append(rec_row)
            elif sc:
                s2 = dict(sc)
                for c_ in nv:
                    if c_ in s2:
                        s2[c_] += W_RANGE
                top = max(s2.items(), key=lambda kv: (kv[1], [-ord(ch) for ch in kv[0]]))[0]
                rec_row["new_owner"] = top
                rec_row["old_scores"] = sc
                if top != rec_row["today_owner"]:
                    reown.append(rec_row)
                if rec_row["today_owner"] in nv:
                    vetoes_on_winner.append(rec_row)
    cnt = lambda L, g: sum(1 for r in L if r["gate"] == g)
    cnth = lambda L, g: sum(1 for r in L if r["gate"] == g and r["category"] == "notehead")
    cats = collections.Counter(cat.get(g) for g in bands)
    res["range_veto"] = {"contested_glyphs": len(bands), "owner_reasons": dict(seen_reason), "candidate_staves": len(cand_staves),
                         "candidate_with_own_instrument": len(cand_own), "candidate_would_gain_through_part_of": len(cand_part),
                         **{"%s_%s" % (n, g): cnt(L, g) for g in ("all", "gated") for n, L in
                            (("glyphs_with_newly_firing_veto", newly), ("would_change_owner", reown), ("veto_on_todays_winner", vetoes_on_winner), ("tied_a_veto_would_decide", tied_decides))},
                         **{"HEADS_%s_%s" % (n, g): cnth(L, g) for g in ("all", "gated") for n, L in
                            (("glyphs_with_newly_firing_veto", newly), ("would_change_owner", reown), ("veto_on_todays_winner", vetoes_on_winner))},
                         "contested_by_category": dict(cats),
                         "reown": reown, "tied": tied_decides, "all_newly_vetoed": [x for x in newly if x["category"] == "notehead"], "heads_veto_on_winner": [x for x in vetoes_on_winner if x["category"] == "notehead"]}
    json.dump(res, open(out, "w"), default=str, indent=1)
    s = dict(res); 
    for key in ("clef", "range_veto"):
        s[key] = {k: v for k, v in res[key].items() if not isinstance(v, list)}
    print(json.dumps(s, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
