"""ROADMAP 2.571 step 1 -- THE POPULATION. From the 2.563 ledger (his bar truth on Litolff p2, p3 and Brahms p1; 78 marks with nothing
written at their place, 1,844 read right): every box any reader filed whose rectangle holds at least half of the mark's own ink pixels,
by reader, family and fate. A mark is NEVER BOXED when no PRODUCTION detector box of a note or rest class holds its ink; it is
'boxed as another kind' when only a production box of another mark-sized kind does; 'rescued' when only a second-look reader's box does.

    python3 pop.py            -> SCR/2571/pop.json
"""
import collections
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import c2571 as C  # noqa: E402

COVER = 0.5           # a box "holds the mark" when its rectangle holds at least this share of the mark's own ink pixels
MARK_SIZED_SP = 3.0   # a box of another kind counts as boxing the mark only if no side is longer than this (a slur box is not)


def boxes_over(P, r):
    ib = r["ink_box"]
    u = P.sp.get(C.staff_key(r), 16.0)
    out = []
    for b in P.boxes:
        if b["subj"].split("/")[1] != str(r["page"]):
            continue
        bx = b["box"]
        if bx[2] < ib[0] or bx[0] > ib[2] or bx[3] < ib[1] or bx[1] > ib[3]:
            continue
        cv = C.cover(bx, ib, P.name, r["page"])
        if cv < COVER:
            continue
        p = b["subj"].split("/")
        own = (int(p[2]), int(p[3])) == (r["system"], r["staff"])
        w, h = (bx[2] - bx[0]) / u, (bx[3] - bx[1]) / u
        out.append(dict(subj=b["subj"], reader=b["reader"], source=b["source"], cls=b["cls"], fam=C.fam(b["cls"]), conf=round(b["conf"], 3),
                        cover=round(cv, 2), w_sp=round(w, 2), h_sp=round(h, 2), own_staff=own, refused=P.refused(b["subj"]),
                        box=[round(v, 1) for v in bx]))
    return out


def classify(over, kind):
    """boxed: a production box of the mark's OWN family (a head for a note, a rest for a rest) in its own staff's bar picture holds its
    ink. Otherwise, in order: boxed_from_another_staff (own family, another staff's picture); boxed_as_another_kind (a production box of the
    other family, or of another mark-sized kind); inside_a_larger_box (only a production box of another kind larger than a mark);
    rescue_box_only (only a second-look reader's head/rest box); no_box."""
    own_fam = "head" if kind == "note" else "rest"
    prod = [b for b in over if b["reader"] == "detector"]
    if any(b["fam"] == own_fam and b["own_staff"] for b in prod):
        return "boxed"
    if any(b["fam"] == own_fam for b in prod):
        return "boxed_from_another_staff"
    if any(b["fam"] in ("head", "rest") or (b["fam"] == "other" and max(b["w_sp"], b["h_sp"]) <= MARK_SIZED_SP) for b in prod):
        return "boxed_as_another_kind"
    if any(b["fam"] == "other" for b in prod):
        return "inside_a_larger_box"
    if any(b["reader"] in C.RESCUE_READERS and b["fam"] in ("head", "rest") for b in over):
        return "rescue_box_only"
    return "no_box"


def main():
    L = C.ledger()
    plates = {n: C.Plate(n) for n in ("litolff", "brahms")}
    rows = []
    for grp in ("lost", "read"):
        for r in L[grp]:
            if not r.get("ink_box"):
                continue
            P = plates[r["plate"]]
            over = boxes_over(P, r)
            cat = classify(over, r["kind"])
            rows.append(dict(id=r["id"], group=grp, plate=r["plate"], page=r["page"], system=r["system"], staff=r["staff"], cell=r["cell"],
                             where=r["where"], kind=r["kind"], pitch=r.get("pitch"), value_q=r.get("value_q"), onset=r.get("onset"),
                             written_elsewhere=r.get("written_elsewhere", False), had_box_2563=r.get("had_box"),
                             last_alive=r.get("last_alive"), killer=r.get("killer"), truth_bar=r.get("truth_bar"),
                             staff_name=r.get("staff_name"), staff_kind=r.get("staff_kind"), ink_box=r["ink_box"],
                             written_box=(r.get("box") or {}).get("subj") if grp == "read" else None,
                             cat=cat, over=over, ink=r.get("ink"), place_in_bar=r.get("place_in_bar"),
                             two_voices=r.get("two_voices_in_bar"), chord=r.get("chord"), second_mate=r.get("second_mate"),
                             pos_expected=r.get("pos_expected")))
    # the read-right marks whose WRITTEN box came from a second-look reader (and no production head/rest box holds the ink)
    for row in rows:
        if row["group"] != "read":
            continue
        wb = plates[row["plate"]].by_subj.get(row["written_box"] or "")
        row["written_reader"] = wb["reader"] if wb else None
        row["rescued"] = bool(wb and wb["reader"] != "detector" and row["cat"] not in ("boxed", "boxed_from_another_staff"))
    json.dump(rows, open(C.OUT / "pop.json", "w"), indent=0)
    lost = [r for r in rows if r["group"] == "lost"]
    print("lost", len(lost))
    for we in (False, True):
        print(" written elsewhere" if we else " truly not in the file",
              collections.Counter((r["plate"], r["cat"]) for r in lost if r["written_elsewhere"] == we))
    read = [r for r in rows if r["group"] == "read"]
    print("read", len(read), collections.Counter((r["plate"], r["cat"]) for r in read))
    print("read written by", collections.Counter((r["plate"], r["written_reader"]) for r in read))
    print("rescued (written from a second-look box, no production box on the ink)",
          collections.Counter((r["plate"], r["kind"], r["written_reader"]) for r in read if r["rescued"]))
    print()
    for r in lost:
        if r["cat"] in ("boxed",):
            continue
        print(r["id"], r["where"], r["pitch"] or "rest", r["cat"], "WE" if r["written_elsewhere"] else "",
              [(b["reader"][:12], b["cls"], b["conf"], b["cover"], b["own_staff"], b["refused"]) for b in r["over"]])


if __name__ == "__main__":
    main()
