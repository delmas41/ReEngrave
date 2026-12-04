import sys
sys.path.insert(0, '.')
from PIL import Image, ImageDraw
from tools.omr.staged import lane_report as LR
from tools.omr.preprocessing import render_page
OUT = 'out/print/word-proof/'
CASES = [
 ('A_litolff_p4_whole_rest_staff0_bar2', 'litolff', 4, [662.5, 442.2, 686.7, 452.6]),
 ('B_litolff_p4_whole_rest_staff0_bar4', 'litolff', 4, [943.4, 437.3, 971.0, 449.5]),
 ('C_litolff_p4_bar50_natural_A_staff3', 'litolff', 4, [624.55, 895.2, 648.9, 918.1]),
 ('D_litolff_p4_bar51_A_pitch_staff3', 'litolff', 4, [797.6, 893.8, 819.3, 917.8]),
 ('E1_litolff_p4_bar49_chord_low_head', 'litolff', 4, [509.5, 897.3, 533.7, 919.8]),
 ('E2_litolff_p4_bar49_chord_high_head', 'litolff', 4, [505.3, 842.6, 531.2, 860.0]),
 ('F_litolff_p4_bar50_head_blue_lost', 'litolff', 4, [619.6, 842.5, 646.6, 868.7]),
 ('G_litolff_p8_quarter_rest_on_iu', 'litolff', 8, [1790.7, 1270.6, 1820.9, 1315.0]),
 ('H_litolff_p8_bar93_note_half_to_quarter', 'litolff', 8, [1815.2, 1417.4, 1844.1, 1439.3]),
 ('I_litolff_p8_bar119_half_note_staff5', 'litolff', 8, [1816.7, 1254.2, 1842.0, 1271.4]),
 ('J_brahms_p8_word_gained_staff10', 'brahms', 8, [2387.5, 7016.0, 2428.0, 7051.5]),
 ('K1_brahms_p5_slur_sys0_end', 'brahms', 5, [5327.4, 1195.6, 5496.0, 1236.5]),
 ('K2_brahms_p5_slur_sys1_end', 'brahms', 5, [909.5, 4648.7, 982.7, 4671.7]),
 ('L_litolff_p1_tempo_mark_area', 'litolff', 1, [662.4, 1091.8, 831.1, 1146.3]),
]
cache = {}
for name, plate, pg, box in CASES:
    if (plate, pg) not in cache:
        cache.clear()
        cache[(plate, pg)] = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]['pdf']), pg, dpi=600).rgb).convert('RGB')
    im = cache[(plate, pg)]
    u = LR.PLATES[plate]['unit']
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    x0, y0, x1, y1 = max(0, int(cx - 6 * u)), max(0, int(cy - 4 * u)), int(cx + 6 * u), int(cy + 4 * u)
    c = im.crop((x0, y0, x1, y1)).copy()
    ImageDraw.Draw(c).rectangle([box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0], outline=(31, 111, 235), width=1)
    W = 900
    c = c.resize((W, int(W * c.height / c.width)))
    c.save(OUT + name + '.png')
    print(name, c.size, flush=True)
