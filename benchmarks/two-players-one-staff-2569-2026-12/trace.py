"""ROADMAP 2.569 -- every truth mark of a two-player wind bar (TWO and TOGETHER, players.py) walked through the record and the export:
its glyph (the written note's rg, or lane 2.563's ledger box for a mark not written), its stem (Q.HEAD_STEM: which stem, which side), its
direction (Q.STEM_DIRECTION), whether Q.EVENT grouped it with the other player's head at its beat, which voice Q.VOICES gave it and on what
reason, and what the export's voice layout did with its bar (trace_export.py's per-bar log). Names the FIRST stage where the two players stop
being two lines, per mark and per bar.

    python3 trace.py            # prints the bar table and the per-mark counts; writes SC/2569/trace_rows.json
Inputs: SC/2569/{lit,bra}.trace.json (trace_export.py), the 2.563 ledger (benchmarks/lost-note-ledger-2563-2026-12/ledger.json)."""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import players as PL  # noqa: E402

SC = "/private/tmp/claude-501/s/939606582134/scratchpad/2569/"
TR = {"litolff": SC + "lit.trace.json", "brahms": SC + "bra.trace.json"}
LEDGER = HERE.parent / "lost-note-ledger-2563-2026-12" / "ledger.json"


def gidx(s):
    try:
        return int(str(s).split("/")[-1])
    except Exception:
        return None


def ledger_index():
    L = json.load(open(LEDGER))
    out = {}
    for r in L["lost"]:
        k = (r["plate"], r["page"], r["system"], r["staff"], r["cell"], float(r["onset"]), r["pitch"] if r["kind"] == "note" else "rest")
        out[k] = r
    return out


def short_export(log):
    if not log:
        return "no layout decision logged"
    st = log.get("stats") or []
    unt = [w for w, r in (log.get("untag") or []) if r]
    last = (log.get("split") or [{}])[-1]
    words = []
    if "wind_voices_bar_tagged" in st:
        words.append("2.519 tagged")
    words += ["2.519 " + w.replace("bar_untagged_", "untagged: ") for w in unt]
    if "wind_voices_bar_kept_not_to_vote_a_chord" in st:
        words.append("2.519 kept (not to vote a chord)")
    for w in st:
        if w.startswith("bars_left_fused_"):
            words.append("2.90 fused: " + w[len("bars_left_fused_"):])
            break
    if "bars_kept_as_two_voices" in st:
        words.append("2.90 kept two voices")
    for w in st:
        if w.startswith("wind_voices_bar_left_"):
            words.append("2.519 not tagged: " + w[len("wind_voices_bar_left_"):])
    words.append("writer: " + ("+".join(last.get("why") or []) or "-") + (" (one line)" if not last.get("streams") else " (%d lines)" % len(last["streams"])))
    return "; ".join(words)


def run():
    rows, brs = PL.score()
    LI = ledger_index()
    T = {k: json.load(open(v)) for k, v in TR.items()}
    out = []
    bars = collections.defaultdict(list)
    for r in rows:
        if r["kind"] != "wind" or r["pop"] not in ("TWO", "TOGETHER"):
            continue
        bars[(r["plate"], r["page"], r["system"], r["staff"], r["cell"])].append(r)
    bar_rows = []
    for bk, rs in sorted(bars.items()):
        plate, page, sy, st, ce = bk
        tr = T[plate]
        ck = "%d/%d/%d/%d" % (page, sy, st, ce)
        V = tr["verdicts"]
        cv = V.get("cell/" + ck, {})
        vo = cv.get("voices") or {}
        ev = cv.get("event") or {}
        vval = vo.get("value") if isinstance(vo.get("value"), dict) else {}
        voice_of = {}
        for k, vs in enumerate(vval.get("voices") or []):
            for g in vs:
                voice_of[g] = k + 1
        event_of = {}
        for k, e in enumerate((ev.get("value") or {}).get("events") or [] if isinstance(ev.get("value"), dict) else []):
            for g in e.get("glyphs") or []:
                event_of[g] = k
        log = tr["log"].get(ck)
        # glyph per truth mark
        for r in rs:
            g = None
            src = None
            if r["rg"] and str(r["rg"]).startswith("glyph/"):
                g, src = r["rg"], "written"
            else:
                lr = LI.get((plate, page, sy, st, ce, float(r["t"]), r["what"]))
                if lr is not None:
                    r["ledger_last_alive"] = lr["last_alive"]
                    r["ledger_killer"] = lr["killer"]
                    if lr.get("box") and lr["box"].get("subj"):
                        g, src = lr["box"]["subj"], "ledger"
            r["glyph"], r["glyph_src"] = g, src
            gv = V.get(g, {}) if g else {}
            hs = gv.get("head_stem") or {}
            sd = gv.get("stem_direction") or {}
            r["stem"] = hs.get("value") if hs.get("outcome") == "decided" else None
            r["stem_reason"] = hs.get("reason")
            try:
                r["stem_side"] = json.loads(hs["detail"]).get("flush") if hs.get("detail") else None
            except Exception:
                r["stem_side"] = None
            r["dir"] = sd.get("value") if sd.get("outcome") == "decided" else None
            r["rec_voice"] = voice_of.get(gidx(g)) if g else None
            r["rec_event"] = event_of.get(gidx(g)) if g else None
        # per bar: does the record keep the two players apart?
        p1 = {r["rec_voice"] for r in rs if r["player"] == 1 and r["rec_voice"] and r["verdict"] != "rest shared"}
        p2 = {r["rec_voice"] for r in rs if r["player"] == 2 and r["rec_voice"] and r["verdict"] != "rest shared"}
        # unison or shared marks (both players' truth mark mapped to one glyph) do not count
        shared_g = collections.Counter(r["glyph"] for r in rs if r["glyph"])
        p1 = {r["rec_voice"] for r in rs if r["player"] == 1 and r["rec_voice"] and shared_g[r["glyph"]] == 1}
        p2 = {r["rec_voice"] for r in rs if r["player"] == 2 and r["rec_voice"] and shared_g[r["glyph"]] == 1}
        nv = vval.get("n_voices") if vval else None
        if vo.get("outcome") != "decided":
            rec = "record: voices abstained (%s)" % vo.get("reason")
        elif nv == 1:
            rec = "record: one voice (%s)" % vo.get("reason")
        elif p1 and p2 and len(p1) == 1 and len(p2) == 1 and p1 != p2:
            rec = "record: two voices, players apart (%s)" % vo.get("reason")
        elif not p1 or not p2:
            rec = "record: two voices, a player has no glyph (%s)" % vo.get("reason")
        else:
            rec = "record: two voices, players mixed (%s)" % vo.get("reason")
        # same-beat heads of the two players: one stem? one event?
        same_stem = same_event = pairs = 0
        by_t = collections.defaultdict(lambda: {1: [], 2: []})
        for r in rs:
            if r["what"] != "rest" and r["glyph"]:
                by_t[r["t"]][r["player"]].append(r)
        for t, d in by_t.items():
            for a in d[1]:
                for b in d[2]:
                    if a["glyph"] == b["glyph"]:
                        continue
                    pairs += 1
                    if a["stem"] and a["stem"] == b["stem"]:
                        same_stem += 1
                    if a["rec_event"] is not None and a["rec_event"] == b["rec_event"]:
                        same_event += 1
        exp = short_export(log)
        b0 = next(b for b in brs if (b["plate"], b["page"], b["system"], b["staff"], b["cell"]) == bk)
        right_all = all(r["verdict"] in ("right", "rest shared") for r in rs)
        bar_rows.append(dict(plate=plate, page=page, cell=ck, name=rs[0]["name"], bar=rs[0]["bar"], pop=rs[0]["pop"], rec=rec,
                             pairs=pairs, same_stem=same_stem, same_event=same_event, export=exp, right=right_all,
                             n=len(rs), n_right=sum(1 for r in rs if r["verdict"] in ("right", "rest shared")), truth=b0["truth_text"],
                             written=b0["written_text"], red=b0["red"], box=b0["box"], system=sy, staff=st, cellno=ce))
        for r in rs:
            r["bar_rec"] = rec
            r["bar_export"] = exp
            r["bar_same_stem"] = same_stem
            r["bar_pairs"] = pairs
            r["bar_same_event"] = same_event
            out.append(r)
    for r in out:
        r["first"] = first_stage(r)
    return out, bar_rows


def first_stage(r):
    """the first stage at which THIS mark stops standing in its own player's line (only asked of a mark not written right)."""
    if r["verdict"] in ("right", "rest shared"):
        return None
    if r["glyph"] is None:
        k = r.get("ledger_last_alive") or ""
        if k.startswith("EXPORT"):
            return "EXPORT: " + (r.get("ledger_killer") or "")[:60]
        if k:
            return "GATHER: " + (r.get("ledger_killer") or k)[:60]
        return "GATHER: no box found for it (not in the ledger)"
    if r["glyph_src"] == "ledger":
        return ("GATHER: " if (r.get("ledger_last_alive") or "").startswith("GATHER") else "LATER: ") + (r.get("ledger_killer") or "")[:60]
    rec = r["bar_rec"]
    if "players apart" not in rec:
        return "ADJUDICATE: " + rec.replace("record: ", "Q.VOICES ")
    return "EXPORT: " + r["bar_export"]


if __name__ == "__main__":
    out, bar_rows = run()
    json.dump(dict(rows=out, bars=bar_rows), open(SC + "trace_rows.json", "w"), default=str)
    print("BARS (wind, two players): record split, same-beat pairs on one stem / in one Q.EVENT, export layout")
    for b in bar_rows:
        print("%s p%d %-9s %-4s %-8s %s %2d/%2d | %s | pairs %d stem %d event %d | %s" % (
            b["plate"][:3], b["page"], b["name"], b["bar"], b["pop"], "RIGHT" if b["right"] else "     ", b["n_right"], b["n"], b["rec"],
            b["pairs"], b["same_stem"], b["same_event"], b["export"]))
    c = collections.Counter()
    for r in out:
        if r["first"]:
            c[(r["pop"], r["player"], r["first"].split(":")[0])] += 1
    print("\nFIRST STAGE per mark not written right (pop, player, stage):")
    for k in sorted(c):
        print("  ", k, c[k])
