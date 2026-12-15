"""2.547: cut the REAL rows the controls read, from the saved records (Mozart 40 Baerenreiter 2026-12-14 third; Tchaikovsky 4 Jurgenson 2026-12-15
fourth): every staff's standing instrument / slot_index / clef verdict, and for a few named glyphs their box and band rows. Writes
tools/omr/tests/fixtures/three_readers_of_the_part_2547.json."""
import json, sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from tools.omr.staged.judged import iter_array
from tools.omr import instruments as I
from tools.omr.staged import staff_family as SF
R = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records")
SC = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/2547")
KEEP = ("id", "subject", "quantity", "outcome", "value", "decider", "reason", "supersedes")


def staff_verdicts(path):
    rows = collections.defaultdict(list)
    for v in iter_array(path, "verdicts"):
        if v["quantity"] in ("instrument", "slot_index", "clef", "part_name") and v["subject"].startswith("staff/"):
            rows[v["quantity"]].append({k: v.get(k) for k in KEEP})
    out = []
    for q, L in rows.items():
        sup = {r["supersedes"] for r in L if r["supersedes"]}
        out += [r for r in L if r["id"] not in sup]
    return out


def glyph_rows(path, glyphs):
    out = []
    for o in iter_array(path, "observations"):
        if o["subject"] in glyphs and o["quantity"] in ("glyph_box", "glyph_band_distance"):
            out.append({k: o.get(k) for k in ("id", "subject", "quantity", "value", "detail")})
    return out


moz = R / "mozart40-barenreiter-mvt1-whole-20261214-third.record.json"
tch = R / "tchaikovsky4-jurgenson-mvt1-whole-20261215-fourth.record.json"
m0 = json.load(open(SC / "s0_moz.json"))["range_veto"]
t0 = json.load(open(SC / "s0_tch.json"))["range_veto"]
# real heads: Mozart p1 Flute head far below its staff (print: the lower staff's head, c07), a Tchaikovsky head whose part rests on family_block
mz_veto = "glyph/1/0/0/6/13"
tc_block = [x["glyph"] for x in t0["all_newly_vetoed"] if x["gate"] == "all" and x["category"] == "notehead"
            and all(v["slot_reason"] == "family_block" for v in x["vetoed"].values())][:1]
glyphs_m = {mz_veto}
glyphs_t = set(tc_block)
# a REAL in-range Flute head, and a real non-head (beam) with a Flute candidate out of range, found by the same arithmetic as step0
cat = {}
bands = collections.defaultdict(list)
for o in iter_array(moz, "observations"):
    if o["quantity"] == "glyph_box":
        cat[o["subject"]] = (o.get("detail") or {}).get("category")
    elif o["quantity"] == "glyph_band_distance" and o["subject"].startswith("glyph/1/0/0/"):
        bands[o["subject"]].append(o)
sv = staff_verdicts(moz)
clef = {r["subject"]: r["value"] for r in sv if r["quantity"] == "clef" and r["outcome"] == "decided"}
from tools.omr.pitch_resolver import _pitch_from_position, pitch_to_midi
inrange, beam = None, None
for g, bl in sorted(bands.items()):
    for b in bl:
        c = b["detail"]["candidate"]
        if c != "staff/1/0/0" or c not in clef or not b["detail"].get("own"):
            continue
        n = _pitch_from_position(int(round(float(b["detail"]["position_in_candidate"]))), clef[c])
        midi = pitch_to_midi(n) if n else None
        if midi is None:
            continue
        if cat.get(g) == "notehead" and 59 <= midi <= 96 and inrange is None:
            inrange = g
        if cat.get(g) != "notehead" and not (59 <= midi <= 96) and beam is None:
            beam = g
print("in-range head", inrange, "non-head out of range", beam, cat.get(beam), "tch block head", tc_block)
glyphs_m |= {inrange, beam}
fx = {"mozart": {"verdicts": sv, "obs": glyph_rows(moz, glyphs_m)},
      "tchaikovsky": {"verdicts": staff_verdicts(tch), "obs": glyph_rows(tch, glyphs_t)},
      "glyphs": {"mozart_head_far_below_its_flute": mz_veto, "mozart_head_in_flute_range": inrange, "mozart_nonhead_out_of_range": beam,
                 "tch_head_part_by_family_block": tc_block[0] if tc_block else None}}
out = pathlib.Path(__file__).resolve().parents[2] / "tools/omr/tests/fixtures/three_readers_of_the_part_2547.json"
json.dump(fx, open(out, "w"), indent=0)
print(out, out.stat().st_size)
