"""ROADMAP 2.426 (read-only): 8 print crops per top blue bucket -> out/print/2426-census/<plate>/<bucket>.png (2 x 4 montage).
Thin blue box = the written blue note's box (ours, a place to look); the left strip is the page's left margin at the same height (clef/key of that staff).
python3 crops.py PLATE"""
import json, sys, os, random
sys.path.insert(0, os.getcwd())
import cv2, numpy as np
from tools.omr.preprocessing import render_page
LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": LIB + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": LIB + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
plate = sys.argv[1]
BUCKETS = {
 "litolff": {"accidental_family": ["accidental_family"], "fill_part_key": ["fill_part_key"], "far_head_ledger_unread": ["far_head_ledger_unread"],
             "stem_end_ink_only": ["stem_end_ink_only"], "onset_partial_bar": ["onset_from_partial_bar_prefix", "onset_from_partial_bar_suffix"],
             "bar_sum_wrong_after_claimed_gap": ["bar_sum_wrong_after_claimed_gap"], "voice_guessed": ["voice_guessed"]},
 "brahms": {"accidental_family": ["accidental_family"], "onset_partial_bar": ["onset_from_partial_bar_prefix", "onset_from_partial_bar_suffix"],
            "fill_part_key": ["fill_part_key"], "bar_sum_wrong_after_claimed_gap": ["bar_sum_wrong_after_claimed_gap"],
            "carry_clef_past_unread_mark": ["carry_clef_past_unread_mark"], "stem_end_ink_only": ["stem_end_ink_only"],
            "length_of_a_black_head_with_no_stem_found": ["length_of_a_black_head_with_no_stem_found"]},
}
RESTS = {"litolff": {"REST_quarter_rest_boxed_as_other": ["quarter_rest_boxed_as_other"]},
         "brahms": {"REST_onset_partial_bar": ["onset_from_partial_bar_prefix", "onset_from_partial_bar_suffix"], "REST_one_ink_merged": ["one_ink_merged"],
                    "REST_rest_value_from_ink_height": ["rest_value_from_ink_height"]}}
J = json.load(open("benchmarks/blue-census-2026-12/joined_%s.json" % plate))
random.seed(2426)
picks = {}
for bk, rules in BUCKETS[plate].items():
    pool = [h for h in J if h["kind"] == "note" and h["rule"] in rules]
    picks[bk] = random.sample(pool, min(8, len(pool)))
for bk, rules in RESTS[plate].items():
    pool = [h for h in J if h["kind"] == "rest" and h["rule"] in rules]
    picks[bk] = random.sample(pool, min(8, len(pool)))
need = sorted({h["page"] for v in picks.values() for h in v})
tiles = {bk: [None] * len(v) for bk, v in picks.items()}
W, H, LS = 620, 250, 300
for pg in need:
    im = render_page(PDF[plate], pg).rgb
    Hh, Ww = im.shape[:2]
    for bk, v in picks.items():
        for i, h in enumerate(v):
            if h["page"] != pg: continue
            cx, cy = int(h["cx"]), int(h["cy"])
            x0 = max(0, min(Ww - W, cx - W // 2)); y0 = max(0, min(Hh - H, cy - H // 2))
            c = im[y0:y0 + H, x0:x0 + W].copy()
            b = [int(t) for t in h["box"]]
            cv2.rectangle(c, (b[0] - x0, b[1] - y0), (b[2] - x0, b[3] - y0), (235, 111, 31), 1)   # RGB for #1F6FEB
            left = im[y0:y0 + H, 60:60 + LS].copy()
            t = np.concatenate([left, np.full((H, 8, 3), 255, np.uint8), c], axis=1)
            cv2.putText(t, "%s p%d m%s %s %s" % (h["part"], pg, h["measure"], h["pitch"] or "rest", h["type"]), (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 0, 0), 1)
            tiles[bk][i] = t
    del im
od = "out/print/2426-census/" + plate
os.makedirs(od, exist_ok=True)
for bk, ts in tiles.items():
    ts = [t for t in ts if t is not None]
    while len(ts) % 2: ts.append(np.full_like(ts[0], 255))
    rows = [np.concatenate([ts[i], np.full((H, 10, 3), 255, np.uint8), ts[i + 1]], axis=1) for i in range(0, len(ts), 2)]
    sep = np.full((6, rows[0].shape[1], 3), 255, np.uint8)
    out = rows[0]
    for r in rows[1:]: out = np.concatenate([out, sep, r], axis=0)
    cv2.imwrite(os.path.join(od, bk + ".png"), cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
    json.dump([{k: h[k] for k in ("part", "measure", "page", "rg", "pitch", "type", "rule", "box")} for h in picks[bk]], open(os.path.join(od, bk + ".json"), "w"))
    print(bk, len(ts))
