import sys,pickle; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from pic import *
from cols import np_,dia
from tools.omr.staged import bar_truth as B
import json
from fractions import Fraction as F
M='/private/tmp/claude-501/s/939606582134/scratchpad/l2710r2/arms/bra.p25.unset'
C,HD,W=pickle.load(open(S+'probeEI/r6.mvt.pkl','rb')); by={h['id']:(i,k) for i,H in HD.items() for k,h in enumerate(H)}
nb=collections.defaultdict(list)
for a,b,i,n in W:
    if n>=.93: nb[(a,i)].append((b,n)); nb[(b,i)].append((a,n))
sym=json.load(open(M+'.symbols.json')); hs=collections.defaultdict(list)
for h in sym['hosts']:
    if h.get('pitch') and h.get('rg','').startswith('glyph/25/'): hs[tuple(map(int,h['rg'].split('/')[1:5]))].append(h)
c=collections.Counter(); ctl=collections.Counter()
for it in B.score_file(open(M+'.musicxml').read(),'brahms',[25])['items']:
    if it['kind']!='pitch' or it['truth'] in(None,'','rest') or not it['got']: continue
    p=(it['page'],it['system'],it['staff'],it['cell']); cand=[h for h in hs.get(p,[]) if np_(h['pitch'])==it['got'] and h['rg'] in by]
    if not cand: continue
    cand.sort(key=lambda h:abs(float(F(h['onset'] or 0))-float(it['t']))); i,k=by[cand[0]['rg']]; m=HD[i][k]
    d=dia(it['got'])-dia(it['truth']); v=collections.Counter(HD[b][k]['pos'] for b,n in nb.get((i,k),[]) if not HD[b][k]['refused'])
    c['right' if d==0 else 'step lost']+=1
    if d==0:
        ctl['right heads']+=1
        if len(v)==1 and list(v)[0]==m['pos'] and v[m['pos']]>=2: ctl['would be put back if misread (two twins)']+=1
        if len(v)==1 and list(v)[0]==m['pos']: ctl['would be put back if refused (one twin)']+=1
    else: print(it['where'],it['t'],it['truth'],it['got'],'ours',m['pos'],'his',m['pos']+d,m['refused'],dict(v),it['flag'])
print(c,ctl)
