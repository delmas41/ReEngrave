import json,sys,collections,statistics
sys.path.insert(0,'.')
import analyse
S=[]
def add(sc,L):
    for t in L: S.append((sc,)+t)
add('mahler',[(2,0,5),(3,0,4),(3,0,5),(3,0,6),(3,0,9),(4,0,3),(4,0,4),(4,0,7),(6,0,3),(6,0,4),(6,0,8),(7,0,6),(7,0,10),(8,0,6),(9,0,4),(9,0,5),(9,0,6)]+[(0,0,7),(5,0,3),(8,0,10),(2,0,4),(9,0,7)])
add('tchai',[(142,0,4),(142,1,6),(142,1,7),(142,1,8),(142,1,11),(143,0,4),(143,1,2),(143,1,3),(143,1,4),(144,0,2),(144,0,3),(144,0,4),(144,1,2),(144,1,3),(144,1,4),(145,0,6),(145,0,7),(145,0,8),(145,0,11)]+[(136,0,6),(143,0,2),(144,0,7)])
add('brahms',[(11,0,5),(11,0,6),(11,0,7),(11,0,8),(11,1,5),(11,1,6),(11,1,7)]+[(0,0,6),(12,1,7),(14,0,8)])
add('mozart',[(0,0,3),(0,0,4),(2,0,4)])
add('beet',[(1,0,4),(1,0,5),(1,0,6)])
assert len(S)==60,len(S)
out=[]
for t in S:
    f=analyse.feat(*t)
    v=f['value']; oc=f['outcome']
    f['truth']=0
    f['verdict']='abstained' if oc!='decided' else ('right' if v==0 else 'wrong')
    out.append(f)
json.dump(out,open('seed60.json','w'),default=str)
C=collections.Counter((f['score'],f['verdict']) for f in out); print(sorted(C.items()))
C=collections.Counter((f['verdict'],f['reason']) for f in out); print(sorted(C.items(),key=str))
for f in out:
    mk=f['markers']
    m0=mk[0] if mk else {}
    print(f"{f['score'][:3]} {f['p']}/{f['s']}/{f['i']} {str(f['inst'])[:7]:7} {f['verdict']:9} {str(f['value']):4} {f['reason']:26} nmk={len(mk)} gapclef={m0.get('gap_clef_sp')} vout={m0.get('v_out_sp')} step={m0.get('step')} s1={m0.get('slot1_step')} gaphead={m0.get('gap_head_sp')} touch={m0.get('touch_head')} cls={m0.get('cls')}")
