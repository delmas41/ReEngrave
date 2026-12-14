import json, sys
sys.argv=[sys.argv[0]]
import geo, holes
C=json.load(open('cases.json'))
for i,o in enumerate(C):
    p=int(o['g'].split('/')[1]); b=geo.page(p)
    L=o['local'] if all(x is not None for x in o['local']) else o['comb']
    H=holes.holes(b,o['box'],o['sp'],L)
    ps=[(round(geo.pos_against(h['cy'],L),2),h['a'],int(h.get('cut',0))) for h in H]
    bp=o['pos_box_local'] if o['pos_box_local'] is not None else o['rec_pos']
    pick=min(ps,key=lambda h:abs(h[0]-bp))[0] if ps else None
    ok='RIGHT' if pick is not None and round(pick)==o['truth_pos'] else 'wrong'
    print('#%-2d %-18s %-6s tp %3d rec %6.2f | holes %s pick %s %s'%(i,o['where'],o['seen'],o['truth_pos'],o['rec_pos'],ps,pick,ok))
