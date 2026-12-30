"""ROADMAP 2.722 dot fix: cut `data_word_dots_2722.npz` out of the saved page pictures (`mac.{plate}.pN.look.pkl`). Each row: window, plate, pdf page, word,
the reader's box and the one small mark named by eye, in page pixels.  usage: make_dot_fixture.py LOOKS_DIR OUT.npz"""
import json,pickle,sys
import numpy as np
ROWS=[
    ('bit_p', 'lit', 8, 'pizz.', [2600, 2803, 2773, 2883], [2598, 2866, 2606, 2881]),
    ('bit_a', 'bra', 16, 'a 2', [4742, 693, 4823, 737], [4742, 705, 4754, 735]),
    ('a2_dot', 'bra', 4, 'a 2', [3535, 4462, 3623, 4531], [3575, 4512, 3584, 4520]),
    ('over_cresc', 'bra', 4, 'cresc.', [2260, 6695, 2442, 6753], [2406, 6691, 2418, 6701]),
    ('after_dim', 'bra', 25, 'dim.', [3009, 3235, 3160, 3293], [3148, 3238, 3158, 3247]),
    ('under_pizz', 'bra', 25, 'pizz.', [2473, 3228, 2635, 3292], [2518, 3285, 2529, 3295]),
    ('under_cresc_lit', 'lit', 5, 'cresc.', [2432, 2880, 2636, 2933], [2525, 2931, 2535, 2939]),
    ('stop_bra_cresc', 'bra', 1, 'cresc.', [1744, 6458, 1919, 6505], [1903, 6487, 1911, 6495]),
    ('stop_bra_pizz', 'bra', 1, 'pizz.', [2079, 2622, 2226, 2690], [2205, 2662, 2217, 2671]),
    ('stop_bra_dim', 'bra', 1, 'dim.', [3677, 4350, 3837, 4413], [3816, 4393, 3826, 4402]),
    ('stop_bra_marc', 'bra', 8, 'marc.', [3712, 6464, 3910, 6534], [3883, 6511, 3894, 6521]),
    ('stop_lit_cresc', 'lit', 1, 'cresC.', [929, 5825, 1137, 5887], [1111, 5862, 1124, 5875]),
    ('stop_lit_vcl', 'lit', 3, 'Vcl.', [853, 2962, 988, 3027], [963, 3004, 976, 3015]),
    ('stop_lit_bassi', 'lit', 3, 'Bassi.', [867, 6463, 1085, 6519], [1055, 6500, 1067, 6511]),
    ('stop_lit_arco', 'lit', 5, 'arco.', [902, 6465, 1074, 6535], [1053, 6515, 1067, 6527]),
    ('stop_lit_dimin', 'lit', 7, 'dimin.', [1553, 2692, 1802, 2764], [1778, 2737, 1791, 2750]),
    ('stop_lit_ten', 'lit', 8, 'ten.', [1502, 2250, 1644, 2303], [1618, 2279, 1632, 2291]),
]
Z={}; M={}
for n,pl,p,text,b,g in ROWS:
    l=pickle.load(open(f'{sys.argv[1]}/mac.{pl}.p{p}.look.pkl','rb')); im,s=l.ink(),l.scale
    x0,y0,x1,y1=(int(round(v*s)) for v in (b[0]-40,b[1]-50,b[2]+40,b[3]+60)); at=lambda q:[round(v-(x0,y0)[i%2]/s,1) for i,v in enumerate(q)]
    Z[n]=im[y0:y1,x0:x1]; M[n]=dict(plate=pl,page=p,text=text,scale=s,box=at(b),mark=at(g))
np.savez_compressed(sys.argv[2],meta=np.frombuffer(json.dumps(M).encode(),np.uint8),**Z)
