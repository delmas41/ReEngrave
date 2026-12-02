"""ROADMAP 2.378 stage 4c -- how often is a CLEF, KEY SIGNATURE or TIME SIGNATURE itself wrong or unread in the WRITTEN file, and why?
STAGED, reading only: no gather, no adjudication, nothing under tools/ changed.

    python3 benchmarks/claim-order-2026-12/stage4c_header_count.py [OUT.json]

READS (all saved):
  * the default-order exported MusicXML of each page (the same 13 pages as stage4_count.py): what is WRITTEN, per staff and per bar -- the clef,
    the key (fifths) and the time signature in force; every clef / key / time element after the first bar (a "change"), where in the bar it
    stands (before the first note, or after one); and the red marks the exporter wrote for what it could not read (`clef?`, `meter?`).
  * the saved GATHER rows of the page (library/_shared-records/lane-2.369-r3-slices/<plate>/pN): `Q.CLAIMED_AREA` rows (each header mark's own claim:
    clef `clef_pagewide` / `detector`, key `detector_key_run` / `system_key_object`, with kind, line, slots and the detector box it used);
    `cell_box` (which bar a printed x belongs to), `Q.GLYPH_STROKES` / `Q.STROKE` / `Q.PAGE_STROKE` (the ink a box covers).
  * the bench's boxes.json (every detector box, its class) and settle.json (who owns each stroke's ink).
WHO SAYS IT'S RIGHT, in this order and no other: (1) Sean's judged marks on these pages (JUDGED below, with his words); (2) data/hand-truth labelled
  pages (only Brahms Breitkopf p0 exists: none of these 13 pages); (3) otherwise the staff is "no truth" and is counted so. Written-vs-claimed
  disagreement, and a mark the file itself calls unread, are counted as what they are (our own two readings disagree / the file says unread);
  they are never called right or wrong.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import statistics
import sys
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_spec = importlib.util.spec_from_file_location("stage4_count", HERE / "stage4_count.py")
S4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S4)   # reuse load_rows, held_by, PAGES, SLICES (read-only helpers, no run)

OWN_MARK = {"clef": "clef", "key": "key", "meter": "meter"}
CLS_CLEF = {"clefG": ("G", 2), "clefF": ("F", 4), "clefCAlto": ("C", 3), "clefCTenor": ("C", 4)}
KEY_CLASSES = ("keyFlat", "keySharp", "keyNatural")   # stage4_count.HEADER_CLS also takes `keyboardPedal*` (cls.startswith("key")): not a key


def header_cls(cls):
    """clef / key / meter by the detector class; `keyboardPedal*` is a piano pedal mark, never a key."""
    if cls.startswith("clef") and cls not in ("clef8", "clef15"):
        return "clef"
    if cls in KEY_CLASSES:
        return "key"
    if cls.startswith("timeSig"):
        return "meter"
    return None


OWNER_NAME = {"clef": "clef", "key": "key_signature", "meter": "meter"}

#: Sean's judged marks that are about a clef (his words, with what they answered).
JUDGED = [
    dict(plate="brahms", page=3, sys=1, staff=3, x=1896, mark="clef", truth=("F", 4), words="yes bass clef (clef printed just before the first barline, x~1896; "
         "out/print/clef-barline-2376/answers_brahms_p3_clef.json, 2026-12-01)"),
    dict(plate="brahms", page=3, sys=1, staff=12, x=2550, mark="clef", truth=("F", 4), words="yes, that is a bass clef (clef reader's own box, x~2512-2589; "
         "answers_brahms_p3_staff12_clef.json, 2026-12-01)"),
    dict(plate="brahms", page=3, sys=0, staff=12, cell=9, glyph="glyph/3/0/12/9/21", mark="clef", truth=("C", 4),
         words="part of a tenor clef (chord-value sheet tile 9, 2026-11-30)"),
    dict(plate="brahms", page=11, sys=1, staff=3, cell=5, glyph="glyph/11/1/3/5/14", mark="clef", truth=("F", 4),
         words="part of a bass clef, just missing the double dots (tall-head sheet tile 20, 2026-11-30)"),
]


def parse_written(xml: str):
    """{part: [measure dicts]} -- per measure: number, rgs (note keys), clef/key/time events as (before_first_note?, value), red words."""
    parts = {}
    for pm in re.finditer(r'<part id="([^"]+)">(.*?)</part>', xml, re.S):
        ms = []
        for m in re.finditer(r'<measure number="(\d+)"[^>]*>(.*?)</measure>', pm.group(2), re.S):
            body = m.group(2)
            first_note = body.find("<note")
            ev = dict(clef=[], key=[], time=[])
            for a in re.finditer(r"<attributes>(.*?)</attributes>", body, re.S):
                before = first_note < 0 or a.start() < first_note
                at = a.group(1)
                for c in re.finditer(r"<clef[^>]*>\s*<sign>(\w+)</sign>\s*<line>(\d)</line>", at):
                    ev["clef"].append((before, (c.group(1), int(c.group(2)))))
                for k in re.finditer(r"<fifths>(-?\d+)</fifths>", at):
                    ev["key"].append((before, int(k.group(1))))
                for t in re.finditer(r"<beats>(\d+)</beats>\s*<beat-type>(\d+)</beat-type>", at):
                    ev["time"].append((before, (int(t.group(1)), int(t.group(2)))))
            words = re.findall(r'<words color="(#[0-9A-Fa-f]+)">([^<]*)', body)
            rgs = re.findall(r'<note rg="([^"]+)"', body)
            ms.append(dict(n=int(m.group(1)), ev=ev, words=words, rgs=rgs))
        parts[pm.group(1)] = ms
    return parts


def page_obs(plate, page):
    cells, claims, markers = {}, defaultdict(list), defaultdict(list)
    meter_rows = defaultdict(list)
    for line in open(S4.SLICES / plate / ("p%d" % page) / "observations.jsonl"):
        o = json.loads(line)
        q = o["quantity"]
        if q == "cell_box":
            p = o["subject"].split("/")
            cells[(int(p[2]), int(p[3]), int(p[4]))] = o["value"]
        elif q == "claimed_area":
            d = o.get("detail") or {}
            if d.get("owner") in ("clef", "key_signature", "meter", "leading_column") and d.get("unit") == "area":
                p = o["subject"].split("/")
                claims[(int(p[2]), int(p[3]))].append(dict(owner=d["owner"], cell=d.get("cell"), box=o["value"], d=d))
        elif q in ("meter_glyph", "meter_template", "meter_ocr", "meter_template_at_bar"):
            p = o["subject"].split("/")
            meter_rows[(int(p[2]), int(p[3]))].append(dict(q=q, v=o["value"], rd=o.get("reader"), sc=o.get("score")))
    return cells, claims, meter_rows


def build_part_map(parts, cells):
    """part id -> (staff, [(sys, cell) per written measure]). The staff a part writes in each system is read from its notes' rg keys; a system
    where the part writes no note is filled in only when the measure count forces it. A part that does not fit is returned as unmapped."""
    nsys = sorted({s for s, _st, _c in cells})
    out, unmapped = {}, []
    ncell = Counter((a, b) for (a, b, _c) in cells)
    for pid, ms in parts.items():
        staff_in = defaultdict(Counter)
        for m in ms:
            for r in m["rgs"]:
                q = r.split("/")
                staff_in[int(q[2])][int(q[3])] += 1
        if not staff_in:
            unmapped.append(pid)
            continue
        known = {s: c.most_common(1)[0][0] for s, c in staff_in.items()}
        seq = []
        for s in nsys:
            if s in known:
                seq += [(s, c) for c in range(ncell[(s, known[s])])]
            elif len(seq) < len(ms):
                prev = list(known.values())[0]
                seq += [(s, c) for c in range(ncell[(s, prev)])]
        if len(seq) != len(ms):
            unmapped.append(pid)
            continue
        ok = all(all((int(r.split("/")[2]), int(r.split("/")[4])) == seq[i] for r in m["rgs"]) for i, m in enumerate(ms) if m["rgs"])
        if not ok:
            unmapped.append(pid)
            continue
        out[pid] = (known, seq)
    return out, unmapped


def cell_of_x(cells, s, staff, x):
    for (a, b, c), bx in cells.items():
        if a == s and b == staff and bx[0] <= x < bx[2]:
            return c
    return None


def carry(ms, seq):
    """In-force (clef, key, time) at the START of each measure (after any attribute standing before its first note) and at its END."""
    clef = key = time = None
    start, end = [], []
    for m in ms:
        for bf, v in m["ev"]["clef"]:
            if bf:
                clef = v
        for bf, v in m["ev"]["key"]:
            if bf:
                key = v
        for bf, v in m["ev"]["time"]:
            if bf:
                time = v
        start.append((clef, key, time))
        for bf, v in m["ev"]["clef"]:
            if not bf:
                clef = v
        for bf, v in m["ev"]["key"]:
            if not bf:
                key = v
        for bf, v in m["ev"]["time"]:
            if not bf:
                time = v
        end.append((clef, key, time))
    return start, end


def main(out_path: str) -> None:
    out = dict(pages=[], staves=[], cases=[], summary={}, judged=[], no_truth=[])
    cnt = defaultdict(Counter)
    for plate, page, d in S4.PAGES:
        xml_p = d / ("%s.p%d.musicxml" % (plate, page))
        if not xml_p.exists():
            print("MISSING", plate, page)
            continue
        boxes = json.loads((d / ("%s.p%d.boxes.json" % (plate, page))).read_text())
        settle = json.loads((d / ("%s.p%d.settle.json" % (plate, page))).read_text())
        parts = parse_written(xml_p.read_text())
        cells, claims, meter_rows = page_obs(plate, page)
        pmap, unmapped = build_part_map(parts, cells)
        gs, strokes, barline_pages, clef_ink = S4.load_rows(plate, page)
        c = cnt[plate]
        c["pages"] += 1
        out["pages"].append(dict(plate=plate, page=page, parts=len(parts), unmapped_parts=unmapped))
        staves = sorted({(s, st) for s, st, _c in cells})
        # which part writes which (sys, staff)
        part_of = {}
        for pid, (known, seq) in pmap.items():
            for s in {s for s, _c in seq}:
                part_of[(s, known.get(s, list(known.values())[0]))] = pid
        # ---- header width per system: median right edge of the key / clef claims in cell 0
        hdr_edge = {}
        for s in sorted({s for s, _ in staves}):
            edges = []
            for (ss, st), cl in claims.items():
                if ss != s:
                    continue
                for x in cl:
                    if x["cell"] == 0 and x["owner"] in ("key_signature", "clef") and not x["d"].get("change"):
                        edges.append(x["box"][2])
            hdr_edge[s] = statistics.median(edges) if edges else None
        # ---- the detector's header-class boxes, with the ink they cover and who holds it
        hdr_boxes = []
        for gk, b in boxes.items():
            cls = b.get("cls") or ""
            kind = header_cls(cls)
            if not kind:
                continue
            q = gk.split("/")
            s, st, ce = int(q[2]), int(q[3]), int(q[4])
            cellk = "cell/" + "/".join(q[1:5])
            tot, held, anyown = 0.0, Counter(), 0.0
            for o, sh in gs.get(gk, []):
                h, w = S4.held_by(cellk, int(o), settle, strokes, barline_pages, clef_ink)
                w *= sh
                tot += w
                for mk in h:
                    held[mk] += w
                if h:
                    anyown += w
            share = {k: round(v / tot, 3) for k, v in held.items()} if tot > 0 else {}
            mine = share.get(OWN_MARK[kind], 0.0)
            other = {k: v for k, v in share.items() if k != OWN_MARK[kind]}
            cx = (b["box"][0] + b["box"][2]) / 2
            edge = hdr_edge.get(s)
            zone = "header" if (ce == 0 and edge is not None and cx < edge + 20) else "past_header"
            state = "no_ink_rows" if tot <= 0 else ("held_by_own_mark" if mine >= 0.5 else ("held_by_other_mark" if any(v >= 0.5 for v in other.values()) else "held_by_nothing"))
            area = [x for x in claims.get((s, st), []) if x["owner"] == OWNER_NAME[kind] and x["box"][0] <= cx <= x["box"][2]
                    and x["box"][1] <= (b["box"][1] + b["box"][3]) / 2 <= x["box"][3]]
            hdr_boxes.append(dict(glyph=gk, in_own_claim_area=[dict(cell=x["cell"], source=x["d"].get("source"), standing=x["d"].get("standing")) for x in area], cls=cls, kind=kind, sys=s, staff=st, cell=ce, zone=zone, box=[round(v, 1) for v in b["box"]], share_own=mine,
                                  other=other, state=state, conf=b.get("conf"), x=round(cx, 1)))
        # ---- per staff
        for (s, st) in staves:
            pid = part_of.get((s, st))
            row = dict(plate=plate, page=page, sys=s, staff=st, part=pid)
            if pid is None:
                row["unmapped"] = True
                out["staves"].append(row)
                c["staves_unmapped"] += 1
                continue
            ms = parts[pid]
            seq = pmap[pid][1]
            start, end = carry(ms, seq)
            idx = [i for i, (ss, cc) in enumerate(seq) if ss == s]
            i0 = idx[0]
            row["written_start"] = dict(clef=start[i0][0], fifths=start[i0][1], time=start[i0][2])
            # events written inside this system after its first bar start
            chg = defaultdict(list)
            for i in idx:
                for kk in ("clef", "key", "time"):
                    for bf, v in ms[i]["ev"][kk]:
                        if i == idx[0] and bf and seq[i][1] == 0 and s == seq[0][0]:
                            continue                        # the very first bar's header
                        if bf and i == idx[0] and kk != "clef" and False:
                            continue
                        chg[kk].append(dict(cell=seq[i][1], before_first_note=bf, value=v))
            row["written_events_after_first_bar"] = chg
            row["unread_words"] = [dict(cell=seq[i][1], word=w[1], color=w[0]) for i in idx for w in ms[i]["words"] if w[1] in ("clef?", "meter?", "key?")]
            # claims
            cl = claims.get((s, st), [])
            row["clef_claims"] = [dict(cell=x["cell"], source=x["d"].get("source"), standing=x["d"].get("standing"), kind=x["d"].get("kind") or x["d"].get("cls"),
                                       family=x["d"].get("family") or CLS_CLEF.get(x["d"].get("cls") or "", (None, None))[0],
                                       line=x["d"].get("line") or CLS_CLEF.get(x["d"].get("cls") or "", (None, None))[1], change=x["d"].get("change"), x=round((x["box"][0] + x["box"][2]) / 2, 1),
                                       detector_box=x["d"].get("detector_box") or x["d"].get("owner_glyph"), witnesses=x["d"].get("witnesses"))
                                  for x in cl if x["owner"] == "clef"]
            row["key_claims"] = [dict(cell=x["cell"], source=x["d"].get("source"), slots=x["d"].get("slots"), standing=x["d"].get("standing"),
                                      part=x["d"].get("part"), own=(x["d"].get("key_object") or {}).get("own_slots"),
                                      placed=(x["d"].get("key_object") or {}).get("placed_slots"), right=round(x["box"][2], 1))
                                 for x in cl if x["owner"] == "key_signature"]
            row["meter_claims"] = [dict(cell=x["cell"], source=x["d"].get("source")) for x in cl if x["owner"] == "meter"]
            row["meter_rows"] = [dict(q=m["q"], v=m["v"], sc=m["sc"]) for m in meter_rows.get((s, st), [])]
            row["boxes"] = [b for b in hdr_boxes if b["sys"] == s and b["staff"] == st]
            out["staves"].append(row)
            c["staves"] += 1

            # ============ CLEF at the system start: read (claim) vs written
            start_claim = [x for x in row["clef_claims"] if x["cell"] == 0 and not x["change"]]
            wc = row["written_start"]["clef"]
            if start_claim:
                sc = start_claim[0]
                c["clef_start_read"] += 1
                if wc is None:
                    c["clef_start_read_but_nothing_written"] += 1
                elif (wc[0], wc[1]) != (sc["family"], sc["line"]):
                    c["clef_start_written_differs_from_read"] += 1
                    out["cases"].append(dict(plate=plate, page=page, sys=s, staff=st, mark="clef", kind_of_case="start_written_differs_from_its_own_read",
                                             written=wc, read=(sc["family"], sc["line"]), claim=sc))
            else:
                c["clef_start_no_claim"] += 1
                out["cases"].append(dict(plate=plate, page=page, sys=s, staff=st, mark="clef", kind_of_case="system_start_clef_no_claim", written=wc,
                                         boxes=[b for b in row["boxes"] if b["kind"] == "clef" and b["cell"] == 0]))
            # ============ CLEF changes read (claims with change true, or any claim past cell 0 / past the header), versus written at that bar
            for x in row["clef_claims"]:
                if x["change"] or x["cell"] != 0:
                    c["clef_change_claims"] += 1
                    cell = x["cell"]
                    j = [i for i in idx if seq[i][1] == cell]
                    j = j[0] if j else None
                    wr_start, wr_end = (start[j][0], end[j][0]) if j is not None else (None, None)
                    # a clef printed just before a barline governs the NEXT bar; a mid-bar clef governs the rest of this bar and the next
                    nxt = [i for i in idx if seq[i][1] == cell + 1]
                    wr_next = start[nxt[0]][0] if nxt else wr_end
                    cb = cells.get((s, st, cell))
                    sp = 27.5
                    if cb is None or cell == 0 and x["x"] < cb[0] + 8 * sp and x["change"] is not True:
                        where = "header"
                    elif cb[2] - x["x"] < 3.5 * sp:
                        where = "before_barline"       # governs the NEXT bar
                    elif x["x"] - cb[0] < 3.5 * sp and cell > 0:
                        where = "at_bar_start"
                    else:
                        where = "mid_bar"             # governs the rest of this bar and the next
                    x["where"] = where
                    c["clef_change_where_" + where] += 1
                    c["clef_change_where_%s_%s" % (where, x["source"] + "_" + (x["standing"] or ""))] += 1
                    ok_here = wr_end is not None and (wr_end[0], wr_end[1]) == (x["family"], x["line"])
                    ok_next = wr_next is not None and (wr_next[0], wr_next[1]) == (x["family"], x["line"])
                    state = "written_in_bar" if ok_here else ("written_next_bar" if ok_next else "not_written")
                    c["clef_change_" + state] += 1
                    c["clef_change_%s_%s" % (where, state)] += 1
                    if where in ("mid_bar", "before_barline") and state == "written_in_bar":
                        c["clef_change_%s_written_from_the_bars_own_start" % where] += 1
                    if where in ("mid_bar", "before_barline") and j is not None and state == "written_in_bar":
                        # written marks of that bar that stand LEFT of the clef: they are written under the later clef
                        left = [g for g in ms[j]["rgs"] if g in boxes and (boxes[g]["box"][0] + boxes[g]["box"][2]) / 2 < x["x"] - 20]
                        x["written_marks_left_of_the_clef_in_that_bar"] = len(left)
                        out["cases"].append(dict(plate=plate, page=page, sys=s, staff=st, mark="clef", kind_of_case="clef_read_%s_written_from_the_bars_own_start" % where,
                                                 claim=x, marks_left_of_the_clef=len(left)))
                        c["clef_change_%s_marks_left_of_clef" % where] += len(left)
                        if left:
                            c["clef_change_%s_with_marks_left_of_clef" % where] += 1
                    if state != "written_in_bar":
                        out["cases"].append(dict(plate=plate, page=page, sys=s, staff=st, mark="clef", kind_of_case="clef_change_read_but_" + state, claim=x,
                                                 written_start_of_bar=wr_start, written_end_of_bar=wr_end, written_next_bar=wr_next))
            # ============ the file's own unread marks
            for u in row["unread_words"]:
                c["unread_" + u["word"].rstrip("?") + "_marks"] += 1
            # ============ KEY at the system start. The staff's OWN printed count is what its key object read on THIS staff (`own_slots`, part == read/placed);
            # the system count (`slots`) is the concert key and is NOT comparable on a transposing staff. No truth here: the print is Sean's / the crop.
            fifths = row["written_start"]["fifths"]
            kcl = [x for x in row["key_claims"] if x["cell"] == 0]
            hdr_key_boxes = [b for b in row["boxes"] if b["kind"] == "key" and b["zone"] == "header"]
            nflat = sum(1 for b in hdr_key_boxes if b["cls"] == "keyFlat")
            nsharp = sum(1 for b in hdr_key_boxes if b["cls"] == "keySharp")
            parts_seen = sorted({x["part"] for x in kcl if x["part"]})
            own = max([x["own"] for x in kcl if x["own"] is not None], default=None)
            row["key_summary"] = dict(written_fifths=fifths, claim_parts=parts_seen, own_slots=own, system_slots=max([x["slots"] or 0 for x in kcl], default=0),
                                      header_flat_boxes=nflat, header_sharp_boxes=nsharp)
            c["key_system_starts"] += 1
            nbox = nflat + nsharp
            if fifths is None:
                c["key_start_nothing_written"] += 1
                if not nbox and parts_seen == ["none_read"]:
                    c["key_start_nothing_written_and_no_accidental_found_in_header"] += 1
                out["cases"].append(dict(plate=plate, page=page, sys=s, staff=st, mark="key", kind_of_case="key_start_nothing_written", summary=row["key_summary"]))
            else:
                basis = "read" if "read" in parts_seen else ("placed" if "placed" in parts_seen else ("none_read" if "none_read" in parts_seen else "no_claim"))
                c["key_start_basis_" + basis] += 1
                if basis == "read" and own is not None and abs(fifths) != own:
                    c["key_start_written_differs_from_own_read_count"] += 1
                    out["cases"].append(dict(plate=plate, page=page, sys=s, staff=st, mark="key", kind_of_case="key_start_written_differs_from_own_read_count", summary=row["key_summary"]))
                if basis in ("placed", "none_read", "no_claim") and fifths != 0:
                    c["key_start_written_without_a_read_on_this_staff"] += 1
                    out["cases"].append(dict(plate=plate, page=page, sys=s, staff=st, mark="key", kind_of_case="key_start_written_without_a_read_on_this_staff", summary=row["key_summary"]))
                if basis in ("none_read", "no_claim") and fifths == 0 and nbox:
                    c["key_start_zero_written_but_detector_key_boxes"] += 1
                    out["cases"].append(dict(plate=plate, page=page, sys=s, staff=st, mark="key", kind_of_case="key_zero_written_but_detector_key_boxes", summary=row["key_summary"]))
                if fifths and nbox and ((fifths < 0 and nsharp > nflat) or (fifths > 0 and nflat > nsharp)):
                    c["key_start_sign_differs_from_detector_class"] += 1
                    out["cases"].append(dict(plate=plate, page=page, sys=s, staff=st, mark="key", kind_of_case="key_sign_differs_from_detector_class", summary=row["key_summary"]))
            # ============ METER
            tw = row["written_start"]["time"]
            c["meter_system_starts"] += 1
            hdr_tb = [b for b in row["boxes"] if b["kind"] == "meter" and b["zone"] == "header"]
            for b in hdr_tb:
                inkey = [x for x in cl if x["owner"] == "key_signature" and x["box"][0] <= b["x"] <= x["box"][2]]
                b["inside_key_claim_area"] = bool(inkey)
                c["meter_header_box_inside_key_claim_area" if inkey else "meter_header_box_outside_key_claim_area"] += 1
            if tw is not None:
                c["meter_start_written"] += 1
            elif hdr_tb:
                c["meter_start_not_written_but_a_time_signature_box_in_header"] += 1
            else:
                c["meter_start_not_written_no_box_in_header"] += 1
        # ---- past-header detector boxes of every kind: read or not. A key or meter CHANGE is printed on every staff at one bar (page-facts), so a box
        #      is a change candidate by its CLUSTER: the staves of its system with a same-kind box within CLUSTER_PX of its x.
        CLUSTER_PX = 90
        sys_staves = Counter(s for (s, _st) in staves)
        for b in hdr_boxes:
            kind = b["kind"]
            c["boxes_" + kind + "_" + b["zone"]] += 1
            c["boxes_%s_%s_%s" % (kind, b["zone"], b["state"])] += 1
            if b["zone"] != "past_header":
                continue
            same = {o["staff"] for o in hdr_boxes if o["kind"] == kind and o["zone"] == "past_header" and o["sys"] == b["sys"] and abs(o["x"] - b["x"]) < CLUSTER_PX}
            b["cluster_staves"] = len(same)
            b["system_staves"] = sys_staves[b["sys"]]
            pid = part_of.get((b["sys"], b["staff"]))
            wr = None
            if pid:
                ms = parts[pid]
                seq = pmap[pid][1]
                st_, en_ = carry(ms, seq)
                ii = [i for i, (ss, cc) in enumerate(seq) if ss == b["sys"] and cc == b["cell"]]
                if ii:
                    i = ii[0]
                    nxt = i + 1 if i + 1 < len(seq) and seq[i + 1][0] == b["sys"] else i
                    wr = dict(start=dict(clef=st_[i][0], fifths=st_[i][1], time=st_[i][2]), end=dict(clef=en_[i][0], fifths=en_[i][1], time=en_[i][2]),
                              next_bar_start=dict(clef=st_[nxt][0], fifths=st_[nxt][1], time=st_[nxt][2]),
                              events_in_bar={k: ms[i]["ev"][k] for k in ("clef", "key", "time")}, events_in_next_bar={k: ms[nxt]["ev"][k] for k in ("clef", "key", "time")} if nxt != i else None)
            b["written_in_that_bar"] = wr
            out["cases"].append(dict(plate=plate, page=page, mark=kind, kind_of_case="detector_box_past_header_" + b["state"], box=b))
        out.setdefault("past_header_boxes", []).extend([dict(plate=plate, page=page, **b) for b in hdr_boxes if b["zone"] == "past_header"])
        # Sean's judged clefs on this page: how many written marks stand AFTER the clef in that staff-system (they are written under whatever clef is carried)
        for j in JUDGED:
            if (j["plate"], j["page"]) != (plate, page):
                continue
            pid = part_of.get((j["sys"], j["staff"]))
            if not pid:
                continue
            ms = parts[pid]
            seq = pmap[pid][1]
            if "x" in j:
                cx_, cell_ = j["x"], cell_of_x(cells, j["sys"], j["staff"], j["x"])
            else:
                bb = boxes[j["glyph"]]["box"]
                cx_, cell_ = (bb[0] + bb[2]) / 2, j["cell"]
            after = {"bars_after_the_clef_bar": 0, "marks": 0}
            for i, m in enumerate(ms):
                if seq[i][0] != j["sys"]:
                    continue
                if seq[i][1] > cell_:
                    after["bars_after_the_clef_bar"] += 1
                for g in m["rgs"]:
                    if g in boxes and (seq[i][1] > cell_ or (seq[i][1] == cell_ and (boxes[g]["box"][0] + boxes[g]["box"][2]) / 2 > cx_)):
                        after["marks"] += 1
            j["written_after_the_clef"] = after
            j["clef_x"] = round(cx_, 1)
            j["clef_cell"] = cell_
        # mid-bar attributes (written after the first note of a bar)
        for pid, ms in parts.items():
            for m in ms:
                for kk in ("clef", "key", "time"):
                    for bf, v in m["ev"][kk]:
                        if not bf:
                            c["written_%s_after_first_note_of_a_bar" % kk] += 1
                        elif m["n"] > 1:
                            c["written_%s_at_bar_start_after_bar_1" % kk] += 1
    # ---- Sean's judged clef marks
    for j in JUDGED:
        entry = dict(j)
        pg = next((p for p in out["pages"] if p["plate"] == j["plate"] and p["page"] == j["page"]), None)
        if pg is None:
            entry["on_saved_pages"] = False
            out["judged"].append(entry)
            continue
        entry["on_saved_pages"] = True
        st = next((x for x in out["staves"] if x["plate"] == j["plate"] and x["page"] == j["page"] and x["sys"] == j["sys"] and x["staff"] == j["staff"]), None)
        entry["staff_row"] = None if st is None else dict(part=st.get("part"), clef_claims=st.get("clef_claims"), written_start=st.get("written_start"),
                                                          written_events=st.get("written_events_after_first_bar", {}).get("clef"),
                                                          unread=st.get("unread_words"))
        out["judged"].append(entry)
    # ---- the staves with no truth: every staff-system that is not one of Sean's judged staves
    judged_staves = {(j["plate"], j["page"], j["sys"], j["staff"]) for j in JUDGED}
    for r in out["staves"]:
        if r.get("unmapped"):
            continue
        if (r["plate"], r["page"], r["sys"], r["staff"]) not in judged_staves:
            cnt[r["plate"]]["staves_no_truth"] += 1
    out["summary"] = {p: dict(c) for p, c in cnt.items()}
    pathlib.Path(out_path).write_text(json.dumps(out, indent=1, default=list))
    for p, c in cnt.items():
        print("\n==", p)
        for k in sorted(c):
            print("  %-70s %d" % (k, c[k]))
    print("\n%d cases, %d staves -> %s" % (len(out["cases"]), len(out["staves"]), out_path))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(HERE / "stage4c/count.json"))
