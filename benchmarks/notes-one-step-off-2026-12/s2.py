import json, sys
sys.argv=[sys.argv[0]]
import geo, stack
C=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'cases.json'))
for i,o in enumerate(C):
    p=int(o['g'].split('/')[1]); b=geo.page(p)
    L=o['local'] if all(x is not None for x in o['local']) else o['comb']
    st=stack.stack_heads(b,o['box'],o['sp'],lambda y: geo.pos_against(y,L))
    if not st: print(i,o['where'],'none'); continue
    bp=o['pos_box_local'] if o['pos_box_local'] is not None else o['rec_pos']
    pick=min(st['heads'],key=lambda h:abs(h-bp))
    print('#%-2d %-18s %-6s tp %3d rec %6.2f | E %.2f n %d heads %s pick %5.2f -> %s'%(i,o['where'],o['seen'],o['truth_pos'],o['rec_pos'],st['E'],st['n'],[round(h,2) for h in st['heads']],pick,'RIGHT' if round(pick)==o['truth_pos'] else 'wrong'))
