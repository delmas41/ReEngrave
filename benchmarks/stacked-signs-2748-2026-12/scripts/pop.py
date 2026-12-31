"""cases: every chord/single note of his truth matched to a head box, with the printed sign his truth implies."""
import sys; sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9d7314a401c88bc4')
import pickle,json,re,collections,numpy as np
from tools.omr.staged import head_place_ink as H
S='/private/tmp/claude-501/s/856574397030/scratchpad/probeEH/'
import os
HELD='_h' if os.environ.get('HELD') else ''
P=pickle.load(open(S+'pop%s.pkl'%HELD,'rb'))
CL=pickle.load(open(S+'cl%s.pkl'%HELD,'rb'))
if not HELD: P[('bra',1)]['lines']=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/probe-DF-r12/sl_brahms_p1.json'))
TOP={'treble':5*7+3,'bass':3*7+5,'alto':4*7+4,'tenor':4*7+2}
ST=dict(C=0,D=1,E=2,F=3,G=4,A=5,B=6)
def kindof(n):
    m=re.match(r'([A-G])(bb|b|#|x|n)?(-?\d+)',n); return {'#':'sharp','b':'flat',None:'natural','n':'natural'}.get(m[2],m[2])
def step(n):
    m=re.match(r'([A-G])(bb|b|#|x|n)?(-?\d+)',n); return int(m[3])*7+ST[m[1]]
IMG={}
def img(k,pg):
    if (k,pg) not in IMG:
        if len(IMG)>2: IMG.clear()
        z=np.load(S+f'ras/{k}{pg}.npz'); IMG[(k,pg)]=(z['ink'],z['staff'])
    return IMG[(k,pg)]
def cases():
    out=[]
    for (k,pg),d in sorted(P.items()):
        ink,_=img(k,pg)
        heads=[(s,b[1]) for s,b in d['boxes'].items() if str(b[0]).startswith('notehead')]
        hb=collections.defaultdict(list)
        for s,b in heads: hb[tuple(s.split('/')[1:4])].append((s,b))
        # chord = truth notes with the same onset in the bar on the staff, same x column
        rows=[n for n in d['notes'] if n['mark'] in d['boxes'] and str(d['boxes'][n['mark']][0]).startswith('notehead') and n['clef'] in TOP]
        g=collections.defaultdict(list)
        for n in rows: g[(n['sys'],n['staff'],n['cell'],round(n['t'],3))].append(n)
        for key,ns in g.items():
            Ls=d['lines'].get('staff/%d/%d/%d'%(pg,key[0],key[1]))
            if not Ls or len(Ls)!=5: continue
            Ls=CL.get((k,pg)+key[:3],Ls)
            sp0=(Ls[-1]-Ls[0])/4
            for n in ns:
                b=d['boxes'][n['mark']][1]; x=(b[0]+b[2])/2; ll=H.local_lines(ink,Ls,sp0,x); sp=(ll[-1]-ll[0])/4
                pl=TOP[n['clef']]-step(n['his']['pitch']); y=ll[0]+pl*sp/2
                n.update(pub=k,page=pg,box=b,x=x,y=y,sp=sp,lines=ll,place=pl,group=key,
                    printed=kindof(n['his']['pitch']) if (str(n['need']).startswith('printed') or n['his'].get('printed_sign')) else None,
                    spell=kindof(n['his']['pitch']),boxoff=((b[1]+b[3])/2-y)/sp)
            xs=[n['x'] for n in ns]
            for n in ns:
                n['mates']=[m for m in ns if abs(m['x']-n['x'])<1.6*n['sp']]
                n['n']=len(n['mates']); n['lx']=min(m['box'][0] for m in n['mates'])
                w=n['ex'].get('written'); n['written']=w
                n['status']='right' if n['ex'].get('as')=='right' and n['ex'].get('written') else 'lost'
                n['acconly']= bool(w) and w.rstrip('!')!=n['his']['pitch'].rstrip('!') and re.match(r'([A-G])',w)[1]==n['his']['pitch'][0] and w[-1]==n['his']['pitch'].rstrip('!')[-1]
                out.append(n)
    return out
if __name__=='__main__':
    C=cases(); pickle.dump(C,open(S+'cases%s.pkl'%HELD,'wb'))
    T=collections.Counter()
    for n in C: T[(n['pub'],'chord' if n['n']>1 else 'single','printed '+n['printed'] if n['printed'] else 'none',n['status'],n['acconly'])]+=1
    for a,b in sorted(T.items()): print(a,b)
    print('boxoff>0.45',sum(abs(n['boxoff'])>.45 for n in C),len(C))
    for n in C:
        if n['acconly']: print(n['pub'],n['page'],n['ins'],n['bar'],n['t'],n['his']['pitch'],'wrote',n['written'],n['ex'].get('colour'),'printed',n['printed'],'n',n['n'],n['need'][:30] if n['need'] else None)
